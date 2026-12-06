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

# Closing is the exact opening playhead in reverse, including a mid-open click.
motion = q.PopupMotion()
assert motion.advance(1000) == 0
assert motion.advance(1200) == 200
assert motion.advance(1400) == 400
assert motion.advance(1900) == 900 and motion.finished
assert motion.close() and not motion.finished
assert motion.advance(5000) == 900  # no jump after waiting fully open
assert motion.advance(5250) == 650
assert not motion.close()  # focus loss + bar click must not reset the clock
assert motion.advance(5500) == 400
assert q.animation(motion.elapsed) == (q.WIDTH, q.HEIGHT, 0)
assert motion.advance(5700) == 200
assert q.animation(motion.elapsed) == (8, q.HEIGHT, 0)
assert motion.advance(5900) == 0 and motion.finished
assert q.animation(motion.elapsed) == (8, 8, 0)
for partial in (100, 300, 650):
    motion = q.PopupMotion()
    motion.advance(1000)
    motion.advance(1000 + partial)
    before = q.animation(motion.elapsed)
    assert motion.close()
    assert q.animation(motion.advance(2000)) == before
    assert motion.advance(2000 + partial / 2) == partial / 2
    assert motion.advance(2000 + partial) == 0 and motion.finished
motion = q.PopupMotion()
assert motion.close() and motion.finished  # nothing visible yet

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
print("PASS: quick-settings reference grid, reversible animation stages and idempotent closing, session identity, live-state parsing, guarded toggles and absolute sliders")
