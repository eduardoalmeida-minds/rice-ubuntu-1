#!/usr/bin/env python3
"""Verify lock geometry, sharp exterior, adaptive contrast and monochrome avatar."""
import importlib.util
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from wallpaper import extract, rgb, contrast
SPEC = importlib.util.spec_from_file_location("renderer", ROOT / "scripts/render-lock-background.py")
renderer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(renderer)
with tempfile.TemporaryDirectory() as tmp:
    src = Path(tmp) / "fixture.png"
    for base, stripe in (("white", "black"), ("black", "white"), ("#2453A0", "#D7ECFF")):
        image = Image.new("RGB", (1920, 1200), base)
        draw = ImageDraw.Draw(image)
        for x in range(0, 1920, 16):
            draw.rectangle((x, 0, x + 4, 1199), fill=stripe)
        image.save(src)
        palette = extract(image)
        result = renderer.render(src, palette)
        assert result.size == (1920, 1200) and result.mode == "RGB"
        assert result.crop((800, 0, 1920, 1200)).tobytes() == image.crop((800, 0, 1920, 1200)).tobytes()
        assert result.getpixel((100, 110)) == image.getpixel((100, 110))
        assert abs(result.getpixel((320, 600))[0] - result.getpixel((328, 600))[0]) < 20
        assert result.getpixel((320, 600)) != image.getpixel((320, 600))
        fg = rgb(palette["foreground"])
        for pixel in result.crop((180, 200, 560, 1000)).resize((80, 160)).getdata():
            assert contrast(pixel, fg) >= 4.5 - 0.01
        assert renderer.render(src, palette).tobytes() == result.tobytes()
        assert {p[:3] for p in renderer.avatar(palette).getdata() if p[3]} == {fg}
    try:
        renderer.render(Path(tmp) / "missing.jpg", palette)
    except OSError:
        pass
    else:
        raise AssertionError("Missing source should abort before deployment")
print("PASS: lock geometry, blur, sharp exterior, adaptive contrast, determinism, palette avatar and invalid source rejection")
