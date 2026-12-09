#!/usr/bin/env python3
# rice-ubuntu-1: managed session file
"""Bounded local status reads, real CAVA output, and explicit bar menu actions."""
import json
import os
import re
import selectors
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PLAYER = re.compile(r"[A-Za-z0-9_.-]{1,200}\Z")
ACTIVE = {"Playing", "Paused"}
FIELDS = ("status", "title", "artist", "position", "mpris:length")
FORMAT = "\x1f".join("{{" + field + "}}" for field in FIELDS)
BARS = 12
DEFAULT_SINK = "@" + "DEFAULT_AUDIO_SINK" + "@"
GLYPHS = "\u2581\u2582\u2583\u2584\u2585\u2586\u2587\u2588"


def run(*args, timeout=2):
    try:
        return subprocess.run(args, capture_output=True, text=True, errors="replace",
                              check=True, timeout=timeout).stdout.rstrip("\r\n")
    except (OSError, subprocess.SubprocessError):
        return None


def text(value, limit=160):
    return " ".join("".join(c for c in str(value) if c.isprintable()).split())[:limit]


def truncate(value, limit):
    return value if len(value) <= limit else value[:limit - 1] + "\u2026"


def select_player():
    names = (run("playerctl", "-l", timeout=0.5) or "").splitlines()
    paused = None
    for name in [n for n in names if PLAYER.fullmatch(n)][:6]:
        result = run("playerctl", "--player=" + name, "metadata", "--format", FORMAT, timeout=0.5)
        fields = result.split("\x1f") if result else []
        if len(fields) != len(FIELDS) or fields[0] not in ACTIVE:
            continue
        data = dict(zip(FIELDS, fields), player=name)
        if fields[0] == "Playing":
            return data
        if paused is None:
            paused = data
    return paused


def duration(value):
    try:
        minutes, seconds = divmod(max(0, int(value) // 1_000_000), 60)
        return f"{minutes}:{seconds:02d}"
    except (TypeError, ValueError):
        return "--:--"


def frame(line):
    parts = line.rstrip(b";\r\n").split(b";")
    if len(parts) != BARS or not all(re.fullmatch(rb"[0-7]", p) for p in parts):
        return None
    return "".join(GLYPHS[int(p)] for p in parts)


def media_label(data, spectrum=None):
    if not data:
        return {"text": "", "tooltip": "", "class": "idle"}
    title = text(data["title"]) or "Media"
    artist = text(data["artist"])
    if data["status"] == "Paused":
        label = "\u23f8 " + truncate(title, 15)
    elif spectrum:
        label = spectrum[:BARS // 2] + " " + truncate(title, 14) + " " + spectrum[BARS // 2:]
    else:
        label = "\u266a " + truncate(title, 15)
    tip = f"{title}\n{artist}\n{duration(data['position'])} / {duration(data['mpris:length'])}\n{data['status']} \u00b7 Click for controls"
    if data["status"] == "Playing" and not spectrum:
        tip += "\nSpectrum unavailable"
    return {"text": label, "tooltip": tip, "class": data["status"].lower()}


def emit(value):
    print(json.dumps(value, ensure_ascii=False), flush=True)


def media_stream():
    # CAVA uses the default sink's monitor (system output), never the microphone.
    # Start only during MPRIS playback; no recording or audio saved.
    player, spectrum, child, pending = None, None, None, b""
    selector = selectors.DefaultSelector()
    next_query, next_start, last_frame, previous = 0.0, 0.0, 0.0, None

    def stop():
        nonlocal child, pending, spectrum
        if child is not None:
            if child.stdout:
                try:
                    selector.unregister(child.stdout)
                except KeyError:
                    pass
            if child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=1)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait(timeout=1)
            if child.stdout:
                child.stdout.close()
            child = None
        pending, spectrum = b"", None

    def terminate(_signum, _frame):
        raise SystemExit(0)

    signal.signal(signal.SIGTERM, terminate)
    signal.signal(signal.SIGINT, terminate)
    try:
        while True:
            now = time.monotonic()
            if now >= next_query:
                player = select_player()
                next_query = time.monotonic() + 2
                if not player or player["status"] != "Playing":
                    stop()
            if player and player["status"] == "Playing" and child is None and now >= next_start:
                next_start = now + 10
                try:
                    child = subprocess.Popen(["cava", "-p", str(ROOT / "rice-ubuntu-1-cava.conf")],
                                             stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                             stderr=None, bufsize=0)
                    selector.register(child.stdout, selectors.EVENT_READ)
                    last_frame = now
                except OSError as exc:
                    print(f"cava: {exc}", file=sys.stderr)
                    stop()
            for key, _ in selector.select(timeout=0.12) if child else []:
                raw = os.read(key.fileobj.fileno(), 4096)
                if not raw:
                    stop()
                    break
                pending += raw
                while b"\n" in pending:
                    line, pending = pending.split(b"\n", 1)
                    parsed = frame(line)
                    if parsed is not None:
                        spectrum, last_frame = parsed, time.monotonic()
                if len(pending) > 4096:
                    pending = b""
            if child and (child.poll() is not None or time.monotonic() - last_frame > 8):
                stop()
            label = media_label(player, spectrum)
            if label != previous:
                emit(label)
                previous = label
            if child is None:
                time.sleep(0.4)
    except BrokenPipeError:
        pass
    finally:
        stop()
        selector.close()


def read(path):
    try:
        return path.read_text().strip()
    except OSError:
        return ""


def hardware(pci=Path("/sys/bus/pci/devices"), hwmon=Path("/sys/class/hwmon")):
    # Reading runtime PM status does not request a resume. Never use nvidia-smi
    # or read a suspended discrete GPU's device telemetry to populate the bar.
    gpu = "GPU ?"
    details = []
    for device in sorted(pci.glob("*")):
        if not read(device / "class").startswith("0x03"):
            continue
        vendor = read(device / "vendor")
        if vendor == "0x10de":
            state = read(device / "power/runtime_status")
            gpu = {"suspended": "GPU slp", "active": "GPU on"}.get(state, "GPU ?")
            details.append("NVIDIA runtime: " + (state or "unavailable") + " (not utilization)")
        elif vendor == "0x8086":
            details.append("Intel integrated graphics detected")
    temp = None
    for chip in sorted(hwmon.glob("hwmon*")):
        if read(chip / "name") != "coretemp":
            continue
        for label in sorted(chip.glob("temp*_label")):
            if read(label).startswith("Package id"):
                try:
                    value = int(read(label.with_name(label.name.replace("_label", "_input")))) / 1000
                    if 0 <= value <= 125:
                        temp = value if temp is None else max(temp, value)
                except ValueError:
                    pass
    shown = f"{gpu} {round(temp)}\u00b0" if temp is not None else gpu
    return {"text": shown, "tooltip": "\n".join(details + ["CPU package: " + (f"{temp:.1f}\u00b0C" if temp is not None else "unavailable")]), "class": "hardware"}


def property_value(player, name):
    return run("busctl", "--user", "get-property", "org.mpris.MediaPlayer2." + player,
               "/org/mpris/MediaPlayer2", "org.mpris.MediaPlayer2.Player", name)


def media_action(action):
    data = select_player()
    if not data or property_value(data["player"], "CanControl") != "b true":
        return False
    name = data["player"]
    args = ["playerctl", "--player=" + name]
    capabilities = {"previous": "CanGoPrevious", "next": "CanGoNext",
                    "back": "CanSeek", "forward": "CanSeek",
                    "play-pause": "CanPause" if data["status"] == "Playing" else "CanPlay"}
    if action in capabilities:
        if property_value(name, capabilities[action]) != "b true":
            return False
        commands = {"previous": ["previous"], "next": ["next"], "play-pause": ["play-pause"],
                    "back": ["position", "10-"], "forward": ["position", "10+"]}
        return run(*args, *commands[action]) is not None
    if action == "shuffle":
        current = property_value(name, "Shuffle")
        return current in ("b true", "b false") and run(*args, "shuffle", "Off" if current == "b true" else "On") is not None
    if action == "repeat":
        current = property_value(name, "LoopStatus")
        modes = {'s "None"': "Playlist", 's "Playlist"': "Track", 's "Track"': "None"}
        return current in modes and run(*args, "loop", modes[current]) is not None
    return False


def brightness(step, root=Path("/sys/class/backlight/intel_backlight")):
    try:
        current, maximum = int(read(root / "brightness")), int(read(root / "max_brightness"))
        if not 1 <= maximum <= 2**32 - 1 or not 0 <= current <= maximum:
            return False
        target = max(1, min(maximum, current + step * max(1, maximum // 10)))
    except ValueError:
        return False
    return run("busctl", "--system", "call", "org.freedesktop.login1",
               "/org/freedesktop/login1/session/auto", "org.freedesktop.login1.Session",
               "SetBrightness", "ssu", "backlight", "intel_backlight", str(target)) is not None


def launch(*args):
    if not shutil.which(args[0]):
        return False
    try:
        subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, start_new_session=True)
        return True
    except OSError:
        return False


def system_action(action):
    # Explicit header clicks only; preserve normal logind policy/inhibitors.
    # The empty session ID is the invoking process's login session. Do not
    # terminate the whole user (which could also end SSH/other sessions).
    if action == "shutdown":
        return run("systemctl", "--no-ask-password", "--check-inhibitors=yes",
                   "poweroff", timeout=10) is not None
    if action == "sign-out":
        return run("loginctl", "--no-ask-password", "terminate-session",
                   "", timeout=10) is not None
    commands = {
        "volume-up": ("wpctl", "set-volume", "-l", "1.0", DEFAULT_SINK, "5%+"),
        "volume-down": ("wpctl", "set-volume", "-l", "1.0", DEFAULT_SINK, "5%-"),
        "mute": ("wpctl", "set-mute", DEFAULT_SINK, "toggle"),
        "wifi-on": ("nmcli", "radio", "wifi", "on"),
        "wifi-off": ("nmcli", "radio", "wifi", "off"),
        "bluetooth-on": ("bluetoothctl", "power", "on"),
        "bluetooth-off": ("bluetoothctl", "power", "off"),
        "balanced": ("powerprofilesctl", "set", "balanced"),
        "power-saver": ("powerprofilesctl", "set", "power-saver"),
    }
    if action in commands:
        return run(*commands[action]) is not None
    if action in ("brightness-up", "brightness-down"):
        return brightness(1 if action == "brightness-up" else -1)
    settings = {"sound-settings": "sound", "wifi-settings": "wifi",
                "bluetooth-settings": "bluetooth", "power-settings": "power"}
    if action in settings:
        return launch("gnome-control-center", settings[action])
    if action == "lock":
        return launch("bash", str(ROOT / "rice-ubuntu-1-session.sh"), "lock")
    return False


def main():
    args = sys.argv[1:]
    if args == ["media"]:
        media_stream()
    elif args == ["hardware"]:
        emit(hardware())
    elif len(args) == 2 and args[0] in ("media-action", "system-action"):
        action = media_action if args[0] == "media-action" else system_action
        if not action(args[1]):
            print(f"Bar action unavailable or failed: {args[1]}", file=sys.stderr)
            return 1
    else:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
