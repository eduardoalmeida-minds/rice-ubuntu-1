#!/usr/bin/env bash
# rice-ubuntu-1: managed session file
set -euo pipefail
export LC_ALL=C
case "${1:-}" in
    date)
        day="$(date +%-d)"
        case "$day" in 11|12|13) suffix=th;; *1) suffix=st;; *2) suffix=nd;; *3) suffix=rd;; *) suffix=th;; esac
        printf '%s %s%s %s\n' "$(date '+%A, %b.')" "$day" "$suffix" "$(date +%Y)"
        ;;
    battery)
        shopt -s nullglob
        for supply in /sys/class/power_supply/*; do
            [[ -r "$supply/type" && -r "$supply/capacity" ]] || continue
            [[ "$(cat "$supply/type")" == Battery ]] || continue
            read -r value < "$supply/capacity"
            [[ "$value" =~ ^[0-9]{1,3}$ ]] || continue
            status="$(cat "$supply/status" 2>/dev/null || true)"
            case "$status" in Charging) printf 'Battery %s%% · Charging\n' "$value";; Full) printf 'Battery %s%% · Full\n' "$value";; *) printf 'Battery %s%%\n' "$value";; esac
            exit 0
        done
        printf 'Battery unavailable\n'
        ;;
    weather)
        exec python3 "$(dirname -- "${BASH_SOURCE[0]}")/rice-ubuntu-1-weather.py" show
        ;;
    *) exit 2;;
esac
