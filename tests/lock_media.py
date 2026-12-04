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

print("PASS: playing/paused/stopped, correct controls, transparent no-media, local/remote artwork, card rendering")
