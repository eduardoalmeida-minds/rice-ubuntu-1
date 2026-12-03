#!/usr/bin/env bash
# Sourced by apply.sh and rollback.sh.
set -euo pipefail
umask 077

die() { printf 'Error: %s\n' "$*" >&2; exit 1; }
[[ $EUID -ne 0 ]] || die 'Do not run as root.'
repo_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
config_dir="${XDG_CONFIG_HOME:-$HOME/.config}/hypr"
main="$config_dir/hyprland.conf"
overlay="$config_dir/rice-ubuntu-1.conf"
state="${XDG_STATE_HOME:-$HOME/.local/state}/rice-ubuntu-1"
backups="$state/backups"
marker='# rice-ubuntu-1: managed source'
mkdir -p -- "$backups"
# Prevent concurrent changes by this project's scripts.
exec 9>"$state/lock"
flock -n 9 || die 'Another rice apply or rollback is running.'
[[ -d "$config_dir" && -f "$main" && ! -L "$main" ]] || die "Expected a regular Hyprland config: $main"
[[ ! -L "$overlay" ]] || die "Refusing to overwrite a symbolic link: $overlay"

atomic_copy() {
    local src="$1" dst="$2" tmp
    tmp="$(mktemp -- "$config_dir/.rice-copy.XXXXXXXX")" || return 1
    if ! cp -p -- "$src" "$tmp" || ! mv -f -- "$tmp" "$dst"; then
        rm -f -- "$tmp"
        return 1
    fi
}

snapshot() {
    local dir
    dir="$(mktemp -d -- "$backups/$(date +%Y%m%d-%H%M%S)-XXXXXXXX")" || return 1
    cp -p -- "$main" "$dir/hyprland.conf" || return 1
    if [[ -e "$overlay" ]]; then
        [[ -f "$overlay" ]] || return 1
        cp -p -- "$overlay" "$dir/rice-ubuntu-1.conf" || return 1
    fi
    printf '%s\n' "$dir"
}

restore() {
    local dir="$1"
    [[ -f "$dir/hyprland.conf" ]] || return 1
    if [[ -f "$dir/rice-ubuntu-1.conf" ]]; then
        atomic_copy "$dir/rice-ubuntu-1.conf" "$overlay" || return 1
    fi
    atomic_copy "$dir/hyprland.conf" "$main" || return 1
    if [[ ! -f "$dir/rice-ubuntu-1.conf" ]]; then
        rm -f -- "$overlay" || return 1
    fi
}

live_session() {
    [[ -n "${HYPRLAND_INSTANCE_SIGNATURE:-}" ]] && command -v hyprctl >/dev/null && hyprctl monitors >/dev/null 2>&1
}

reload_and_check() {
    local result errors
    result="$(hyprctl reload)" || return 1
    [[ "$result" == ok* ]] || { printf '%s\n' "$result" >&2; return 1; }
    errors="$(hyprctl configerrors)" || return 1
    if [[ -n "${errors//[[:space:]]/}" ]]; then
        printf '%s\n' "$errors" >&2
        return 1
    fi
}
