#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
config_dir="$tmp/config"; prev="$tmp/previous"
mkdir -p "$config_dir" "$prev" "$tmp/proc/123"
bar_files=(rice-ubuntu-1-waybar.jsonc rice-ubuntu-1-waybar.css rice-ubuntu-1-media-menu.xml rice-ubuntu-1-system-menu.xml rice-ubuntu-1-cava.conf)
export HYPRLAND_INSTANCE_SIGNATURE=fixture
source "$root/scripts/bar-lifecycle.sh"
live_session() { [[ "${mock_live:-yes}" == yes ]]; }
pgrep() { [[ "$4" == waybar && -s "$tmp/pid" ]] && cat "$tmp/pid"; }
hyprctl() { printf '%s\n' "$*" >> "$tmp/dispatch"; echo "${mock_result:-ok}"; }
printf 'waybar\0-c\0%s\0-s\0%s\0' "$bar_config" "$bar_style" > "$tmp/proc/123/cmdline"
printf 'RICE_MANAGED_WAYBAR=1\0HYPRLAND_INSTANCE_SIGNATURE=fixture\0' > "$tmp/proc/123/environ"
bar_matches 123 "$tmp/proc"
printf 'RICE_MANAGED_WAYBAR=1\0HYPRLAND_INSTANCE_SIGNATURE=other\0' > "$tmp/proc/123/environ"
! bar_matches 123 "$tmp/proc"
bar_matches() { [[ "${owned:-no}" == yes && "$1" == 123 ]]; }
kill() {
    [[ "$2" == 123 ]] || return 2
    case "$1" in
        -TERM) echo "$2" >> "$tmp/signals"; : > "$tmp/pid" ;;
        -0) [[ -s "$tmp/pid" ]] ;;
        *) return 2 ;;
    esac
}
bar_sync "$prev"
[[ ! -e "$tmp/dispatch" ]]
for f in "${bar_files[@]}" rice-ubuntu-1-bar.py rice-ubuntu-1-quick-settings.py; do echo old > "$config_dir/$f"; done
bar_preflight
bar_sync "$prev"
grep -Fxq "dispatch exec $bar_launch" "$tmp/dispatch"
echo 123 > "$tmp/pid"
! bar_preflight
owned=yes
bar_preflight
cp "$config_dir/"* "$prev/"
: > "$tmp/dispatch"
bar_sync "$prev"
[[ ! -e "$tmp/signals" && ! -s "$tmp/dispatch" ]]
echo new > "$config_dir/rice-ubuntu-1-quick-settings.py"
bar_sync "$prev"
[[ "$(cat "$tmp/signals")" == 123 ]]
grep -Fxq "dispatch exec $bar_launch" "$tmp/dispatch"
echo 123 > "$tmp/pid"
rm "$bar_config"
: > "$tmp/dispatch"
bar_sync "$prev"
[[ ! -s "$tmp/pid" && ! -s "$tmp/dispatch" ]]
echo next > "$bar_config"
mock_live=no
bar_sync "$prev"
[[ ! -s "$tmp/dispatch" ]]
mock_live=yes; mock_result=error
! bar_sync "$prev"
echo 'PASS: Waybar identity, foreign process refusal, unchanged config, restart, removal, offline and dispatch failure'
