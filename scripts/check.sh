#!/usr/bin/env bash
# Read-only diagnostics; no common.sh (which creates state and takes a lock).
set -euo pipefail
repo="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
config="${XDG_CONFIG_HOME:-$HOME/.config}/hypr"
state="${XDG_STATE_HOME:-$HOME/.local/state}/rice-ubuntu-1"
printf '=== Repository ===\n'
if git -C "$repo" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    git -C "$repo" rev-parse --short HEAD
    git -C "$repo" status --short
else
    printf 'Not a Git working tree.\n'
fi
printf '\n=== Required commands ===\n'
for cmd in bash git flock hyprctl kitty hyprlock hypridle brightnessctl playerctl python3 busctl hyprpaper rofi waybar cava; do
    if command -v "$cmd" >/dev/null; then printf '%s: present\n' "$cmd"; else printf '%s: missing\n' "$cmd"; fi
done
if python3 -c 'import PIL' >/dev/null 2>&1; then echo 'python3-pil: present'; else echo 'python3-pil: missing'; fi
printf '\n=== Wallpaper and palette selections ===\n'
for context in desktop lock; do
    theme="$config/rice-ubuntu-1-$context-theme.toml"
    printf '\n--- %s ---\n' "$context"
    if [[ -f "$theme" ]]; then cat -- "$theme"; else echo 'Not selected yet'; fi
done
if pgrep -u "$UID" -ax hyprpaper; then echo 'hyprpaper: running'; else echo 'hyprpaper: not running'; fi
paper_log="${XDG_RUNTIME_DIR:-/nonexistent}/rice-ubuntu-1-hyprpaper.log"
if [[ -r "$paper_log" ]]; then tail -n 12 "$paper_log"; fi
printf '\n=== Status bar ===\n'
if python3 -c 'import gi; gi.require_version("Gtk","3.0"); gi.require_version("GtkLayerShell","0.1"); from gi.repository import Gtk, GtkLayerShell' >/dev/null 2>&1; then
    echo 'Quick settings GTK layer-shell: present'
else
    echo 'Quick settings GTK layer-shell: missing (native right-click fallback available)'
fi
if pgrep -u "$UID" -ax waybar; then echo 'Waybar: running'; else echo 'Waybar: not running'; fi
bar_log="${XDG_RUNTIME_DIR:-/nonexistent}/rice-ubuntu-1-waybar.log"
if [[ -r "$bar_log" ]]; then tail -n 25 "$bar_log"; fi
printf '\n=== Managed files ===\n'
for f in hyprland.conf rice-ubuntu-1.conf rice-ubuntu-1-lock.conf rice-ubuntu-1-lock-visual.conf hypridle.conf rice-ubuntu-1-session.sh rice-ubuntu-1-widgets.sh rice-ubuntu-1-media.py rice-ubuntu-1-weather.py rice-ubuntu-1-weather.toml rice-ubuntu-1-brightness.py rice-ubuntu-1-desktop-theme.toml rice-ubuntu-1-lock-theme.toml rice-ubuntu-1-hyprpaper.conf rice-ubuntu-1-bar.py rice-ubuntu-1-quick-settings.py rice-ubuntu-1-waybar.jsonc rice-ubuntu-1-waybar.css rice-ubuntu-1-media-menu.xml rice-ubuntu-1-system-menu.xml rice-ubuntu-1-cava.conf; do
    if [[ -f "$config/$f" ]]; then printf '%s: present\n' "$f"; else printf '%s: missing\n' "$f"; fi
done
if [[ -f "$state/latest" ]]; then printf 'Latest backup: %s\n' "$(cat -- "$state/latest")"; else printf 'No apply backup yet.\n'; fi
printf '\n=== Session security ===\n'
if grep -Fxq "exec-once = bash $config/rice-ubuntu-1-session.sh idle-start" "$config/rice-ubuntu-1.conf" 2>/dev/null; then echo 'hypridle autostart: enabled'; else echo 'hypridle autostart: not configured'; fi
if pgrep -u "$UID" -ax hypridle; then echo 'hypridle: running (verify only one instance)'; else echo 'hypridle: NOT RUNNING'; fi
idle_log="${XDG_RUNTIME_DIR:-/nonexistent}/rice-ubuntu-1-hypridle.log"
if [[ -r "$idle_log" ]]; then
    printf '\n--- Last managed Hypridle startup ---\n'
    grep -E '^\[rice\]|Registered timeout rule|found [0-9]+ rules|Sleep inhibition enabled|[Ee]rror|failed' "$idle_log" | tail -n 20 || true
fi
[[ ! -r /etc/pam.d/hyprlock ]] || echo 'Hyprlock PAM service: present'
for mode in lock quick-lock auto-lock; do
    log="${XDG_RUNTIME_DIR:-/nonexistent}/rice-ubuntu-1-$mode.log"
    if [[ -r "$log" ]]; then
        printf '\n--- Last %s launch ---\n' "$mode"
        grep -E '^\[rice\]|Starting fade|onLockLocked|Skipping screencopy|Missing screenshot|Config has errors' "$log" || true
    fi
done
printf '\n=== Intel backlight (read only) ===\n'
backlight=/sys/class/backlight/intel_backlight
if [[ -r "$backlight/brightness" && -r "$backlight/max_brightness" ]]; then
    printf 'intel_backlight: %s / %s\n' "$(cat "$backlight/brightness")" "$(cat "$backlight/max_brightness")"
else
    printf 'intel_backlight unavailable.\n'
fi
printf '\n=== Weather (local cache only) ===\n'
if [[ -f "$config/rice-ubuntu-1-weather.py" ]]; then
    python3 "$config/rice-ubuntu-1-weather.py" status || printf 'Weather configuration or cache unavailable.\n'
else
    printf 'Weather integration not deployed.\n'
fi
printf '\n=== Hyprland ===\n'
if [[ -n "${HYPRLAND_INSTANCE_SIGNATURE:-}" ]] && command -v hyprctl >/dev/null && hyprctl monitors >/dev/null 2>&1; then
    for query in version configerrors monitors 'getoption general:layout' 'getoption general:border_size' 'getoption general:gaps_in' 'getoption general:gaps_out' 'getoption decoration:rounding' 'getoption decoration:rounding_power' 'getoption decoration:dim_inactive' 'getoption decoration:blur:enabled' 'getoption decoration:blur:size' 'getoption decoration:blur:passes' 'getoption decoration:shadow:range' 'getoption decoration:shadow:color' animations 'getoption input:follow_mouse' 'getoption input:kb_layout' 'getoption input:kb_variant' 'getoption gestures:workspace_swipe_distance' 'getoption gestures:workspace_swipe_cancel_ratio' workspaces; do
        printf '\n--- %s ---\n' "$query"
        read -r -a args <<< "$query"
        hyprctl "${args[@]}" || printf 'Query failed: %s\n' "$query" >&2
    done
else
    printf 'No accessible live Hyprland session. Run inside Hyprland for runtime checks.\n'
fi
