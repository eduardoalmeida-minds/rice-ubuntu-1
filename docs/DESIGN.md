# Visual direction

The owner shared four screenshots as inspiration, not as a final design specification. No theme, palette, wallpaper, font, or bar implementation is approved yet. These notes preserve the intent without redistributing third-party images.

| Reference | Observed inspiration |
|---|---|
| overall_cool2.webp | Pastel accents, gradient borders, floating bar, dock, rounded transparent windows |
| cool_bar_and_windows.webp | Compact bar, warm/gold accents, thin borders, tiling and side notification panel |
| overall_cool.webp | Dark anime-inspired wallpaper, blur, music player, audio visualization and desktop widgets |
| nice_bar.webp | Minimal bar, monochrome wallpaper, transparent terminals and restrained typography |

Common direction: dark backgrounds with distinct accents, uncluttered workspace, coherent typography, selective transparency/blur, intentional gaps and borders, functional widgets. These are observations, not requirements. Show options and let the owner choose before implementing each component.

Status workspace is intended for a future dashboard; its contents and implementation are still undecided. Favor consistent cross-application styling once the palette is selected. Use readable contrast and avoid unnecessary background GPU load. No assets copied into Git in this phase. Obtain permission/license before adding third-party assets.

## Phase 03 lock-screen design brief

The owner supplied four additional visual references (not licensed assets to redistribute):

| Reference | Design observation |
|---|---|
| Mountain landscape with a left frosted sidebar | Clock, date, authentication, weather, and generous space for landscape |
| Pink anime illustration | Artwork-first composition, minimal password field, coordinated type |
| Japanese ink illustration | Large illustration, expressive clock typography, negative space |
| Dark dashboard with right sidebar | Modular information cards, time, weather, and authentication |

Approved direction: a split lock screen with information and authentication on one side and artwork on the other. Time and weather are explicit requested widgets. Proposed initial composition: left sidebar approximately 28–32% of the logical display width, remaining area for the artwork; side and dimensions not final. Date, battery and keyboard-layout labels are optional proposals. No specific font, artwork, palette, weather location, provider, or extra widget has been approved. Keep layout and artwork independent of the eventual global palette.

### Animation target

Lock: progressive blur of desktop, then fade in artwork and widgets. Unlock: after successful authentication, fade out widgets and artwork, then progressively unblur. Animated artwork is desired in the future if practical. These are design goals, not validated capabilities.

### Technical constraints and staged approach

- Hyprlock 0.9.2 supports image backgrounds, blur, shapes, labels and fadeIn/fadeOut. Its screenshot background is static, and native GIF/video and independent staged transitions are not supported. Do not claim an exact implementation of the target animation with that version.
- Start with native Hyprlock and a static, opaque privacy-preserving composition; supported fades may be tested for manual lock/unlock. Use immediate opaque locking for sleep/automatic paths if needed to avoid revealing desktop content. Never use a normal overlay as a substitute for the Wayland session-lock protocol.
- Consider Quickshell/QML and its real session-lock protocol + PAM integration later for programmable transitions and multimedia. Verify compatible versions, secure compositor coverage, failure behavior, rendering, and battery cost before approving a replacement. Do not add it now.
- Weather is nonessential to authentication. Use a user-selected coarse location, explicit provider approval, cached data and a safe unavailable state; no automatic location inference, no network requirement to lock/unlock, no credentials in Git. Do not expose private notifications, Wi-Fi identifiers or media metadata by default.
- Do not copy reference images into the repository. Obtain permission or licensed/owner-provided artwork before adding assets.

References:
- https://wiki.hypr.land/0.53.0/Hypr-Ecosystem/hyprlock/
- https://wiki.hypr.land/0.53.0/Hypr-Ecosystem/hypridle/
- https://github.com/hyprwm/hyprlock/issues/632
- https://quickshell.org/docs/v0.3.2/types/Quickshell.Wayland/WlSessionLock/

### Confirmed layout (Phase 03)

Left 30% translucent glass panel with rounded corners; right solid artwork area for now. Digital 24h clock, English weekday/abbreviated month/ordinal day/year directly below. Weather temperature/icon/conditions, battery, profile picture above username/password. No keyboard layout. Playback-only controls at the bottom (previous/pause/next); no title/album information. Native implementation approximates frosted glass with an alpha-tinted panel over an opaque solid color. True localized blur, animated artwork and sequential blur/fade choreography are future requirements. Initial colors and Ubuntu Sans are provisional. Profile image loads from local ~/.face if present; otherwise generic avatar. Weather stays unavailable until the owner chooses a data source/location; the cache contract is in SESSION_SECURITY.md.

### Native frosted glass and transition trial

Shared lock template now renders a normal opaque quick profile and an attended visual profile. The visual profile samples the desktop through Hyprlock's built-in screencopy, applies four blur passes at size 14 plus dimming/noise, and overlays the rounded translucent sidebar. A solid shape covers the right 69%; the sidebar retains its 30% width and 1% inset. The blur is a real blurred snapshot, not a live glass shader; the snapshot may retain recognizable colors/shapes. Test with nonsensitive content. Provisional tint and animation speed (8 deciseconds) are implementation parameters for evaluation. Clock, date, weather placeholder, battery, profile, password and media controls are unchanged. Native fade blends the original captured image into the blurred image and simultaneously animates the widgets/solid pane, then reverses on authentication. Exact ordered blur then widget fade and animated artwork remain unimplemented. No third-party assets or dependencies.
