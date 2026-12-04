#!/usr/bin/env python3
"""Render the selected lock wallpaper and glass panel using its own palette."""
import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps
from wallpaper import contrast, luminance, read_theme, validate_palette

WIDTH, HEIGHT = 1920, 1200
PANEL = (0.052, 0.092, 0.282, 0.816)


def render(source: Path, palette: dict) -> Image.Image:
    colors = validate_palette(palette)
    with Image.open(source) as original:
        wallpaper = ImageOps.fit(ImageOps.exif_transpose(original).convert("RGB"),
                                 (WIDTH, HEIGHT), method=Image.Resampling.LANCZOS)
    left, top, width, height = PANEL
    x, y = round(left * WIDTH), round(top * HEIGHT)
    w, h = round(width * WIDTH), round(height * HEIGHT)
    radius = round(0.046 * HEIGHT)
    mask_hi = Image.new("L", (WIDTH * 2, HEIGHT * 2), 0)
    box = (2 * x, 2 * y, 2 * (x + w) - 1, 2 * (y + h) - 1)
    ImageDraw.Draw(mask_hi).rounded_rectangle(box, radius=radius * 2, fill=255)
    mask = mask_hi.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    blurred = wallpaper.filter(ImageFilter.GaussianBlur(24))
    surface, foreground = colors["surface"], colors["foreground"]
    # Conservative channel extrema bound every fully covered pixel in the panel.
    # Keep the original 46% tint when readable; increase only as required.
    lighter = luminance(foreground) > luminance(surface)
    extremes = blurred.crop((x, y, x + w, y + h)).getextrema()
    worst = tuple(pair[int(lighter)] for pair in extremes)
    for percent in range(46, 101):
        opacity = percent / 100
        bound = tuple((math.ceil if lighter else math.floor)(a * (1 - opacity) + b * opacity) for a, b in zip(worst, surface))
        if contrast(bound, foreground) >= 4.5 and (luminance(bound) < luminance(foreground)) == lighter:
            break
    glass = Image.blend(blurred, Image.new("RGB", wallpaper.size, surface), opacity)
    result = Image.composite(glass, wallpaper, mask)
    edge_hi = Image.new("L", mask_hi.size, 0)
    ImageDraw.Draw(edge_hi).rounded_rectangle(box, radius=radius * 2, outline=34, width=3)
    edge = edge_hi.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    return Image.composite(Image.new("RGB", result.size, colors["secondary"]), result, edge)


def avatar(palette):
    colors = validate_palette(palette)
    image = Image.new("RGBA", (232, 232))
    draw = ImageDraw.Draw(image)
    ink = colors["foreground"] + (255,)
    draw.ellipse((87, 50, 145, 108), fill=ink)
    draw.rounded_rectangle((57, 119, 175, 184), radius=32, fill=ink)
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wallpaper", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--palette", type=Path, required=True)
    parser.add_argument("--avatar", type=Path, required=True)
    args = parser.parse_args()
    palette = read_theme(args.palette)
    render(args.wallpaper, palette).save(args.output, format="PNG", compress_level=5)
    avatar(palette).save(args.avatar, format="PNG")


if __name__ == "__main__":
    main()
