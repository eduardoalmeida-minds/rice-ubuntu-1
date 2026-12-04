# Current status — 2026-12-03

Phase 03 widget refinement: owner likes the revised layout; weather/media/shortcut improvements committed, acceptance pending.

| Item | State | Evidence / next action |
|---|---|---|
| 00 Project architecture | Implemented | Agent rules and docs in repository |
| 01 Ubuntu/Hyprland foundation | Accepted | Hyprland 0.53.3, 1920x1200@165, DRM, explicit sync supported |
| 02 Window behavior | Configuration verified; manual acceptance pending | 7f15bc2 check.sh: scale 1.25, dwindle, follow_mouse=0, br, 10 persistent workspaces; workspace 1 label was still numeric |
| 03 Manual locking | Owner reported working before redesign | Previous visual trial manually launched: resources 7ms, session lock and PAM authentication logged; keyboard shortcut did not work and owner rejected appearance |
| 03 Revised lock design | Implemented; acceptance pending | Owner approved general widget layout; requested weather reposition and media card that persists while paused. Both animation modes look alike and Shift shortcut still fails on laptop. Physical L binding and longer native fade are attempted fixes; not verified. |
| 03 Idle policy | Configured; untested | Foreground only; no autostart; balanced dim/lock/DPMS/battery suspend |
| Weather | Placeholder, moved above profile | Provider and location undecided |
| Media | New rounded player card | Owner confirmed prior controls work with Firefox but disappeared on pause. Mock-tested Playing/Paused/Stopped, toggle, card and no remote art; real rendering pending |
| 04+ Visual identity | Pending | See DESIGN.md and ROADMAP.md |

## Evidence and remaining checks

The owner explicitly rejected third-party repositories/source-build workarounds for this locker. Retain Hyprlock 0.9.2 and Hypridle 0.1.7; one additional official Ubuntu dependency python3-pil renders the wallpaper. No package installation or actual laptop rendering was performed by the agent. The image renderer was tested locally using a synthetic fixture (geometry, rounded corner, sharp exterior, blur, deterministic output and missing-file fallback). The owner's actual wallpaper is not accessible to the agent. All 12 mocked deployment checks passed with the exact apply/common/rollback/check and test scripts, using a minimal configuration fixture with both bindings and lock template tokens (not the complete real configuration). They cover first apply, content-addressed wallpaper reuse, protected files, rejection, simulated config errors and rollback. Actual live deployment/Hyprlock/PAM/idle tests remain pending. Do not mark acceptance until confirmed by the owner.

## Next actions

1. Pull/apply, test weather placement and media card while playing, paused, resumed and stopped in Firefox. Compare normal and immediate lock, collect per-mode logs using check.sh. The physical-code shortcut change is unverified; native fades may still be visually indistinguishable. No exact sequential blur implemented.
2. Finish Phase 02 manual checks.
3. Test idle policy in foreground only after manual and fallback lock acceptance. Do not leave the unvalidated session unattended.
4. Choose weather source/location and global visual identity later.

The media helper was tested with fake MPRIS metadata and synthetic rendering; actual Firefox MPRIS, image reload, clickable overlays, artwork availability, and fade timing require device testing. No new package dependencies. Deployment tests were extended, not yet rerun against the full updated tree.
