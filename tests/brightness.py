#!/usr/bin/env python3
"""Offline brightness callback tests with fake sysfs and logind."""
import importlib.util
import subprocess
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("brightness", root / "config/hypr/session/rice-ubuntu-1-brightness.py")
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)

with tempfile.TemporaryDirectory() as tmp:
    device = Path(tmp) / "intel_backlight"
    device.mkdir()
    level = device / "brightness"
    (device / "max_brightness").write_text("19200")
    state = Path(tmp) / "brightness.json"
    calls = []

    def setter(value):
        calls.append(value)
        level.write_text(str(value))

    def dim():
        b.change("dim", device, state, setter)

    def restore():
        b.change("restore", device, state, setter)

    level.write_text("12345")
    dim()
    assert calls == [1920] and level.read_text() == "1920"
    dim()
    assert calls == [1920]
    restore()
    assert calls == [1920, 12345] and not state.exists()
    restore()
    assert calls == [1920, 12345]
    level.write_text("1000")
    dim()
    assert level.read_text() == "1000" and not state.exists()
    level.write_text("9000")
    dim()
    level.write_text("5000")  # Manual brightness change while dimmed.
    restore()
    assert level.read_text() == "5000" and not state.exists()

    def denied(value):
        raise subprocess.CalledProcessError(1, "busctl")

    level.write_text("8000")
    try:
        b.change("dim", device, state, denied)
    except subprocess.CalledProcessError:
        pass
    else:
        raise AssertionError("D-Bus failure not surfaced")
    assert level.read_text() == "8000" and state.exists()
    restore()  # Failed dim did not change hardware; clear the pending state.
    assert not state.exists() and level.read_text() == "8000"
    dim()
    try:
        b.change("restore", device, state, denied)
    except subprocess.CalledProcessError:
        pass
    else:
        raise AssertionError("Restore failure not surfaced")
    assert state.exists() and level.read_text() == "1920"
    restore()
    assert level.read_text() == "8000" and not state.exists()
    state.write_text('{"original": 99999, "target": 1920, "maximum": 19200}')
    try:
        restore()
    except ValueError:
        pass
    else:
        raise AssertionError("Invalid saved brightness accepted")
    assert level.read_text() == "8000"
    state.unlink()
    (device / "max_brightness").unlink()
    try:
        dim()
    except FileNotFoundError:
        pass
    else:
        raise AssertionError("Missing backlight accepted")

# Check the exact command used on the laptop, without invoking D-Bus.
requests = []
b.subprocess.run = lambda args, **kw: requests.append((args, kw))
b.set_brightness(1920)
assert requests == [(["busctl", "--system", "call", "org.freedesktop.login1",
                     "/org/freedesktop/login1/session/auto", "org.freedesktop.login1.Session",
                     "SetBrightness", "ssu", "backlight", "intel_backlight", "1920"],
                    {"check": True, "timeout": 8})]
print("PASS: dim, exact restoration, repeated callbacks, low brightness, manual change, D-Bus errors, invalid/missing state, command arguments")
