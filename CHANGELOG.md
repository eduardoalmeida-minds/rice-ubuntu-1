# Changelog

## 2026-12-04 — Select official wallpaper tools and defer crossfade

- Owner authorizes crossfade deferral until suitable native support is available in official Ubuntu packages. Select Hyprpaper 0.8.3-1 and Rofi 2.0.0-0.2 with instant switching for now.
- Preserve independent palette requirements and future smooth transition goal; no unofficial repositories or animation workarounds. Documentation only.


## 2026-12-04 — Verify wallpaper package candidates

- Record owner-confirmed official Hyprpaper and Rofi APT candidates and unavailable SWWW/AWWW. Native crossfade remains a blocker for Hyprpaper; recommended deferral awaits owner approval. Documentation only.


## 2026-12-04 — Separate desktop and lock-screen palettes

- Owner corrects the previous shared palette decision: independently selected desktop and lock images each generate their own adaptive palette, with a maximum of four colors per palette.
- Update agent rules, architecture, design, roadmap and acceptance criteria; preserve other wallpaper preferences. Documentation only; no runtime changes.


## 2026-12-04 — Record Phase 05 wallpaper choices

- Owner selects manual graphical static wallpaper selection from ~/Pictures/Wallpapers, independent lock artwork, shared desktop wallpaper across monitors, smooth crossfade and automatic shared palette regeneration.
- Clarify desktop wallpaper as the single palette source; record requirements and pending official-package/backend verification. Documentation only; no runtime changes.


## 2026-12-04 — Complete Phase 04 design decisions

- Owner approves adaptive extraction (option B), including brightness/saturation adjustments for contrast, adaptive light/dark appearance, four shared palette roles and all proposed minimalist styling defaults.
- Record final design requirements in agent instructions and documentation; proceed to Phase 05 wallpaper/palette planning. No runtime changes or new dependencies.


## 2026-12-04 — Preserve normal middle-click

- Record the owner's explicit rejection of a global middle-click remap. Defer the three-finger media tap and resume visual identity planning; documentation only, no runtime changes.


## 2026-12-04 — Add workspace pin toggle for PiP

- Add Super+Shift+P to toggle native pinning of the focused floating window; preserve other input behavior.
- Record three-finger media tap request; native middle-click remap requires approval of its broader effect, so it remains pending.
- Add deployment assertion and device acceptance checklist. Static checks passed; full deployment and live PiP tests pending.


## 2026-12-04 — Record Phase 04 visual identity

- Owner approves a shared wallpaper-derived palette of at most four colors, including the lock screen, and consistent modern minimalist frosted glass, transparency, blur, subtle borders, rounded corners and smooth animations.
- Record the design rules, future shared theme contract and acceptance criteria; move wallpaper/palette implementation to Phase 05. Documentation only; no runtime settings changed.


## 2026-12-04 — Apply owner-selected workspace swipe values

- Supersede initial gesture tuning with distance 1000 and cancellation ratio 0.0 exactly, leaving ordinary touchpad scrolling and other input settings unchanged.
- Synchronize deployment assertions and documentation. Static source checks passed; full deployment and physical gesture acceptance pending.


## 2026-12-04 — Make workspace touchpad swipes more responsive

- Set native workspace swipe distance to 180 and completion ratio to 0.30; preserve all existing bindings and other input settings.
- Add diagnostic queries and mocked deployment assertions. Versioned options and source values verified; live gesture acceptance and deployment suite execution pending.


## 2026-12-04 — Enable managed background Hypridle

- Owner reports dimming works alongside idle lock, DPMS and suspend. Enable Hyprland login startup and post-apply launch with duplicate guard and private log.
- Restart only verified current-session managed Hypridle during live apply/rollback, restoring brightness before mutation. No idle-policy or privilege changes.
- Isolated lifecycle tests passed; full deployment and real background lifecycle verification pending.


## 2026-12-04 — Fix idle backlight permissions via logind

- Owner confirms idle lock, DPMS and suspend work; brightnessctl direct write is denied, but native logind brightness commands succeed.
- Replace the dim/restore callback with a private-state helper using the existing busctl session API on intel_backlight. Preserve exact prior brightness and manual changes; no additional privileges or packages.
- Preserve all timings/inhibitors and foreground-only trial. Offline helper tests passed; full deployment and live dim/restore still require verification.


## 2026-12-04 — Tighten profile picture spacing

- Move all avatar layers downward by four percentage points, closer to username and farther from weather; keep every other widget fixed.
- Add deployment assertions for default and local photo alignment. Static coordinate checks passed; full deployment and live visual tests pending.


## 2026-12-04 — Simplify lock-screen weather label

- Remove the visible provider name, retaining only the manually selected city. Provider attribution remains in WEATHER.md and diagnostics.
- Record owner-reported initial weather success. No provider, cache, refresh, layout, or authentication changes. Added city-only regression assertion; execution pending.


## 2026-12-04 — Integrate manually selected Miami weather

- Add Open-Meteo current conditions, Celsius and weather symbols; city/provider line below the existing weather label. Location is explicit, never detected.
- Add separate per-Hyprland-session refresh worker, validated offline cache, 15-minute refresh target, 5-minute retry floor, 30-minute stale marker and 6-hour expiry. No lock-time HTTP, no packages or credential changes.
- Include helper/location in reversible deployment; validate location before apply, start worker after successful apply, and add offline diagnostics. Weather unit tests passed; extended deployment and live laptop/provider acceptance remain pending.


## 2026-12-03 — Polish accepted lock-screen layout

- Correct media-button coordinates for the native 1920x1200 viewport; keep the existing card and player behavior.
- Add proportional battery icon with charge-dependent colors and cached local widget rendering, using existing packages.
- Reduce localized Gaussian blur from 32 to 24 native pixels and manual fade timings to 900/700ms.
- Record owner-confirmed fade, visible media card, and all ten workspace labels; battery/media and background fixture tests passed, updated deployment suite and live rendering still require verification.


## 2026-12-03 — Refine lock widgets and media playback

- Move weather between date and avatar, retain existing wallpaper and inset glass layout.
- Add rounded media card with art fallback, title/artist, read-only progress/times and previous/play-pause/next. Keep paused sessions visible; hide when no active/paused player. No remote art or new packages.
- Try physical L-key code for alternate lock, capture per-mode diagnostics from launch, extend native manual fades to 1.2s/1.0s. Real shortcut/animation results remain pending.
- Extend managed-file rollback, docs and tests. Mock media helper test passed; full updated deployment suite not yet verified.


## 2026-12-03 — Redesign lock screen from floating glass reference

- Replace the rejected screenshot-based panel with full-screen local Pikachu wallpaper and sharply bounded inset rounded glass. Render locally using official Ubuntu python3-pil; preserve immutable content-addressed images for rollback.
- Use the normal Super+L for native manual fades, with immediate quick/automatic profile retained; exact ordered blur remains unsupported, no third-party locker or artificial delay.
- Fix malformed previous deployment test section, add actual image-rendering tests, update architecture, user decisions, acceptance checklist and status. Renderer fixture tests and all 12 mocked deployment checks with a minimal configuration fixture passed; laptop validation remains pending.


## 2026-12-03 — Attended frosted-glass and fade trial

- Preserve working immediate manual and automatic lock profiles; add Super+Shift+L for a real-lock visual trial with native blurred screenshot, tinted sidebar, right solid pane and 800ms native crossfades.
- Render both profiles from one template; add ownership checks, backup/rollback coverage and mock assertions for both.
- Record owner-reported manual lock success and outstanding idle validation. Exact staged animation, privacy review and laptop acceptance remain pending; extended tests not yet executed.


## 2026-12-03 — Phase 03 native lock screen and idle trial

- Record exact approved sidebar, clock, date, weather, battery, profile and playback-only media design.
- Add version-matched Hyprlock and Hypridle templates, local widget helpers and manual Super+L binding; no daemon autostart until acceptance.
- Extend deployment and snapshot/restore to session files, refuse unowned files and require explicit dependencies.
- Use provisional solid background/translucent sidebar and native fades; defer true staged blur, animated images, and weather provider/location.
- Extend mock tests and document manual security acceptance; no live testing performed in this commit.

## 2026-12-03 — Phase 03 security and lock-screen design decisions

- Record approved Hyprlock/Hypridle and balanced inactivity policy, split artwork/widgets composition, and future animation goals.
- Document native Hyprlock constraints and Quickshell as a research candidate, not an approved migration.
- Record Phase 02 on-device configuration verification while preserving pending manual acceptance.
- No deployment/config changes or assets; package availability and secure implementation still pending.

## 2026-12-03 — Project architecture and AI development foundation

- Add agent instructions, architecture, component inventory, status tracker, design notes and troubleshooting.
- Synchronize user decisions and phase sequencing, prioritize session locking after Phase 02.
- Persist Brazilian Portuguese keyboard (standard XKB br / default ABNT2).
- Add diagnostics and isolated deployment tests; explicitly handle temporary-file creation failure in shared helpers.
- Review initial configuration against Hyprland 0.53 documentation. All nine mock deployment checks passed using the complete four-module overlay; local script and configuration blob hashes matched the staged Git tree. Real laptop acceptance remains pending.
- No aesthetic decisions, package installations or driver changes.

## 2026-12-03 — Phase 02 initial configuration

- Bootstrap private dotfiles repository.
- Add modular display, input/layout, workspace, and keyboard settings.
- Apply through a managed overlay with pre-apply backups, live reload checks and rollback.
- Preserve GNOME fallback and existing system configuration.
- Document provisional choices and pending on-device acceptance tests.

## 2026-12-04 — Phase 05 initial implementation

- Add Rofi static-image picker, two persisted independent adaptive palettes, and immutable normalized wallpaper assets.
- Add managed Hyprpaper startup/recovery, desktop borders, and independent lock palette adapters for both profiles, glass, avatar, media, battery and weather glyphs.
- Preserve lock/idle policies and geometry. No crossfade workaround, new shortcut or unofficial repository.
- Initial palette/picker, exact lock renderer and lifecycle tests passed in isolation; refined picker/media, full integrated suite and laptop acceptance pending.

## 2026-12-04 — Phase 06 compact window spacing

- Set one-pixel border and inner/outer gap parameters to maximize usable tiling area.
- Keep existing adaptive border colors and other window appearance, wallpaper and lock/idle behavior unchanged.
- Add diagnostic queries and deployment assertions. Static checks only; full suite and live acceptance pending.

## 2026-12-04 — Implement approved window appearance and animations

- Add compact squircle rounding, selective utility opacity and blur, floating-only desktop-palette shadows, 30% inactive border alpha.
- Add short native ease-out transitions. Shared movement/resize 180ms and 200ms scratchpad fade are native approximations; preserve touchpad and lock animations.
- Add darkest-swatch lookup, diagnostic queries and deployment assertions. No new packages. Full integration and live tests pending.

## 2026-12-05 — Record Phase 08 status bar requirements

- Record owner-supplied visual references, module order, centered application name, semantic workspace icons and interactive hover cards.
- Document Waybar native interaction limitation, official package candidates and possible GTK Layer Shell route. Exact backend/parameters pending; no runtime or image changes.

## 2026-12-05 — Phase 08 native status bar

- Implement Waybar with desktop-palette gradient, semantic workspace icons, fixed-center application name, real standalone CAVA visualization, telemetry/date/status modules and native click menus.
- Add slow native GTK content fade trial; defer geometry sequence and rich reference cards. Keep existing global animations and lock/idle behavior.
- Integrate named bar files into staged deployment, managed process lifecycle and rollback. Exact renderer GTK3 parse/contrast fixture checks and lifecycle tests passed; full integrated and device acceptance pending.

## 2026-12-06 — Match right quick-settings reference

- Keep Waybar/media unchanged; use small official GTK3 Layer Shell panel opened from right-side icons, with native right-click fallback.
- Implement reference header, volume/brightness sliders, paired tiles and split arrows, shared palette and typography, 800/800/600ms opening animation. Unconfigured actions stay inactive; power opens settings.
- Add managed helper ownership, close-before-update and regression assertions. Pure extracted logic, exact lifecycle mocks and scoped GTK3 stylesheet parse passed; actual popup and full integrated deployment unverified.

## 2026-12-06 — Refine quick-settings opening and reverse close

- Set approved opening timings 200/200/500ms; reverse the same playhead on close and retain the window until animation finishes.
- Make normal bar toggle, Escape and focus loss animated and duplicate close requests idempotent; preserve immediate explicit deployment/lock dismissal. Cancel pending slider edits while closing.
- Targeted exact motion and mocked callback checks passed; actual reverse rendering and full deployment pending.

## 2026-12-06 — Shorten quick-settings close and dismiss outside

- Remove closing fade; preserve opening and reverse geometry for 400ms, hiding content immediately.
- Add temporary transparent per-output click dismissal surfaces scoped to popup lifetime, with no keyboard focus, reservation, dimming or global input hook. Consume outside clicks; clean up on close, failure and output changes.
- Targeted exact source excerpt and mocked callback tests passed; full deployment and actual Wayland rendering/input routing pending.

## 2026-12-06 — Normalize focused application names

- Generate a native, case-preserving reverse-domain class fallback with explicit friendly alias priority; ordinary and malformed classes stay unchanged.
- Preserve fixed-center class format, font, styling, max-length and lifecycle; no new dependencies, poller or background process.
- Full bar regression suite and separate C++ checks for 31 naming cases passed; deployment assertions extended, live laptop acceptance pending.

## 2026-12-07 — Automatic picture-in-picture behavior

- Set native floating and pinning defaults for new PiP windows using exact initial-title matching.
- Keep existing manual float and pin shortcuts, other window behavior and pull/apply workflow. Add deployment regression checks and document the static-title limitation. Static checks passed; device acceptance pending.

## 2026-12-07 — Compact Firefox picture-in-picture

- Add Firefox-only initial size 368x207 logical px based on upstream seek-bar visibility thresholds, retaining generic float/pin defaults and manual resizing.
- Add deployment assertions and document the chosen size and actual viewport verification needs. Static checks passed; full deployment and laptop test pending.

## 2026-12-08 — Quick-settings shutdown and sign-out

- Replace the graphical header power-settings shortcut with actual inhibitor-respecting poweroff and add current-login-session sign-out between lock and shutdown.
- Preserve styling, lock, power-profile/battery settings, native fallback and media menu. Direct clicks only; no new packages or privileged fallback.
- Exact fingerprint-verified mocked regression excerpts passed; real session/power actions and full integration remain untested.
