# Customization decisions

## Confirmed
- Ubuntu 26.04 LTS remains the OS; GNOME and GDM remain available as fallback.
- Hyprland 0.53.3, Wayland, Dwindle tiling with manual floating.
- Click-to-focus with directional keyboard navigation (follow_mouse = 0).
- Laptop panel eDP-1, 1920x1200 at 165 Hz, 125% scaling.
- Dedicated workspaces in order: status, browser, development, terminal, media, communications, others.
- Custom keyboard shortcuts, especially Super+T for terminal and Super+Q for closing windows.
- Brazilian Portuguese keyboard in Hyprland: XKB `br`, default ABNT2 variant. Do not change GNOME, console, or system-wide layout.
- GitHub is the source of truth. The laptop pulls and applies changes; AI agents maintain project code, docs and tests. Owner makes functional and aesthetic decisions.
- Preserve a simple, modular, reversible deployment architecture; no blind third-party installs. Session security before unattended use.
- Keep current Intel/NVIDIA PRIME on-demand drivers; don't force GPU selection without evidence.

## Workspace mapping

| ID | Label | Shortcut |
|---|---|---|
| 1 | Status | Super+1 |
| 2 | Browser | Super+2 |
| 3 | Development | Super+3 |
| 4 | Terminal | Super+4 |
| 5 | Media | Super+5 |
| 6 | Communications | Super+6 |
| 7 | Files | Super+7 |
| 8 | Other 1 | Super+8 |
| 9 | Other 2 | Super+9 |
| 10 | Other 3 | Super+0 |

Workspace 7 is provisionally reserved for files; 8-10 are miscellaneous. All ten are persistent. App-specific assignment rules are deferred until app choices/class names are known. Terminals can open anywhere. The scratchpad is named scratchpad.

## Keyboard mapping

| Shortcut | Action |
|---|---|
| Super+T | Kitty terminal (provisional terminal) |
| Super+Q | Close focused window |
| Super+B | Firefox (provisional browser) |
| Super+E | Nautilus (provisional file manager) |
| Super+F | Fullscreen |
| Super+V | Toggle floating |
| Super+Shift+P | Toggle pinning of focused floating window across workspaces |
| Super+1-0 | Workspace 1-10 |
| Super+Shift+1-0 | Move window to workspace |
| Super+arrows | Focus window |
| Super+Shift+arrows | Move window |
| Super+Tab / Super+Shift+Tab | Next / previous open workspace |
| Super+S | Toggle scratchpad |
| Super+Ctrl+S | Send window to scratchpad silently |
| Super+left/right mouse drag | Move/resize |
| Super+Shift+Escape | Exit Hyprland |
| Super+Space | Reserved: launcher |
| Super+L | Lock screen (manual lock implemented, pending acceptance) |
| Super+Shift+S | Reserved: selection screenshot |

Original Super+C (close) and Super+M (exit) are intentionally retired. Other original bindings not explicitly overridden are preserved.

## Provisional implementation choices

Persistent workspace labels, Files workspace 7, Kitty, Firefox and Nautilus bindings are initial defaults, subject to owner acceptance. No dedicated routing or application theming is implemented. The existing base config remains local and untouched except for the managed source directive.

## Phase 03 — Session security (approved, implementation pending)

- Hyprlock and Hypridle are selected for the initial implementation. Use system password authentication via PAM, no passwordless grace period, and no fingerprint authentication initially.
- Balanced policy: dim at 120 seconds, lock at 300 seconds, display off at 480 seconds, suspend after 900 seconds on battery only. No automatic inactivity suspension on AC. Respect media/idle inhibitors. Restore brightness/display on activity; lock before sleep and require authentication on wake. Lid closure should lock; inspect existing logind behavior before changing it. No system-wide changes without explicit approval.
- Super+L manually locks. Do not display notifications, readable open application content, or password characters on the locked screen. Security takes priority over animations; do not postpone locking to animate.
- Confirmed layout: left inset frosted-glass module with rounded corners; wallpaper spans the full screen. The latest reference supersedes the earlier flush sidebar/solid right pane. Large digital 24-hour clock; date directly below in English weekday, abbreviated month, ordinal day, year (e.g. Wednesday, Jan. 1st 2026 as a format example). Temperature, weather icon and conditions; battery on sidebar; no keyboard-layout widget. Profile picture above username and password; media controls below everything during playing or paused media. Weather is now manually set to Miami, Florida; profile photo, palette and final fonts remain open.
- Future goal: animated artwork if practical, blur desktop then fade in artwork/widgets when locking, reverse after successful authentication when unlocking. Treat exact staged transitions as a desired capability, not a guarantee in Hyprlock 0.9.2. Quickshell migration rejected because it is not available through the owner's official Ubuntu repositories. No external repository or source build approved.
- Current baseline: local wallpaper with a rounded, locally blurred and tinted inset module; profile photo if present or fallback avatar. Manual lock uses native fades; automatic/quick lock is immediate without animations. Idle activation remains a manual foreground trial; permanent autostart and final sleep/lid validation pending.

## Deferred decisions

Colors, wallpaper, border/gap styling, opacity, animations, status bar, fonts, icon theme, cursor, terminal, shell, prompt, launcher, notifications, widgets, media, application themes, automatic app placement, final lock-screen artwork/theme, advanced lock animations, boot/login screen.

See DESIGN.md for inspiration only, COMPONENTS.md for inventory, STATUS.md for current evidence and ROADMAP.md for sequencing.

## Documentation for installed version

- https://wiki.hypr.land/0.53.0/configuring/variables/
- https://wiki.hypr.land/0.53.0/configuring/workspace-rules/
- https://wiki.hypr.land/0.53.0/configuring/binds/

## Phase 03 — Revised design (latest)

The owner rejected the first screenshot-based glass trial and supplied a new reference: a single floating rounded module at the left, sharp full-screen background around it. Use the local ~/Pictures/Wallpapers/pikachu_wallpaper.jpg, not a repository asset or captured desktop as the final lock background. Approximate reference proportions: 5.2% left inset, 9.2% top inset, 28.2% width, 81.6% height, large rounded corners. Preserve approved 24-hour clock, exact English date format, weather, battery, photo, username, password, and media card beneath all other widgets, retained while paused. No keyboard layout widget. Final font and tint are provisional.

Use official Ubuntu packages only; python3-pil is a small packaged renderer dependency, not a new desktop framework. Native 900ms fade-in and 700ms fade-out are the closest simple supported transition with Hyprlock 0.9.2. The requested independently timed desktop blur -> lock UI fade and exact reverse are not supported by its shared opacity animation. Do not add fake fullscreen overlays, passwordless grace, artificial pre-lock sleeps, or custom locker forks. Preserve a separate immediate fallback and automatic lock policy. The normal Super+L shortcut launches the redesigned native manual fade; Super+Shift+L is an optional immediate fallback and can also be invoked by terminal.

## Phase 03 — Widget refinement

The owner likes the floating lock-screen widget layout. Move weather directly below clock/date, before the profile picture; keep the wallpaper, inset panel, profile, password and date styling. The media reference shows a horizontal rounded player with artwork, title, artist, progress and previous/play-pause/next. This explicitly supersedes the earlier playback-only/metadata-hidden preference: retain the card while paused, hide when no playing or paused player is available. Display local art only (generic icon otherwise), do not download album art at lock time. Progress is read-only; previous/next depend on the browser/player. Track titles and artist names are now intentionally visible while locked. Native fade was slowed for diagnostic comparison; owner subsequently confirmed it works and requested shorter timing. Physical L keycode 46 is used for the alternate shortcut; manual verification remains necessary.

## Phase 03 — Final visual tuning in progress

At 996bb32 the owner confirms the native fade works and the media card looks much better. Retain the wallpaper, panel dimensions and existing widget layout. Correct the right-shifted previous/play-pause/next labels to match the card's fixed native-pixel geometry. Add a battery icon directly before the battery text; proportional fill, light blue for normal discharge, amber at 20% or less, red at 10% or less, green while charging/full. Reduce wallpaper Gaussian blur from 32 to 24 native pixels, and manual linear fade-in/out from 1200/1000 to 900/700 ms. These exact values/colors are provisional implementation choices for the requested smaller adjustments. No new dependencies, no idle activation or authentication changes. Alternate shortcut still lacks confirmation; exact sequential blur is deferred.

## Phase 03 — Weather

Owner selected Miami, Florida, and explicitly requires manual location selection at all times. The city-center coordinates are 25.7617, -80.1918. Do not infer location or change it automatically; the tracked TOML file is authoritative. Open-Meteo free personal/noncommercial API, Celsius, English conditions, weather icon, city-only line, approximately 15-minute refresh and local offline cache are implementation choices. After 30 minutes mark cache stale; after 6 hours hide expired readings. Keep the existing widget positions except for the small city-only line immediately below the weather. No new package, credentials, timezone change or network dependency in the locker. See WEATHER.md.

Owner reports that the weather integration appears to work and explicitly requests removing the provider name from the lock screen. Keep the city name, icon, temperature and conditions; retain Open-Meteo attribution in documentation and provider identification in diagnostics. No provider, location or refresh-policy changes.

## Phase 03 — Avatar spacing

Owner requests the profile picture be closer to the username than to the weather. Move only the avatar (including photo, circular frame and fallback icon) downward to +2.5% vertical center offset; leave other widgets and size unchanged. Exact offset is an implementation choice pending visual acceptance.

## Phase 03 — Idle dimming implementation

Keep the approved 120/300/480/900-second policy, including inhibitors and battery-only inactivity suspend. Replace only the failed direct brightnessctl backlight writes with the owner-verified systemd-logind Session.SetBrightness API for intel_backlight. Read maximum dynamically and dim to 10% (or leave an already lower level unchanged); restore the exact original value unless manually changed. No extra privileges, packages, driver or system policy changes. Keep foreground testing before enabling autostart.

## Phase 03 — Background idle startup

Owner reports dimming works after the logind fix and wants Hypridle without an open terminal. Enable native Hyprland autostart and post-apply launch, with a singleton wrapper and private log. Restart only the identified managed daemon during future apply/rollback. Preserve all timeout values, inhibitors, battery-only inactivity suspend and authentication. No system-wide services or privilege changes. Lid, wake authentication, inhibitor and AC checks remain pending explicit confirmation.

## Phase 02 refinement — workspace swipe sensitivity

Owner requests shorter, easier touchpad workspace switches before Phase 04 because long drags frequently snap back. Tune the native Hyprland 0.53.x gestures settings: workspace_swipe_distance = 180 and workspace_swipe_cancel_ratio = 0.30. These are initial implementation choices pending owner feel/acceptance. The documented defaults are 300 and 0.5, so the distance-based completion threshold changes from about 150 to 54 gesture-delta units relative to defaults (actual prior local overrides unknown). Retain existing gesture bindings, finger count, direction, speed-to-force behavior, workspace layout, direction lock, and other touchpad/multimedia controls. No packages, input driver or system-wide changes. Reference: https://wiki.hypr.land/0.53.0/configuring/variables/#gestures

## Phase 02 refinement — owner-selected swipe values

Supersedes the initial 180/0.30 tuning. Owner explicitly selects workspace_swipe_distance = 1000 and workspace_swipe_cancel_ratio = 0.0, prioritizing easy completion and smooth interactive motion. The long tracking distance reduces workspace movement per unit of swipe; the zero cancellation ratio removes the positive distance-based completion threshold. Other native conditions (including gesture recognition and available target workspace) still apply. Preserve ordinary touchpad scrolling, gesture bindings, direction and all other input settings. Actual feel and accidental switching remain subject to device acceptance.

## Phase 04 — Approved visual identity

The owner explicitly selects a dynamic color palette, always derived from the current wallpaper. Originally at most four distinct colors in one palette shared by desktop and lock screen. Superseded by the later Phase 05 correction: two independent wallpaper-derived palettes of at most four colors each; no additional fixed neutral, accent or status-color palettes. This supersedes the provisional fixed lock-screen colors, including gold media progress and red/amber/green battery and authentication colors, when theming is implemented. Preserve authentication and semantic state feedback using the shared palette and non-color cues (text, symbols, shape and fill). The owner approves modern minimalism, frosted glass, transparency, blurring, subtle borders, rounded corners and smooth animations across desktop components. Opacity and blur may reuse the same base colors; image content itself is not a palette color count. Exact swatches must derive from the wallpaper, not this decision document. The subsequent Phase 04 final specification below approves adaptive extraction and light/dark behavior; algorithm details, low-contrast handling, geometry, animation timings, wallpaper service and update implementation remain to be decided or tested. Existing fixed styling is transitional until migrated; no runtime changes in this decision commit.

## Phase 02 refinement — PiP and media tap

Owner requests Super+Shift+P to toggle whether a PiP window follows workspace changes. Use the native pin dispatcher on the focused floating non-fullscreen window; if tiled, the existing Super+V can float it first. No automatic browser-specific rules or forced changes to ordinary tiled windows. Owner also requests a three-finger touchpad tap to toggle media playback. Hyprland 0.53.3 exposes three-finger tap as a middle-button event and its native gestures accept swipes/pinches, not taps. A global mouse:274 media binding would also consume unmodified physical middle-clicks; do not change them without owner approval. Owner subsequently explicitly rejected changing normal middle-click functionality. Defer the three-finger tap request unless a separate touchpad-only implementation is approved. Return to the Phase 04 visual identity decisions without further input changes. Preserve existing scrolling and swipe values 1000/0.0. No additional packages or privileges. Upstream references: https://raw.githubusercontent.com/hyprwm/Hyprland/v0.53.3/src/managers/KeybindManager.cpp and https://wiki.hypr.land/0.53.0/configuring/gestures/.

## Phase 04 — Final approved design specification

Owner explicitly approves all proposed design defaults and option B (adaptive extraction). Derive dominant colors from the active wallpaper and permit brightness and saturation adjustments for readability/contrast. The appearance adapts between light and dark according to the wallpaper. Use at most four distinct base RGB colors in each applicable palette (originally shared; see subsequent Phase 05 correction): dominant surface, contrasting foreground, primary accent and secondary accent/border; roles may alias when fewer colors suffice. Do not introduce unrelated fixed neutrals, status colors or additional component-specific palettes. Moderate transparency with readability first, soft consistent blur, subtle borders and shadows, rounded corners, balanced uncluttered spacing, minimalist monochrome icons, gradients restricted to the palette, and smooth decelerating animation without exaggerated bouncing are approved. All project-controlled components including the lock screen must comply progressively. Exact numeric parameters, algorithms, wallpaper selection/rotation, static/animated wallpaper support, lock wallpaper policy and wallpaper transition implementation remain open for later phases. No runtime changes in this decision commit. Phase 04 decision exit condition met; proceed to Phase 05 planning.

## Phase 05 — Approved wallpaper behavior

Owner selects manual wallpaper selection, graphical picker, static images for now, ~/Pictures/Wallpapers as the library, independently selected lock-screen artwork, smooth crossfade, automatic palette regeneration on wallpaper change, and shared desktop wallpaper across monitors. No automatic rotation or animated wallpapers in this milestone. The original interpretation of one desktop-derived shared palette is superseded by the owner's subsequent correction below; adaptive extraction and the four-color cap remain in force for each independent palette. Both screens must remain readable. The picker should offer visual previews and separate desktop/lock targets. Exact picker, wallpaper backend, palette algorithm, transition timing, initial desktop selection and failure handling are not selected yet. The existing official Ubuntu package constraint applies. Native crossfade must be verified rather than promised or silently dropped. Documentation only; no installation or runtime changes.

## Phase 05 — Independent lock-screen palette (owner correction)

The owner explicitly requires independently selected lock-screen artwork and an independent color palette derived from that wallpaper. This supersedes the previous shared-palette rule. Keep one adaptive maximum-four-color palette for desktop components and one adaptive maximum-four-color palette for lock-screen components; use the same extraction algorithm and approved visual design, but derive each palette from its own wallpaper. Regenerate only the affected palette and dependent assets when either wallpaper changes. Both lock profiles and lock widgets use the lock palette. Preserve other wallpaper choices, official Ubuntu package constraint, contrast validation and reversible deployment. No implementation changes yet.

## Phase 05 — Backend selection and crossfade deferral

Owner explicitly authorizes deferring smooth transitions only when suitable native support is unavailable through official Ubuntu packages. The confirmed repository candidates are Hyprpaper 0.8.3-1 and Rofi 2.0.0-0.2; SWWW and AWWW are unavailable. Swaybg lacks native transitions; wpaperd's upstream explicitly excludes Hyprland support. Proceed with Hyprpaper and Rofi, accepting instant switching temporarily. Preserve smooth crossfade as a future enhancement when suitable native support becomes available in official Ubuntu repositories. No unofficial packages, source builds or custom animation workarounds. All independent wallpaper/palette rules remain unchanged.

## Phase 05 — Implementation defaults

First apply prompts for desktop artwork; retain the previously approved Pikachu lock image if present, otherwise prompt separately. Use two managed manifests and a shared adaptive four-role extraction algorithm, with foreground >=7:1 and accents >=4.5:1 on the surface. Preserve existing lock geometry and 24px blur; tint starts at 46% and increases if needed for contrast. Battery uses palette color, fill and explicit status text instead of fixed colors. Invoke picker from terminal until a shortcut is chosen. Native Hyprpaper restart on desktop configuration change; no custom transition. These implementation choices await visual acceptance.

## Phase 06 — Compact window spacing

Owner requests minimal wasted screen space, thin borders, small gaps between tiled windows and approximately a one-pixel outer gap. Implement native Hyprland 0.53.x general settings: border_size = 1, gaps_in = 1, gaps_out = 1. One layout pixel for the inner gap parameter is an initial implementation choice for a narrow separation; exact visible distances can differ with scale, layout and borders. Keep existing desktop-derived border colors, window rounding, opacity, blur, shadows, floating behavior, reserved areas and animations unchanged. Other Phase 06 proposals remain unapproved. No package or lock-screen changes.

## Phases 06–07 — Approved window styling and transitions

Owner accepts the proposed 6px tiled / 10px floating rounding, squircle curvature, 1px borders/gaps, selective 95% active / 90% inactive and 95% floating utility opacity, opaque fullscreen and content-first applications, no inactive dimming, blur size 6 with 2 passes and very subtle noise, no tiled shadows and floating shadows of range 8px at 20% opacity using the darkest existing desktop swatch. Active borders use the primary swatch; inactive borders use secondary at approximately 30% alpha. Use a single swatch per border, no gradients. Unclassified applications retain full compositor opacity; Kitty, Nautilus and GNOME Settings are initially opted in. Native application background transparency is preferred as application-specific theming is implemented; current utility transparency is compositor-level. No terminal config or new applications introduced.

Owner also accepts short ease-out animations: open 200ms from 96% scale plus fade, close 150ms scale/fade, resize 180ms, rearrange 200ms, workspace slide 250ms, scratchpad scale/fade 200ms, focus/border 150ms and menu/popup fades 120ms. Native Hyprland 0.53.x uses one windowsMove timer for resizing and rearranging; use 180ms for both. Special workspaces support fade/slide but not scale, so use 200ms fade. Curve riceEaseOut = (0.22, 1.0, 0.36, 1.0), no bounce. Implementation choices: rounding power 4.0, blur noise 0.005, shadow render power 2, alpha 0x33 and inactive border alpha 0x4D. No changes to swipe sensitivity, workspace bindings, lock-screen profiles, Hypridle or wallpaper transitions. Bar/launcher glass and native per-application theming remain for later phases. Device acceptance pending.

Version references: https://wiki.hypr.land/0.53.0/configuring/variables/ ; https://wiki.hypr.land/0.53.0/configuring/window-rules/ ; https://wiki.hypr.land/0.53.0/configuring/animations/ .

## Phase 08 — Owner-selected status bar design

Use a top status bar, visually based on cool_bar_design.webp: one slim centered rounded continuous bar with a gradient, not the reference's module ordering. All configured colors derive exclusively from the existing desktop palette (maximum four base RGB colors; interpolation and alpha allowed), never the lock palette. Preserve compact usable window area. Left to right: workspace icons, audio-reactive media player, focused application name at the exact horizontal center, CPU/GPU and other system metrics, date and clock, communication icons/Bluetooth/sound/Wi-Fi/battery at the right edge. The application name, not the entire window title, is centered relative to the output; other modules must adapt/truncate rather than intentionally shift it.

All ten existing named workspaces keep their assigned purposes, IDs, bindings and click navigation. Use recognizable monochrome icons based on workspace names/purposes rather than printed numbers. Owner accepts filled active, outlined occupied, subdued empty and pulsating urgent indicators. Suggested icons: dashboard, globe, code brackets, terminal, music, chat, folder, circle, square, diamond (the three Other workspaces); exact glyphs pending available icon set.

The bar media module is inspired by media_player_cava_bar.webp: audio-reactive miniature spectrum bars with track identity, not a decorative fake animation. Hover opens an interactive media card inspired by media_popup_bar.webp, with artwork, title/artist, progress and playback controls. Right-hand status icon group opens an interactive hover menu inspired by menu_status_icons_right.webp, with volume/brightness and connectivity controls. Popovers must remain usable when the pointer moves from the trigger into them; close after leaving both regions. Do not silently replace hover with click-only or confuse passive tooltips with interactive controls. Use MPRIS capabilities for media actions; unsupported controls disabled. Avoid remote cover downloads by default, consistent with existing privacy direction. Communication icons show actual supported app state; do not invent unread counters.

Implementation proposals, not yet owner-confirmed: about 80% width (reference proportions), 28 logical px height, 1px top margin, 8px rounded corners, subtle 1px border, translucent palette gradient with contrast validation and blur, compact padding. Suggested telemetry CPU/GPU/RAM/temperature; use bounded read-only sampling and consider hybrid GPU power impact, do not wake a sleeping discrete GPU merely for telemetry. Detailed controls, icon set, exact dimensions and overflow priorities are pending fit tests/approval. Preserve current lock/idle policy and independent palette/rollback lifecycle.

Technology not yet selected. Ubuntu 26.04 archive lists Waybar 0.15.0-1 and CAVA 0.10.7+dfsg-1; Waybar's documented custom/MPRIS interfaces support hover tooltips and click actions/menus, not the requested interactive hover cards through native config alone. Its built-in CAVA module build availability is unverified. Ubuntu also packages GTK Layer Shell bindings (gir1.2-gtklayershell-0.1). An integrated small GTK/Python layer-shell bar using packaged libraries and CAVA is a candidate for exact hover interaction; it requires purpose-built UI code and explicit owner choice rather than an unofficial shell/framework installation. Waybar with simpler native interaction is the lower-maintenance alternative only if owner accepts a changed behavior. Verify laptop apt candidates before implementation. References: https://packages.ubuntu.com/resolute/waybar ; https://packages.ubuntu.com/resolute/cava ; https://packages.ubuntu.com/source/resolute/gtk-layer-shell ; https://manpages.ubuntu.com/manpages/resolute/man5/waybar-custom.5.html ; https://manpages.ubuntu.com/manpages/resolute/man5/waybar-mpris.5.html ; https://manpages.ubuntu.com/manpages/resolute/man5/waybar-hyprland-window.5.html . Reference images remain outside Git.

## Phase 08 — Owner approves click menus and slow animation trial

Owner accepts the Waybar click approach instead of hover. Use official Waybar 0.15.0, standalone CAVA 0.10.7 and the packaged Font Awesome 4 icon font. Native GtkMenu actions are the initial implementation; do not substitute passive tooltips as controls. The rich reference cards (artwork, continuous progress and sliders, dynamically disabled controls and icon-grid layout) are not reproduced by native GtkMenu. Provide supported discrete controls and informative metadata tooltips first. The owner requests deliberately slow opening animations so each stage is obvious: thin panel expands downward, then widens, then content fades in. Target trial timing 800ms + 800ms + 600ms (2.2s total), chosen as initial implementation/design defaults. Native menus cannot reliably expose independently animated geometry without a custom UI; defer that geometry sequence. Use supported GTK CSS content opacity animation as an experiment: 600ms delay, 1200ms ease-out from 20% to 100% opacity. GTK may not replay it on every mapping; verify visually. Keep unrelated global window/popup and lock timings unchanged. No custom GTK shell or source builds.

Initial bar uses 28 logical px, 1px top margin, 154px side margins (about 80% at 1536 logical px), 8px rounded corners, 11px compact typography, fixed-center native layout, and an 85%-minimum-opacity gradient from existing surface mixed with primary/secondary. Raise opacity if needed for contrast. Actual tray app icons are app-provided content and may retain their own colors; other glyphs are palette-colored. Ten workspace icons follow purposes/names with numeric ID fallback mappings, not displayed numbers. Native workspace states style active/occupied/empty/urgent; urgent pulses. CPU/RAM utilization, CPU package temperature when available, and passive NVIDIA runtime power status (not GPU utilization) form initial telemetry. Avoid nvidia-smi and waking dGPU for a number. Use real CAVA raw output from the default PulseAudio-compatible sink monitor only during playing MPRIS media; paused title retained and no player hides module. No recording files or network media/art requests.

Left click media opens transport/seek/shuffle/repeat menu; capability checks reject unsupported actions safely. Click Bluetooth, volume, network or battery opens common system menu. Supported actions: volume/mute, logind brightness, Wi-Fi/Bluetooth radio controls, balanced/power-saver profile, opening installed GNOME settings panels and locking through existing wrapper. No automatic shutdown/reboot actions added. Optional underlying tools/services may be absent; fail safely, log error. Bar files integrate with existing backup/restore and only owned current-session Waybar may be restarted. Desktop palette change regenerates style; lock-only changes preserve it. Scope is initial native implementation, pending device acceptance, not full animated reference panels.

References: https://manpages.ubuntu.com/manpages/resolute/man5/waybar-menu.5.html ; https://manpages.ubuntu.com/manpages/resolute/man5/waybar.5.html ; https://docs.gtk.org/gtk3/css-properties.html ; https://raw.githubusercontent.com/karlstav/cava/0.10.7/input/pulse.c .

## Phase 08 — Reference-layout right quick settings

Owner requests that the right-hand menu match the button layout and positioning in menu_status_icons_right(1).webp, while preserving current font and style. Native GtkMenu cannot supply this grid with continuous sliders. Keep Waybar and all other modules unchanged; introduce only an on-demand GTK3 Layer Shell helper using official Ubuntu python3-gi, gir1.2-gtk-3.0 and gir1.2-gtklayershell-0.1 (archive 0.10.0-1). This is scoped to the requested popup, not a custom bar/shell replacement. Retain native system menu on right-click, existing native media menu on left-click.

Adopt the reference header battery + screenshot/settings/lock/power buttons, volume and brightness sliders, then Wi-Fi/Bluetooth, power mode/night light, keyboard/airplane, GSConnect/tiling in four two-column rows with split arrows matching the reference. Preserve current 11px font/fallbacks, desktop palette, 8px rounding, subtle glass and border. Minimum 334x356 logical px, 12px padding, 8px spacing, 6px gap below bar; these are implementation choices subject to visual acceptance. Implement previously requested slow three-stage opening with exact 800/800/600ms timings on the right panel. No other animation or lock setting changes.

Retain existing supported radio, audio, brightness, power profile, settings and lock actions; add absolute slider values through existing PipeWire and logind APIs. Screenshot, night light, airplane mode and GSConnect are inactive until their functionality is configured/approved. Tiling shows actual managed layout read-only. Power icon opens power settings, not destructive power commands. No unrelated system changes. Optional GUI dependencies may be missing; right-click fallback remains. Actual render/interaction acceptance pending.

## Phase 08 — Approved quick-settings timing and closing

Owner accepts reference-layout panel and opening animation, and selects 200ms down, 200ms wide, 500ms fade in. Replace 800/800/600ms trial. Close with the exact reversed timeline (500ms fade out, 200ms narrow toward right, 200ms height contraction), including the same opening icon clicked again. Preserve Escape/focus-loss dismissal, but animate these too. Treat simultaneous focus loss and activation as one idempotent close; ignore additional activations during closing until complete. Reverse from current rendered frame if opening interrupted. Explicit rollback/update close and observed lock state remain immediate; cancel pending slider timers on close. No changes to styling, layout, other animation settings or dependencies.

## Phase 08 — Geometry-only closing and outside click

Owner supersedes previous full reverse animation: retain opening 200/200/500ms, remove fade-out entirely, hide controls immediately and narrow for 200ms then contract height for 200ms. Click anywhere outside, including the opening icon, dismisses with the same close animation. Implementation uses temporary transparent modal dismissal surfaces per output because focus loss alone misses empty desktop clicks. Consume the dismissal click instead of forwarding it; do not introduce global mouse hooks, input capture permissions or a permanent listener. Preserve native right-click fallback when panel is closed, ordinary interaction within an open panel, immediate deployment/lock dismissal and all styling. Actual device acceptance pending.

## Phase 08 — Friendly focused application names

Owner requests generic, case-preserving reverse-domain class normalization at the existing fixed center, preserving friendly aliases and the class (not title) source, font, layout, truncation and other modules. Use native Waybar rewrite rules in the tracked generator. Existing aliases take priority through a generated exclusion; preserve ordinary and unrecognized classes rather than guessing a name or using a window title. Implementation conservatively requires three or more identifier components and a nonnumeric final identifier with a letter/underscore; no new dependencies or helper.

## Phase 02/06 — Automatic picture-in-picture defaults

Owner now requests automatic floating and workspace pinning for new PiP windows, equivalent to Super+V followed by Super+Shift+P on a tiled, unpinned PiP. Supersedes the earlier manual-only decision. Use a single native Hyprland 0.53.x static window rule matching the initial title exactly (case-insensitive Picture-in-Picture, Picture in Picture or PiP, allowing a space or hyphen at each separator). Set float on and pin on together. Preserve native same-monitor workspace behavior, existing shortcuts, opacity, size, placement, focus and other window rules. This is a default at window creation, not a permanent forced state; manual unpin remains possible. Titles that are localized, nonstandard or assigned only after mapping may not match. Do not broaden the rule to all browser windows or add a polling service. Verify on the owner's browser, including repeated PiP openings. Reference: https://wiki.hypr.land/0.53.0/configuring/window-rules/#static-effects .

## Firefox picture-in-picture — Compact opening size

Owner requests the smallest practical Firefox PiP that retains the progress/seek bar. Firefox upstream player.css hides the video scrubber at viewport width <=300 CSS px or height <=200 CSS px. Select 368x207 logical px (the smallest integer-multiple 16:9 dimensions exceeding both cutoffs) as an initial compact landscape target. This is an implementation choice pending laptop acceptance; actual viewport dimensions depend on Firefox version, scaling, aspect ratio and client/compositor size negotiation. Use native Hyprland 0.53.x static size rule matching both initial Firefox class (same firefox.* / org.mozilla.firefox family used by the existing opacity policy) and recognized initial PiP title. Retain the generic float/pin rule independently. Do not change other applications, Firefox browser settings, PiP placement, styling, shortcuts, or impose a minimum/maximum size. Non-seekable content and controls hidden by native hover behavior are unaffected. References: https://raw.githubusercontent.com/mozilla-firefox/firefox/main/toolkit/themes/shared/pictureinpicture/player.css ; https://wiki.hypr.land/0.53.0/configuring/window-rules/#static-effects .

## Phase 08 — Actual shutdown and complete sign-out

Owner supersedes the earlier power-settings-only header decision. Replace the power icon action with normal systemd poweroff respecting inhibitors/authorization; insert a sign-out icon between Lock and Power that terminates only the invoking logind login session, not all sessions of the user. Direct clicks, no extra confirmation dialog or forced/privileged fallback. Preserve power-profile settings and battery link, native right-click menu, media menu, lock action, palette, dimensions/spacing and existing animations. No new dependencies or login-manager changes. The existing Super+Shift+Escape compositor exit binding remains unchanged. Device acceptance pending.
