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
        # Future provider writes a private cache: integer Celsius|condition code.
        # Never make network calls or evaluate cache contents.
        cache="${XDG_CACHE_HOME:-$HOME/.cache}/rice-ubuntu-1/weather"
        if [[ -f "$cache" && ! -L "$cache" ]]; then
            IFS='|' read -r temp condition < "$cache" || true
            if [[ "${temp:-}" =~ ^-?[0-9]{1,3}$ ]]; then
                case "${condition:-}" in
                    clear) icon='☀'; desc=Clear;;
                    cloudy) icon='☁'; desc=Cloudy;;
                    rain) icon='☂'; desc=Rain;;
                    snow) icon='❄'; desc=Snow;;
                    fog) icon='≋'; desc=Fog;;
                    storm) icon='⚡'; desc=Storm;;
                    *) icon=''; desc='';;
                esac
                if [[ -n "$desc" ]]; then printf '%s %s°C · %s\n' "$icon" "$temp" "$desc"; exit 0; fi
            fi
        fi
        printf 'Weather unavailable\n'
        ;;
    *) exit 2;;
esac
