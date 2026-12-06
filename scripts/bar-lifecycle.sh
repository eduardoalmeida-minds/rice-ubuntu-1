#!/usr/bin/env bash
# Sourced by common.sh. No broad process killing.
bar_config="$config_dir/rice-ubuntu-1-waybar.jsonc"
bar_style="$config_dir/rice-ubuntu-1-waybar.css"
bar_launch="bash $config_dir/rice-ubuntu-1-session.sh bar-start"

bar_matches() {
    local pid="$1" proc="${2:-/proc}"; local -a args=()
    [[ -n "${HYPRLAND_INSTANCE_SIGNATURE:-}" ]] || return 1
    mapfile -d '' -t args < "$proc/$pid/cmdline" || return 1
    [[ ${#args[@]} == 5 && "${args[0]##*/}" == waybar &&
       "${args[1]}" == -c && "${args[2]}" == "$bar_config" &&
       "${args[3]}" == -s && "${args[4]}" == "$bar_style" ]] || return 1
    grep -Fzxq -- 'RICE_MANAGED_WAYBAR=1' "$proc/$pid/environ" &&
        grep -Fzxq -- "HYPRLAND_INSTANCE_SIGNATURE=$HYPRLAND_INSTANCE_SIGNATURE" "$proc/$pid/environ"
}

# 0 owned, 1 absent, 2 foreign/multiple/unverifiable.
bar_pid() {
    local pids rc=0
    pids="$(pgrep -u "$UID" -x waybar)" || rc=$?
    [[ $rc == 1 ]] && return 1
    [[ $rc == 0 && "$pids" =~ ^[0-9]+$ ]] && live_session && bar_matches "$pids" || {
        printf 'Unmanaged, multiple or other-session Waybar processes; stop the identified process yourself before updating.\n' >&2
        return 2
    }
    printf '%s\n' "$pids"
}

bar_preflight() {
    local rc=0
    bar_pid >/dev/null || rc=$?
    (( rc != 2 )) || return 1
    local daemon
    for daemon in swaybar polybar ironbar; do
        if pgrep -u "$UID" -x "$daemon" >/dev/null; then
            printf 'Competing bar %s is running; stop it yourself before continuing.\n' "$daemon" >&2
            return 1
        fi
    done
}

# Close the per-session D-Bus application, not arbitrary Python/GTK processes.
bar_close_popup() {
    local popup="$config_dir/rice-ubuntu-1-quick-settings.py"
    if [[ -f "$popup" ]] && live_session; then
        timeout 3s python3 "$popup" --close || printf 'Quick settings close was not confirmed.\n' >&2
    fi
}

bar_sync() {
    local previous="$1" pid rc=0 i file same=true result
    [[ -f "$bar_config" || -f "$previous/rice-ubuntu-1-waybar.jsonc" ]] || return 0
    pid="$(bar_pid)" || rc=$?
    (( rc != 2 )) || return 1
    if [[ $rc == 0 ]]; then
        for file in "${bar_files[@]}" rice-ubuntu-1-bar.py rice-ubuntu-1-quick-settings.py; do
            if [[ ! -e "$config_dir/$file" && ! -e "$previous/$file" ]]; then continue; fi
            cmp -s "$config_dir/$file" "$previous/$file" || same=false
        done
        if [[ -f "$bar_config" && "$same" == true ]]; then
            return 0
        fi
        bar_matches "$pid" || return 1
        kill -TERM "$pid" || return 1
        for ((i=0; i<50; i++)); do
            if ! kill -0 "$pid" 2>/dev/null; then break; fi
            sleep 0.1
        done
        if kill -0 "$pid" 2>/dev/null; then
            printf 'Managed Waybar did not exit.\n' >&2
            return 1
        fi
    fi
    [[ -f "$bar_config" ]] || return 0
    live_session || return 0
    result="$(hyprctl dispatch exec "$bar_launch" 2>/dev/null)" || return 1
    [[ "$result" == ok* ]] || return 1
    printf 'Waybar startup requested; verify the bar and runtime log.\n'
}
