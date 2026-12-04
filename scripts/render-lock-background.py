#!/usr/bin/env python3
"""Render the local wallpaper with a localized, rounded frosted-glass panel."""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps

WIDTH, HEIGHT = 1920, 1200
BASE = (32, 41, 56)
TINT = (18, 28, 45)
PANEL = (0.052, 0.092, 0.282, 0.816)  # left, top, width, height


def render(source: Path) -> Image.Image:
    try:
        with Image.open(source) as original:
            wallpaper = ImageOps.fit(
                ImageOps.exif_transpose(original).convert("RGB"),
                (WIDTH, HEIGHT), method=Image.Resampling.LANCZOS,
            )
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        print(f"Lock wallpaper unavailable ({exc}); using solid fallback.", file=sys.stderr)
        wallpaper = Image.new("RGB", (WIDTH, HEIGHT), BASE)

    left, top, width, height = PANEL
    x, y = round(left * WIDTH), round(top * HEIGHT)
    w, h = round(width * WIDTH), round(height * HEIGHT)
    radius = round(0.046 * HEIGHT)
    # Supersampled edge masks keep the curves smooth at native resolution.
    mask_hi = Image.new("L", (WIDTH * 2, HEIGHT * 2), 0)
    box = (2 * x, 2 * y, 2 * (x + w) - 1, 2 * (y + h) - 1)
    ImageDraw.Draw(mask_hi).rounded_rectangle(box, radius=radius * 2, fill=255)
    mask = mask_hi.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    blurred = wallpaper.filter(ImageFilter.GaussianBlur(32))
    glass = Image.blend(blurred, Image.new("RGB", wallpaper.size, TINT), 0.46)
    result = Image.composite(glass, wallpaper, mask)
    edge_hi = Image.new("L", mask_hi.size, 0)
    ImageDraw.Draw(edge_hi).rounded_rectangle(box, radius=radius * 2, outline=34, width=3)
    edge = edge_hi.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    return Image.composite(Image.new("RGB", result.size, (240, 246, 255)), result, edge)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wallpaper", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    render(args.wallpaper).save(args.output, format="PNG", compress_level=5)


if __name__ == "__main__":
    main()
