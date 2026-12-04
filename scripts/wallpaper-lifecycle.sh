#!/usr/bin/env bash
# Sourced by common.sh. Only signal the explicitly owned Hyprpaper process.
wallpaper_config="$config_dir/rice-ubuntu-1-hyprpaper.conf"
wallpaper_launch="bash $config_dir/rice-ubuntu-1-session.sh wallpaper-start"

wallpaper_matches() {
    local pid="$1" proc="${2:-/proc}"; local -a args=()
    [[ -n "${HYPRLAND_INSTANCE_SIGNATURE:-}" ]] || return 1
    mapfile -d '' -t args < "$proc/$pid/cmdline" || return 1
    [[ ${#args[@]} == 3 && "${args[0]##*/}" == hyprpaper && "${args[1]}" == -c && "${args[2]}" == "$wallpaper_config" ]] || return 1
    grep -Fzxq -- 'RICE_MANAGED_HYPRPAPER=1' "$proc/$pid/environ" &&
        grep -Fzxq -- "HYPRLAND_INSTANCE_SIGNATURE=$HYPRLAND_INSTANCE_SIGNATURE" "$proc/$pid/environ"
}

# 0 = owned process, 1 = absent, 2 = unsafe/unknown process.
wallpaper_pid() {
    local pids rc=0
    pids="$(pgrep -u "$UID" -x hyprpaper)" || rc=$?
    [[ $rc == 1 ]] && return 1
    [[ $rc == 0 && "$pids" =~ ^[0-9]+$ ]] && live_session && wallpaper_matches "$pids" || {
        printf 'Unmanaged, multiple or other-session Hyprpaper processes; stop them yourself before changing wallpaper configuration.\n' >&2
        return 2
    }
    printf '%s\n' "$pids"
}

wallpaper_preflight() {
    local rc=0 daemon
    wallpaper_pid >/dev/null || rc=$?
    (( rc != 2 )) || return 1
    # Avoid competing wallpaper layers; never kill another backend.
    for daemon in swaybg swww-daemon awww-daemon wpaperd; do
        if pgrep -u "$UID" -x "$daemon" >/dev/null; then
            printf 'Competing wallpaper backend %s is running; stop it yourself before continuing.\n' "$daemon" >&2
            return 1
        fi
    done
}

# Call after native config installation/reload. Only restart if desktop config changed.
wallpaper_sync() {
    local previous="$1" pid rc=0 i result
    [[ -f "$wallpaper_config" || -f "$previous/rice-ubuntu-1-hyprpaper.conf" ]] || return 0
    pid="$(wallpaper_pid)" || rc=$?
    (( rc != 2 )) || return 1
    if [[ $rc == 0 ]]; then
        if [[ -f "$wallpaper_config" ]] && cmp -s "$wallpaper_config" "$previous/rice-ubuntu-1-hyprpaper.conf"; then
            return 0
        fi
        # The next process uses the new persistent fallback image on every output.
        wallpaper_matches "$pid" || return 1
        kill -TERM "$pid" || return 1
        for ((i=0; i<50; i++)); do
            if ! kill -0 "$pid" 2>/dev/null; then break; fi
            sleep 0.1
        done
        if kill -0 "$pid" 2>/dev/null; then
            printf 'Managed Hyprpaper did not exit.\n' >&2
            return 1
        fi
    fi
    [[ -f "$wallpaper_config" ]] || return 0
    live_session || return 0
    result="$(hyprctl dispatch exec "$wallpaper_launch" 2>/dev/null)" || return 1
    [[ "$result" == ok* ]] || return 1
    printf 'Hyprpaper startup requested; verify the wallpaper and runtime log.\n'
}
