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
for cmd in bash git flock hyprctl kitty; do
    if command -v "$cmd" >/dev/null; then printf '%s: present\n' "$cmd"; else printf '%s: missing\n' "$cmd"; fi
done
printf '\n=== Managed files ===\n'
for f in hyprland.conf rice-ubuntu-1.conf; do
    if [[ -f "$config/$f" ]]; then printf '%s: present\n' "$f"; else printf '%s: missing\n' "$f"; fi
done
if [[ -f "$state/latest" ]]; then printf 'Latest backup: %s\n' "$(cat -- "$state/latest")"; else printf 'No apply backup yet.\n'; fi
printf '\n=== Hyprland ===\n'
if [[ -n "${HYPRLAND_INSTANCE_SIGNATURE:-}" ]] && command -v hyprctl >/dev/null && hyprctl monitors >/dev/null 2>&1; then
    for query in version configerrors monitors 'getoption general:layout' 'getoption input:follow_mouse' 'getoption input:kb_layout' 'getoption input:kb_variant' workspaces; do
        printf '\n--- %s ---\n' "$query"
        read -r -a args <<< "$query"
        hyprctl "${args[@]}" || printf 'Query failed: %s\n' "$query" >&2
    done
else
    printf 'No accessible live Hyprland session. Run inside Hyprland for runtime checks.\n'
fi
