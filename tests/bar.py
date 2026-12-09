#!/usr/bin/env python3
"""Offline bar generation, palette, spectrum and safe command tests."""
import importlib.util
import json
import re
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch
from PIL import Image

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "scripts"))
from wallpaper import extract, rgb, contrast, ROLES

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, root / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def check_focused_app_name(bar):
    # Inspect the generated configuration, not a second hardcoded runtime map.
    assert bar["fixed-center"] is True
    assert bar["modules-center"] == ["hyprland/window"]
    module = bar["hyprland/window"]
    assert (module["format"], module["max-length"], module["tooltip"]) == ("{class}", 16, False)
    assert set(module) == {"format", "max-length", "tooltip", "rewrite"}
    rules = [(re.compile(pattern, re.IGNORECASE), replacement)
             for pattern, replacement in module["rewrite"].items()]
    fallback = [pattern for pattern, replacement in rules if replacement == "$1"]
    assert len(fallback) == 1 and fallback[0].groups == 1
    cases = {
        "com.libretro.RetroArch": "RetroArch",
        "org.libretro.RetroArch": "RetroArch",
        "org.gnome.Loupe": "Loupe",
        "org.gnome.TextEditor": "TextEditor",
        "io.github.example.FutureApp": "FutureApp",
        "net.example-tools.New_App": "New_App",
        "com.1password.1Password": "1Password",
        "org.example.lowercase": "lowercase",
        "ORG.EXAMPLE.MixedCASE": "MixedCASE",
        "org.example.some-app": "some-app",
        "org.example.VeryLongApplicationName": "VeryLongApplicationName",
        "firefox": "Firefox",
        "firefox-esr": "Firefox",
        "firefox.example.App": "Firefox",
        "org.mozilla.firefox": "Firefox",
        "ORG.MOZILLA.FIREFOX": "Firefox",
        "kitty": "Kitty",
        "org.gnome.Nautilus": "Files",
        "ORG.GNOME.NAUTILUS": "Files",
        "nautilus": "Files",
        "code": "VS Code",
        "org.gnome.Settings": "Settings",
        "Alacritty": "Alacritty",
        "unknown-app": "unknown-app",
        "some.app": "some.app",
        "python3.12.4": "python3.12.4",
        "192.168.1.1": "192.168.1.1",
        "org..App": "org..App",
        "org.example.": "org.example.",
        "org.example.Name With Spaces": "org.example.Name With Spaces",
        "": "",
    }
    for original, expected in cases.items():
        # Waybar uses ECMAScript regex_match (case-insensitive) on the original
        # formatted value, then regex_replace on the accumulated result.
        # Model that for the supported anchored/capture-only rule subset.
        # Non-overlap ensures behavior does not depend on object order.
        assert sum(pattern.fullmatch(original) is not None for pattern, _ in rules) <= 1, original
        for ordering in (rules, list(reversed(rules))):
            actual = original
            for pattern, replacement in ordering:
                if pattern.fullmatch(original):
                    actual = pattern.sub(r"\g<1>" if replacement == "$1" else replacement, actual)
            assert actual == expected, (original, actual, expected)


r = load("render_bar", "scripts/render-bar.py")
h = load("bar", "config/hypr/session/rice-ubuntu-1-bar.py")
with tempfile.TemporaryDirectory() as tmp:
    stage = Path(tmp)
    config = Path("/home/test/.config/hypr")
    for color in ("white", "black", "#888888", "#E4C13F", "#1053AB", "#FF00FF"):
        palette = extract(Image.new("RGB", (32, 32), color))
        r.render(config, stage, palette)
        bar = json.loads((stage / "rice-ubuntu-1-waybar.jsonc").read_text().split("*/\n", 1)[1])
        check_focused_app_name(bar)
        assert bar["modules-left"] == ["hyprland/workspaces", "custom/media"]
        assert bar["modules-right"] == ["cpu", "custom/hardware", "memory", "clock", "tray",
                                         "bluetooth", "pulseaudio", "network", "battery"]
        assert all(name in bar["hyprland/workspaces"]["format-icons"] for name in r.NAMES)
        for kind, module in (("media", "custom/media"), ("system", "battery")):
            conf = bar[module]
            assert conf["menu"] == ("on-click" if kind == "media" else "on-click-right")
            if kind == "system":
                assert conf["on-click"] == "python3 /home/test/.config/hypr/rice-ubuntu-1-quick-settings.py"
            xml = ET.parse(stage / Path(conf["menu-file"]).name)
            ids = {obj.attrib["id"] for obj in xml.findall(".//object") if obj.attrib["class"] == "GtkMenuItem"}
            assert ids == set(conf["menu-actions"])
            assert all(cmd.startswith("python3 /home/test/.config/hypr/rice-ubuntu-1-bar.py ") for cmd in conf["menu-actions"].values())
        for module in ("bluetooth", "pulseaudio", "network", "battery"):
            assert bar[module]["menu"] == "on-click-right"
            assert bar[module]["on-click"].endswith("/rice-ubuntu-1-quick-settings.py")
        assert "on-click" not in bar["custom/media"]
        style = (stage / "rice-ubuntu-1-waybar.css").read_text()
        assert "window#rice-quick-dismiss" in style
        assert "#rice-quick-settings .rice-quick-panel" in style
        assert "#rice-quick-settings scale highlight" in style
        assert all("#" + palette[k] in style for k in ROLES)
        assert 0.85 <= r.glass_alpha(palette) <= 1.0
        assert "rice-popup-content 1200ms ease-out 600ms both" in style
        assert "method = pulse" in r.CAVA and "source = auto" in r.CAVA
    assert h.frame(b"0;1;2;3;4;5;6;7;6;5;4;3;") == "\u2581\u2582\u2583\u2584\u2585\u2586\u2587\u2588\u2587\u2586\u2585\u2584"
    assert h.frame(b"0;8;bad") is None
    assert h.frame(b"7;" * 13) is None
    assert h.media_label(None)["text"] == ""
    player = {"player": "test", "status": "Playing", "title": "<song>", "artist": "Artist", "position": "3000000", "mpris:length": "10000000"}
    label = h.media_label(player, h.GLYPHS[:6] * 2)
    assert "<song>" in label["text"] and "0:03 / 0:10" in label["tooltip"]
    player["status"] = "Paused"
    assert h.media_label(player)["class"] == "paused"
    with patch.object(h, "select_player", return_value=player), patch.object(h, "property_value", return_value="b false"), patch.object(h, "run") as call:
        assert not h.media_action("next")
        call.assert_not_called()
    with patch.object(h, "select_player", return_value=player), patch.object(h, "property_value", return_value="b true"), patch.object(h, "run", return_value="") as call:
        assert h.media_action("forward")
        call.assert_called_once_with("playerctl", "--player=test", "position", "10+")
    device = stage / "pci" / "0000:01:00.0"
    (device / "power").mkdir(parents=True)
    (device / "class").write_text("0x030000")
    (device / "vendor").write_text("0x10de")
    (device / "power/runtime_status").write_text("suspended")
    chip = stage / "hwmon" / "hwmon0"
    chip.mkdir(parents=True)
    (chip / "name").write_text("coretemp")
    (chip / "temp1_label").write_text("Package id 0")
    (chip / "temp1_input").write_text("43000")
    with patch.object(h, "run") as call:
        assert h.hardware(stage / "pci", stage / "hwmon")["text"] == "GPU slp 43\u00b0"
        call.assert_not_called()
    backlight = stage / "backlight"
    backlight.mkdir()
    (backlight / "brightness").write_text("1920")
    (backlight / "max_brightness").write_text("19200")
    with patch.object(h, "run", return_value="") as call:
        assert h.brightness(1, backlight)
        assert call.call_args.args[-3:] == ("backlight", "intel_backlight", "3840")
    # Never execute real shutdown or session termination in automated tests.
    for action, expected in (
        ("shutdown", ("systemctl", "--no-ask-password", "--check-inhibitors=yes", "poweroff")),
        ("sign-out", ("loginctl", "--no-ask-password", "terminate-session", "")),
    ):
        for result in ("", None):
            with patch.object(h, "run", return_value=result) as call, \
                 patch.object(h, "launch") as launch:
                assert h.system_action(action) is (result is not None)
                call.assert_called_once_with(*expected, timeout=10)
                launch.assert_not_called()
    with patch.object(h, "launch", return_value=True) as launch:
        assert h.system_action("power-settings")
        launch.assert_called_once_with("gnome-control-center", "power")
    with patch.object(h, "run") as call:
        assert not h.system_action("not-an-action")
        call.assert_not_called()
print("PASS: focused application rewrites, bar layout, palette, native click menus, spectrum parsing, media capability guards, passive GPU/temperature, logind brightness and guarded shutdown/sign-out commands")
