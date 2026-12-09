#!/usr/bin/env python3
"""Pure logic checks; no GTK display or system writes."""
import importlib.util
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("quick", ROOT / "config/hypr/session/rice-ubuntu-1-quick-settings.py")
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)
assert q.TILES == ("wifi", "bluetooth", "power", "night", "keyboard", "airplane", "connect", "tiling")
assert (q.DOWN_MS, q.WIDE_MS, q.FADE_MS, q.TOTAL_MS) == (200, 200, 500, 900)
assert q.animation(0) == (8, 8, 0)
assert q.animation(200) == (8, q.HEIGHT, 0)
assert q.animation(400) == (q.WIDTH, q.HEIGHT, 0)
assert q.animation(900) == (q.WIDTH, q.HEIGHT, 1)
assert q.animation(100)[0] == 8
assert q.animation(300)[1] == q.HEIGHT
assert 0 < q.animation(650)[2] < 1
frames = [q.animation(i) for i in range(0, 901, 20)]
assert all(all(x <= y for x, y in zip(a, b)) for a, b in zip(frames, frames[1:]))

# Closing drops opacity immediately, then reverses geometry for 400ms.
assert q.CLOSE_MS == 400
motion = q.PopupMotion()
assert motion.advance(1000) == 0
assert motion.advance(1200) == 200
assert motion.advance(1400) == 400
assert motion.advance(1900) == 900 and motion.finished
assert motion.close() and not motion.finished
assert motion.advance(5000) == 400  # skip all 500ms of fade
assert q.animation(motion.elapsed) == (q.WIDTH, q.HEIGHT, 0)
assert motion.advance(5100) == 300
assert not motion.close()  # repeated dismissals cannot restart the clock
assert motion.advance(5200) == 200
assert q.animation(motion.elapsed) == (8, q.HEIGHT, 0)
assert motion.advance(5400) == 0 and motion.finished
assert q.animation(motion.elapsed) == (8, 8, 0)
for partial in (100, 300, 650, 900):
    motion = q.PopupMotion()
    motion.advance(1000)
    motion.advance(1000 + partial)
    before = q.animation(motion.elapsed)
    assert motion.close()
    remaining = min(partial, q.CLOSE_MS)
    assert q.animation(motion.advance(2000)) == (*before[:2], 0)
    assert motion.advance(2000 + remaining / 2) == remaining / 2
    assert motion.advance(2000 + remaining) == 0 and motion.finished
motion = q.PopupMotion()
assert motion.close() and motion.finished  # nothing visible yet

# Model the GTK layer-shell calls without any actual display or input grab.
from types import SimpleNamespace
from unittest.mock import Mock
gtk = Mock()
gtk.WindowType.TOPLEVEL = "toplevel"
gdk = SimpleNamespace(EventMask=SimpleNamespace(BUTTON_PRESS_MASK=1))
layer = Mock()
layer.Layer.OVERLAY = "overlay"
layer.KeyboardMode.NONE = "none"
layer.Edge.TOP, layer.Edge.BOTTOM = "top", "bottom"
layer.Edge.LEFT, layer.Edge.RIGHT = "left", "right"
display = Mock()
display.get_n_monitors.return_value = 2
display.get_monitor.side_effect = ["monitor-a", "monitor-b"]
windows = [Mock(), Mock()]
gtk.Window.side_effect = windows
close = Mock()
ui = (gtk, gdk, None, None, layer, None)
visual = object()
assert q.dismiss_layers(ui, display, visual, close) == windows
for window, monitor in zip(windows, ("monitor-a", "monitor-b")):
    window.set_name.assert_called_once_with("rice-quick-dismiss")
    window.set_accept_focus.assert_called_once_with(False)
    window.set_focus_on_map.assert_called_once_with(False)
    window.set_visual.assert_called_once_with(visual)
    layer.set_monitor.assert_any_call(window, monitor)
    layer.set_layer.assert_any_call(window, "overlay")
    layer.set_exclusive_zone.assert_any_call(window, -1)
    layer.set_keyboard_mode.assert_any_call(window, "none")
    for edge in ("top", "bottom", "left", "right"):
        layer.set_anchor.assert_any_call(window, edge, True)
    window.add_events.assert_called_once_with(1)
    signal, callback = window.connect.call_args.args
    assert signal == "button-press-event" and callback(window, object()) is True
    window.show_all.assert_called_once()
assert close.call_count == 2
# On partial construction failure, release every already-created input surface.
partial = Mock()
gtk.Window.side_effect = [partial, RuntimeError("fixture failure")]
display.get_monitor.side_effect = ["monitor-a", "monitor-b"]
try:
    q.dismiss_layers(ui, display, visual, close)
except RuntimeError:
    pass
else:
    raise AssertionError("Expected failure")
partial.destroy.assert_called_once()

# Inspect and invoke the exact callbacks used by the header, with no real commands.
with patch.object(q.bar, "system_action", return_value=True) as action, \
     patch.object(q, "settings", return_value=True) as settings:
    header = q.header_actions()
    assert tuple((glyph, label) for glyph, label, _ in header) == (
        ("\uf030", "Screenshot not configured"),
        ("\uf013", "System settings"),
        ("\uf023", "Lock screen"),
        ("\uf08b", "Sign out of this session"),
        ("\uf011", "Shut down computer"),
    )
    assert header[0][2] is None
    action.assert_not_called()
    settings.assert_not_called()
    assert header[1][2]()
    settings.assert_called_once_with()
    for index, command in ((2, "lock"), (3, "sign-out"), (4, "shutdown")):
        action.reset_mock()
        assert header[index][2]()
        action.assert_called_once_with(command)
    # No shutdown or logout callback may be routed through settings.
    settings.assert_called_once_with()

assert q.app_id("session-A") != q.app_id("session-B")
assert q.app_id("session-A") == q.app_id("session-A")
with patch.object(q, "run", return_value="Volume: 0.42 [MUTED]"):
    assert q.volume_state() == (42, True)
with patch.object(q, "run", return_value=None):
    assert q.volume_state() == (None, False)
    assert q.wifi_state() is None and q.bluetooth_state() is None
    with patch.object(q.bar, "system_action") as action:
        assert not q.toggle_wifi() and not q.toggle_bluetooth() and not q.toggle_power()
        action.assert_not_called()
with patch.object(q, "run", return_value="enabled"), patch.object(q.bar, "system_action", return_value=True) as action:
    assert q.toggle_wifi()
    action.assert_called_once_with("wifi-off")
with patch.object(q, "run", return_value="Controller test\n\tPowered: no\n"), patch.object(q.bar, "system_action", return_value=True) as action:
    assert q.toggle_bluetooth()
    action.assert_called_once_with("bluetooth-on")
with patch.object(q, "run", return_value="balanced"), patch.object(q.bar, "system_action", return_value=True) as action:
    assert q.toggle_power()
    action.assert_called_once_with("power-saver")
with patch.object(q, "run", return_value="") as call:
    assert q.set_volume(150)
    call.assert_called_once_with("wpctl", "set-volume", "-l", "1.0", q.SINK, "100%")
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    assert q.brightness_state(root) is None
    (root / "brightness").write_text("1920")
    (root / "max_brightness").write_text("19200")
    assert q.brightness_state(root) == (1920, 19200)
    with patch.object(q, "run", return_value="") as call:
        assert q.set_brightness(45, root)
        assert call.call_args.args[-3:] == ("backlight", "intel_backlight", "8640")
        assert q.set_brightness(0, root)
        assert call.call_args.args[-1] == "192"
    (root / "max_brightness").write_text("0")
    with patch.object(q, "run") as call:
        assert not q.set_brightness(50, root)
        call.assert_not_called()
    bat = root / "BAT0"
    bat.mkdir()
    (bat / "type").write_text("Battery\n")
    (bat / "capacity").write_text("45\n")
    (bat / "status").write_text("Charging\n")
    assert q.battery_state(root) == (45, "Charging")
    assert q.battery_label(*q.battery_state(root)) == "\uf0e7 45%"
print("PASS: quick-settings reference grid, 400ms geometry-only closing, outside-click layers and idempotent dismissal, session identity, live-state parsing, guarded toggles, absolute sliders and ordered session/power callbacks")
