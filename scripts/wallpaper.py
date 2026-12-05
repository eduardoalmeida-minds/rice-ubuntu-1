#!/usr/bin/env python3
"""Prepare independent static-wallpaper themes and offer a local Rofi picker."""
import argparse
import colorsys
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import warnings
from pathlib import Path

from PIL import Image, ImageOps

MARKER = "# rice-ubuntu-1: managed session file"
CONTEXTS = ("desktop", "lock")
ROLES = ("surface", "foreground", "primary", "secondary")
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}
MAX_PIXELS = 40_000_000


def library():
    return Path.home() / "Pictures/Wallpapers"


def config_home():
    return Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config"))) / "hypr"


def manifest_name(context):
    if context not in CONTEXTS:
        raise ValueError("Unknown wallpaper context")
    return f"rice-ubuntu-1-{context}-theme.toml"


def rgb(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9A-F]{6}", value):
        raise ValueError("Invalid palette color")
    return tuple(bytes.fromhex(value))


def hex_color(color):
    return bytes(color).hex().upper()


def luminance(color):
    def linear(v):
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return sum(w * linear(v) for w, v in zip((0.2126, 0.7152, 0.0722), color))


def contrast(a, b):
    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def tone(color, lightness, max_saturation=1.0):
    hue, _, saturation = colorsys.rgb_to_hls(*(v / 255 for v in color))
    return tuple(round(v * 255) for v in colorsys.hls_to_rgb(hue, lightness, min(saturation, max_saturation)))


def contrasting(color, surface, light_theme, start, target, saturation):
    for i in range(101):
        lightness = max(0, start - i / 100) if light_theme else min(1, start + i / 100)
        result = tone(color, lightness, saturation)
        if contrast(result, surface) >= target:
            return result
    raise ValueError("Unable to produce readable wallpaper-derived color")


def extract(image):
    sample = image.convert("RGB")
    sample.thumbnail((160, 160), Image.Resampling.LANCZOS)
    quantized = sample.quantize(colors=12, method=Image.Quantize.MEDIANCUT)
    table = quantized.getpalette()
    ranked = [(count, tuple(table[3 * index:3 * index + 3]))
              for count, index in sorted(quantized.getcolors(), reverse=True)]
    base = ranked[0][1]
    total = sum(count for count, _ in ranked)
    light_theme = sum(count * luminance(c) for count, c in ranked) / total >= 0.43
    surface = tone(base, 0.91 if light_theme else 0.12, 0.28)
    # Rank existing image colors by prominence and chroma; no synthetic hue.
    accents = sorted(ranked, key=lambda pair: pair[0] ** 0.5 * (0.2 + colorsys.rgb_to_hls(*(v / 255 for v in pair[1]))[2]), reverse=True)
    first = accents[0][1]
    second = max((c for _, c in ranked), key=lambda c: sum((x - y) ** 2 for x, y in zip(c, first)))
    foreground = contrasting(base, surface, light_theme, 0.08 if light_theme else 0.96, 7.0, 0.12)
    primary = contrasting(first, surface, light_theme, 0.38 if light_theme else 0.68, 4.5, 0.80)
    secondary = contrasting(second, surface, light_theme, 0.42 if light_theme else 0.64, 4.5, 0.48)
    return {"mode": "light" if light_theme else "dark", **{key: hex_color(value) for key, value in zip(ROLES, (surface, foreground, primary, secondary))}}


def validate_palette(data):
    if data.get("mode") not in ("light", "dark"):
        raise ValueError("Invalid theme mode")
    colors = {role: rgb(data[role]) for role in ROLES}
    if contrast(colors["surface"], colors["foreground"]) < 7:
        raise ValueError("Insufficient text contrast")
    for role in ("primary", "secondary"):
        if contrast(colors["surface"], colors[role]) < 4.5:
            raise ValueError("Insufficient accent contrast")
    return colors


def darkest_color(data):
    """Return an existing swatch, not an additional derived color."""
    return hex_color(min(validate_palette(data).values(), key=luminance))


def open_static(path):
    path = Path(path).expanduser().resolve(strict=True)
    if not path.is_relative_to(library().resolve()) or not path.is_file() or path.suffix.lower() not in EXTENSIONS:
        raise ValueError("Choose a static image inside ~/Pictures/Wallpapers")
    if path.stat().st_size > 100 * 1024 * 1024:
        raise ValueError("Wallpaper exceeds 100 MiB")
    with warnings.catch_warnings():
        warnings.simplefilter("error", Image.DecompressionBombWarning)
        with Image.open(path) as source:
            if getattr(source, "n_frames", 1) != 1 or source.width * source.height > MAX_PIXELS:
                raise ValueError("Animated or oversized wallpaper is not supported")
            image = ImageOps.exif_transpose(source).convert("RGB")
    image.thumbnail((4096, 4096), Image.Resampling.LANCZOS)
    return path, image


def store_image(image, assets):
    buffer = io.BytesIO()
    image.save(buffer, format="PNG", compress_level=5)
    content = buffer.getvalue()
    digest = hashlib.sha256(content).hexdigest()
    if assets.is_symlink():
        raise ValueError("Refusing symbolic-link asset directory")
    assets.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = assets / f"wallpaper-{digest}.png"
    if path.is_symlink() or (path.exists() and (not path.is_file() or path.read_bytes() != content)):
        raise ValueError("Invalid cached wallpaper asset")
    if not path.exists():
        with tempfile.NamedTemporaryFile(dir=assets, delete=False) as temporary:
            temp = Path(temporary.name)
            temporary.write(content)
        try:
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)
    return path


def read_theme(path, assets=None):
    if path.is_symlink() or not path.is_file():
        raise ValueError("Theme manifest is not a regular file")
    text = path.read_text()
    if not text.startswith(MARKER + "\n"):
        raise ValueError("Unmanaged theme manifest")
    data = tomllib.loads(text)
    if set(data) != {"source", "image", "mode", *ROLES}:
        raise ValueError("Unexpected theme manifest fields")
    validate_palette(data)
    if assets is not None:
        image = Path(data["image"])
        match = re.fullmatch(r"wallpaper-([a-f0-9]{64})\.png", image.name)
        if image.parent != assets or not match or image.is_symlink() or not image.is_file():
            raise ValueError("Missing or invalid immutable wallpaper asset")
        with image.open("rb") as file:
            if hashlib.file_digest(file, "sha256").hexdigest() != match[1]:
                raise ValueError("Wallpaper asset digest mismatch")
    return data


def write_theme(path, data):
    validate_palette(data)
    path.write_text(MARKER + "\n" + "".join(f"{key} = {json.dumps(value, ensure_ascii=False)}\n" for key, value in data.items()))


def rofi_index(rows, prompt, palette=None, icons=False):
    cmd = ["rofi", "-no-config", "-dmenu", "-i", "-no-custom", "-format", "i", "-p", prompt]
    styles = []
    if icons:
        cmd += ["-show-icons"]
        styles.append( "listview { columns: 3; lines: 4; } element { orientation: vertical; padding: 8px; } element-icon { size: 112px; } element-text { horizontal-align: 0.5; }")
    if palette:
        # Rofi is a desktop component, even when selecting lock-screen artwork.
        s, f, p, b = ("#" + palette[k] for k in ROLES)
        # Override default theme's state variables as well as visible widget colors.
        styles.append(f"""* {{
            background: {s}; foreground: {f}; background-color: {s}; text-color: {f};
            normal-background: {s}; normal-foreground: {f};
            alternate-normal-background: {s}; alternate-normal-foreground: {f};
            selected-normal-background: {f}; selected-normal-foreground: {s};
            active-background: {s}; active-foreground: {p};
            alternate-active-background: {s}; alternate-active-foreground: {p};
            selected-active-background: {f}; selected-active-foreground: {s};
            urgent-background: {s}; urgent-foreground: {b};
            alternate-urgent-background: {s}; alternate-urgent-foreground: {b};
            selected-urgent-background: {f}; selected-urgent-foreground: {s};
            separatorcolor: {b}; border-color: {b}; spacing: 6px;
        }}
        window {{ border: 1px; border-color: {b}; border-radius: 14px; padding: 12px; }}
        element {{ border-radius: 8px; }}
        element selected {{ background-color: {f}; text-color: {s}; }}
        element-icon {{ background-color: transparent; }}
        element-text {{ background-color: transparent; text-color: inherit; }}
        entry {{ text-color: {f}; }}""")
    if styles:
        cmd += ["-theme-str", " ".join(styles)]
    result = subprocess.run(cmd, input=b"\n".join(rows) + b"\n", stdout=subprocess.PIPE)
    if result.returncode == 1:
        return None
    if result.returncode != 0:
        raise ValueError(f"Rofi failed (exit {result.returncode})")
    index = int(result.stdout.decode().strip())
    if not 0 <= index < len(rows):
        raise ValueError("Invalid picker selection")
    return index


def choose(context, palette=None):
    paths = []
    for path in sorted(library().glob("**/*")):
        try:
            if (not path.is_file() or not path.resolve().is_relative_to(library().resolve())
                    or path.suffix.lower() not in EXTENSIONS
                    or any(c in str(path) for c in "\n\r\x00\x1f")
                    or path.stat().st_size > 100 * 1024 * 1024):
                continue
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                with Image.open(path) as preview:
                    if getattr(preview, "n_frames", 1) == 1 and preview.width * preview.height <= MAX_PIXELS:
                        paths.append(path)
        except (OSError, ValueError, Image.DecompressionBombError, Image.DecompressionBombWarning):
            continue
    if not paths:
        raise ValueError("No static wallpaper images in ~/Pictures/Wallpapers")
    rows = [str(p.relative_to(library())).encode() + b"\0icon\x1f" + str(p).encode() for p in paths]
    index = rofi_index(rows, f"{context.title()} wallpaper", palette, icons=True)
    return None if index is None else paths[index]


def prepare(config, state, stage, selections):
    assets = state / "assets"
    desktop_palette = None
    for context in CONTEXTS:
        name = manifest_name(context)
        current = config / name
        requested = selections.get(context)
        if requested is None and current.exists():
            data = read_theme(current, assets)
            shutil.copyfile(current, stage / name)
        else:
            if requested is None:
                # The existing, explicitly owner-approved lock artwork is retained on migration.
                legacy = library() / "pikachu_wallpaper.jpg"
                requested = legacy if context == "lock" and legacy.is_file() else choose(context, desktop_palette)
            if requested is None:
                raise ValueError(f"{context.title()} wallpaper selection cancelled; no active configuration changed")
            source, image = open_static(requested)
            data = {"source": str(source), "image": str(store_image(image, assets)), **extract(image)}
            write_theme(stage / name, data)
        if context == "desktop":
            desktop_palette = data
            (stage / "rice-ubuntu-1-hyprpaper.conf").write_text(
                f"{MARKER}\nsplash = false\nipc = true\nwallpaper {{\n    monitor =\n    path = {data['image']}\n    fit_mode = cover\n}}\n")


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    prep = sub.add_parser("prepare")
    for field in ("config", "state", "stage"):
        prep.add_argument(field, type=Path)
    for context in CONTEXTS:
        prep.add_argument("--" + context, type=Path)
    values = sub.add_parser("values")
    values.add_argument("manifest", type=Path)
    darkest = sub.add_parser("darkest")
    darkest.add_argument("manifest", type=Path)
    picker = sub.add_parser("pick")
    picker.add_argument("context", choices=CONTEXTS, nargs="?")
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            prepare(args.config, args.state, args.stage, {key: getattr(args, key) for key in CONTEXTS})
        elif args.command == "values":
            data = read_theme(args.manifest)
            print(data["image"], *(data[k] for k in ROLES), sep="\n")
        elif args.command == "darkest":
            print(darkest_color(read_theme(args.manifest)))
        else:
            desktop = config_home() / manifest_name("desktop")
            palette = read_theme(desktop) if desktop.exists() else None
            context = args.context
            if context is None:
                index = rofi_index([b"Desktop wallpaper", b"Lock screen wallpaper"], "Wallpaper target", palette)
                if index is None:
                    return 0
                context = CONTEXTS[index]
            path = choose(context, palette)
            if path is None:
                return 0
            return subprocess.call(["bash", str(Path(__file__).resolve().with_name("apply.sh")), "--" + context, str(path)])
    except (OSError, ValueError, KeyError, TypeError, Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
        print(f"Wallpaper: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
