#!/usr/bin/env bash
# Isolated process identity and lifecycle tests; never signal real processes.
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
config_dir="$tmp/hypr"; overlay="$config_dir/rice-ubuntu-1.conf"
mkdir -p "$config_dir" "$tmp/proc/123"
touch "$config_dir/hypridle.conf"
export HYPRLAND_INSTANCE_SIGNATURE=fixture-session
source "$root/scripts/idle-lifecycle.sh"
die() { echo "$*" >&2; exit 1; }
live_session() { [[ "${mock_live:-yes}" == yes ]]; }
hyprctl() { printf '%s\n' "$*" >> "$tmp/dispatch"; echo "${mock_dispatch:-ok}"; }
printf 'exec-once = %s\n' "$idle_launch" > "$overlay"
printf 'hypridle\0-c\0%s\0' "$config_dir/hypridle.conf" > "$tmp/proc/123/cmdline"
printf 'RICE_MANAGED_HYPRIDLE=1\0HYPRLAND_INSTANCE_SIGNATURE=fixture-session\0' > "$tmp/proc/123/environ"
idle_matches 123 "$tmp/proc"
printf 'RICE_MANAGED_HYPRIDLE=1\0HYPRLAND_INSTANCE_SIGNATURE=other\0' > "$tmp/proc/123/environ"
! idle_matches 123 "$tmp/proc"
printf 'HYPRLAND_INSTANCE_SIGNATURE=fixture-session\0' > "$tmp/proc/123/environ"
! idle_matches 123 "$tmp/proc"
printf 'RICE_MANAGED_HYPRIDLE=1\0HYPRLAND_INSTANCE_SIGNATURE=fixture-session\0' > "$tmp/proc/123/environ"
printf 'hypridle\0' > "$tmp/proc/123/cmdline"
! idle_matches 123 "$tmp/proc"
start_idle_if_enabled
grep -Fxq "dispatch exec $idle_launch" "$tmp/dispatch"
mock_dispatch=error
! start_idle_if_enabled
mock_dispatch=ok
rm "$tmp/dispatch"
mock_live=no
start_idle_if_enabled
[[ ! -e "$tmp/dispatch" ]]
mock_live=yes
cp "$overlay" "$tmp/overlay"
: > "$overlay"
start_idle_if_enabled
[[ ! -e "$tmp/dispatch" ]]
cp "$tmp/overlay" "$overlay"
# Replace process discovery and signalling with controlled test doubles.
pgrep() { [[ -s "$tmp/pids" ]] && cat "$tmp/pids"; }
idle_matches() { [[ "${mock_owned:-no}" == yes && "$1" == 123 ]]; }
kill() {
    [[ "$2" == 123 ]] || return 2
    case "$1" in
        -TERM) echo "$2" >> "$tmp/signals"; : > "$tmp/pids" ;;
        -0) [[ -s "$tmp/pids" ]] ;;
        *) return 2 ;;
    esac
}
python3() { printf '%s\n' "$*" > "$tmp/restore"; [[ "${mock_restore:-yes}" == yes ]]; }
: > "$tmp/pids"
stop_idle_for_update
[[ ! -e "$tmp/signals" ]]
echo 123 > "$tmp/pids"
if ( stop_idle_for_update ); then exit 1; fi
[[ ! -e "$tmp/signals" ]]
mock_owned=yes
printf '123\n456\n' > "$tmp/pids"
if ( stop_idle_for_update ); then exit 1; fi
[[ ! -e "$tmp/signals" ]]
echo 123 > "$tmp/pids"
stop_idle_for_update
[[ "$(cat "$tmp/signals")" == 123 ]]
grep -Fxq "$config_dir/rice-ubuntu-1-brightness.py restore" "$tmp/restore"
echo 123 > "$tmp/pids"
mock_restore=no
if ( stop_idle_for_update ); then exit 1; fi
grep -Fxq "dispatch exec $idle_launch" "$tmp/dispatch"
echo 'PASS: process ownership, absent/foreign/multiple guards, targeted stop, brightness restoration, restart dispatch, offline/disabled behavior and failed restore recovery'
