# Troubleshooting

## Before reporting a problem
Run from the checkout inside Hyprland:
```bash
bash scripts/check.sh
```
Review output before sharing. Do not include VPN files, keys, tokens, personal logs or full environment dumps.

## Config rejected
The apply script attempts to restore the pre-apply files if reload validation fails. Read the error, run `hyprctl configerrors`, and report the output. Do not repeatedly apply an unchanged failing commit. If the original config already had errors, restoring it may still leave errors.

## Cannot open terminal / unusable desktop
Press Ctrl+Alt+F3, log in, then:
```bash
cd ~/rice-ubuntu-1
bash scripts/rollback.sh
```
This works without live Hyprland and restores files. Log out of Hyprland and log in again to load them. If necessary, return to Ubuntu via the GDM session selector. Save work before ending sessions; avoid forced reboots unless required.

## Earlier backup
List snapshot names:
```bash
ls "${XDG_STATE_HOME:-$HOME/.local/state}/rice-ubuntu-1/backups"
```
Pass the selected exact directory name to `bash scripts/rollback.sh SNAPSHOT_NAME`. Latest points to the most recent pre-apply snapshot, not necessarily the original config. A rollback takes a safety snapshot of the current state but does not move latest.

## Keyboard layout
Persistent setting lives in 20-input-layout.conf. For an immediate temporary switch:
```bash
hyprctl keyword input:kb_layout br
hyprctl keyword input:kb_variant ""
```
Check `hyprctl devices` and type ç, ã, á, /, ?, and AltGr characters. Device-specific overrides in the original config may need review. This project does not change GNOME or the console keyboard layout.

## Bind or workspace conflict
Inspect `hyprctl binds`, `hyprctl workspaces`, and relevant original config lines. Hyprland unbind matching is case-sensitive; do not clear all local bindings to fix one conflict. Existing workspace labels may require a fresh session. Do not commit a complete machine-specific config dump.

## Version mismatch
Apply intentionally refuses other compositor versions until compatibility is reviewed. Do not bypass this check or change graphics drivers as a first troubleshooting step.

## Phase 03

See SESSION_SECURITY.md. Stop the old foreground trial once with Ctrl+C. Future live deployment restarts the verified managed daemon; other processes are protected. Do not activate idle until manual lock/unlock is verified. The independent weather worker is configured; see WEATHER.md. Recovery examples assume the owner's actual checkout ~/Workspace/rice-ubuntu-1; use your checkout path.


## Lock wallpaper / native fades

Run apply after changing ~/Pictures/Wallpapers/pikachu_wallpaper.jpg. Missing/unreadable files produce a solid fallback; install Ubuntu python3-pil if preflight fails. The local state/assets directory contains generated immutable images used by rollback snapshots. Do not delete images referenced by active configs or backups. For shortcut failures, test `bash ~/.config/hypr/rice-ubuntu-1-session.sh lock` in a terminal and inspect `$XDG_RUNTIME_DIR/rice-ubuntu-1-lock.log` after a shortcut launch. Immediate fallback: `bash ~/.config/hypr/rice-ubuntu-1-session.sh quick-lock`. Native fading may briefly show the desktop snapshot; use quick lock when privacy is important.

### Lock shortcut still fails / fades look the same

Use `bash scripts/check.sh` after testing both. The new binding for Super+Shift+L uses code:46. If the quick-lock log is missing, inspect `hyprctl binds` and confirm the physical keycode/modifiers with Ubuntu-packaged wev if needed; do not remap the whole keyboard. If log exists, inspect the first mode/profile lines and errors. The immediate profile must disable animations, the manual profile must enable them; compare direct wrapper invocations. Native fades depend on screencopy resources and renderer timing, not a programmable staged blur. Avoid speculative driver changes.

If media card does not appear, check `playerctl -l` and `playerctl status` while playing/paused. No HTTP artwork fetching is performed. Unknown length hides the progress bar; the elapsed label is still shown.

### Weather unavailable

See WEATHER.md. Check the deployed helper's status, then force one refresh if needed. If offline, the last valid matching-city data remains usable until expiry. If the manual city changes, the old city's cache is deliberately hidden. Do not use automatic IP/location detection as a fallback. Check the worker after login or start it manually using the documented dispatcher command. Locking and unlocking are independent of this widget.

### Idle dimming fails with permission denied

The owner confirmed brightnessctl cannot write intel_backlight, but busctl logind SetBrightness works. Use the deployed brightness helper's dim/restore commands (SESSION_SECURITY.md), not sudo, chmod or group/driver changes. Check `pgrep -ax hypridle` and the foreground logs, and run scripts/check.sh for read-only backlight status. If restoring fails, the helper preserves its state for retry. An already-low level is deliberately unchanged. Stop the foreground trial before deployment; restore a dimmed display first. If the daemon is not running none of the idle rules fire.

### Hypridle background startup

Check `pgrep -ax hypridle`, `bash scripts/check.sh` and the runtime log in SESSION_SECURITY.md. If absent, use the documented dispatcher command or log in again. Do not run a second daemon. Multiple/foreign instances cause refusal, not broad process killing. An accepted dispatch is not a readiness check.

## Phase 05 wallpaper/palette

Check `apt-cache policy hyprpaper rofi` for required version candidates. Apply refuses competing/unmanaged wallpaper daemons; stop the identified process yourself rather than using indiscriminate kill commands. `bash scripts/check.sh` reports both manifests and runtime state. Inspect `$XDG_RUNTIME_DIR/rice-ubuntu-1-hyprpaper.log` if dispatch succeeds but artwork does not appear. Invalid selections abort before mutation. Roll back if activation fails; log out and back in if needed. Keep private immutable assets for older snapshots. See WALLPAPERS.md.

## Phase 08 Waybar

Install official Waybar/CAVA/fonts-font-awesome before applying. If a foreign bar is detected, identify it with pgrep -ax waybar and stop/disable its own startup yourself; do not indiscriminately kill. Check $XDG_RUNTIME_DIR/rice-ubuntu-1-waybar.log for module errors, invalid CSS or menu behavior. Waybar startup dispatch is not proof that a layer appeared. Native GTK menu behavior may vary, and upstream menu freeze fixes after 0.15.0 mean actual click acceptance is essential. If controls fail, inspect optional wpctl/nmcli/bluetoothctl/powerprofilesctl/GNOME settings availability. No unofficial replacement or automatic system changes. Roll back to the prior snapshot if necessary.

## Right quick-settings popup

If left click does not open, install official `python3-gi gir1.2-gtk-3.0 gir1.2-gtklayershell-0.1` and inspect `tail -n 80 "$XDG_RUNTIME_DIR/rice-ubuntu-1-waybar.log"`. The old native menu remains on right-click. To test directly within Hyprland: `python3 ~/.config/hypr/rice-ubuntu-1-quick-settings.py`; run again to toggle, or append `--close` to request dismissal. Do not kill arbitrary GTK/Python processes. Missing optional tools/services show unavailable or fail safely. Report actual geometry, animation, control or focus problems; use rollback if needed.
