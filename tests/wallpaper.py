#!/usr/bin/env python3
"""Offline palette, static image, independent selection and picker tests."""
import importlib.util
import os
import tempfile
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("wallpaper", root / "scripts/wallpaper.py")
w = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)
for color in ("white", "black", "#777777", "#EEF5FF", "#103A90", "#FFAA11", "#FA00FF"):
    image = Image.new("RGB", (80, 60), color)
    palette = w.extract(image)
    assert palette == w.extract(image)
    assert len(set(palette[k] for k in w.ROLES)) <= 4
    w.validate_palette(palette)
    darkest = w.darkest_color(palette)
    assert darkest in [palette[k] for k in w.ROLES]
    assert all(w.luminance(w.rgb(darkest)) <= w.luminance(w.rgb(palette[k])) for k in w.ROLES)
    if color == "white":
        assert palette["mode"] == "light"
    if color == "black":
        assert palette["mode"] == "dark"

with tempfile.TemporaryDirectory() as tmp:
    home = Path(tmp)
    with patch.dict(os.environ, HOME=str(home)):
        library = w.library()
        library.mkdir(parents=True)
        config, state, stage = (home / x for x in ("config", "state", "stage"))
        for path in (config, state, stage):
            path.mkdir()
        desktop, lock, change = [library / x for x in ("desktop image.png", "pikachu_wallpaper.jpg", "change.png")]
        Image.new("RGB", (80, 60), "#184582").save(desktop)
        Image.new("RGB", (80, 60), "#F7D45A").save(lock)
        Image.new("RGB", (80, 60), "#D33270").save(change)
        w.prepare(config, state, stage, {"desktop": desktop, "lock": lock})
        names = [w.manifest_name(x) for x in w.CONTEXTS]
        original = {name: (stage / name).read_bytes() for name in names}
        for name in names:
            (config / name).write_bytes(original[name])
        a, b = (w.read_theme(stage / name, state / "assets") for name in names)
        assert a["surface"] != b["surface"]
        assert a["mode"] == "dark" and b["mode"] == "light"
        assert a["image"] in (stage / "rice-ubuntu-1-hyprpaper.conf").read_text()
        w.prepare(config, state, stage, {"desktop": change, "lock": None})
        assert (stage / names[0]).read_bytes() != original[names[0]]
        assert (stage / names[1]).read_bytes() == original[names[1]]
        w.prepare(config, state, stage, {"desktop": None, "lock": change})
        assert (stage / names[0]).read_bytes() == original[names[0]]
        assert (stage / names[1]).read_bytes() != original[names[1]]
        w.prepare(config, state, stage, {})
        assert all((stage / name).read_bytes() == original[name] for name in names)
        desktop.unlink()
        w.prepare(config, state, stage, {})  # retained immutable asset, not the source
        bad = library / "bad.png"
        bad.write_bytes(b"not an image")
        outside = home / "outside.png"
        Image.new("RGB", (10, 10)).save(outside)
        for path in (bad, outside):
            try:
                w.prepare(config, state, stage, {"desktop": path})
            except (OSError, ValueError):
                pass
            else:
                raise AssertionError("Invalid wallpaper accepted")
        assert (config / names[0]).read_bytes() == original[names[0]]
        with patch.object(w, "rofi_index", return_value=None):
            assert w.choose("desktop") is None
        with patch.object(w, "rofi_index", return_value=0):
            assert w.choose("lock").is_relative_to(library)
            assert w.choose("lock") != bad
        with patch.object(w.subprocess, "run", return_value=SimpleNamespace(returncode=0, stdout=b"1\n")) as mocked:
            assert w.rofi_index([b"one", b"two"], "Wallpaper", a, icons=True) == 1
            argv = mocked.call_args.args[0]
            assert argv.count("-theme-str") == 1 and "-show-icons" in argv and "-no-custom" in argv
            assert all(a[k] in argv[-1] for k in w.ROLES)
        with patch.object(w.subprocess, "run", return_value=SimpleNamespace(returncode=1, stdout=b"")):
            assert w.rofi_index([b"one"], "Wallpaper") is None
print("PASS: deterministic four-color palettes, contrast, light/dark, independent selection, immutable assets, invalid sources and picker cancellation")
