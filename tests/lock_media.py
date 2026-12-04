#!/usr/bin/env python3
"""Exercise media card with fake MPRIS data; no real playback or lock required."""
import contextlib
import importlib.util
import io
import os
import sys
import tempfile
from pathlib import Path

from PIL import Image

root = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("media", root / "config/hypr/session/rice-ubuntu-1-media.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
m.PALETTE = {"surface": "182435", "foreground": "E8F0FA", "primary": "B7D4F1", "secondary": "D0BDEA"}
active = "Playing"
commands = []


def mock(*args):
    commands.append(args)
    if args == ("-l",):
        return "firefox.instance123\nspotify"
    if args[0] == "--player=firefox.instance123" and args[1] == "metadata":
        return "\x1f".join([active, "12000000", "180000000", "https://example.invalid/cover", "Song <&>", "Artist"])
    if args[0] == "--player=firefox.instance123" and args[1] == "status":
        return active
    return ""


m.playerctl = mock
assert m.select_player()["status"] == "Playing"
assert m.select_player()["player"] == "firefox.instance123"
active = "Paused"
assert m.select_player()["status"] == "Paused"
assert m.select_player()["player"] == "firefox.instance123"
assert m.art_image("https://example.invalid/cover") is None
assert m.render(None).getbbox() is None
card = m.render(m.select_player())
assert card.size == (752, 752) and card.getbbox() is not None

with tempfile.TemporaryDirectory() as tmp:
    os.environ["RICE_LOCK_MEDIA_DIR"] = tmp
    cover = Path(tmp) / "cover.png"
    Image.new("RGB", (50, 80), "red").save(cover)
    assert m.art_image(cover.as_uri()).size == (128, 128)

    def invoke(action):
        sys.argv = ["media.py", action]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            m.main()
        return out.getvalue().strip()

    # Battery uses the same private per-lock directory, with independent state.
    supply = Path(tmp) / "power_supply" / "BAT0"
    supply.mkdir(parents=True)
    (supply / "type").write_text("Battery\n")
    (supply / "capacity").write_text("45\n")
    (supply / "status").write_text("Discharging\n")
    assert m.read_battery(supply.parent) == (45, "Discharging")
    (supply / "capacity").write_text("101\n")
    assert m.read_battery(supply.parent) == (None, "Unknown")
    assert m.read_battery(Path(tmp) / "missing") == (None, "Unknown")
    assert m.render_battery(0, "Discharging").size == (512, 512)
    regular_fill = m.rgba("foreground", 230)
    def fill_pixels(percent):
        return sum(pixel == regular_fill for pixel in m.render_battery(percent, "Discharging").getdata())
    assert 0 < fill_pixels(30) < fill_pixels(65) < fill_pixels(100)
    allowed = {m.rgba(role)[:3] for role in m.PALETTE}
    for percent, status in ((5, "Discharging"), (15, "Discharging"), (50, "Charging"), (None, "Unknown")):
        battery = m.render_battery(percent, status)
        assert {p[:3] for p in battery.getdata() if p[3]} <= allowed
    # Antialiased text over the card intentionally composites palette colors.
    assert m.rgba("surface", 242) in set(card.getdata())
    assert m.rgba("primary") in set(card.getdata())
    m.read_battery = lambda: (45, "Discharging")
    battery_path = Path(tmp) / "battery.png"
    assert invoke("battery-render") == str(battery_path)
    initial = battery_path.read_bytes()
    mtime = battery_path.stat().st_mtime_ns
    invoke("battery-render")
    assert battery_path.stat().st_mtime_ns == mtime
    m.read_battery = lambda: (75, "Charging")
    invoke("battery-render")
    assert battery_path.read_bytes() != initial

    assert invoke("render") == str(Path(tmp) / "card.png")
    assert invoke("toggle-label") == "▶"
    invoke("play-pause")
    assert ("--player=firefox.instance123", "play-pause") in commands
    active = "Playing"
    invoke("render")
    assert invoke("toggle-label") == "Ⅱ"
    active = "Stopped"
    invoke("render")
    assert invoke("toggle-label") == ""
    with Image.open(Path(tmp) / "card.png") as im:
        assert im.getbbox() is None

print("PASS: playing/paused/stopped, correct controls, transparent no-media, local/remote artwork, card rendering, battery state and level rendering")
