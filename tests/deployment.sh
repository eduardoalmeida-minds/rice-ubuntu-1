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
bash "$apply"
first="$(cat "$state/latest")"
cmp "$tmp/original" "$state/backups/$first/hyprland.conf"
grep -Fqx "source = $overlay" "$main"
grep -Eq '^[[:space:]]*kb_layout = br$' "$overlay"
cp "$main" "$tmp/managed-main"
cp "$overlay" "$tmp/managed-overlay"
pass 'first apply and backup'
bash "$apply"
cmp "$tmp/managed-main" "$main"
cmp "$tmp/managed-overlay" "$overlay"
[[ "$(grep -Fc '# rice-ubuntu-1: managed source' "$main")" == 1 ]]
pass 'repeat apply is idempotent for config files'
printf '\n# MOCK_INVALID\n' > "$tmp/repo/config/hypr/conf/99-test.conf"
reject bash "$apply"
cmp "$tmp/managed-main" "$main"
cmp "$tmp/managed-overlay" "$overlay"
rm "$tmp/repo/config/hypr/conf/99-test.conf"
pass 'failed reload validation restores previous config'
reject bash "$rollback" '../invalid'
pass 'invalid rollback target rejected'
env -u HYPRLAND_INSTANCE_SIGNATURE bash "$rollback" "$first"
cmp "$tmp/original" "$main"
[[ ! -e "$overlay" ]]
pass 'offline rollback restores original config'
printf '\nAll deployment tests passed.\n'
