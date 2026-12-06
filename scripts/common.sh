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
extra_files=(rice-ubuntu-1-lock.conf rice-ubuntu-1-lock-visual.conf hypridle.conf rice-ubuntu-1-session.sh rice-ubuntu-1-widgets.sh rice-ubuntu-1-media.py rice-ubuntu-1-weather.py rice-ubuntu-1-weather.toml rice-ubuntu-1-brightness.py rice-ubuntu-1-bar.py rice-ubuntu-1-quick-settings.py)
bar_files=(rice-ubuntu-1-waybar.jsonc rice-ubuntu-1-waybar.css rice-ubuntu-1-media-menu.xml rice-ubuntu-1-system-menu.xml rice-ubuntu-1-cava.conf)
theme_files=(rice-ubuntu-1-desktop-theme.toml rice-ubuntu-1-lock-theme.toml rice-ubuntu-1-hyprpaper.conf "${bar_files[@]}")
managed_files=(rice-ubuntu-1.conf "${extra_files[@]}" "${theme_files[@]}")
file_marker='# rice-ubuntu-1: managed session file'
mkdir -p -- "$backups"
# Prevent concurrent changes by this project's scripts.
exec 9>"$state/lock"
flock -n 9 || die 'Another rice apply or rollback is running.'
[[ -d "$config_dir" && -f "$main" && ! -L "$main" ]] || die "Expected a regular Hyprland config: $main"
[[ ! -L "$overlay" ]] || die "Refusing to overwrite a symbolic link: $overlay"
# Never overwrite user-owned files, including a pre-existing hypridle.conf.
for name in "${extra_files[@]}" "${theme_files[@]}"; do
    target="$config_dir/$name"
    [[ ! -L "$target" ]] || die "Refusing symbolic link: $target"
    if [[ -e "$target" ]]; then
        [[ -f "$target" ]] && grep -Fxq -- "$file_marker" "$target" || die "Unmanaged session file: $target"
    fi
done
# Managed Hypridle lifecycle (unmanaged/other-session processes are protected).
source "$repo_dir/scripts/idle-lifecycle.sh"
source "$repo_dir/scripts/wallpaper-lifecycle.sh"
source "$repo_dir/scripts/bar-lifecycle.sh"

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
    local name
    for name in "${managed_files[@]}"; do
        if [[ -e "$config_dir/$name" ]]; then
            [[ -f "$config_dir/$name" && ! -L "$config_dir/$name" ]] || return 1
            cp -p -- "$config_dir/$name" "$dir/$name" || return 1
        fi
    done
    printf '%s\n' "$dir"
}

restore() {
    local dir="$1"
    [[ -f "$dir/hyprland.conf" ]] || return 1
    local name
    # Restore all managed files first, then base. Missing files in old snapshots
    # mean the project did not own them yet; remove only known managed paths.
    for name in "${managed_files[@]}"; do
        if [[ -f "$dir/$name" ]]; then
            atomic_copy "$dir/$name" "$config_dir/$name" || return 1
        else
            rm -f -- "$config_dir/$name" || return 1
        fi
    done
    atomic_copy "$dir/hyprland.conf" "$main" || return 1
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
