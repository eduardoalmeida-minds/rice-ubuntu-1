#!/usr/bin/env bash
# rice-ubuntu-1: managed session file
set -euo pipefail
config="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
case "${1:-}" in
    lock|auto-lock|visual-lock|quick-lock)
        [[ -n "${WAYLAND_DISPLAY:-}" && -n "${HYPRLAND_INSTANCE_SIGNATURE:-}" ]] || exit 1
        [[ -r /etc/pam.d/hyprlock ]] || { echo 'Hyprlock PAM configuration missing; cannot verify locking.' >&2; exit 1; }
        [[ -n "${XDG_RUNTIME_DIR:-}" ]] || exit 1
        umask 077
        exec 8>"$XDG_RUNTIME_DIR/rice-ubuntu-1-hyprlock.lock"
        flock -n 8 || { echo "Another lock attempt is already running." >&2; exit 0; }
        # Normal manual lock uses the same known shortcut with native fades.
        # Automatic and emergency quick lock skip screenshot acquisition for animation.
        if [[ "$1" == lock || "$1" == visual-lock ]]; then
            flags=(--config "$config/rice-ubuntu-1-lock-visual.conf" --grace 0)
        else
            flags=(--config "$config/rice-ubuntu-1-lock.conf" --grace 0 --immediate-render --no-fade-in)
        fi
        # Keep logs for shortcut-launched failures without logging password input.
        if [[ ! -t 2 ]]; then exec >"$XDG_RUNTIME_DIR/rice-ubuntu-1-lock.log" 2>&1; fi
        exec hyprlock "${flags[@]}"
        ;;
    suspend-on-battery)
        # Unknown power state is treated as AC; never suspend on uncertainty.
        shopt -s nullglob
        battery=false
        for supply in /sys/class/power_supply/*; do
            [[ -r "$supply/type" ]] || continue
            read -r type < "$supply/type" || continue
            if [[ "$type" == Battery ]]; then
                [[ -r "$supply/status" ]] || exit 0
                read -r status < "$supply/status" || exit 0
                [[ "$status" != Charging ]] || exit 0
                [[ "$status" != Discharging ]] || battery=true
            elif [[ -r "$supply/online" ]]; then
                read -r online < "$supply/online" || exit 0
                [[ "$online" == 0 ]] || exit 0
            fi
        done
        [[ "$battery" == true ]] || exit 0
        # logind + hypridle inhibit_sleep=3 requests a lock before suspension.
        exec systemctl suspend
        ;;
    *) echo 'Usage: lock | quick-lock | auto-lock | visual-lock | suspend-on-battery' >&2; exit 2 ;;
esac
