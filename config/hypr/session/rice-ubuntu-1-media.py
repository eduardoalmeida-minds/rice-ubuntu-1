#!/usr/bin/env python3
# rice-ubuntu-1: managed session file
"""Local media and battery widgets for Hyprlock; no network or shell evaluation."""
import io
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote, urlsplit

from PIL import Image, ImageDraw, ImageFont, ImageOps

SIZE = 376
BATTERY_SIZE = 256
SCALE = 2
# Substituted at deployment from the independent lock-screen palette.
PALETTE = {"surface": "@LOCK_SURFACE@", "foreground": "@LOCK_FOREGROUND@", "primary": "@LOCK_PRIMARY@", "secondary": "@LOCK_SECONDARY@"}


def rgba(role, alpha=255):
    return tuple(bytes.fromhex(PALETTE[role])) + (alpha,)

ACTIVE = {"Playing", "Paused"}
ACTIONS = {"previous", "play-pause", "next"}
PLAYER = re.compile(r"[A-Za-z0-9_.-]{1,200}\Z")
FORMAT = "\x1f".join("{{" + field + "}}" for field in ("status", "position", "mpris:length", "mpris:artUrl", "title", "artist"))


def playerctl(*args):
    try:
        return subprocess.run(["playerctl", *args], capture_output=True, text=True,
                              errors="replace", timeout=0.6, check=True).stdout.strip("\n")
    except (OSError, subprocess.SubprocessError):
        return ""


def select_player(previous=""):
    names = [name for name in playerctl("-l").splitlines() if PLAYER.fullmatch(name)][:8]
    if previous in names:
        names.remove(previous)
        names.insert(0, previous)
    paused = None
    for name in names:
        fields = playerctl("--player=" + name, "metadata", "--format", FORMAT).split("\x1f")
        if len(fields) != 6 or fields[0] not in ACTIVE:
            continue
        data = dict(zip(("status", "position", "length", "art", "title", "artist"), fields))
        data["player"] = name
        if data["status"] == "Playing":
            return data
        if paused is None:
            paused = data
    return paused


def seconds(value):
    try:
        return max(0, int(value) // 1_000_000)
    except (ValueError, TypeError):
        return 0


def duration(value):
    minutes, sec = divmod(value, 60)
    return f"{minutes}:{sec:02d}"


def art_image(uri):
    # A browser may supply a local cached image. Never fetch a remote art URL.
    try:
        parsed = urlsplit(uri)
        if parsed.scheme != "file" or parsed.netloc not in ("", "localhost"):
            return None
        path = Path(unquote(parsed.path))
        if not path.is_absolute():
            return None
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
        with os.fdopen(fd, "rb") as source:
            info = os.fstat(source.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size > 8 * 1024 * 1024:
                return None
            raw = source.read(8 * 1024 * 1024 + 1)
        if len(raw) > 8 * 1024 * 1024:
            return None
        with Image.open(io.BytesIO(raw)) as image:
            if image.width * image.height > 16_000_000:
                return None
            return ImageOps.fit(image.convert("RGB"), (128, 128))
    except (OSError, ValueError, Image.DecompressionBombError):
        return None


def font(size, bold=False):
    try:
        result = subprocess.run(["fc-match", "-f", "%{file}", "Ubuntu Sans:style=" + ("Bold" if bold else "Regular")],
                                capture_output=True, text=True, check=True, timeout=0.5)
        return ImageFont.truetype(result.stdout, size * SCALE)
    except (OSError, subprocess.SubprocessError):
        return ImageFont.truetype("DejaVuSans.ttf", size * SCALE)


def render(data):
    image = Image.new("RGBA", (SIZE * SCALE, SIZE * SCALE))
    if not data:
        return image
    draw = ImageDraw.Draw(image)
    def box(x, y, w, h):
        return (x * SCALE, y * SCALE, (x + w) * SCALE, (y + h) * SCALE)
    def text(x, y, value, face, color, width):
        value = " ".join(str(value).split())[:160]
        value = "".join(c for c in value if c.isprintable())
        full = value
        while value and draw.textlength(value + ("…" if value != full else ""), font=face) > width * SCALE:
            value = value[:-1]
        draw.text((x * SCALE, y * SCALE), value + ("…" if value != full else ""), font=face, fill=color, anchor="lt")
    regular, bold, small = font(12), font(14, True), font(10)
    # Square transparent canvas: Hyprlock sizes images by their smaller dimension.
    draw.rounded_rectangle(box(0, 136, SIZE - 1, 104), radius=18 * SCALE, fill=rgba("surface", 242), outline=rgba("secondary", 90), width=2)
    art = art_image(data.get("art", ""))
    if art is not None:
        mask = Image.new("L", art.size)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, 127, 127), radius=18, fill=255)
        image.paste(art, (12 * SCALE, 156 * SCALE), mask)
    else:
        draw.rounded_rectangle(box(12, 156, 64, 64), radius=9 * SCALE, fill=rgba("surface"), outline=rgba("secondary", 120))
        ink = rgba("foreground")
        draw.ellipse(box(30, 190, 12, 9), fill=ink)
        draw.ellipse(box(46, 185, 12, 9), fill=ink)
        draw.line([(40 * SCALE, 195 * SCALE), (40 * SCALE, 176 * SCALE), (56 * SCALE, 171 * SCALE), (56 * SCALE, 190 * SCALE)], fill=ink, width=3 * SCALE)
    text(88, 150, data.get("title") or "Unknown track", bold, rgba("foreground"), 164)
    text(88, 170, data.get("artist") or data["player"].split(".")[0], regular, rgba("foreground"), 164)
    position, length = seconds(data.get("position")), seconds(data.get("length"))
    if length:
        position = min(position, length)
        draw.rounded_rectangle(box(88, 192, 164, 4), radius=4, fill=rgba("secondary", 100))
        if position:
            draw.rounded_rectangle(box(88, 192, 164 * position / length, 4), radius=4, fill=rgba("primary"))
    text(88, 203, duration(position) + (" / " + duration(length) if length else " / --:--"), small, rgba("foreground"), 164)
    # The actual buttons are native clickable labels, centered over these positions.
    draw.ellipse(box(292, 173, 30, 30), fill=rgba("surface"), outline=rgba("secondary", 120))
    return image


def read_battery(root=Path("/sys/class/power_supply")):
    for supply in sorted(root.glob("*")):
        try:
            if (supply / "type").read_text().strip() != "Battery":
                continue
            percent = int((supply / "capacity").read_text().strip())
            if not 0 <= percent <= 100:
                continue
            try:
                status = (supply / "status").read_text().strip()
            except OSError:
                status = "Unknown"
            return percent, status
        except (OSError, ValueError):
            continue
    return None, "Unknown"


def render_battery(percent, status):
    # Square transparent canvas, matching Hyprlock's image sizing convention.
    image = Image.new("RGBA", (BATTERY_SIZE * SCALE, BATTERY_SIZE * SCALE))
    draw = ImageDraw.Draw(image)
    face = font(16)
    text = "Battery unavailable" if percent is None else f"Battery {percent}%"
    if percent is not None and status in ("Charging", "Full"):
        text += f" · {status}"
    elif percent is not None and percent <= 10:
        text += " · Critical"
    elif percent is not None and percent <= 20:
        text += " · Low"
    # Fill level and explicit text convey status without unrelated colors.
    ink = rgba("foreground")
    color = rgba("foreground", 230)
    icon_width, gap = 32 * SCALE, 9 * SCALE
    text_width = draw.textlength(text, font=face)
    x = round((image.width - icon_width - gap - text_width) / 2)
    y = image.height // 2
    draw.rounded_rectangle((x, y - 8 * SCALE, x + 28 * SCALE, y + 8 * SCALE),
                           radius=3 * SCALE, outline=ink, width=2 * SCALE)
    draw.rounded_rectangle((x + 29 * SCALE, y - 3 * SCALE, x + 32 * SCALE, y + 3 * SCALE),
                           radius=SCALE, fill=ink)
    if percent:
        fill = max(1, round(22 * SCALE * percent / 100))
        draw.rounded_rectangle((x + 3 * SCALE, y - 5 * SCALE, x + 3 * SCALE + fill - 1, y + 5 * SCALE),
                               radius=min(2 * SCALE, fill // 2), fill=color)
    draw.text((x + icon_width + gap, y), text, font=face, fill=ink, anchor="lm")
    return image


def save_atomic(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temporary = Path(tmp.name)
        tmp.write(data)
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def png(image):
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def state(directory):
    try:
        value = json.loads((directory / "selection.json").read_text())
        if PLAYER.fullmatch(value["player"]) and value["status"] in ACTIVE:
            return value
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return {}


def main():
    command = sys.argv[1]
    if command == "blank":
        Path(sys.argv[2]).write_bytes(png(render(None)))
        return
    if command == "battery-blank":
        Path(sys.argv[2]).write_bytes(png(Image.new("RGBA", (BATTERY_SIZE * SCALE, BATTERY_SIZE * SCALE))))
        return
    root = os.environ.get("RICE_LOCK_MEDIA_DIR")
    if not root or not Path(root).is_dir():
        return
    directory = Path(root)
    if command == "battery-render":
        percent, status = read_battery()
        target = directory / "battery.png"
        key = json.dumps([percent, status]).encode()
        state_path = directory / "battery-state.json"
        if not target.is_file() or not state_path.is_file() or state_path.read_bytes() != key:
            save_atomic(target, png(render_battery(percent, status)))
            save_atomic(state_path, key)
        print(target)
        return
    current = state(directory)
    if command == "render":
        data = select_player(current.get("player", ""))
        target = directory / "card.png"
        content = png(render(data))
        if not target.exists() or target.read_bytes() != content:
            save_atomic(target, content)
        save_atomic(directory / "selection.json", json.dumps({k: data[k] for k in ("player", "status")} if data else {}).encode())
        print(target)
    elif command.endswith("-label") and current:
        print({"previous-label": "⏮", "toggle-label": "Ⅱ" if current["status"] == "Playing" else "▶", "next-label": "⏭"}.get(command, ""))
    elif command in ACTIONS and current:
        if playerctl("--player=" + current["player"], "status") in ACTIVE:
            playerctl("--player=" + current["player"], command)


if __name__ == "__main__":
    main()
