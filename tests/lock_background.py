#!/usr/bin/env python3
"""Test geometry, sharp exterior, blur, deterministic rendering and fallback."""
import importlib.util
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("renderer", ROOT / "scripts/render-lock-background.py")
assert SPEC is not None and SPEC.loader is not None
renderer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(renderer)

with tempfile.TemporaryDirectory() as tmp:
    src = Path(tmp) / "fixture.png"
    image = Image.new("RGB", (1920, 1200), "white")
    draw = ImageDraw.Draw(image)
    for x in range(0, 1920, 16):
        draw.rectangle((x, 0, x + 7, 1199), fill="black")
    image.save(src)
    result = renderer.render(src)
    assert result.size == (1920, 1200)
    assert result.mode == "RGB"
    assert result.crop((800, 0, 1920, 1200)).tobytes() == image.crop((800, 0, 1920, 1200)).tobytes()
    assert result.getpixel((100, 110)) == image.getpixel((100, 110)), "rounded outer corner must remain sharp"
    # The inner stripes lose contrast; the unblurred exterior remains exact.
    assert abs(result.getpixel((320, 600))[0] - result.getpixel((328, 600))[0]) < 20
    assert result.getpixel((320, 600)) != image.getpixel((320, 600))
    assert renderer.render(src).tobytes() == result.tobytes()
    missing = renderer.render(Path(tmp) / "missing.jpg")
    assert missing.size == result.size and missing.getpixel((1000, 500)) == renderer.BASE
print("PASS: lock background geometry, localized blur, sharp exterior, determinism, solid fallback")
