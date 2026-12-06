#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"

if (( $# > 1 )); then die 'Usage: bash scripts/rollback.sh [snapshot-name]'; fi
if (( $# == 1 )); then
    name="$1"
else
    [[ -f "$state/latest" ]] || die 'No apply snapshot found.'
    name="$(cat -- "$state/latest")"
fi
[[ "$name" =~ ^[0-9]{8}-[0-9]{6}-[a-zA-Z0-9]{8}$ ]] || die 'Invalid snapshot name.'
backup="$backups/$name"
[[ -d "$backup" && ! -L "$backup" && -f "$backup/hyprland.conf" ]] || die "Snapshot not found: $backup"
if [[ -f "$wallpaper_config" || -f "$backup/rice-ubuntu-1-hyprpaper.conf" ]]; then
    wallpaper_preflight || die 'Resolve the wallpaper backend conflict before rollback.'
fi
if [[ -f "$bar_config" || -f "$backup/rice-ubuntu-1-waybar.jsonc" ]]; then
    bar_preflight || die 'Resolve the status bar conflict before rollback.'
fi
# Preserve the current state too, without changing the selected rollback target.
safety="$(snapshot)" || die 'Could not back up current state; rollback aborted.'
bar_close_popup
stop_idle_for_update
if ! restore "$backup"; then
    if restore "$safety" && live_session && reload_and_check; then
        wallpaper_sync "$backup" || true
        bar_sync "$backup" || true
        start_idle_if_enabled || true
    fi
    die "Restore failed. Pre-rollback snapshot: $safety"
fi
printf 'Restored %s (pre-rollback state saved to %s).\n' "$backup" "$safety"
if live_session; then
    if ! reload_and_check || ! wallpaper_sync "$safety" || ! bar_sync "$safety"; then
        if restore "$safety" && reload_and_check; then
            wallpaper_sync "$backup" || true
        bar_sync "$backup" || true
            start_idle_if_enabled || true
        fi
        die "Rollback activation failed; attempted pre-rollback recovery: $safety"
    fi
    start_idle_if_enabled || exit 1
else
    printf 'No live Hyprland session in this shell. Log out and back in to load the restored configuration.\n'
fi
