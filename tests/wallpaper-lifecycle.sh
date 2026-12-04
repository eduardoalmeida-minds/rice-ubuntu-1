#!/usr/bin/env bash
# Fake process discovery and signals: never start/stop a real desktop daemon.
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
config_dir="$tmp/config"; prev="$tmp/previous"
mkdir -p "$config_dir" "$prev" "$tmp/proc/123"
export HYPRLAND_INSTANCE_SIGNATURE=fixture
source "$root/scripts/wallpaper-lifecycle.sh"
live_session() { [[ "${mock_live:-yes}" == yes ]]; }
pgrep() { [[ "$4" == hyprpaper && -s "$tmp/pid" ]] && cat "$tmp/pid"; }
hyprctl() { printf '%s\n' "$*" >> "$tmp/dispatch"; echo "${mock_result:-ok}"; }
printf 'hyprpaper\0-c\0%s\0' "$wallpaper_config" > "$tmp/proc/123/cmdline"
printf 'RICE_MANAGED_HYPRPAPER=1\0HYPRLAND_INSTANCE_SIGNATURE=fixture\0' > "$tmp/proc/123/environ"
wallpaper_matches 123 "$tmp/proc"
printf 'RICE_MANAGED_HYPRPAPER=1\0HYPRLAND_INSTANCE_SIGNATURE=other\0' > "$tmp/proc/123/environ"
! wallpaper_matches 123 "$tmp/proc"
wallpaper_matches() { [[ "${owned:-no}" == yes && "$1" == 123 ]]; }
kill() {
    [[ "$2" == 123 ]] || return 2
    case "$1" in
        -TERM) echo "$2" >> "$tmp/signals"; : > "$tmp/pid" ;;
        -0) [[ -s "$tmp/pid" ]] ;;
        *) return 2 ;;
    esac
}
wallpaper_sync "$prev"
[[ ! -e "$tmp/dispatch" ]]
echo old > "$wallpaper_config"
wallpaper_preflight
wallpaper_sync "$prev"
grep -Fxq "dispatch exec $wallpaper_launch" "$tmp/dispatch"
echo 123 > "$tmp/pid"
! wallpaper_preflight
owned=yes
wallpaper_preflight
cp "$wallpaper_config" "$prev/$(basename "$wallpaper_config")"
: > "$tmp/dispatch"
wallpaper_sync "$prev"
[[ ! -e "$tmp/signals" && ! -s "$tmp/dispatch" ]]
echo new > "$wallpaper_config"
wallpaper_sync "$prev"
[[ "$(cat "$tmp/signals")" == 123 ]]
grep -Fxq "dispatch exec $wallpaper_launch" "$tmp/dispatch"
echo 123 > "$tmp/pid"
rm "$wallpaper_config"
: > "$tmp/dispatch"
wallpaper_sync "$prev"
[[ ! -s "$tmp/pid" && ! -s "$tmp/dispatch" ]]
echo next > "$wallpaper_config"
mock_live=no
wallpaper_sync "$prev"
[[ ! -s "$tmp/dispatch" ]]
mock_live=yes; mock_result=error
! wallpaper_sync "$prev"
echo 'PASS: Hyprpaper process identity, foreign-process refusal, unchanged selection, restart, removal, offline and dispatch failure'
