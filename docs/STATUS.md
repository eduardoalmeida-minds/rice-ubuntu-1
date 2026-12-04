# Current status — 2026-12-03

Milestone: Phase 03 requirements recorded; Phase 02 runtime configuration validated, manual acceptance incomplete. Latest state is described here; use Git history for exact commit IDs.

| Work item | State | Evidence / next action |
|---|---|---|
| 00 Architecture and AI instructions | Implemented | Docs and agent rules added |
| 01 Ubuntu + Hyprland foundation | Accepted | User ran 0.53.3, DRM, eDP-1 1920x1200@165, explicit sync supported, original configerrors empty |
| 02 Dwindle, click focus, 125%, workspaces, shortcuts | Applied; configuration verified, manual acceptance pending | Owner ran check.sh at 7f15bc2: no configerrors, 165 Hz, 1.25 scale, dwindle, follow_mouse=0, 10 persistent workspaces; workspace 1 still named 1, others named correctly |
| 02 pt-BR keyboard | Applied; configuration verified, manual acceptance pending | br and empty/default variant observed; actual typing remains to test |
| Deployment scripts | Mock-tested; apply observed on laptop | Isolated Bash fixture: syntax, version refusal, diagnostic, unmanaged-file and symlink refusal, first apply/backup, repeat apply, error rollback, invalid rollback target, offline restore |
| 03 Lock/idle | Decisions approved; implementation pending | Hyprlock + Hypridle, balanced policy; split layout and animation goal documented; confirm packages and implement safe deployment |
| 04+ Visual customization | Undecided | See DESIGN.md and ROADMAP.md |

## Evidence and limitations
The first commit was inspected against Hyprland 0.53 documentation: Dwindle options, follow_mouse, workspace persistence/defaultName, keybind format. The exact existing local hyprland.conf has not been supplied; unbind case, active workspace names, effective overrides and keyboard mappings require testing on device. No actual compositor ran in the automated test environment. Package versions not reported by the owner are unknown. The active rendering GPU has not been confirmed. 125% scale was verified by owner on 7f15bc2. Owner checkout is ~/Workspace/rice-ubuntu-1; scripts are location-independent. Phase 02 manual shortcuts, typing, click focus and recovery tests are not yet confirmed.

## Next actions
1. Owner requested starting Phase 03 while Phase 02 manual acceptance remains outstanding; keep pending tests in TESTING.md.
2. Confirm apt-cache policy hyprlock hypridle brightnessctl. Verify package versions and existing lid/sleep behavior.
3. Implement secure initial locker, idle policy and explicit dependency checks; extend backup/rollback coverage and tests before deploying new files. Test manual lock and PAM unlock before enabling idle/suspend; validate resume and lid handling.
4. Implement split design, clock, selected weather integration and static artwork after resolving visual/data choices. Record exact animation limits and investigate advanced version separately.
5. Choose visual identity, then proceed through remaining phases after acceptance.

This commit records decisions only; no locker/idle configuration or packages have been deployed. Do not leave the session unattended until locking is tested.
