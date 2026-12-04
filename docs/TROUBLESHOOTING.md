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

See SESSION_SECURITY.md. Stop foreground hypridle with Ctrl+C before applying or rolling back. Do not activate idle until manual lock/unlock is verified. No weather network service is configured yet. Recovery examples assume the owner's actual checkout ~/Workspace/rice-ubuntu-1; use your checkout path.
