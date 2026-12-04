# Current status — 2026-12-03

Milestone: Phase 03 native manual locker and idle trial committed; Phase 02 runtime configuration validated, manual acceptance incomplete. Latest state is described here; use Git history for exact commit IDs.

| Work item | State | Evidence / next action |
|---|---|---|
| 00 Architecture and AI instructions | Implemented | Docs and agent rules added |
| 01 Ubuntu + Hyprland foundation | Accepted | User ran 0.53.3, DRM, eDP-1 1920x1200@165, explicit sync supported, original configerrors empty |
| 02 Dwindle, click focus, 125%, workspaces, shortcuts | Applied; configuration verified, manual acceptance pending | Owner ran check.sh at 7f15bc2: no configerrors, 165 Hz, 1.25 scale, dwindle, follow_mouse=0, 10 persistent workspaces; workspace 1 still named 1, others named correctly |
| 02 pt-BR keyboard | Applied; configuration verified, manual acceptance pending | br and empty/default variant observed; actual typing remains to test |
| Deployment scripts | Mock-tested; apply observed on laptop | Isolated Bash fixture: syntax, version refusal, diagnostic, unmanaged-file and symlink refusal, first apply/backup, repeat apply, error rollback, invalid rollback target, offline restore |
| 03 Lock/idle | Initial implementation committed; acceptance pending | Native manual lock, split solid-background UI and balanced foreground idle trial; packages available but not installed in supplied apt output |
| 04+ Visual customization | Undecided | See DESIGN.md and ROADMAP.md |

## Evidence and limitations
The first commit was inspected against Hyprland 0.53 documentation: Dwindle options, follow_mouse, workspace persistence/defaultName, keybind format. The exact existing local hyprland.conf has not been supplied; unbind case, active workspace names, effective overrides and keyboard mappings require testing on device. No actual compositor ran in the automated test environment. Package versions not reported by the owner are unknown. The active rendering GPU has not been confirmed. 125% scale was verified by owner on 7f15bc2. Owner checkout is ~/Workspace/rice-ubuntu-1; scripts are location-independent. Phase 02 manual shortcuts, typing, click focus and recovery tests are not yet confirmed.

## Next actions
1. Install explicit prerequisites, pull and apply from ~/Workspace/rice-ubuntu-1. Check the actual lock screen and PAM unlock before running hypridle.
2. Test balanced idle policy in a foreground trial, including inhibitor, brightness, wake and lid behavior. Do not leave the machine unattended until accepted. No permanent autostart yet.
3. Resolve Phase 02 outstanding manual acceptance and record results. Verify Phase 03 on-device tests; then enable idle autostart in a separate approved change.
4. Choose weather provider and location, optional local profile photo, and eventually palette/artwork. Exact staged blur transitions and animated artwork remain future research.

The user confirmed Ubuntu candidates hyprlock 0.9.2-1build4, hypridle 0.1.7-2, brightnessctl 0.5.1-3.1build1; none were installed at the time. Playerctl is an additional explicit dependency. Extended mock test cases are committed but execution is not verified in this change; actual PAM, lock rendering, idle, suspend and lid tests are required.
