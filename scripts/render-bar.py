#!/usr/bin/env python3
"""Generate named Waybar configuration, GTK menus and desktop-palette CSS."""
import argparse
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from wallpaper import contrast, luminance, read_theme, rgb, ROLES

MARK = "# rice-ubuntu-1: managed session file"
CSS_MARK = "/*\n" + MARK + "\n*/\n"
NAMES = ("Status", "Browser", "Development", "Terminal", "Media",
         "Communications", "Files", "Other 1", "Other 2", "Other 3")
ICONS = tuple(chr(int(x, 16)) for x in ("f0e4", "f0ac", "f121", "f120", "f001",
                                         "f086", "f07b", "f10c", "f096", "f219"))
MEDIA = [
    ("previous", "Previous track"), ("play-pause", "Play / pause"), ("next", "Next track"),
    ("back", "Seek back 10 seconds"), ("forward", "Seek forward 10 seconds"),
    ("shuffle", "Toggle shuffle"), ("repeat", "Cycle repeat"),
]
SYSTEM = [
    ("volume-down", "Volume -5%"), ("volume-up", "Volume +5%"), ("mute", "Toggle mute"),
    ("brightness-down", "Brightness -10%"), ("brightness-up", "Brightness +10%"),
    ("sound-settings", "Sound settings"),
    ("wifi-on", "Wi-Fi on"), ("wifi-off", "Wi-Fi off"), ("wifi-settings", "Wi-Fi settings"),
    ("bluetooth-on", "Bluetooth on"), ("bluetooth-off", "Bluetooth off"),
    ("bluetooth-settings", "Bluetooth settings"), ("balanced", "Balanced power profile"),
    ("power-saver", "Power saver"), ("power-settings", "Battery and power settings"),
    ("lock", "Lock screen"),
]
PREFIX = "rice-ubuntu-1-"


def menu_xml(items):
    root = ET.Element("interface")
    menu = ET.SubElement(root, "object", {"class": "GtkMenu", "id": "menu"})
    for action, label in items:
        item = ET.SubElement(ET.SubElement(menu, "child"), "object",
                             {"class": "GtkMenuItem", "id": action})
        ET.SubElement(item, "property", {"name": "label"}).text = label
        ET.SubElement(item, "property", {"name": "visible"}).text = "True"
    ET.indent(root)
    return '<?xml version="1.0" encoding="UTF-8"?>\n<!--\n' + MARK + "\n-->\n" + ET.tostring(root, encoding="unicode") + "\n"


def focused_app_rewrites():
    # Keep these anchored, capture-free aliases as the source of truth.
    aliases = {
        r"^firefox.*$": "Firefox",
        r"^org\.mozilla\.firefox$": "Firefox",
        r"^kitty$": "Kitty",
        r"^org\.gnome\.Nautilus$": "Files",
        r"^nautilus$": "Files",
        r"^code$": "VS Code",
        r"^org\.gnome\.Settings$": "Settings",
    }
    # Waybar 0.15.0 tests each rule against the original value and applies
    # replacements to the accumulated result. Avoid overlapping an alias,
    # regardless of JSON object iteration order. Use only noncapturing groups
    # in the prefix, leaving the application's original spelling in group 1.
    # Require >=3 identifier components and a nonnumeric final identifier.
    reverse_domain = (
        r"^(?!(?:" + "|".join(aliases) + r"))"
        r"[A-Za-z][A-Za-z0-9-]*\.(?:[A-Za-z0-9_][A-Za-z0-9_-]*\.)+"
        r"(?=[A-Za-z0-9_-]*[A-Za-z_])([A-Za-z0-9_][A-Za-z0-9_-]*)$"
    )
    return {**aliases, reverse_domain: "$1"}


def build_config(config):
    if not re.fullmatch(r"/[A-Za-z0-9_./-]+", str(config)):
        raise ValueError("Unsupported native configuration path")
    helper = "python3 " + str(config / (PREFIX + "bar.py"))
    def menu(kind, items):
        return {"menu": "on-click", "menu-file": str(config / (PREFIX + kind + "-menu.xml")),
                "menu-actions": {name: helper + " " + kind + "-action " + name for name, _ in items}}
    icons = dict(zip(NAMES, ICONS))
    icons.update({str(i): icon for i, icon in enumerate(ICONS, 1)})
    icons["default"] = "\uf10c"
    # The reference-layout quick settings panel is opened on left click.
    # Preserve the original native menu as an explicit right-click fallback.
    controls = {**menu("system", SYSTEM), "menu": "on-click-right",
                "on-click": "python3 " + str(config / (PREFIX + "quick-settings.py"))}
    return {
        "name": "rice", "layer": "top", "position": "top", "height": 28,
        # 1536 logical px at 125% on the laptop; symmetric margins approximate 80%.
        "margin-top": 1, "margin-bottom": 0, "margin-left": 154, "margin-right": 154,
        "exclusive": True, "fixed-center": True, "spacing": 3,
        "modules-left": ["hyprland/workspaces", "custom/media"],
        "modules-center": ["hyprland/window"],
        "modules-right": ["cpu", "custom/hardware", "memory", "clock", "tray",
                          "bluetooth", "pulseaudio", "network", "battery"],
        "hyprland/workspaces": {"format": "{icon}", "format-icons": icons,
            "all-outputs": True, "active-only": False, "persistent-only": False,
            "show-special": False, "sort-by": "id", "disable-scroll": True},
        "custom/media": {"exec": helper + " media", "return-type": "json",
            "format": "{}", "escape": True, "restart-interval": 5, "max-length": 29,
            "exec-on-event": False, **menu("media", MEDIA)},
        "hyprland/window": {"format": "{class}", "max-length": 16, "tooltip": False,
            "rewrite": focused_app_rewrites()},
        "cpu": {"interval": 3, "format": "CPU {usage}%", "tooltip": True},
        "custom/hardware": {"exec": helper + " hardware", "interval": 10,
                            "return-type": "json", "format": "{}", "escape": True},
        "memory": {"interval": 5, "format": "RAM {percentage}%"},
        "clock": {"interval": 60, "format": "{:%a %d %b %H:%M}",
                  "tooltip-format": "{:%A, %d %B %Y}"},
        "tray": {"icon-size": 12, "spacing": 3, "show-passive-items": False},
        "bluetooth": {"format": "\uf294", "format-off": "\uf294 off",
                      "format-disabled": "\uf294 off", "format-connected": "\uf294",
                      "format-no-controller": "", **controls},
        "pulseaudio": {"format": "{icon} {volume}%", "format-muted": "\uf026 M",
                       "format-icons": {"default": ["\uf026", "\uf027", "\uf028"]},
                       "scroll-step": 5, "max-volume": 100, **controls},
        "network": {"format-wifi": "\uf1eb", "format-ethernet": "\uf0c1",
                    "format-disconnected": "\uf127", "format-disabled": "\uf127",
                    "tooltip-format-wifi": "{essid} \u00b7 {signalStrength}%",
                    "tooltip-format-disconnected": "Network disconnected", **controls},
        "battery": {"interval": 15, "format": "{icon} {capacity}%",
                    "format-charging": "\uf0e7 {capacity}%", "format-full": "\uf240 {capacity}%",
                    "format-icons": ["\uf244", "\uf243", "\uf242", "\uf241", "\uf240"],
                    "states": {"warning": 20, "critical": 10}, **controls},
    }


def glass_alpha(data):
    # Gradient endpoints are 92% surface / 8% existing accent. Require >=4.5:1
    # foreground against both endpoints over any RGB backdrop; no extra swatches.
    s, f, p, b = (rgb(data[k]) for k in ROLES)
    ends = [tuple(round(0.92 * x + 0.08 * y) for x, y in zip(s, c)) for c in (p, b)]
    lighter = luminance(f) > luminance(s)
    for percent in range(85, 101):
        alpha = percent / 100
        worst = [tuple(round(alpha * x + (1-alpha) * (255 if lighter else 0)) for x in c)
                 for c in ends + [s]]
        if all(contrast(c, f) >= 4.55 and (luminance(c) < luminance(f)) == lighter for c in worst):
            return alpha
    raise ValueError("Cannot make readable bar using the selected palette")


def css(data):
    alpha = glass_alpha(data)
    definitions = "".join(f"@define-color rice_{k} #{data[k]};\n" for k in ROLES)
    return CSS_MARK + definitions + f"""
* {{
    font-family: "Ubuntu Sans", "FontAwesome", "DejaVu Sans";
    font-size: 11px;
    min-height: 0;
    color: @rice_foreground;
    text-shadow: none;
    box-shadow: none;
}}
window#waybar {{
    background-color: transparent;
    background-image: linear-gradient(to right,
        alpha(mix(@rice_surface, @rice_primary, 0.08), {alpha:.2f}),
        alpha(mix(@rice_surface, @rice_secondary, 0.08), {alpha:.2f}));
    border: 1px solid alpha(@rice_secondary, 0.60);
    border-radius: 8px;
}}
#workspaces {{ padding: 1px 3px; }}
#workspaces button {{
    min-width: 17px;
    min-height: 0;
    padding: 0 1px;
    margin: 2px 1px;
    border: 1px solid @rice_secondary;
    border-radius: 5px;
    background: transparent;
    transition: background-color 300ms ease-out, color 300ms ease-out;
}}
#workspaces button.empty {{
    border-color: transparent;
    opacity: 0.72;
}}
#workspaces button.active {{
    background-color: @rice_primary;
    border-color: @rice_primary;
    opacity: 1;
}}
#workspaces button.active label {{ color: @rice_surface; }}
#workspaces button:hover {{ border-color: @rice_primary; }}
@keyframes rice-urgent {{ 0% {{ opacity: 1; }} 50% {{ opacity: 0.55; }} 100% {{ opacity: 1; }} }}
#workspaces button.urgent {{
    border-color: @rice_primary;
    animation: rice-urgent 2s ease-in-out infinite;
}}
#window {{ padding: 0 5px; font-weight: 600; }}
#custom-media, #cpu, #custom-hardware, #memory, #clock, #tray,
#bluetooth, #pulseaudio, #network, #battery {{ padding: 0 3px; }}
#battery.critical {{ border-bottom: 1px solid @rice_foreground; }}
menu, tooltip {{
    background-color: alpha(@rice_surface, {alpha:.2f});
    background-image: none;
    border: 1px solid @rice_secondary;
    border-radius: 8px;
    padding: 5px;
}}
/* Native GTK CSS experiment: keep the items visible and fade them in slowly.
   Replaying the animation on each opening depends on GTK menu mapping. */
@keyframes rice-popup-content {{ from {{ opacity: 0.20; }} to {{ opacity: 1; }} }}
menu > menuitem {{
    background: transparent;
    border-radius: 5px;
    padding: 5px 9px;
    animation: rice-popup-content 1200ms ease-out 600ms both;
    transition: background-color 250ms ease-out, color 250ms ease-out;
}}
menuitem:hover {{ background-color: @rice_primary; }}
menuitem:hover label {{ color: @rice_surface; }}
menuitem:disabled {{ opacity: 0.5; }}

/* Standalone right-hand panel: share the current Waybar font and palette. */
window#rice-quick-settings, window#rice-quick-dismiss {{
    background-color: transparent;
    background-image: none;
    border: none;
    box-shadow: none;
}}
#rice-quick-settings .rice-quick-panel {{
    background-color: alpha(@rice_surface, {alpha:.2f});
    background-image: none;
    border: 1px solid @rice_secondary;
    border-radius: 8px;
}}
#rice-quick-settings button.rice-quick-button {{
    min-width: 0;
    min-height: 0;
    padding: 4px 7px;
    border: 1px solid alpha(@rice_secondary, 0.35);
    border-radius: 8px;
    background-color: mix(@rice_surface, @rice_secondary, 0.10);
    background-image: none;
    box-shadow: none;
    text-shadow: none;
    transition: background-color 180ms ease-out;
}}
#rice-quick-settings button.rice-tile-main {{ border-radius: 8px 0 0 8px; }}
#rice-quick-settings button.rice-tile-arrow {{ border-radius: 0 8px 8px 0; }}
#rice-quick-settings button.rice-quick-button:hover {{ border-color: @rice_primary; }}
#rice-quick-settings button.rice-quick-active {{ background-color: @rice_primary; border-color: @rice_primary; }}
#rice-quick-settings button.rice-quick-active label {{ color: @rice_surface; }}
#rice-quick-settings button.rice-quick-button:disabled {{ opacity: 0.50; }}
#rice-quick-settings .rice-quick-subtitle {{ opacity: 0.85; }}
#rice-quick-settings scale {{ padding: 0 4px; }}
#rice-quick-settings scale trough {{
    min-height: 6px;
    background-color: mix(@rice_surface, @rice_secondary, 0.20);
    background-image: none;
    border: none;
    border-radius: 4px;
    box-shadow: none;
}}
#rice-quick-settings scale highlight {{
    background-color: @rice_primary;
    background-image: none;
    border: none;
    border-radius: 4px;
    box-shadow: none;
}}
#rice-quick-settings scale slider {{
    min-height: 12px;
    min-width: 12px;
    margin: -3px;
    background-color: @rice_foreground;
    background-image: none;
    border: 2px solid @rice_primary;
    border-radius: 50%;
    box-shadow: none;
}}
#rice-quick-settings scale:disabled {{ opacity: 0.50; }}
"""


CAVA = MARK + """
[general]
bars = 12
framerate = 15
autosens = 1

[input]
method = pulse
source = auto

[output]
method = raw
channels = mono
raw_target = /dev/stdout
data_format = ascii
ascii_max_range = 7
bar_delimiter = 59
frame_delimiter = 10
"""


def render(config, stage, palette):
    files = {
        PREFIX + "waybar.jsonc": CSS_MARK + json.dumps(build_config(config), ensure_ascii=False, indent=2) + "\n",
        PREFIX + "waybar.css": css(palette),
        PREFIX + "media-menu.xml": menu_xml(MEDIA),
        PREFIX + "system-menu.xml": menu_xml(SYSTEM),
        PREFIX + "cava.conf": CAVA,
    }
    for name, content in files.items():
        (stage / name).write_text(content, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("stage", type=Path)
    parser.add_argument("palette", type=Path)
    args = parser.parse_args()
    render(args.config, args.stage, read_theme(args.palette))


if __name__ == "__main__":
    main()
