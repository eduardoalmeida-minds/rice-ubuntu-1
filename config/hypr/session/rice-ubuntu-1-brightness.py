#!/usr/bin/env python3
# rice-ubuntu-1: managed session file
"""Dim and restore the confirmed Intel backlight via the logind session API."""
import fcntl
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

DEVICE = "intel_backlight"
BACKLIGHT = Path("/sys/class/backlight") / DEVICE


def set_brightness(value):
    subprocess.run([
        "busctl", "--system", "call", "org.freedesktop.login1",
        "/org/freedesktop/login1/session/auto", "org.freedesktop.login1.Session",
        "SetBrightness", "ssu", "backlight", DEVICE, str(value),
    ], check=True, timeout=8)


def read_levels(device):
    maximum = int((device / "max_brightness").read_text().strip())
    current = int((device / "brightness").read_text().strip())
    if maximum <= 0 or not 0 <= current <= maximum:
        raise ValueError("Invalid backlight levels")
    return current, maximum


def save_state(path, original, target, maximum):
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        json.dump({"original": original, "target": target, "maximum": maximum}, stream)
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def load_state(path, maximum):
    if path.is_symlink():
        raise ValueError("Refusing symlink brightness state")
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    original, target, saved_max = (data[key] for key in ("original", "target", "maximum"))
    if any(type(value) is not int for value in (original, target, saved_max)):
        raise ValueError("Invalid brightness state")
    if saved_max != maximum or not 1 <= target < original <= maximum:
        raise ValueError("Invalid or obsolete brightness state")
    return original, target


def change(action, device, state, setter=set_brightness):
    # Serialize timeout/resume callbacks; do not overwrite the original on repeat dim.
    fd = os.open(state.with_suffix(".lock"), os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        current, maximum = read_levels(device)
        saved = load_state(state, maximum)
        if action == "dim":
            if saved is not None:
                return
            target = max(1, maximum // 10)
            if current <= target:
                return  # Never increase brightness just because the user is idle.
            # Save before requesting the change so an interrupted call is recoverable.
            save_state(state, current, target, maximum)
            setter(target)
        elif saved is not None:
            original, target = saved
            if current == target:
                setter(original)  # Retain state if restoration fails; retry on demand.
            # If brightness was changed manually, respect that value instead.
            state.unlink()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("dim", "restore"):
        print("Usage: rice-ubuntu-1-brightness.py dim|restore", file=sys.stderr)
        return 2
    runtime = os.environ.get("XDG_RUNTIME_DIR")
    signature = os.environ.get("HYPRLAND_INSTANCE_SIGNATURE")
    if not runtime or not signature or os.geteuid() == 0:
        print("Brightness: run as the user in the Hyprland session", file=sys.stderr)
        return 1
    os.umask(0o077)
    key = hashlib.sha256(signature.encode()).hexdigest()[:24]
    state = Path(runtime) / f"rice-brightness-{key}.json"
    try:
        change(sys.argv[1], BACKLIGHT, state)
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as exc:
        print(f"Brightness {sys.argv[1]} failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
