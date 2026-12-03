# Current status — 2026-12-03

Milestone: project foundation and Phase 02 behavior validation. Latest state is described here; use Git history for exact commit IDs.

| Work item | State | Evidence / next action |
|---|---|---|
| 00 Architecture and AI instructions | Implemented | Docs and agent rules added |
| 01 Ubuntu + Hyprland foundation | Accepted | User ran 0.53.3, DRM, eDP-1 1920x1200@165, explicit sync supported, original configerrors empty |
| 02 Dwindle, click focus, 125%, workspaces, shortcuts | Committed; acceptance pending | Initial customization commit 32a582a; apply and run manual tests |
| 02 pt-BR keyboard | Implemented; acceptance pending | br with default variant (ABNT2); verify actual keys |
| Deployment scripts | Mock-tested; laptop pending | Isolated Bash fixture: syntax, version refusal, diagnostic, unmanaged-file and symlink refusal, first apply/backup, repeat apply, error rollback, invalid rollback target, offline restore |
| 03 Lock/idle | Not implemented | Next priority after behavior validation; do not leave session unattended |
| 04+ Visual customization | Undecided | See DESIGN.md and ROADMAP.md |

## Evidence and limitations
The first commit was inspected against Hyprland 0.53 documentation: Dwindle options, follow_mouse, workspace persistence/defaultName, keybind format. The exact existing local hyprland.conf has not been supplied; unbind case, active workspace names, effective overrides and keyboard mappings require testing on device. No actual compositor ran in the automated test environment. Package versions not reported by the owner are unknown. The active rendering GPU has not been confirmed. Original 150% scale was observed before the initial managed config; 125% is approved but not verified after deployment.

## Next actions
1. Owner pulls latest main and runs scripts/apply.sh from Hyprland.
2. Run scripts/check.sh; test Phase 02 behavior and type Brazilian special characters.
3. Resolve actual configuration errors or shortcut conflicts if found; record evidence here. Do not mark Phase 02 accepted until user confirms.
4. Choose and configure lock screen/idle handling before unattended use.
5. Choose visual identity, then proceed through remaining phases.

No aesthetic choices or new packages were added in this milestone.
