#!/usr/bin/env bash
# Sourced by common.sh. Only manage the project's current-session daemon.
idle_launch="bash $config_dir/rice-ubuntu-1-session.sh idle-start"

idle_enabled() {
    [[ -f "$overlay" && -f "$config_dir/hypridle.conf" ]] &&
        grep -Fxq "exec-once = $idle_launch" "$overlay"
}

idle_matches() {
    local pid="$1" proc="${2:-/proc}"; local -a args=()
    [[ -n "${HYPRLAND_INSTANCE_SIGNATURE:-}" ]] || return 1
    mapfile -d '' -t args < "$proc/$pid/cmdline" || return 1
    [[ ${#args[@]} == 3 && "${args[0]##*/}" == hypridle && "${args[1]}" == -c && "${args[2]}" == "$config_dir/hypridle.conf" ]] || return 1
    grep -Fzxq -- 'RICE_MANAGED_HYPRIDLE=1' "$proc/$pid/environ" &&
        grep -Fzxq -- "HYPRLAND_INSTANCE_SIGNATURE=$HYPRLAND_INSTANCE_SIGNATURE" "$proc/$pid/environ"
}

start_idle_if_enabled() {
    idle_enabled || return 0
    live_session || return 0
    local result
    if ! result="$(hyprctl dispatch exec "$idle_launch" 2>/dev/null)" || [[ "$result" != ok* ]]; then
        printf 'Hypridle startup dispatch failed. Run the documented idle-start command or log in again.\n' >&2
        return 1
    fi
    printf 'Hypridle background startup requested; verify with scripts/check.sh.\n'
}

stop_idle_for_update() {
    local pids rc=0 i
    pids="$(pgrep -u "$UID" -x hypridle)" || rc=$?
    [[ $rc == 1 ]] && return 0
    [[ $rc == 0 ]] || die 'Could not inspect running Hypridle processes.'
    if [[ ! "$pids" =~ ^[0-9]+$ ]] || ! live_session || ! idle_enabled || ! idle_matches "$pids"; then
        die 'Unmanaged or other-session Hypridle is running. Stop the foreground trial with Ctrl+C, or stop the other session yourself, then retry.'
    fi
    # No broad pkill: only the verified managed daemon in this session.
    kill -TERM "$pids" || die 'Could not stop managed Hypridle.'
    for ((i=0; i<50; i++)); do
        if ! kill -0 "$pids" 2>/dev/null; then break; fi
        sleep 0.1
    done
    if kill -0 "$pids" 2>/dev/null; then die 'Managed Hypridle did not exit; no configuration changes applied.'; fi
    if ! python3 "$config_dir/rice-ubuntu-1-brightness.py" restore; then
        start_idle_if_enabled || true
        die 'Brightness restore failed; no configuration changes applied. Check the backlight and retry.'
    fi
}
