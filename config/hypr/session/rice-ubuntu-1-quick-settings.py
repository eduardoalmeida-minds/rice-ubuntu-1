#!/usr/bin/env python3
# rice-ubuntu-1: managed session file
"""On-demand GTK3 quick settings for the existing Waybar, not a second bar."""
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("rice_bar", ROOT / "rice-ubuntu-1-bar.py")
bar = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bar)

WIDTH, HEIGHT, THIN = 334, 356, 8
DOWN_MS, WIDE_MS, FADE_MS = 200, 200, 500
CLOSE_MS = DOWN_MS + WIDE_MS
TOTAL_MS = CLOSE_MS + FADE_MS
SINK = "@" + "DEFAULT_AUDIO_SINK" + "@"
BACKLIGHT = Path("/sys/class/backlight/intel_backlight")
TILES = ("wifi", "bluetooth", "power", "night", "keyboard", "airplane", "connect", "tiling")
ICONS = {
    "wifi": "\uf1eb", "bluetooth": "\uf294", "power": "\uf0e4",
    "night": "\uf186", "keyboard": "\uf11c", "airplane": "\uf072",
    "connect": "\uf10b", "tiling": "\uf00a",
}


def run(*args, timeout=1.2):
    try:
        return subprocess.run(args, capture_output=True, text=True, errors="replace",
                              env={**os.environ, "LC_ALL": "C"},
                              check=True, timeout=timeout).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None


def clamp(value, low=0, high=100):
    return max(low, min(high, int(round(value))))


def animation(elapsed_ms, width=WIDTH, height=HEIGHT):
    """Visual bounds and content opacity; the layer surface stays fixed."""
    def ease(t):
        return 1 - (1 - max(0.0, min(1.0, t))) ** 3
    h = round(THIN + (height - THIN) * ease(elapsed_ms / DOWN_MS))
    w = round(THIN + (width - THIN) * ease((elapsed_ms - DOWN_MS) / WIDE_MS))
    opacity = ease((elapsed_ms - DOWN_MS - WIDE_MS) / FADE_MS)
    return w, h, opacity


class PopupMotion:
    """Reverse the geometry playhead, skipping the content fade on close."""
    def __init__(self):
        self.elapsed = 0.0
        self.closing = False
        self.previous_ms = None

    def advance(self, now_ms):
        if self.previous_ms is not None:
            delta = max(0.0, now_ms - self.previous_ms)
            direction = -1 if self.closing else 1
            self.elapsed = max(0.0, min(TOTAL_MS, self.elapsed + direction * delta))
        self.previous_ms = now_ms
        return self.elapsed

    def close(self):
        # Focus loss and a subsequent Waybar activation can be the same click.
        # Treat them as one dismissal; never restart/reopen a closing panel.
        if self.closing:
            return False
        self.closing = True
        self.elapsed = min(self.elapsed, CLOSE_MS)
        self.previous_ms = None
        return True

    @property
    def finished(self):
        return self.elapsed <= 0 if self.closing else self.elapsed >= TOTAL_MS


def app_id(signature):
    if not signature:
        raise ValueError("Run inside Hyprland")
    return "org.riceubuntu.QuickSettings.s" + hashlib.sha256(signature.encode()).hexdigest()[:24]


def volume_state():
    output = run("wpctl", "get-volume", SINK)
    match = re.search(r"(?m)^Volume:\s*([0-9]+(?:\.[0-9]+)?)", output or "")
    if not match:
        return None, False
    return clamp(float(match.group(1)) * 100), "[MUTED]" in output


def brightness_state(root=BACKLIGHT):
    try:
        current = int(bar.read(root / "brightness"))
        maximum = int(bar.read(root / "max_brightness"))
        if not 1 <= maximum <= 2**32 - 1 or not 0 <= current <= maximum:
            return None
        return current, maximum
    except ValueError:
        return None


def set_brightness(percent, root=BACKLIGHT):
    value = brightness_state(root)
    if value is None:
        return False
    target = max(1, round(value[1] * clamp(percent, 1, 100) / 100))
    return run("busctl", "--system", "call", "org.freedesktop.login1",
               "/org/freedesktop/login1/session/auto", "org.freedesktop.login1.Session",
               "SetBrightness", "ssu", "backlight", "intel_backlight", str(target)) is not None


def set_volume(percent):
    return run("wpctl", "set-volume", "-l", "1.0", SINK, f"{clamp(percent)}%") is not None


def wifi_state():
    value = run("nmcli", "-t", "-f", "WIFI", "radio")
    return {"enabled": True, "disabled": False}.get(value)


def bluetooth_state():
    value = run("bluetoothctl", "show") or ""
    match = re.search(r"(?m)^\s*Powered:\s*(yes|no)\s*$", value)
    return None if not match else match.group(1) == "yes"


def power_state():
    value = run("powerprofilesctl", "get")
    return value if value in ("balanced", "power-saver", "performance") else None


def battery_state(root=Path("/sys/class/power_supply")):
    for supply in sorted(root.glob("*")):
        if bar.read(supply / "type") != "Battery":
            continue
        try:
            percent = int(bar.read(supply / "capacity"))
            if 0 <= percent <= 100:
                return percent, bar.read(supply / "status")
        except ValueError:
            pass
    return None, ""


def battery_label(percent, status):
    if percent is None:
        return "\uf244 --%"
    glyphs = ("\uf244", "\uf243", "\uf242", "\uf241", "\uf240")
    icon = "\uf0e7" if status == "Charging" else glyphs[min(4, percent // 25)]
    return f"{icon} {percent}%"


def snapshot():
    volume, muted = volume_state()
    brightness = brightness_state()
    wifi = wifi_state()
    connection = ""
    if wifi:
        # Read active connection profiles, do not scan or enable any radios.
        for line in (run("nmcli", "-t", "-e", "no", "-f", "TYPE,NAME",
                         "connection", "show", "--active") or "").splitlines():
            kind, sep, name = line.partition(":")
            if sep and kind in ("802-11-wireless", "wifi"):
                connection = bar.text(name, 80)
                break
    layout = ""
    try:
        data = json.loads(run("hyprctl", "-j", "getoption", "general:layout") or "{}")
        if isinstance(data.get("str"), str):
            layout = bar.text(data["str"], 20)
    except (ValueError, AttributeError):
        pass
    return {"volume": volume, "muted": muted,
            "brightness": None if brightness is None else round(100 * brightness[0] / brightness[1]),
            "wifi": wifi, "connection": connection, "bluetooth": bluetooth_state(),
            "power": power_state(), "battery": battery_state(), "layout": layout,
            "locked": run("pgrep", "-u", str(os.getuid()), "-x", "hyprlock") is not None}


def toggle_wifi():
    state = wifi_state()
    return state is not None and bar.system_action("wifi-off" if state else "wifi-on")


def toggle_bluetooth():
    state = bluetooth_state()
    return state is not None and bar.system_action("bluetooth-off" if state else "bluetooth-on")


def toggle_power():
    state = power_state()
    return state is not None and bar.system_action("power-saver" if state == "balanced" else "balanced")


def settings(panel=None):
    args = ["gnome-control-center"]
    if panel:
        args.append(panel)
    return bar.launch(*args)


def header_actions():
    """Ordered header controls, with only explicit clicks invoking actions."""
    return (
        ("\uf030", "Screenshot not configured", None),
        ("\uf013", "System settings", settings),
        ("\uf023", "Lock screen", lambda: bar.system_action("lock")),
        ("\uf08b", "Sign out of this session", lambda: bar.system_action("sign-out")),
        ("\uf011", "Shut down computer", lambda: bar.system_action("shutdown")),
    )


def load_ui():
    import gi
    gi.require_version("Gtk", "3.0")
    gi.require_version("GtkLayerShell", "0.1")
    from gi.repository import Gtk, Gdk, GLib, Gio, GtkLayerShell, Pango
    return Gtk, Gdk, GLib, Gio, GtkLayerShell, Pango


def dismiss_layers(ui, display, visual, request_close):
    """Temporary transparent pointer surfaces; no keyboard grab or global hooks."""
    Gtk, Gdk, GLib, Gio, Layer, Pango = ui
    windows = []

    def outside_press(_widget, _event):
        request_close()
        return True  # the dismissal click is consumed, never synthesized

    try:
        for index in range(display.get_n_monitors()):
            monitor = display.get_monitor(index)
            if monitor is None:
                continue
            window = Gtk.Window(type=Gtk.WindowType.TOPLEVEL)
            windows.append(window)
            window.set_name("rice-quick-dismiss")
            window.set_decorated(False)
            window.set_accept_focus(False)
            window.set_focus_on_map(False)
            window.set_app_paintable(True)
            window.set_visual(visual)
            Layer.init_for_window(window)
            Layer.set_namespace(window, "rice-quick-dismiss")
            Layer.set_monitor(window, monitor)
            Layer.set_layer(window, Layer.Layer.OVERLAY)
            for edge in (Layer.Edge.TOP, Layer.Edge.BOTTOM, Layer.Edge.LEFT, Layer.Edge.RIGHT):
                Layer.set_anchor(window, edge, True)
            # Cover reserved areas too, without reserving any space ourselves.
            Layer.set_exclusive_zone(window, -1)
            Layer.set_keyboard_mode(window, Layer.KeyboardMode.NONE)
            window.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
            window.connect("button-press-event", outside_press)
        if not windows:
            raise RuntimeError("No active outputs for quick settings")
        for window in windows:
            window.show_all()
        return windows
    except Exception:
        for window in windows:
            window.destroy()
        raise


def create_panel(app, ui):
    Gtk, Gdk, GLib, Gio, Layer, Pango = ui
    screen = Gdk.Screen.get_default()
    if not screen or not Layer.is_supported():
        raise RuntimeError("GTK layer shell requires a supported Wayland session")
    provider = Gtk.CssProvider()
    provider.load_from_path(str(ROOT / "rice-ubuntu-1-waybar.css"))
    Gtk.StyleContext.add_provider_for_screen(screen, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    class Panel:
        def __init__(self):
            self.closed = False
            self.ready = False
            self.motion = PopupMotion()
            self.tick_running = False
            self.had_focus = False
            self.dismiss_windows = []
            self.monitor_handlers = []
            self.refreshing = False
            self.writing = False
            self.updating = False
            self.timers = {}
            self.edited = {}
            self.tiles = {}
            self.scales = {}
            self.executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="rice-quick")
            self.window = Gtk.ApplicationWindow(application=app)
            self.window.set_name("rice-quick-settings")
            self.window.set_title("Quick settings")
            self.window.set_decorated(False)
            self.window.set_resizable(False)
            self.window.set_app_paintable(True)
            visual = screen.get_rgba_visual()
            if visual is None:
                raise RuntimeError("No RGBA visual for popup")
            self.window.set_visual(visual)
            Layer.init_for_window(self.window)
            Layer.set_namespace(self.window, "rice-quick-settings")
            # The scoped Hyprland layer order keeps the panel above its backdrop.
            Layer.set_layer(self.window, Layer.Layer.OVERLAY)
            Layer.set_anchor(self.window, Layer.Edge.TOP, True)
            Layer.set_anchor(self.window, Layer.Edge.RIGHT, True)
            Layer.set_exclusive_zone(self.window, 0)
            Layer.set_margin(self.window, Layer.Edge.TOP, 6)
            # Same generated right margin as Waybar. The exclusive zone places
            # the panel below the bar, not over its icons or tiled windows.
            config = json.loads((ROOT / "rice-ubuntu-1-waybar.jsonc").read_text().split("*/\n", 1)[1])
            Layer.set_margin(self.window, Layer.Edge.RIGHT, int(config["margin-right"]))
            display = Gdk.Display.get_default()
            self.display = display
            try:
                cursor = json.loads(run("hyprctl", "-j", "cursorpos") or "{}")
                monitor = display.get_monitor_at_point(int(cursor["x"]), int(cursor["y"]))
                if monitor:
                    Layer.set_monitor(self.window, monitor)
            except (KeyError, TypeError, ValueError):
                pass
            Layer.set_keyboard_mode(self.window, Layer.KeyboardMode.ON_DEMAND)
            if hasattr(Layer, "set_respect_close"):
                Layer.set_respect_close(self.window, True)
            self.window.connect("destroy", self.destroyed)
            self.window.connect("key-press-event", self.key_press)
            self.window.connect("focus-in-event", self.focus_in)
            self.window.connect("focus-out-event", self.focus_out)
            self.window.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
            self.window.connect("button-press-event", self.panel_press)

            overlay = Gtk.Overlay()
            self.overlay = overlay
            self.fixed = Gtk.Fixed()
            self.panel = Gtk.EventBox()
            self.panel.get_style_context().add_class("rice-quick-panel")
            self.panel.set_size_request(THIN, THIN)
            self.fixed.put(self.panel, WIDTH - THIN, 0)
            overlay.add(self.fixed)

            self.body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            self.body.set_margin_start(12)
            self.body.set_margin_end(12)
            self.body.set_margin_top(12)
            self.body.set_margin_bottom(12)
            self.body.set_halign(Gtk.Align.FILL)
            self.body.set_valign(Gtk.Align.FILL)
            self.header()
            self.slider("volume", "\uf028", "Volume", set_volume, 0)
            self.slider("brightness", "\uf185", "Brightness", set_brightness, 1)

            grid = Gtk.Grid(column_spacing=8, row_spacing=8, column_homogeneous=True)
            grid.set_hexpand(True)
            self.body.pack_start(grid, True, True, 0)
            self.tile(grid, 0, "wifi", "Wi-Fi", toggle_wifi, lambda: settings("wifi"))
            self.tile(grid, 1, "bluetooth", "Bluetooth", toggle_bluetooth, lambda: settings("bluetooth"))
            self.tile(grid, 2, "power", "Power mode", toggle_power, lambda: settings("power"))
            self.tile(grid, 3, "night", "Night light", None)
            self.tile(grid, 4, "keyboard", "Keyboard", lambda: settings("keyboard"), lambda: settings("keyboard"))
            self.tile(grid, 5, "airplane", "Airplane mode", None)
            self.tile(grid, 6, "connect", "GSConnect", None, split=True)
            self.tile(grid, 7, "tiling", "Tiling", None, split=True)
            self.status = Gtk.Label(label=" ")
            self.status.set_xalign(0)
            self.status.set_ellipsize(Pango.EllipsizeMode.END)
            self.status.set_max_width_chars(36)
            self.body.pack_start(self.status, False, False, 0)
            overlay.add_overlay(self.body)
            self.window.add(overlay)
            self.body.show_all()
            _, natural = self.body.get_preferred_size()
            self.width, self.height = max(WIDTH, natural.width), max(HEIGHT, natural.height)
            self.fixed.set_size_request(self.width, self.height)
            self.fixed.move(self.panel, self.width - THIN, 0)
            self.body.set_opacity(0.0)
            self.overlay.set_overlay_pass_through(self.body, True)
            self.window.set_default_size(self.width, self.height)
            self.dismiss_windows = dismiss_layers(ui, display, visual, self.request_close)
            for event in ("monitor-added", "monitor-removed"):
                self.monitor_handlers.append(display.connect(event, self.outputs_changed))
            self.window.show_all()
            if self.closed:
                return
            self.start_tick()
            self.poll = GLib.timeout_add_seconds(3, self.refresh)
            self.refresh()

        def button(self, label, tip, action=None, dismiss=False):
            button = Gtk.Button(label=label) if label else Gtk.Button()
            button.get_style_context().add_class("rice-quick-button")
            button.set_relief(Gtk.ReliefStyle.NONE)
            button.set_tooltip_text(tip)
            button.set_sensitive(action is not None)
            if action is not None:
                button.connect("clicked", lambda *_: self.act(action, dismiss))
            return button

        def header(self):
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
            self.battery = self.button("\uf244 --%", "Battery and power settings",
                                       lambda: settings("power"), True)
            self.battery.set_size_request(66, 34)
            row.pack_start(self.battery, False, False, 0)
            row.pack_start(Gtk.Box(), True, True, 0)
            for glyph, tip, action in header_actions():
                button = self.button(glyph, tip, action, True)
                button.set_size_request(34, 34)
                row.pack_start(button, False, False, 0)
            self.body.pack_start(row, False, False, 0)

        def slider(self, key, glyph, title, action, minimum):
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
            if key == "volume":
                icon = self.button(glyph, "Mute / unmute", lambda: bar.system_action("mute"))
            else:
                icon = Gtk.Label(label=glyph)
                icon.set_tooltip_text(title)
            icon.set_size_request(24, 28)
            row.pack_start(icon, False, False, 0)
            scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, minimum, 100, 1)
            scale.set_draw_value(False)
            scale.set_hexpand(True)
            scale.set_tooltip_text(title)
            scale.get_accessible().set_name(title)
            scale.set_sensitive(False)
            value = Gtk.Label(label="--%")
            value.set_size_request(34, -1)
            row.pack_start(scale, True, True, 0)
            row.pack_end(value, False, False, 0)
            self.body.pack_start(row, False, False, 0)
            self.scales[key] = (scale, value, icon)
            scale.connect("value-changed", lambda widget: self.slider_changed(key, widget, action))

        def tile(self, grid, index, key, title, action, details=None, split=False):
            pair = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
            pair.set_hexpand(True)
            main = self.button("", title, action)
            main.set_hexpand(True)
            main.set_size_request(-1, 42)
            if details or split:
                main.get_style_context().add_class("rice-tile-main")
            if action is None:
                main.set_tooltip_text(title + " is not configured")
            line = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=7)
            line.pack_start(Gtk.Label(label=ICONS[key]), False, False, 0)
            labels = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
            label = Gtk.Label(label=title)
            subtitle = Gtk.Label(label="Loading" if action else "Not configured")
            for widget in (label, subtitle):
                widget.set_xalign(0)
                widget.set_ellipsize(Pango.EllipsizeMode.END)
                widget.set_max_width_chars(13)
            subtitle.get_style_context().add_class("rice-quick-subtitle")
            labels.pack_start(label, False, False, 0)
            labels.pack_start(subtitle, False, False, 0)
            line.pack_start(labels, True, True, 0)
            main.add(line)
            pair.pack_start(main, True, True, 0)
            arrow = None
            if details or split:
                arrow = self.button("\uf105", title + (" settings" if details else " is not configured"), details, True)
                arrow.get_style_context().add_class("rice-tile-arrow")
                arrow.set_size_request(30, 42)
                pair.pack_start(arrow, False, False, 0)
            grid.attach(pair, index % 2, index // 2, 1, 1)
            self.tiles[key] = (main, subtitle, arrow)
            if key in ("wifi", "bluetooth", "power"):
                main.set_sensitive(False)
            if key == "keyboard":
                main.set_sensitive(bool(shutil.which("gnome-control-center")))
                subtitle.set_text("Settings" if main.get_sensitive() else "Unavailable")
                if arrow:
                    arrow.set_sensitive(main.get_sensitive())

        def start_tick(self):
            if not self.closed and not self.tick_running:
                self.tick_running = True
                self.window.add_tick_callback(self.tick)

        def tick(self, _widget, clock, *_):
            elapsed = self.motion.advance(clock.get_frame_time() / 1000)
            w, h, alpha = animation(elapsed, self.width, self.height)
            self.panel.set_size_request(w, h)
            self.fixed.move(self.panel, self.width - w, 0)
            self.body.set_opacity(alpha)
            if self.motion.finished:
                self.tick_running = False
                if self.motion.closing:
                    self.window.destroy()
                else:
                    self.ready = True
                    self.overlay.set_overlay_pass_through(self.body, False)
                return False
            return True

        def request_close(self):
            if self.closed or not self.motion.close():
                return
            self.ready = False
            self.body.set_opacity(0.0)
            self.overlay.set_overlay_pass_through(self.body, True)
            # Do not apply pending slider edits after dismissal begins.
            for source in self.timers.values():
                GLib.source_remove(source)
            self.timers.clear()
            if self.motion.finished:
                self.window.destroy()
            else:
                self.start_tick()

        def panel_press(self, _widget, _event):
            # The fixed-size surface includes transparent space during opening.
            # A click there must still dismiss the partially revealed popup.
            if not self.ready:
                self.request_close()
                return True
            return False

        def outputs_changed(self, *_):
            # Drop stale input surfaces immediately on topology changes.
            self.window.destroy()

        def key_press(self, _widget, event):
            if event.keyval == Gdk.KEY_Escape:
                self.request_close()
                return True
            return False

        def focus_in(self, *_):
            self.had_focus = True
            return False

        def focus_out(self, *_):
            if self.had_focus:
                self.request_close()
            return False

        def destroyed(self, *_):
            self.closed = True
            for handler in self.monitor_handlers:
                self.display.disconnect(handler)
            self.monitor_handlers.clear()
            for window in self.dismiss_windows:
                window.destroy()
            self.dismiss_windows.clear()
            if hasattr(self, "poll"):
                GLib.source_remove(self.poll)
            for source in self.timers.values():
                GLib.source_remove(source)
            self.timers.clear()
            self.executor.shutdown(wait=False, cancel_futures=True)

        def act(self, action, dismiss=False):
            if self.closed or not self.ready or self.writing:
                return
            self.writing = True
            self.status.set_text("Applying...")
            def done(future):
                if self.closed or self.motion.closing:
                    return False
                self.writing = False
                try:
                    ok = future.result()
                except Exception as exc:
                    print(f"Quick settings action failed: {exc}", file=sys.stderr)
                    ok = False
                self.status.set_text(" " if ok else "Action unavailable or failed")
                if ok and dismiss:
                    self.request_close()
                else:
                    self.refresh()
                return False
            self.executor.submit(action).add_done_callback(lambda f: GLib.idle_add(done, f))

        def slider_changed(self, key, widget, action):
            if self.updating or self.closed or not self.ready:
                return
            value = clamp(widget.get_value())
            self.scales[key][1].set_text(f"{value}%")
            self.edited[key] = time.monotonic()
            if key in self.timers:
                GLib.source_remove(self.timers.pop(key))
            def commit():
                if self.closed or self.motion.closing:
                    return False
                if self.writing:
                    return True
                self.timers.pop(key, None)
                self.act(lambda: action(value))
                return False
            self.timers[key] = GLib.timeout_add(150, commit)

        def tile_state(self, key, subtitle, selected, enabled):
            main, label, arrow = self.tiles[key]
            label.set_text(subtitle)
            main.set_sensitive(enabled)
            for button in (main, arrow):
                if button:
                    ctx = button.get_style_context()
                    if selected:
                        ctx.add_class("rice-quick-active")
                    else:
                        ctx.remove_class("rice-quick-active")

        def refresh(self):
            if self.closed:
                return False
            if self.motion.closing or self.refreshing or self.writing:
                return True
            self.refreshing = True
            def done(future):
                if self.closed:
                    return False
                self.refreshing = False
                if self.writing:
                    return False
                try:
                    data = future.result()
                except Exception as exc:
                    print(f"Quick settings read failed: {exc}", file=sys.stderr)
                    return False
                if data["locked"]:
                    self.window.destroy()
                    return False
                if self.motion.closing:
                    return False
                self.updating = True
                for key in ("volume", "brightness"):
                    scale, label, icon = self.scales[key]
                    actual = data[key]
                    scale.set_sensitive(actual is not None)
                    if key not in self.timers and time.monotonic() - self.edited.get(key, -10) > 0.8:
                        if actual is not None:
                            scale.set_value(actual)
                        label.set_text("--%" if actual is None else f"{actual}%")
                self.scales["volume"][2].set_label("\uf026" if data["muted"] else "\uf028")
                self.scales["volume"][2].set_sensitive(data["volume"] is not None)
                percent, status = data["battery"]
                self.battery.set_label(battery_label(percent, status))
                self.battery.set_tooltip_text(status or "Battery unavailable")
                wifi, bluetooth, power = data["wifi"], data["bluetooth"], data["power"]
                self.tile_state("wifi", (data["connection"] or "On") if wifi else ("Off" if wifi is False else "Unavailable"), wifi is True, wifi is not None)
                self.tile_state("bluetooth", "On" if bluetooth else ("Off" if bluetooth is False else "Unavailable"), bluetooth is True, bluetooth is not None)
                self.tile_state("power", power.replace("-", " ").title() if power else "Unavailable", power == "power-saver", power is not None)
                self.tile_state("tiling", data["layout"].title() or "Managed layout", False, False)
                self.updating = False
                return False
            self.executor.submit(snapshot).add_done_callback(lambda f: GLib.idle_add(done, f))
            return True

    return Panel()


def main():
    args = sys.argv[1:]
    if args not in ([], ["--close"]):
        return 2
    signature = os.environ.get("HYPRLAND_INSTANCE_SIGNATURE")
    if not signature or not os.environ.get("WAYLAND_DISPLAY"):
        if args == ["--close"]:
            return 0
        print("Quick settings must run inside Hyprland", file=sys.stderr)
        return 1
    try:
        ui = load_ui()
    except (ImportError, ValueError) as exc:
        print(f"Quick settings requires python3-gi gir1.2-gtk-3.0 gir1.2-gtklayershell-0.1: {exc}", file=sys.stderr)
        return 1
    Gtk, Gdk, GLib, Gio, Layer, Pango = ui
    identifier = app_id(signature)
    if args == ["--close"]:
        try:
            bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
            bus.call_sync(identifier, "/" + identifier.replace(".", "/"),
                          "org.gtk.Actions", "Activate",
                          GLib.Variant("(sava{sv})", ("close", [], {})), None,
                          Gio.DBusCallFlags.NO_AUTO_START, 1000, None)
        except GLib.Error:
            pass  # no open popup (or session bus unavailable)
        return 0
    app = Gtk.Application(application_id=identifier)
    panel = None
    # The explicit deployment/rollback D-Bus action remains immediate.
    def close(*_):
        for window in app.get_windows():
            window.destroy()
    action = Gio.SimpleAction.new("close", None)
    action.connect("activate", close)
    app.add_action(action)
    def activate(*_):
        nonlocal panel
        if app.get_windows():
            if panel is not None:
                panel.request_close()
            return
        try:
            panel = create_panel(app, ui)
        except (OSError, RuntimeError, ValueError, KeyError, TypeError, AttributeError, GLib.Error) as exc:
            print(f"Quick settings: {exc}", file=sys.stderr)
            close()
            app.quit()
    app.connect("activate", activate)
    return app.run([sys.argv[0]])


if __name__ == "__main__":
    sys.exit(main())
