# Current status — 2026-12-03

Milestone: owner reports manual locking works; Phase 03 attended glass/blur trial implemented, idle testing still outstanding. Phase 02 configuration verified, manual acceptance incomplete. Latest state is described here; use Git history for exact commit IDs.

| Work item | State | Evidence / next action |
|---|---|---|
| 00 Architecture and AI instructions | Implemented | Docs and agent rules added |
| 01 Ubuntu + Hyprland foundation | Accepted | User ran 0.53.3, DRM, eDP-1 1920x1200@165, explicit sync supported, original configerrors empty |
| 02 Dwindle, click focus, 125%, workspaces, shortcuts | Applied; configuration verified, manual acceptance pending | Owner ran check.sh at 7f15bc2: no configerrors, 165 Hz, 1.25 scale, dwindle, follow_mouse=0, 10 persistent workspaces; workspace 1 still named 1, others named correctly |
| 02 pt-BR keyboard | Applied; configuration verified, manual acceptance pending | br and empty/default variant observed; actual typing remains to test |
| Deployment scripts | Mock-tested; apply observed on laptop | Isolated Bash fixture: syntax, version refusal, diagnostic, unmanaged-file and symlink refusal, first apply/backup, repeat apply, error rollback, invalid rollback target, offline restore |
| 03 Lock/idle | Manual locking reported working; idle not tested | Owner confirmed lock works on the Phase 03 baseline, but wrong-password, privacy, recovery, suspend and lid results are not separately confirmed. Glass trial committed; test Super+Shift+L. |
| 04+ Visual customization | Undecided | See DESIGN.md and ROADMAP.md |

## Evidence and limitations
The first commit was inspected against Hyprland 0.53 documentation: Dwindle options, follow_mouse, workspace persistence/defaultName, keybind format. The exact existing local hyprland.conf has not been supplied; unbind case, active workspace names, effective overrides and keyboard mappings require testing on device. No actual compositor ran in the automated test environment. Package versions not reported by the owner are unknown. The active rendering GPU has not been confirmed. 125% scale was verified by owner on 7f15bc2. Owner checkout is ~/Workspace/rice-ubuntu-1; scripts are location-independent. Phase 02 manual shortcuts, typing, click focus and recovery tests are not yet confirmed.

## Next actions
1. Pull/apply from ~/Workspace/rice-ubuntu-1. Try Super+Shift+L on a non-sensitive workspace and check the native blur crossfade, rounded frosted glass sidebar, solid right pane and authentication. Super+L retains the immediate quick-lock baseline.
2. Confirm trial privacy and response time before considering promotion to the default manual shortcut; actual lock acquisition can take up to two seconds while Hyprlock gathers resources. No artificial delay or grace period is added. Exact sequential blur-radius and independent widget animations remain unsupported in 0.9.2.
3. Test the balanced idle policy in a foreground trial, including dim/restore, inhibitor, lock, DPMS, battery/AC, wake and lid behavior. No permanent autostart yet; do not leave this session unattended until accepted.
4. Finish Phase 02 manual checks, then record acceptance. Weather source/location and final palette/artwork remain undecided.

This change was reviewed against tagged Hyprlock v0.9.2 source (Background, Renderer, AsyncResourceGatherer and hyprlock.cpp). Added profile and deployment test assertions have not been executed in the target environment; actual rendering/authentication and idle tests are outstanding. No new dependencies or system-wide changes.
