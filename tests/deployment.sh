#!/usr/bin/env bash
# Integration tests with a fake hyprctl. Never touch the real user config.
set -euo pipefail
[[ $EUID -ne 0 ]] || { echo 'Run tests as a normal user, not root.' >&2; exit 1; }
repo="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
mkdir -p "$tmp/repo" "$tmp/bin" "$tmp/home" "$tmp/config/hypr" "$tmp/state"
cp -R "$repo/scripts" "$repo/config" "$tmp/repo/"
export HOME="$tmp/home" XDG_CONFIG_HOME="$tmp/config" XDG_STATE_HOME="$tmp/state" XDG_CACHE_HOME="$tmp/cache"
export HYPRLAND_INSTANCE_SIGNATURE=mock PATH="$tmp/bin:$PATH"
mkdir -p "$HOME/Pictures/Wallpapers"
python3 -c 'from PIL import Image; import sys; Image.new("RGB", (320, 200), "steelblue").save(sys.argv[1]); Image.new("RGB", (320, 200), "gold").save(sys.argv[2]); Image.new("RGB", (320, 200), "purple").save(sys.argv[3])' "$HOME/Pictures/Wallpapers/pikachu_wallpaper.jpg" "$HOME/Pictures/Wallpapers/desktop.png" "$HOME/Pictures/Wallpapers/other.png"
main="$XDG_CONFIG_HOME/hypr/hyprland.conf"
overlay="$XDG_CONFIG_HOME/hypr/rice-ubuntu-1.conf"
state="$XDG_STATE_HOME/rice-ubuntu-1"
apply="$tmp/repo/scripts/apply.sh"
rollback="$tmp/repo/scripts/rollback.sh"
cat > "$tmp/bin/hyprctl" <<'MOCK'
#!/usr/bin/env bash
case "$1" in
    version) echo "Hyprland ${MOCK_VERSION:-0.53.3}" ;;
    monitors) echo 'Mock monitor' ;;
    reload) echo ok ;;
    dispatch) printf '%s\n' "$*" >> "$XDG_STATE_HOME/mock-dispatch.log"; echo ok ;;
    configerrors)
        if grep -q 'MOCK_INVALID' "$XDG_CONFIG_HOME/hypr/rice-ubuntu-1.conf" 2>/dev/null; then echo 'Mock configuration error'; fi
        ;;
    *) echo 'Mock query' ;;
esac
MOCK
chmod +x "$tmp/bin/hyprctl"
# Mock dependency version checks; do not invoke any real locker, brightness or media command.
printf '#!/bin/bash\necho Hyprlock version v0.9.2\n' > "$tmp/bin/hyprlock"
printf '#!/bin/bash\necho hypridle v0.1.7\n' > "$tmp/bin/hypridle"
printf '#!/bin/bash\nexit 0\n' > "$tmp/bin/brightnessctl"
printf '#!/bin/bash\nexit 1\n' > "$tmp/bin/playerctl"
printf '#!/bin/bash\nexit 99\n' > "$tmp/bin/busctl"
printf '#!/bin/bash\necho hyprpaper v0.8.3\n' > "$tmp/bin/hyprpaper"
printf '#!/bin/bash\necho Version: 2.0.0\n' > "$tmp/bin/rofi"
printf '#!/bin/bash\necho Waybar v0.15.0\n' > "$tmp/bin/waybar"
printf '#!/bin/bash\nexit 0\n' > "$tmp/bin/cava"
# Mock process discovery: no real daemons are touched.
printf '#!/bin/bash\nexit 1\n' > "$tmp/bin/pgrep"
chmod +x "$tmp/bin/"{hyprlock,hypridle,brightnessctl,playerctl,busctl,hyprpaper,rofi,waybar,cava,pgrep}
session_files=(rice-ubuntu-1-lock.conf rice-ubuntu-1-lock-visual.conf hypridle.conf rice-ubuntu-1-session.sh rice-ubuntu-1-widgets.sh rice-ubuntu-1-media.py rice-ubuntu-1-weather.py rice-ubuntu-1-weather.toml rice-ubuntu-1-brightness.py rice-ubuntu-1-desktop-theme.toml rice-ubuntu-1-lock-theme.toml rice-ubuntu-1-hyprpaper.conf rice-ubuntu-1-bar.py rice-ubuntu-1-quick-settings.py rice-ubuntu-1-waybar.jsonc rice-ubuntu-1-waybar.css rice-ubuntu-1-media-menu.xml rice-ubuntu-1-system-menu.xml rice-ubuntu-1-cava.conf)
printf '# Original\ninput {\n    sensitivity = 0.1\n}\n' > "$main"
cp "$main" "$tmp/original"
pass() { printf 'PASS: %s\n' "$*"; }
reject() { if "$@" > "$tmp/rejected.log" 2>&1; then echo "Unexpected success: $*" >&2; exit 1; fi; }
for script in "$tmp/repo/scripts/"*.sh; do bash -n "$script"; done
pass 'shell syntax'
MOCK_VERSION=0.54.0 reject bash "$apply"
cmp "$main" "$tmp/original"
[[ ! -e "$overlay" ]]
pass 'unsupported version rejected'
bash "$tmp/repo/scripts/check.sh" > "$tmp/check.log"
[[ ! -e "$overlay" ]]
cmp "$main" "$tmp/original"
pass 'diagnostic does not modify config'
printf 'unmanaged\n' > "$overlay"
reject bash "$apply"
grep -qx unmanaged "$overlay"
rm "$overlay"
pass 'unmanaged overlay protected'
ln -s "$tmp/original" "$overlay"
reject bash "$apply"
[[ -L "$overlay" ]]
rm "$overlay"
pass 'symlink protected'
printf 'personal idle config\n' > "$XDG_CONFIG_HOME/hypr/hypridle.conf"
reject bash "$apply"
grep -qx 'personal idle config' "$XDG_CONFIG_HOME/hypr/hypridle.conf"
rm "$XDG_CONFIG_HOME/hypr/hypridle.conf"
pass 'unmanaged idle configuration protected'
bash "$apply" --desktop "$HOME/Pictures/Wallpapers/desktop.png"
first="$(cat "$state/latest")"
cmp "$tmp/original" "$state/backups/$first/hyprland.conf"
grep -Fqx "source = $overlay" "$main"
grep -Eq '^[[:space:]]*kb_layout = br$' "$overlay"
grep -Fxq '    workspace_swipe_distance = 1000' "$overlay"
grep -Fxq '    workspace_swipe_cancel_ratio = 0.0' "$overlay"
pass 'workspace swipe sensitivity settings deployed'
for setting in border_size gaps_in gaps_out; do
    [[ "$(grep -Fxc "    $setting = 1" "$overlay")" == 1 ]]
done
pass 'compact native window spacing deployed'
for entry in '    rounding = 6' '    rounding_power = 4.0' '    dim_inactive = false' '        size = 6' '        passes = 2' '        noise = 0.005' '        range = 8' 'windowrule = match:float false, rounding 6, no_shadow on' 'windowrule = match:float true, rounding 10, no_shadow off' '    animation = windowsIn, 1, 2, riceEaseOut, popin 96%' '    animation = windowsOut, 1, 1.5, riceEaseOut, popin 96%' '    animation = windowsMove, 1, 1.8, riceEaseOut' '    animation = workspaces, 1, 2.5, riceEaseOut, slide' '    animation = specialWorkspace, 1, 2, riceEaseOut, fade' '    animation = fadeSwitch, 1, 1.5, riceEaseOut' '    animation = border, 1, 1.5, riceEaseOut' '    animation = fadePopupsIn, 1, 1.2, riceEaseOut' '    animation = borderangle, 0'; do
    grep -Fxq "$entry" "$overlay"
done
grep -Fq 'opacity 0.95 override 0.90 override 1.0 override' "$overlay"
grep -Fq 'opacity 0.95 override 0.95 override 1.0 override' "$overlay"
grep -Fxq 'windowrule = match:fullscreen true, opacity 1.0 override 1.0 override 1.0 override, opaque on, no_blur on, no_shadow on' "$overlay"
pass 'selective glass, shadow and animation configuration deployed'
[[ "$(grep -Fxc 'bind = SUPER SHIFT, P, pin, active' "$overlay")" == 1 ]]
pass 'native PiP pin toggle deployed'
[[ "$(grep -Fxc 'bind = SUPER, V, togglefloating, ' "$overlay")" == 1 ]]
[[ "$(grep -Fxc 'windowrule = match:initial_title (?i)^(picture[- ]in[- ]picture|pip)$, float on, pin on' "$overlay")" == 1 ]]
python3 - "$overlay" <<'PY'
import pathlib, re, sys
rules = [line for line in pathlib.Path(sys.argv[1]).read_text().splitlines()
         if line.startswith("windowrule = ") and ", float on, pin on" in line]
assert len(rules) == 1
selector = rules[0].split("match:initial_title ", 1)[1].split(", ", 1)[0]
for title in ("Picture-in-Picture", "Picture in picture", "PiP", "PICTURE-IN-PICTURE"):
    assert re.fullmatch(selector, title), title
for title in ("Mozilla Firefox", "YouTube - Mozilla Firefox", "Picture-in-Picture tutorial",
              "pip install", "PictureXinYpicture", ""):
    assert not re.fullmatch(selector, title), title
PY
pass 'PiP float and pin defaults scoped to initial PiP titles'
[[ "$(grep -Fxc 'windowrule = match:initial_class (?i)^(firefox.*|org\.mozilla\.firefox)$, match:initial_title (?i)^(picture[- ]in[- ]picture|pip)$, size 368 207' "$overlay")" == 1 ]]
python3 - "$overlay" <<'PY'
import pathlib, re, sys
lines = pathlib.Path(sys.argv[1]).read_text().splitlines()
rules = [line for line in lines if line.startswith("windowrule = ") and ", size " in line]
pip_sizes = [line for line in rules if "match:initial_title" in line and "picture" in line]
assert len(pip_sizes) == 1
class_selector, title_selector, size = pip_sizes[0].removeprefix("windowrule = ").split(", ")
class_selector = class_selector.removeprefix("match:initial_class ")
title_selector = title_selector.removeprefix("match:initial_title ")
width, height = map(int, size.removeprefix("size ").split())
assert (width, height) == (368, 207)
assert width > 300 and height > 200 and width * 9 == height * 16
cases = (
    ("firefox", "Picture-in-Picture", True),
    ("firefox-esr", "Picture in picture", True),
    ("org.mozilla.firefox", "Picture-in-Picture", True),
    ("ORG.MOZILLA.FIREFOX", "PiP", True),
    ("firefox", "YouTube - Mozilla Firefox", False),
    ("firefox", "Picture-in-Picture tutorial", False),
    ("firefox", "", False),
    ("chromium", "Picture-in-Picture", False),
    ("mpv", "PiP", False),
    ("kitty", "Picture-in-Picture", False),
    ("org.example.firefox", "Picture-in-Picture", False),
    ("firefox", "PictureXinYpicture", False),
)
for app, title, expected in cases:
    actual = bool(re.fullmatch(class_selector, app) and re.fullmatch(title_selector, title))
    assert actual == expected, (app, title)
PY
pass 'compact Firefox-only PiP initial size above seek-bar thresholds'
cp "$main" "$tmp/managed-main"
cp "$overlay" "$tmp/managed-overlay"
for f in "${session_files[@]}"; do
    [[ -f "$XDG_CONFIG_HOME/hypr/$f" ]]
    cp "$XDG_CONFIG_HOME/hypr/$f" "$tmp/$f"
    [[ "$f" != *.sh ]] || bash -n "$XDG_CONFIG_HOME/hypr/$f"
done
! grep -q '@CONFIG_DIR@' "$overlay"
grep -Fq 'bind = SUPER, L, exec,' "$overlay"
grep -Fq 'bind = SUPER SHIFT, code:46, exec,' "$overlay"
quick="$XDG_CONFIG_HOME/hypr/rice-ubuntu-1-lock.conf"
visual="$XDG_CONFIG_HOME/hypr/rice-ubuntu-1-lock-visual.conf"
# Fallback avatar and its circular frame share the same vertical position.
for profile in "$quick" "$visual"; do
    [[ "$(grep -Fxc '    position = -30.7%, 2.5%' "$profile")" == 2 ]]
    grep -Fxq '    position = -30.7%, -5%' "$profile"
    grep -Fxq '    position = -30.7%, 13%' "$profile"
done
bg="$(sed -n 's/^    path = .*\/lock-/lock-/p' "$visual" | head -n 1)"
[[ "$bg" =~ ^lock-[a-f0-9]{64}\.png$ ]]
[[ -f "$state/assets/$bg" ]]
grep -Fxq "    path = $state/assets/$bg" "$quick"
grep -Fxq "    path = $state/assets/$bg" "$visual"
grep -Fxq '    immediate_render = false' "$visual"
grep -Fxq '    immediate_render = true' "$quick"
grep -Fxq '    enabled = true' "$visual"
grep -Fxq '    enabled = false' "$quick"
grep -Fxq '    animation = fadeIn, 1, 9, linear' "$visual"
grep -Fxq '    animation = fadeOut, 1, 7, linear' "$visual"
grep -Fq 'reload_cmd = python3 ' "$visual"
[[ "$(find "$state/assets" -maxdepth 1 -type f -name 'media-blank-*.png' | wc -l)" == 1 ]]
[[ "$(find "$state/assets" -maxdepth 1 -type f -name 'battery-blank-*.png' | wc -l)" == 1 ]]
battery_asset="$(find "$state/assets" -maxdepth 1 -type f -name 'battery-blank-*.png')"
grep -Fxq "    path = $battery_asset" "$visual"
grep -Fxq "    path = $battery_asset" "$quick"
grep -Fq 'rice-ubuntu-1-media.py battery-render' "$visual"
for x in -26.53 -24.50 -22.47; do
    grep -Fxq "    position = $x%, -30.5%" "$visual"
done
for f in "${session_files[@]}"; do
    if grep -Eq '@[A-Z_]+@' "$XDG_CONFIG_HOME/hypr/$f"; then echo "Unresolved token: $f" >&2; exit 1; fi
done
grep -Fxq "exec-once = python3 $XDG_CONFIG_HOME/hypr/rice-ubuntu-1-weather.py worker" "$overlay"
grep -Fxq "dispatch exec python3 $XDG_CONFIG_HOME/hypr/rice-ubuntu-1-weather.py worker" "$XDG_STATE_HOME/mock-dispatch.log"
python3 "$XDG_CONFIG_HOME/hypr/rice-ubuntu-1-weather.py" validate
grep -Fq 'rice-ubuntu-1-weather.py location' "$visual"
[[ "$(python3 "$XDG_CONFIG_HOME/hypr/rice-ubuntu-1-weather.py" show)" == 'Weather unavailable' ]]
[[ ! -e "$XDG_CACHE_HOME/rice-ubuntu-1/weather-v1.json" ]]
pass 'weather deployment, worker dispatch and offline read'
pass 'both profiles reference the same immutable wallpaper asset'
idle="$XDG_CONFIG_HOME/hypr/hypridle.conf"
grep -Fxq "    on-timeout = python3 $XDG_CONFIG_HOME/hypr/rice-ubuntu-1-brightness.py dim" "$idle"
grep -Fxq "    on-resume = python3 $XDG_CONFIG_HOME/hypr/rice-ubuntu-1-brightness.py restore" "$idle"
for seconds in 120 300 480 900; do grep -Fxq "    timeout = $seconds" "$idle"; done
pass 'logind brightness callbacks deployed; idle timings preserved'
grep -Fxq "exec-once = bash $XDG_CONFIG_HOME/hypr/rice-ubuntu-1-session.sh idle-start" "$overlay"
grep -Fxq "dispatch exec bash $XDG_CONFIG_HOME/hypr/rice-ubuntu-1-session.sh idle-start" "$XDG_STATE_HOME/mock-dispatch.log"
pass 'background idle autostart and current-session dispatch configured'
grep -Fxq "exec-once = bash $XDG_CONFIG_HOME/hypr/rice-ubuntu-1-session.sh wallpaper-start" "$overlay"
grep -Fxq "dispatch exec bash $XDG_CONFIG_HOME/hypr/rice-ubuntu-1-session.sh wallpaper-start" "$XDG_STATE_HOME/mock-dispatch.log"
python3 - "$XDG_CONFIG_HOME/hypr" <<'PY'
import sys, tomllib, pathlib, re
config = pathlib.Path(sys.argv[1])
desktop, lock = (tomllib.loads((config / f"rice-ubuntu-1-{target}-theme.toml").read_text()) for target in ("desktop", "lock"))
roles = ("surface", "foreground", "primary", "secondary")
assert desktop["mode"] != lock["mode"]
overlay_text = (config / "rice-ubuntu-1.conf").read_text()
assert f'col.active_border = rgb({desktop["primary"]})' in overlay_text
assert f'col.inactive_border = rgba({desktop["secondary"]}4D)' in overlay_text
def luminance(value):
    channels = [x / 255 for x in bytes.fromhex(value)]
    return sum(w * (x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for w, x in zip((0.2126, 0.7152, 0.0722), channels))
darkest = min((desktop[k] for k in roles), key=luminance)
assert f'color = rgba({darkest}33)' in overlay_text
assert f'color_inactive = rgba({darkest}33)' in overlay_text
for name in ("rice-ubuntu-1-lock.conf", "rice-ubuntu-1-lock-visual.conf"):
    content = (config / name).read_text()
    assert set(re.findall(r'rgba?\(([A-F0-9]{6})(?:[A-F0-9]{2})?\)', content)) <= {lock[r] for r in roles}
assert desktop["image"] in (config / "rice-ubuntu-1-hyprpaper.conf").read_text()
PY
grep -Fxq "exec-once = bash $XDG_CONFIG_HOME/hypr/rice-ubuntu-1-session.sh bar-start" "$overlay"
grep -Fxq "dispatch exec bash $XDG_CONFIG_HOME/hypr/rice-ubuntu-1-session.sh bar-start" "$XDG_STATE_HOME/mock-dispatch.log"
python3 - "$XDG_CONFIG_HOME/hypr" <<'PY'
import sys, pathlib, json, tomllib, xml.etree.ElementTree as ET
config = pathlib.Path(sys.argv[1])
bar = json.loads((config / "rice-ubuntu-1-waybar.jsonc").read_text().split("*/\n", 1)[1])
assert bar["fixed-center"] and bar["modules-center"] == ["hyprland/window"]
window = bar["hyprland/window"]
assert (window["format"], window["max-length"], window["tooltip"]) == ("{class}", 16, False)
import re
fallbacks = [re.compile(pattern, re.IGNORECASE) for pattern, value in window["rewrite"].items() if value == "$1"]
assert len(fallbacks) == 1
assert fallbacks[0].fullmatch("com.libretro.RetroArch").group(1) == "RetroArch"
assert not fallbacks[0].fullmatch("org.gnome.Nautilus")
assert not fallbacks[0].fullmatch("org.mozilla.firefox")
assert window["rewrite"][r"^org\.gnome\.Nautilus$"] == "Files"
desktop = tomllib.loads((config / "rice-ubuntu-1-desktop-theme.toml").read_text())
style = (config / "rice-ubuntu-1-waybar.css").read_text()
assert all("#" + desktop[key] in style for key in ("surface", "foreground", "primary", "secondary"))
for module in ("custom/media", "bluetooth", "pulseaudio", "network", "battery"):
    data = bar[module]
    assert data["menu"] == ("on-click" if module == "custom/media" else "on-click-right")
    if module != "custom/media":
        assert data["on-click"] == f"python3 {config}/rice-ubuntu-1-quick-settings.py"
    menu = ET.parse(data["menu-file"])
    assert set(data["menu-actions"]) == {obj.attrib["id"] for obj in menu.findall(".//object") if obj.attrib["class"] == "GtkMenuItem"}
PY
grep -Fxq 'layerrule = match:namespace ^rice-quick-settings$, blur on, ignore_alpha 0.05, no_anim on, order -1, above_lock 0' "$overlay"
grep -Fxq 'layerrule = match:namespace ^rice-quick-dismiss$, blur off, no_anim on, order 1, above_lock 0' "$overlay"
pass 'native Waybar generation, desktop palette and right-hand quick settings with native fallback'
pass 'independent palette deployment and native wallpaper startup'
pass 'first apply, session templates and backup'
bash "$apply"
cmp "$tmp/managed-main" "$main"
cmp "$tmp/managed-overlay" "$overlay"
[[ "$(grep -Fc '# rice-ubuntu-1: managed source' "$main")" == 1 ]]
for f in "${session_files[@]}"; do cmp "$XDG_CONFIG_HOME/hypr/$f" "$tmp/$f"; done
[[ "$(find "$state/assets" -maxdepth 1 -type f -name 'lock-*.png' | wc -l)" == 1 ]]
pass 'repeat apply is idempotent for config files and reuses the image'
# Exercise optional local profile image as well as the default silhouette.
python3 -c 'from PIL import Image; import sys; Image.new("RGB", (116, 116), "steelblue").save(sys.argv[1], format="PNG")' "$HOME/.face"
bash "$apply"
for profile in "$quick" "$visual"; do
    grep -Fxq "    path = $HOME/.face" "$profile"
    [[ "$(grep -Fxc '    position = -30.7%, 2.5%' "$profile")" == 3 ]]
done
rm -- "$HOME/.face"
bash "$apply"
for f in "${session_files[@]}"; do cmp "$XDG_CONFIG_HOME/hypr/$f" "$tmp/$f"; done
pass 'local photo and fallback avatar are aligned'
printf '\n# MOCK_INVALID\n' > "$tmp/repo/config/hypr/conf/99-test.conf"
reject bash "$apply"
cmp "$tmp/managed-main" "$main"
cmp "$tmp/managed-overlay" "$overlay"
rm "$tmp/repo/config/hypr/conf/99-test.conf"
for f in "${session_files[@]}"; do cmp "$XDG_CONFIG_HOME/hypr/$f" "$tmp/$f"; done
pass 'failed reload validation restores previous config'
# Invalid manual coordinates must fail before changing any active files.
location_template="$tmp/repo/config/hypr/session/rice-ubuntu-1-weather.toml"
cp "$location_template" "$tmp/location-original"
printf '\nlatitude = 999\n' >> "$location_template"
reject bash "$apply"
for f in "${session_files[@]}"; do cmp "$XDG_CONFIG_HOME/hypr/$f" "$tmp/$f"; done
cmp "$tmp/managed-main" "$main"
cmp "$tmp/managed-overlay" "$overlay"
mv "$tmp/location-original" "$location_template"
pass 'invalid weather location rejected before deployment'
# A desktop-only change must preserve the lock theme and generated profiles/widgets.
bash "$apply" --desktop "$HOME/Pictures/Wallpapers/other.png"
for f in rice-ubuntu-1-lock-theme.toml rice-ubuntu-1-lock.conf rice-ubuntu-1-lock-visual.conf rice-ubuntu-1-media.py; do cmp "$XDG_CONFIG_HOME/hypr/$f" "$tmp/$f"; done
! cmp -s "$XDG_CONFIG_HOME/hypr/rice-ubuntu-1-desktop-theme.toml" "$tmp/rice-ubuntu-1-desktop-theme.toml"
cp "$XDG_CONFIG_HOME/hypr/rice-ubuntu-1-desktop-theme.toml" "$tmp/changed-desktop"
cp "$XDG_CONFIG_HOME/hypr/rice-ubuntu-1-hyprpaper.conf" "$tmp/changed-paper"
! cmp -s "$XDG_CONFIG_HOME/hypr/rice-ubuntu-1-waybar.css" "$tmp/rice-ubuntu-1-waybar.css"
cp "$XDG_CONFIG_HOME/hypr/rice-ubuntu-1-waybar.css" "$tmp/changed-bar"
bash "$apply" --lock "$HOME/Pictures/Wallpapers/other.png"
cmp "$XDG_CONFIG_HOME/hypr/rice-ubuntu-1-desktop-theme.toml" "$tmp/changed-desktop"
cmp "$XDG_CONFIG_HOME/hypr/rice-ubuntu-1-hyprpaper.conf" "$tmp/changed-paper"
cmp "$XDG_CONFIG_HOME/hypr/rice-ubuntu-1-waybar.css" "$tmp/changed-bar"
! cmp -s "$XDG_CONFIG_HOME/hypr/rice-ubuntu-1-lock-theme.toml" "$tmp/rice-ubuntu-1-lock-theme.toml"
printf 'bad image' > "$HOME/Pictures/Wallpapers/bad.png"
cp "$XDG_CONFIG_HOME/hypr/rice-ubuntu-1-lock-theme.toml" "$tmp/changed-lock"
reject bash "$apply" --lock "$HOME/Pictures/Wallpapers/bad.png"
cmp "$XDG_CONFIG_HOME/hypr/rice-ubuntu-1-lock-theme.toml" "$tmp/changed-lock"
cmp "$XDG_CONFIG_HOME/hypr/rice-ubuntu-1-desktop-theme.toml" "$tmp/changed-desktop"
pass 'desktop/lock changes independent; invalid selection leaves both active manifests intact'
reject bash "$rollback" '../invalid'
pass 'invalid rollback target rejected'
env -u HYPRLAND_INSTANCE_SIGNATURE bash "$rollback" "$first"
cmp "$tmp/original" "$main"
[[ ! -e "$overlay" ]]
for f in "${session_files[@]}"; do [[ ! -e "$XDG_CONFIG_HOME/hypr/$f" ]]; done
[[ -f "$state/assets/$bg" ]]
pass 'offline rollback restores original config and retains immutable image for other snapshots'
printf '\nAll deployment tests passed.\n'
