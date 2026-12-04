# Current status — 2026-12-04

Phase 03 foreground idle trial: owner confirms automatic lock, display off and suspension work. Dimming failed due to permissions; native logind calls worked on the laptop. Brightness callback fix committed; device retest and autostart pending.

| Item | State | Evidence / next action |
|---|---|---|
| 00 Project architecture | Implemented | Agent rules and docs in repository |
| 01 Ubuntu/Hyprland foundation | Accepted | Hyprland 0.53.3, 1920x1200@165, DRM, explicit sync supported |
| 02 Window behavior | Configuration verified; manual acceptance pending | 996bb32 check.sh: scale 1.25, dwindle, follow_mouse=0, br, all 10 persistent workspace names correct including Status; configerrors empty |
| 03 Manual locking | Owner reports working; native fade confirmed | Owner's 996bb32 report confirms fade works; diagnostics show Starting fade in and onLockLocked called. Alternate quick-lock shortcut has no new acceptance result |
| 03 Revised lock design | Implemented; acceptance pending | Owner's photo confirms wallpaper, inset module and weather above avatar. Requested less blur and shorter fades; 24px blur and 900/700ms fade now implemented, device retest pending |
| 03 Idle policy | Partial device acceptance; dimming correction pending retest | Owner confirms idle lock, display off and suspension. Direct brightnessctl write denied; logind SetBrightness 1920/19200 worked. No autostart yet; dim/restore, AC/battery distinction, media inhibitor, wake authentication and lid checks need confirmation |
| Weather | Owner reports it appears to work; label refinement pending retest | Miami, Florida; Open-Meteo, cached temperature/icon/conditions; city-only label requested and implemented |
| Battery | Dynamic icon implemented | Proportional fill, status colors and centered text, mock-tested; live appearance pending |
| Media | New rounded player card | Owner reports improved card; photo shows cover art and right-shifted buttons. Positions corrected for native viewport, playback behavior preserved; test on device |
| 04+ Visual identity | Pending | See DESIGN.md and ROADMAP.md |

## Evidence and remaining checks

The owner explicitly rejected third-party repositories/source-build workarounds for this locker. Retain Hyprlock 0.9.2 and Hypridle 0.1.7; one additional official Ubuntu dependency python3-pil renders the wallpaper. No package installation or actual laptop rendering was performed by the agent. The image renderer was tested locally using a synthetic fixture (geometry, rounded corner, sharp exterior, blur, deterministic output and missing-file fallback). The owner's actual wallpaper is not accessible to the agent. All 12 mocked deployment checks passed with the exact apply/common/rollback/check and test scripts, using a minimal configuration fixture with both bindings and lock template tokens (not the complete real configuration). They cover first apply, content-addressed wallpaper reuse, protected files, rejection, simulated config errors and rollback. Actual live deployment/Hyprlock/PAM/idle tests remain pending. Do not mark acceptance until confirmed by the owner.

## Next actions

1. Pull/apply and test the aligned media buttons, battery indicator while charging/discharging, lighter blur and shorter manual fades. Confirm play/pause/resume and next/previous where Firefox supports them. Check quick-lock separately; no new success reported. No exact sequential blur implemented.
2. Finish Phase 02 manual checks; all 10 workspace names and core config values now confirmed.
3. Stop foreground Hypridle (Ctrl+C), pull/apply, test the new helper directly and restart Hypridle. Verify 120s dim and activity restore. Confirm wake authentication, lid, inhibitors and AC no-suspend behavior where not already explicitly tested before enabling autostart. Do not leave an unvalidated session unattended.
4. Verify the city-only weather label after apply; owner reports initial weather works. Offline/stale/worker lifecycle checks remain pending. Then choose global visual identity.

The media and battery Python tests passed locally (fake MPRIS, temporary sysfs fixture, percentage/color rendering, cached state updates). The background renderer fixture passed with blur radius 24. Button offsets were calculated against the 1920px framebuffer and checked numerically, but actual Hyprlock rendering and clicks need laptop acceptance. The expanded deployment assertions are committed; the full updated suite has not been rerun. No new package dependencies or authentication/idle changes.

Weather-specific offline tests passed for location, request parameters, WMO mapping, freshness, stale/expiry, failure preservation, throttling and malformed data. No real network call or Hyprland worker lifecycle test on the owner's machine was performed. The deployment assertions include managed-file ownership/restore, startup dispatch, offline reader and location preflight; the expanded full suite has not yet been executed. No changes to lock authentication, fades, idle policy, or other visual widgets.

The provider-label change only alters the location command output. A regression assertion for the city-only CLI output was added but not executed for this commit. Provider credit remains in WEATHER.md and diagnostics; network/cache behavior is unchanged.

Avatar spacing refinement: owner requested a tighter authentication group and more space below weather. Moved all avatar layers from +6.5% to +2.5%, keeping username at -5% and city at +13%. Static coordinate comparison passes (7.5% versus 10.5%); added fallback and local photo deployment assertions. Full deployment suite and laptop appearance not tested for this change.

Idle evidence: owner log shows immediate profile, successful Wayland session lock and PAM authentication, logind lock request reaching Hypridle, sleep inhibitor released on lock and reacquired on unlock. Owner reports idle lock/display off/suspend working. Single backlight intel_backlight (max 19200) is readable but brightnessctl write is denied; owner confirms both direct logind SetBrightness calls work. New helper passed local fake-sysfs and mocked-D-Bus tests for dim, exact restoration, repeat callbacks, already-low levels, manual adjustment, failure and retry, invalid/missing state, and exact command arguments. The full updated deployment suite and actual helper/idle callback execution on laptop remain unverified.
