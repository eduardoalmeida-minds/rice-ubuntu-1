# Visual direction

The owner shared four screenshots as inspiration, not as a final design specification. Phase 04 now establishes the approved visual identity below; individual wallpaper service, fonts and bar implementation remain undecided. These notes preserve the intent without redistributing third-party images.

| Reference | Observed inspiration |
|---|---|
| overall_cool2.webp | Pastel accents, gradient borders, floating bar, dock, rounded transparent windows |
| cool_bar_and_windows.webp | Compact bar, warm/gold accents, thin borders, tiling and side notification panel |
| overall_cool.webp | Dark anime-inspired wallpaper, blur, music player, audio visualization and desktop widgets |
| nice_bar.webp | Minimal bar, monochrome wallpaper, transparent terminals and restrained typography |

Common reference observations: dark backgrounds with distinct accents, uncluttered workspace, coherent typography, selective transparency/blur, intentional gaps and borders, functional widgets. The approved Phase 04 direction below supersedes any unapproved color preference in these observations. Show options and let the owner choose before implementing each component.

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

Left 30% translucent glass panel with rounded corners; right solid artwork area for now. Digital 24h clock, English weekday/abbreviated month/ordinal day/year directly below. Weather temperature/icon/conditions, battery, profile picture above username/password. No keyboard layout. Playback-only controls at the bottom (previous/pause/next); no title/album information. Native implementation approximates frosted glass with an alpha-tinted panel over an opaque solid color. True localized blur, animated artwork and sequential blur/fade choreography are future requirements. Initial colors and Ubuntu Sans are provisional. Profile image loads from local ~/.face if present; otherwise generic avatar. Weather was initially unavailable pending a provider; the current integration is described in WEATHER.md.
 
### Latest reference: floating frosted module

Supersedes the initial flush panel and screenshot-based trial. The new reference has a rounded, inset left panel at roughly 5.2% x, 9.2% y, 28.2% width and 81.6% height. Render the user's Pikachu wallpaper as the full-screen background. Only the panel region has Gaussian blur (24 native pixels) and a dark translucent-style tint (46%); keep exterior pixels sharp. Supersample the rounded mask and use a subtle border. Panel center is 19.3% from the left; clock/date at top, circular profile and username/password in the middle, weather/battery near bottom, controls for playing or paused media beneath. Use consistent Ubuntu Sans and white text; font and tint are provisional. A precomposited wallpaper is true localized image blur, not dynamic backdrop blur or a desktop screenshot.

The native manual fade crossfades the desktop snapshot into the designed wallpaper with widgets, then reverses after valid PAM authentication. Native fades do not implement the requested sequential blur radius and independent widget timeline; do not claim they do. The user explicitly prefers official packages and rejected a third-party Quickshell installation. Animated artwork and true sequential/live blur remain deferred. The exact user's wallpaper is not available to the agent; the local renderer uses it on the laptop. Native 1920x1200 geometry targets the known eDP-1; other aspect ratios need a future layout adaptation.

### Media card refinement

Keep the accepted inset panel and Pikachu wallpaper geometry. Place weather at +16% vertical center offset, between the date (+23.6%) and photo (+2.5%); battery moves below authentication, with the media card at -30.5%. The new reference's horizontal dark rounded media card is adapted to the existing left panel, not moved to the right. 376 native pixel wide, 104 native pixel tall visible strip, artwork on left, compact title/artist and progress with elapsed/total time in the middle, native clickable previous/toggle/next labels at the right. Gold progress accent and dark slate card tint are provisional. Card shows while a player is playing or paused and goes transparent when none remains. The locally generated image is square/transparent outside the visible strip because Hyprlock 0.9.2 scales the smaller image dimension to size. Native label click handlers do not accept metadata as executable markup. No remote artwork requests or notification display. Actual placement/rendering must be checked on the laptop.

### Owner feedback at 996bb32

The supplied laptop photo shows the native fade is working (owner report), the weather is correctly above the avatar, and the revised media card is visible with local cover art. The three clickable labels were offset too far right, including the next icon outside the card. The card's 376px size uses native framebuffer pixels, while the old percentage offsets were computed against the 1536px logical viewport. On eDP-1 (1920 native pixels) use card-local centers 268/307/346, resulting in -26.53%/-24.50%/-22.47% center-relative x positions. Keep y and card proportions unchanged. Reduce localized blur to radius 24, keep tint 46% unchanged; manual linear fades 900/700ms. Battery text and vector battery indicator are rendered together, centered on the previous battery row, with proportional fill and state colors. No icon font required. Other layout unchanged.

### Manual-city weather integration

Keep the current weather row at +16% (between date and profile). Display a short icon, rounded Celsius and English condition at that position; add a smaller city-only label at +13% (provider credit in WEATHER.md). Miami, Florida is explicitly selected. Cache-only rendering: unavailable and Cached states are intentional. No other widget positions, wallpaper, blur or fade changes in this milestone.

### Avatar spacing refinement

Move the avatar center from +6.5% to +2.5% of the screen height, downward by 4 percentage points (48 native pixels on eDP-1). The username stays at -5%, and the weather and city stay at +16% and +13%. Center-to-center avatar/username distance is now 7.5% versus 10.5% to the city line and 13.5% to the weather row. Keep the optional local photo, fallback silhouette and circular frame aligned at the same coordinates in both lock profiles. All other layout and visual settings remain unchanged.

## Phase 04 — Approved visual identity

**Modern minimalism.** Each selected wallpaper is the sole source of its own palette. As corrected by the owner in Phase 05, all project-controlled desktop components consume one desktop palette, and all lock-screen components consume a separate lock palette, each with at most four colors. Do not use additional component palettes, fixed black/white neutrals, default multicolor status indicators or arbitrary extra accent shades as theme colors. Prefer restrained surfaces, frosted glass with selective transparency and blur, subtle borders, rounded corners and smooth animations. Consistency matters more than individual components having distinctive colors.

The four-color cap concerns distinct configured base RGB swatches, not individual pixels in the wallpaper, profile photo, album artwork or arbitrary application content. Alpha, blur, antialiasing and compositing may naturally produce other displayed pixel values, without introducing additional configured swatches. Where controllable, monochrome icons and status indicators use palette colors. Ensure state remains understandable through text, icon shapes and fill levels even when colors are shared. Do not compromise lock coverage or authentication to achieve visual transparency.

The approved role mapping is one dominant surface color, one contrasting foreground color, one primary accent, and one secondary accent/border color. Roles may alias a color, so fewer than four colors are permitted. Option B is approved: extract dominant colors from the active wallpaper, adapt brightness and saturation for contrast, and choose light/dark mode adaptively. Validate readability, especially on translucent surfaces. The concrete extraction algorithm, contrast thresholds and failure handling remain implementation decisions. A wallpaper that cannot produce a usable palette must not silently introduce unrelated fallback colors; the failure/recovery policy must be defined before implementation.

Use two palette artifacts, one per context, generated by the same extraction implementation. Changing the desktop or lock wallpaper must regenerate and propagate only its own palette without manually editing each component. Current native lock geometry and authentication remain intact; its old fixed colors are provisional and must be migrated, including the frosted panel, labels, inputs, media card and battery indicator. Wallpaper selection and palette implementation are the next milestone; no new runtime colors or dependencies are introduced by this decision.

### Final approved styling defaults

- Moderate transparency with readability prioritized; soft consistent background blur and restrained frosted surfaces.
- Subtle thin borders, subtle shadows, rounded corners and balanced uncluttered spacing.
- Minimalist monochromatic theme icons; gradients may only interpolate the shared palette colors.
- Smooth deceleration without exaggerated bounce. Exact animation curves, durations, geometry and opacity values are decided/tested in their respective phases.

These defaults and adaptive extraction are owner-approved. Phase 04 design decisions are complete. Phase 05 establishes wallpaper selection and the independent runtime palettes; no implementation is claimed here.

## Phase 05 — Approved wallpaper experience

One manual graphical picker with image previews for static wallpapers in ~/Pictures/Wallpapers. No rotation or animated wallpapers for now. Choose desktop wallpaper and lock artwork separately. All monitors share the same desktop selection; changing it should regenerate/propagate the four-color adaptive palette automatically. Instant switching is accepted for now using Hyprpaper; smooth crossfade remains a future enhancement contingent on suitable native support in official Ubuntu packages. Style the independently selected lock screen using its own wallpaper-derived palette, including the glass panel and widgets. A lock selection updates the lock image and palette only; a desktop selection leaves both unchanged. Preserve readability and state cues on either image. Initial Hyprpaper/Rofi integration implemented; picker styling and live lock appearance await device acceptance. Future transition duration remains pending.

Phase 05: the desktop borders and thumbnail picker use desktop colors, both lock profiles and local widgets use lock colors. Existing geometry is retained; lock glass tint adapts to maintain readability.

## Phase 06 — Space-efficient tiling

Favor usable application area over decorative spacing. Use a one-pixel border and one-pixel inner/outer gap parameters; retain current palette-dependent border colors. The existing corner radius and other decoration options remain unchanged until selected. Confirm visible spacing on the 125%-scaled display.

## Phases 06–07 — Approved appearance and motion

Preserve compact geometry. Tiled windows use 6px squircle corners and no drop shadow; floating windows use 10px corners and a soft 8px, 20%-opacity shadow drawn from the darkest desktop palette swatch. Focus uses primary border, inactive uses secondary at 30% alpha. Opt utilities into restrained frosted glass (95% focused, 90% unfocused, floating 95%); keep work/media content and fullscreen opaque. Terminal-native background-only transparency and application themes are later work. Blur size 6, two passes, noise 0.005; no inactive dimming.

Use short decelerating non-bouncing motion. Open 200ms/close 150ms at 96% scale plus fades, shared resize/rearrangement 180ms, horizontal workspace slide 250ms, scratchpad 200ms fade (native scale unavailable), focus/borders 150ms, layer/popup fades 120ms. Maintain existing wallpaper and lock-screen transitions.

## Phase 08 — Status bar references and interaction

| Reference filename | Adopt |
|---|---|
| cool_bar_design.webp | One narrow centered continuous rounded gradient bar; approximate 80% width, not its module order or literal colors |
| media_player_cava_bar.webp | Compact live audio visualizer with track identity |
| media_popup_bar.webp | Hover media card with cover art, metadata, progress and transport controls |
| menu_status_icons_right.webp | Hover quick-settings panel below the right icon group with sliders and compact control tiles |

Order: workspace-purpose icons, media, focused app name at exact screen center, CPU/GPU and other system metrics, date/time, communication icons, Bluetooth, audio, Wi-Fi, battery. Owner accepts filled active/outlined occupied/subdued empty/pulsing urgent workspace states, with no numeric labels. Use only desktop palette swatches for gradient, foreground, icons, outlines and both popup surfaces. Images and application content are exempt as before. Target compact proportions and readable translucent glass; proposed exact dimensions/spacing and popup controls are not final. Popovers must be interactive on hover, not passive tooltips. See DECISIONS.md for backend constraint and pending choices.

### Click-triggered menu refinement

Owner accepts click instead of hover for Waybar. Requested slow staged expansion remains the target: vertical expansion 800ms, widening 800ms, content fade 600ms. Native menu limitations: no guaranteed geometry animation, album art/progress slider or grid/brightness slider. First implementation is rounded palette glass GtkMenu with discrete actions and an experimental slow content fade (600ms delay + 1200ms easing), pending repeated-opening verification. Retain reference aspirations rather than claim unsupported behavior. Native bar width targets about 80% on eDP-1, 28px height, 8px rounding and 11px font for compact fit. Gradient mixes existing surface with palette accents; adjust opacity for readability. No changes to lock-screen appearance.

### Right popup layout refinement (owner reference)

Use menu_status_icons_right(1).webp for geometry and control positioning only. Current desktop palette, typography and styling remain. Compact top battery and utility row; two horizontal sliders; four rows of paired tiles with split arrow segments at the same places as the reference. The right popup is approximately 334x356 logical px, right-aligned beneath Waybar. Controls fade only after the thin strip extends down and expands leftward to full width. The owner accepted the layout and selected 200/200/500ms, replacing the slow 800/800/600ms trial. Closing reverses the same sequence: fade out, narrow, contract upward. Click the opening icon again to trigger it. Preserve media popup and the bar itself. Unsupported tiles are visibly inactive. Exact rendering needs device review.

Right quick-settings refinement: retain 900ms staged opening, eliminate closing fade and use immediate content disappearance followed by 200ms narrowing and 200ms upward contraction. Ordinary click outside closes the panel. Transparent modal dismissal surfaces do not add visible dimming or alter the approved panel design.

Quick-settings header refinement: preserve the approved style and button size; insert a sign-out glyph immediately between lock and shutdown. The far-right power glyph now powers off the computer instead of opening settings. Battery and power-mode tile keep their prior settings links.
