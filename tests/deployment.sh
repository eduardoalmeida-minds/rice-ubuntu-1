#!/usr/bin/env bash
# Integration tests with a fake hyprctl. Never touch the real user config.
set -euo pipefail
[[ $EUID -ne 0 ]] || { echo 'Run tests as a normal user, not root.' >&2; exit 1; }
repo="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
mkdir -p "$tmp/repo" "$tmp/bin" "$tmp/home" "$tmp/config/hypr" "$tmp/state"
cp -R "$repo/scripts" "$repo/config" "$tmp/repo/"
export HOME="$tmp/home" XDG_CONFIG_HOME="$tmp/config" XDG_STATE_HOME="$tmp/state"
export HYPRLAND_INSTANCE_SIGNATURE=mock PATH="$tmp/bin:$PATH"
main="$XDG_CONFIG_HOME/hypr/hyprland.conf"
overlay="$XDG_CONFIG_HOME/hypr/rice-ubuntu-1.conf"
state="$XDG_STATE_HOME/rice-ubuntu-1"
apply="$tmp/repo/scripts/apply.sh"
rollback="$tmp/repo/scripts/rollback.sh"
cat > "$tmp/bin/hyprctl" <<'MOCK'
#!/usr/bin/env bash
case "$1" in
    version) echo "Hyprland ${MOCK_VERSION:-0.53.3}" ;;
    monitors) echo 'Mock monitor' ;;
    reload) echo ok ;;
    configerrors)
        if grep -q 'MOCK_INVALID' "$XDG_CONFIG_HOME/hypr/rice-ubuntu-1.conf" 2>/dev/null; then echo 'Mock configuration error'; fi
        ;;
    *) echo 'Mock query' ;;
esac
MOCK
chmod +x "$tmp/bin/hyprctl"
# Mock dependency version checks; do not invoke any real locker, brightness or media command.
printf '#!/bin/bash\necho Hyprlock version v0.9.2\n' > "$tmp/bin/hyprlock"
printf '#!/bin/bash\necho hypridle v0.1.7\n' > "$tmp/bin/hypridle"
printf '#!/bin/bash\nexit 0\n' > "$tmp/bin/brightnessctl"
printf '#!/bin/bash\nexit 1\n' > "$tmp/bin/playerctl"
chmod +x "$tmp/bin/"{hyprlock,hypridle,brightnessctl,playerctl}
session_files=(rice-ubuntu-1-lock.conf rice-ubuntu-1-lock-visual.conf hypridle.conf rice-ubuntu-1-session.sh rice-ubuntu-1-widgets.sh)
printf '# Original\ninput {\n    sensitivity = 0.1\n}\n' > "$main"
cp "$main" "$tmp/original"
pass() { printf 'PASS: %s\n' "$*"; }
reject() { if "$@" > "$tmp/rejected.log" 2>&1; then echo "Unexpected success: $*" >&2; exit 1; fi; }
for script in "$tmp/repo/scripts/"*.sh; do bash -n "$script"; done
pass 'shell syntax'
MOCK_VERSION=0.54.0 reject bash "$apply"
cmp "$main" "$tmp/original"
[[ ! -e "$overlay" ]]
pass 'unsupported version rejected'
bash "$tmp/repo/scripts/check.sh" > "$tmp/check.log"
[[ ! -e "$overlay" ]]
cmp "$main" "$tmp/original"
pass 'diagnostic does not modify config'
printf 'unmanaged\n' > "$overlay"
reject bash "$apply"
grep -qx unmanaged "$overlay"
rm "$overlay"
pass 'unmanaged overlay protected'
ln -s "$tmp/original" "$overlay"
reject bash "$apply"
[[ -L "$overlay" ]]
rm "$overlay"
pass 'symlink protected'
printf 'personal idle config\n' > "$XDG_CONFIG_HOME/hypr/hypridle.conf"
reject bash "$apply"
grep -qx 'personal idle config' "$XDG_CONFIG_HOME/hypr/hypridle.conf"
rm "$XDG_CONFIG_HOME/hypr/hypridle.conf"
pass 'unmanaged idle configuration protected'
bash "$apply"
first="$(cat "$state/latest")"
cmp "$tmp/original" "$state/backups/$first/hyprland.conf"
grep -Fqx "source = $overlay" "$main"
grep -Eq '^[[:space:]]*kb_layout = br$' "$overlay"
cp "$main" "$tmp/managed-main"
cp "$overlay" "$tmp/managed-overlay"
for f in "${session_files[@]}"; do
    [[ -f "$XDG_CONFIG_HOME/hypr/$f" ]]
    cp "$XDG_CONFIG_HOME/hypr/$f" "$tmp/$f"
    [[ "$f" != *.sh ]] || bash -n "$XDG_CONFIG_HOME/hypr/$f"
done
! grep -q '@CONFIG_DIR@' "$overlay"
grep -Fq 'bind = SUPER, L, exec,' "$overlay"
grep -Fq 'bind = SUPER SHIFT, L, exec,' "$overlay"
quick="$XDG_CONFIG_HOME/hypr/rice-ubuntu-1-lock.conf"
visual="$XDG_CONFIG_HOME/hypr/rice-ubuntu-1-lock-visual.conf"
grep -Eq '^[[:space:]]*path = screenshot
pass 'first apply, session templates and backup'
bash "$apply"
cmp "$tmp/managed-main" "$main"
cmp "$tmp/managed-overlay" "$overlay"
[[ "$(grep -Fc '# rice-ubuntu-1: managed source' "$main")" == 1 ]]
for f in "${session_files[@]}"; do cmp "$XDG_CONFIG_HOME/hypr/$f" "$tmp/$f"; done
pass 'repeat apply is idempotent for config files'
printf '\n# MOCK_INVALID\n' > "$tmp/repo/config/hypr/conf/99-test.conf"
reject bash "$apply"
cmp "$tmp/managed-main" "$main"
cmp "$tmp/managed-overlay" "$overlay"
rm "$tmp/repo/config/hypr/conf/99-test.conf"
for f in "${session_files[@]}"; do cmp "$XDG_CONFIG_HOME/hypr/$f" "$tmp/$f"; done
pass 'failed reload validation restores previous config'
reject bash "$rollback" '../invalid'
pass 'invalid rollback target rejected'
env -u HYPRLAND_INSTANCE_SIGNATURE bash "$rollback" "$first"
cmp "$tmp/original" "$main"
[[ ! -e "$overlay" ]]
for f in "${session_files[@]}"; do [[ ! -e "$XDG_CONFIG_HOME/hypr/$f" ]]; done
pass 'offline rollback restores original config and removes managed session files'
printf '\nAll deployment tests passed.\n'
 "$visual"
! grep -Eq '^[[:space:]]*path = screenshot
pass 'first apply, session templates and backup'
bash "$apply"
cmp "$tmp/managed-main" "$main"
cmp "$tmp/managed-overlay" "$overlay"
[[ "$(grep -Fc '# rice-ubuntu-1: managed source' "$main")" == 1 ]]
for f in "${session_files[@]}"; do cmp "$XDG_CONFIG_HOME/hypr/$f" "$tmp/$f"; done
pass 'repeat apply is idempotent for config files'
printf '\n# MOCK_INVALID\n' > "$tmp/repo/config/hypr/conf/99-test.conf"
reject bash "$apply"
cmp "$tmp/managed-main" "$main"
cmp "$tmp/managed-overlay" "$overlay"
rm "$tmp/repo/config/hypr/conf/99-test.conf"
for f in "${session_files[@]}"; do cmp "$XDG_CONFIG_HOME/hypr/$f" "$tmp/$f"; done
pass 'failed reload validation restores previous config'
reject bash "$rollback" '../invalid'
pass 'invalid rollback target rejected'
env -u HYPRLAND_INSTANCE_SIGNATURE bash "$rollback" "$first"
cmp "$tmp/original" "$main"
[[ ! -e "$overlay" ]]
for f in "${session_files[@]}"; do [[ ! -e "$XDG_CONFIG_HOME/hypr/$f" ]]; done
pass 'offline rollback restores original config and removes managed session files'
printf '\nAll deployment tests passed.\n'
 "$quick"
grep -Eq '^[[:space:]]*immediate_render = false
pass 'first apply, session templates and backup'
bash "$apply"
cmp "$tmp/managed-main" "$main"
cmp "$tmp/managed-overlay" "$overlay"
[[ "$(grep -Fc '# rice-ubuntu-1: managed source' "$main")" == 1 ]]
for f in "${session_files[@]}"; do cmp "$XDG_CONFIG_HOME/hypr/$f" "$tmp/$f"; done
pass 'repeat apply is idempotent for config files'
printf '\n# MOCK_INVALID\n' > "$tmp/repo/config/hypr/conf/99-test.conf"
reject bash "$apply"
cmp "$tmp/managed-main" "$main"
cmp "$tmp/managed-overlay" "$overlay"
rm "$tmp/repo/config/hypr/conf/99-test.conf"
for f in "${session_files[@]}"; do cmp "$XDG_CONFIG_HOME/hypr/$f" "$tmp/$f"; done
pass 'failed reload validation restores previous config'
reject bash "$rollback" '../invalid'
pass 'invalid rollback target rejected'
env -u HYPRLAND_INSTANCE_SIGNATURE bash "$rollback" "$first"
cmp "$tmp/original" "$main"
[[ ! -e "$overlay" ]]
for f in "${session_files[@]}"; do [[ ! -e "$XDG_CONFIG_HOME/hypr/$f" ]]; done
pass 'offline rollback restores original config and removes managed session files'
printf '\nAll deployment tests passed.\n'
 "$visual"
grep -Eq '^[[:space:]]*immediate_render = true
pass 'first apply, session templates and backup'
bash "$apply"
cmp "$tmp/managed-main" "$main"
cmp "$tmp/managed-overlay" "$overlay"
[[ "$(grep -Fc '# rice-ubuntu-1: managed source' "$main")" == 1 ]]
for f in "${session_files[@]}"; do cmp "$XDG_CONFIG_HOME/hypr/$f" "$tmp/$f"; done
pass 'repeat apply is idempotent for config files'
printf '\n# MOCK_INVALID\n' > "$tmp/repo/config/hypr/conf/99-test.conf"
reject bash "$apply"
cmp "$tmp/managed-main" "$main"
cmp "$tmp/managed-overlay" "$overlay"
rm "$tmp/repo/config/hypr/conf/99-test.conf"
for f in "${session_files[@]}"; do cmp "$XDG_CONFIG_HOME/hypr/$f" "$tmp/$f"; done
pass 'failed reload validation restores previous config'
reject bash "$rollback" '../invalid'
pass 'invalid rollback target rejected'
env -u HYPRLAND_INSTANCE_SIGNATURE bash "$rollback" "$first"
cmp "$tmp/original" "$main"
[[ ! -e "$overlay" ]]
for f in "${session_files[@]}"; do [[ ! -e "$XDG_CONFIG_HOME/hypr/$f" ]]; done
pass 'offline rollback restores original config and removes managed session files'
printf '\nAll deployment tests passed.\n'
 "$quick"
grep -Eq '^[[:space:]]*blur_passes = 4
pass 'first apply, session templates and backup'
bash "$apply"
cmp "$tmp/managed-main" "$main"
cmp "$tmp/managed-overlay" "$overlay"
[[ "$(grep -Fc '# rice-ubuntu-1: managed source' "$main")" == 1 ]]
for f in "${session_files[@]}"; do cmp "$XDG_CONFIG_HOME/hypr/$f" "$tmp/$f"; done
pass 'repeat apply is idempotent for config files'
printf '\n# MOCK_INVALID\n' > "$tmp/repo/config/hypr/conf/99-test.conf"
reject bash "$apply"
cmp "$tmp/managed-main" "$main"
cmp "$tmp/managed-overlay" "$overlay"
rm "$tmp/repo/config/hypr/conf/99-test.conf"
for f in "${session_files[@]}"; do cmp "$XDG_CONFIG_HOME/hypr/$f" "$tmp/$f"; done
pass 'failed reload validation restores previous config'
reject bash "$rollback" '../invalid'
pass 'invalid rollback target rejected'
env -u HYPRLAND_INSTANCE_SIGNATURE bash "$rollback" "$first"
cmp "$tmp/original" "$main"
[[ ! -e "$overlay" ]]
for f in "${session_files[@]}"; do [[ ! -e "$XDG_CONFIG_HOME/hypr/$f" ]]; done
pass 'offline rollback restores original config and removes managed session files'
printf '\nAll deployment tests passed.\n'
 "$visual"
grep -Eq '^[[:space:]]*size = 69%, 100%
pass 'first apply, session templates and backup'
bash "$apply"
cmp "$tmp/managed-main" "$main"
cmp "$tmp/managed-overlay" "$overlay"
[[ "$(grep -Fc '# rice-ubuntu-1: managed source' "$main")" == 1 ]]
for f in "${session_files[@]}"; do cmp "$XDG_CONFIG_HOME/hypr/$f" "$tmp/$f"; done
pass 'repeat apply is idempotent for config files'
printf '\n# MOCK_INVALID\n' > "$tmp/repo/config/hypr/conf/99-test.conf"
reject bash "$apply"
cmp "$tmp/managed-main" "$main"
cmp "$tmp/managed-overlay" "$overlay"
rm "$tmp/repo/config/hypr/conf/99-test.conf"
for f in "${session_files[@]}"; do cmp "$XDG_CONFIG_HOME/hypr/$f" "$tmp/$f"; done
pass 'failed reload validation restores previous config'
reject bash "$rollback" '../invalid'
pass 'invalid rollback target rejected'
env -u HYPRLAND_INSTANCE_SIGNATURE bash "$rollback" "$first"
cmp "$tmp/original" "$main"
[[ ! -e "$overlay" ]]
for f in "${session_files[@]}"; do [[ ! -e "$XDG_CONFIG_HOME/hypr/$f" ]]; done
pass 'offline rollback restores original config and removes managed session files'
printf '\nAll deployment tests passed.\n'
 "$visual"
for f in "${session_files[@]}"; do
    if grep -Eq '@[A-Z_]+@' "$XDG_CONFIG_HOME/hypr/$f"; then echo "Unresolved token: $f" >&2; exit 1; fi
done
pass 'quick and visual profiles have distinct backgrounds and timing'
pass 'first apply, session templates and backup'
bash "$apply"
cmp "$tmp/managed-main" "$main"
cmp "$tmp/managed-overlay" "$overlay"
[[ "$(grep -Fc '# rice-ubuntu-1: managed source' "$main")" == 1 ]]
for f in "${session_files[@]}"; do cmp "$XDG_CONFIG_HOME/hypr/$f" "$tmp/$f"; done
pass 'repeat apply is idempotent for config files'
printf '\n# MOCK_INVALID\n' > "$tmp/repo/config/hypr/conf/99-test.conf"
reject bash "$apply"
cmp "$tmp/managed-main" "$main"
cmp "$tmp/managed-overlay" "$overlay"
rm "$tmp/repo/config/hypr/conf/99-test.conf"
for f in "${session_files[@]}"; do cmp "$XDG_CONFIG_HOME/hypr/$f" "$tmp/$f"; done
pass 'failed reload validation restores previous config'
reject bash "$rollback" '../invalid'
pass 'invalid rollback target rejected'
env -u HYPRLAND_INSTANCE_SIGNATURE bash "$rollback" "$first"
cmp "$tmp/original" "$main"
[[ ! -e "$overlay" ]]
for f in "${session_files[@]}"; do [[ ! -e "$XDG_CONFIG_HOME/hypr/$f" ]]; done
pass 'offline rollback restores original config and removes managed session files'
printf '\nAll deployment tests passed.\n'
