# Current status — 2026-12-03

Phase 03 revised lock screen committed; owner acceptance pending.

| Item | State | Evidence / next action |
|---|---|---|
| 00 Project architecture | Implemented | Agent rules and docs in repository |
| 01 Ubuntu/Hyprland foundation | Accepted | Hyprland 0.53.3, 1920x1200@165, DRM, explicit sync supported |
| 02 Window behavior | Configuration verified; manual acceptance pending | 7f15bc2 check.sh: scale 1.25, dwindle, follow_mouse=0, br, 10 persistent workspaces; workspace 1 label was still numeric |
| 03 Manual locking | Owner reported working before redesign | Previous visual trial manually launched: resources 7ms, session lock and PAM authentication logged; keyboard shortcut did not work and owner rejected appearance |
| 03 Revised lock design | Implemented; acceptance pending | Inset reference geometry, local Pikachu wallpaper and localized blur; native manual crossfade and immediate fallback. Exact ordered desktop blur unavailable |
| 03 Idle policy | Configured; untested | Foreground only; no autostart; balanced dim/lock/DPMS/battery suspend |
| Weather | Placeholder | Provider and location undecided |
| 04+ Visual identity | Pending | See DESIGN.md and ROADMAP.md |

## Evidence and remaining checks

The owner explicitly rejected third-party repositories/source-build workarounds for this locker. Retain Hyprlock 0.9.2 and Hypridle 0.1.7; one additional official Ubuntu dependency python3-pil renders the wallpaper. No package installation or actual laptop rendering was performed by the agent. The image renderer was tested locally using a synthetic fixture (geometry, rounded corner, sharp exterior, blur, deterministic output and missing-file fallback). The owner's actual wallpaper is not accessible to the agent. All 12 mocked deployment checks passed with the exact apply/common/rollback/check and test scripts, using a minimal configuration fixture with both bindings and lock template tokens (not the complete real configuration). They cover first apply, content-addressed wallpaper reuse, protected files, rejection, simulated config errors and rollback. Actual live deployment/Hyprlock/PAM/idle tests remain pending. Do not mark acceptance until confirmed by the owner.

## Next actions

1. Install python3-pil through APT, pull/apply, and try the normal Super+L animated locker and immediate fallback. Test the visual proportions, actual wallpaper, native transitions and wrong/correct password.
2. Finish Phase 02 outstanding manual tests.
3. Test idle policy in a foreground terminal after manual locking is confirmed. Validate wake/lid/AC/battery/inhibitor behavior before enabling autostart. Do not leave an unvalidated session unattended.
4. Choose weather provider/location and later global visual identity. Exact staged animation remains deferred unless a supported native option becomes available.
