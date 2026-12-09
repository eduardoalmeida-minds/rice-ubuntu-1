# Architecture

## Goals and boundaries
A modular, inspectable, reversible rice managed in Git, intended for AI-assisted iterative development. Ubuntu remains the base OS and GNOME is the recovery desktop. Hyprland is a separate Wayland session. This project does not manage system-wide configuration, drivers, network/VPN, account credentials, packages or boot settings today.

## Current architecture (implemented)
```text
GitHub main -> local checkout -> scripts/apply.sh
                                    |
                                    +-- config/hypr/conf/*.conf (ordered)
                                    |       |
                                    |       v
                                    |   generated rice-ubuntu-1.conf
                                    |
                                    +-- local pre-apply snapshot
                                    +-- append one managed source to hyprland.conf
                                    +-- hyprctl reload + configerrors
                                    +-- restore pre-apply files on failure

Hyprland -> existing base configuration + generated overlay
GNOME/GDM -> unchanged
```

The repo stores source files, not live state. The user's existing hyprland.conf remains the base. A generated overlay is loaded last and overrides only managed choices. Other local rules may interact with these choices; config validity does not prove all effective behavior. The laptop is the integration test environment.

| Module | Owns |
|---|---|
| 10-monitors.conf | Internal panel mode and scaling |
| 20-input-layout.conf | Keyboard layout, focus, Dwindle settings |
| 30-workspaces.conf | Numeric workspace names and persistence |
| 40-keybindings.conf | Explicit shortcut overrides and reserved keys |

All modules are hyprlang, not Lua. Read in lexicographic order; new modules must have one clear responsibility and avoid duplicate settings. Keep input/layout settings together for now. Workspace IDs 1-10 are the contract for the future bar and app routing. Avoid hardcoding duplicate maps in multiple places where a single source can suffice.

## Deployment contract
- Entry points: scripts/apply.sh (live session, target version), scripts/rollback.sh (live or TTY), scripts/check.sh (diagnostics). scripts/common.sh is shared mutation logic.
- Source root is resolved relative to the scripts, not the current working directory.
- Live config: `$XDG_CONFIG_HOME/hypr` or `~/.config/hypr`. Installer manages `rice-ubuntu-1.conf` and a single marked source line in `hyprland.conf`.
- State: `$XDG_STATE_HOME/rice-ubuntu-1` or `~/.local/state/rice-ubuntu-1`. Snapshots are private and local; latest records the most recent pre-apply snapshot.
- Before modifying files, build the overlay and capture both original files if present. The scripts use a lock, temporary files, and per-file replacement. This is not an atomic multi-file transaction or crash-safe journal; interrupted updates can require TTY rollback. They do not install dependencies or run as root.
- Reload and inspect configuration errors; if validation fails, restore the snapshot. Rollback restores files, not application runtime state, package versions or Git history.
- Automated tests use a temporary fake HOME/XDG and mocked hyprctl; they exercise deployment mechanics, not Hyprland parsing or visual behavior.

## Future architecture (not implemented)
```text
config/<chosen-component>/   Component-native configuration
assets/                     Approved, licensed wallpapers/icons
themes/                     Shared palette/tokens once selected
scripts/                    Deployment, verification and rollback
tests/                      Isolated automated tests
docs/                       Architecture, decisions, state and procedures
```

Possible component roles: compositor, status bar, wallpaper service, notifications, launcher, terminal, lock/idle, widgets, themes. Select actual applications in each phase; do not create placeholder directories for undecided tools. Maintain one owner per managed destination, add a dependency/preflight contract for each new component, and extend snapshot/restore coverage before deployment. Keep privileged dependency installation explicit. Prefer native configuration to a custom framework. Automatic routing, broader multi-component deployment and package management remain future work. Phase 05 adds the initial theme generator.

## Workflow
Owner chooses -> agent records decision -> implements approved change -> tests isolated mechanics -> commits to GitHub -> owner pulls/applies -> laptop acceptance -> status updated. See AGENTS.md and TESTING.md.

## Phase 03 extension (implemented, acceptance pending)

config/hypr/session contains the lock, idle and widget templates. apply renders @CONFIG_DIR@ and optional @PROFILE@ into fixed managed destinations in the existing Hyprland config directory. The overlay adds a manual Super+L shortcut (50-session-security.conf). A named lock config avoids touching default hyprlock.conf. The standard hypridle.conf path is used for compatibility with 0.1.7; an existing unmarked file or symlink is refused. Both snapshot and restore cover all four session files; legacy snapshots without them remove only known project-owned paths. Originally Hypridle was a foreground trial. Current deployments manage weather and Hypridle startup; see the lifecycle sections below. Runtime widgets use local data and fixed commands; no credentials or profile images are copied into Git. See SESSION_SECURITY.md.

### Wallpaper and native fade profiles

scripts/render-lock-background.py (Python + Ubuntu python3-pil) creates a 1920x1200 opaque image during apply, using the independently selected lock wallpaper and palette. Localized Gaussian blur, a rounded mask and tint are composited into the wallpaper; the rest remains sharp. Phase 05 rejects missing or invalid selections during preparation, before active config mutation. The generated asset is stored as a content-addressed PNG under the private state/assets directory. Both rendered profiles point to that immutable file; old snapshots retain references and assets are never automatically pruned. Generated assets are not source-controlled. The script does not read desktop screenshots. No dependency is installed by apply.

The existing shared config/hypr/session/rice-ubuntu-1-lock.conf template produces an immediate profile (animations disabled, no screenshot background) and an animated manual profile (native opacity fade in/out, immediate_render=false). Both use the same wallpaper, layout, PAM and widgets. Super+L selects animated manual locking; Super+Shift+L and auto-lock select immediate mode. Hyprlock itself may capture the desktop transiently for native fades; no screenshots are written by project scripts. The manual path has Hyprlock's built-in resource acquisition wait, not an additional scripted delay. No independent blur animation exists in 0.9.2. Templates and existing managed files retain snapshot/rollback coverage; no new managed destination beyond the immutable asset cache. Only the internal panel aspect ratio is validated by renderer tests.

### Media card and lock diagnostics

The new managed rice-ubuntu-1-media.py uses the existing Python/Pillow and playerctl dependencies. Apply creates a content-addressed transparent initial card in state/assets and renders @MEDIA_BLANK@ in both profiles. The wrapper creates an empty private per-lock runtime directory, passes RICE_LOCK_MEDIA_DIR to the real Hyprlock process and cleans up after it exits. Native image reload_cmd polls MPRIS, renders a transparent square PNG (only the horizontal card is painted), and stores selected player/status privately. Native labels read the selected status and run fixed previous/play-pause/next operations against that same player. No pre-lock media/network work, metadata-as-command, or remote artwork. Local file artwork is bounded and decoded only as an image; the generic fallback is drawn. Multiple players prefer playing, then the previously selected paused player. Polling uses bounded subprocess calls; layout, timer latency and player compatibility are not yet validated on hardware. Snapshots include the new managed Python source, and the immutable blank asset stays available to older snapshots.

Normal Super+L retains the animated profile. Super+Shift+physical L uses code:46; per-mode logs capture the mode and profile before launching, including earlier guard failures. Manual native linear fades are now 0.9s/0.7s, automatic/quick still disable animation. The owner confirmed native fade at 996bb32, but the alternate shortcut is not yet accepted; no independent staged blur support.

### Battery widget and geometry refinement

The existing rice-ubuntu-1-media.py helper now also owns the small native battery widget (historical filename retained for rollback compatibility). Its battery-render command reads sysfs, renders a proportional vector battery icon and centered status text, and reuses the per-lock private directory. It only rewrites the PNG when the state changes. Apply creates a separate immutable transparent battery placeholder to avoid sharing the initial texture with the media widget; both lock profiles receive @BATTERY_BLANK@. No new managed file or package. Existing shell battery command remains available for diagnostics. Native image size is in framebuffer pixels, so clickable labels' percentage offsets are calculated against 1920px (not logical 1536px). Keep renderer and template geometry synchronized if display mode or media size changes.

### Weather integration

config/hypr/session/rice-ubuntu-1-weather.toml stores the owner's manually selected city and coordinates. rice-ubuntu-1-weather.py is the only network/cache owner. Both are managed and covered by snapshot/restore; apply validates the staged TOML before modifying live files. 60-weather.conf starts the singleton worker on Hyprland login; successful apply dispatches it to the active compositor. The worker checks the compositor and managed files every minute and runs a bounded due-only refresh subprocess. No network in apply itself, check.sh, or lock-screen labels. The lock labels call read-only modes: show rejects invalid, expired or mismatched-location caches; location returns only the configured city. Provider credit is in WEATHER.md and the status command. Private generated cache survives rollback; worker stops after session/file removal is detected. No services or idle changes. See WEATHER.md for data contract, attribution, and recovery.

### Idle brightness correction

The owner confirmed direct brightnessctl writes fail with Permission denied, while logind's SetBrightness on the active session works for intel_backlight. The managed rice-ubuntu-1-brightness.py reads the confirmed device's brightness and maximum from sysfs (read only), uses busctl to request the dim/restore through the session API, and saves the prior requested brightness in a private per-Hyprland-instance runtime JSON file protected by flock. The 120-second listener calls dim/restore; all other listeners, inhibitors, sleep/lid policy and authentication are unchanged. Repeated dim does not overwrite the original; brightness already below 10% is not raised; deliberate manual changes are preserved. Failed restore retains state for retry. The state is runtime-only and not part of snapshots. Restore brightness before ending the foreground trial, applying or rolling back if dimmed. New managed helper participates in existing snapshot/restore and syntax preflight; busctl is checked as an existing systemd executable. No new package, root, group, udev or driver changes. The owner subsequently confirmed dimming works; see the background startup section below.

### Managed Hypridle background lifecycle

Hyprland exec-once calls the session helper's idle-start mode. A private flock prevents duplicate managed launches; the wrapper refuses a second user Hypridle, sets RICE_MANAGED_HYPRIDLE=1 and invokes hypridle -c with the explicit config. Logs are in $XDG_RUNTIME_DIR/rice-ubuntu-1-hypridle.log. The deployment lifecycle uses exact process arguments, ownership marker and current instance signature in /proc before stopping the sole managed daemon. Foreign, multiple and foreground instances are refused. Stage and snapshot first, restore brightness before mutation, then dispatch startup after successful apply or live rollback/recovery only when the overlay opts in. Offline rollback cannot stop a running daemon. Dispatch acceptance does not prove readiness; check the process and log. No policy, timeout, inhibitor, GNOME or privilege changes.

### Shared theme contract (Phase 04–05)

The owner has approved two independently generated wallpaper-derived palettes with at most four distinct RGB swatches each: a shared desktop palette and a lock-screen palette shared by Hyprlock and its generated panel/media/battery assets. Phase 05 establishes separate persistent desktop and lock-screen image selections and two generated palette artifacts, produced using the same local extraction/validation implementation. Each component consumes the artifact for its own visual context via native configuration or an existing renderer; do not independently extract per-component colors or hard-code extra swatches. Opacity, blur and compositing may reuse base colors. Approved roles are surface, foreground, primary accent and secondary accent/border, with aliases allowed. The owner selected adaptive extraction (option B): derive dominant colors from the current wallpaper, allowing brightness and saturation adjustments for readability, and choose light/dark appearance adaptively. Validate contrast, including on translucent surfaces, and maximum distinct color count before activating a theme. Define failure/rollback handling so wallpaper and palette cannot become inconsistent; keep generated artifacts and local wallpaper out of Git, retain snapshot/restore coverage, and keep theme generation outside lock acquisition/authentication. No additional package, service, directory or implementation selected here. Choose the extraction implementation, validation thresholds, wallpaper lifecycle and failure/recovery mechanisms during Phase 05; preserve official Ubuntu package constraint and current tested session policy.

### Phase 05 wallpaper lifecycle (implemented, acceptance pending)

Select static images manually from ~/Pictures/Wallpapers with a graphical thumbnail picker. All desktop outputs use the same selected image; lock-screen artwork is selected independently. A desktop selection triggers desktop palette generation and propagation and native Hyprpaper wallpaper switching (instant for now), leaving the lock artwork and palette unchanged. A lock selection regenerates its own palette and derived lock background and widget assets without changing the desktop wallpaper or palette. Each wallpaper/palette pair is activated and recovered coherently; the four-color cap applies independently to each context. No automatic rotation. Stage image decoding, palette/contrast validation, derived assets and native component configs before activation; retain the prior usable selection/theme on failure, and preserve rollback and existing lock/idle behavior. Selection persistence and staged activation are implemented. No theme generation during locking. Actual transitions and daemon readiness require device testing.

Candidate investigation: Ubuntu 26.04 (resolute) officially packages Hyprpaper 0.8.3-1 and Rofi 2.0.0-0.2. Hyprpaper's version-matched configuration documents static images and IPC, but native smooth crossfade has not been verified. Check the laptop APT candidates for hyprpaper, rofi, swww and awww before selecting tools. Do not assume an unavailable package can be installed from official sources. References: https://packages.ubuntu.com/resolute/hyprpaper ; https://packages.ubuntu.com/resolute/rofi ; https://wiki.hypr.land/0.53.0/hypr-ecosystem/hyprpaper/ .

Owner APT output confirms both candidate versions and absence of swww/awww. Native crossfade is not supported by available Hyprpaper; upstream shader-transition proposal https://github.com/hyprwm/hyprpaper/pull/371 remains open. Owner subsequently approved deferring crossfade if a suitable officially packaged backend is unavailable. Hyprpaper 0.8.3-1 and Rofi 2.0.0-0.2 are selected for Phase 05; instant switching is accepted for now. Swaybg is also packaged but does not provide native crossfade; wpaperd supports transitions but explicitly does not support Hyprland upstream. SWWW/AWWW were unavailable in the owner's APT output. Revisit when an appropriate official package supports native crossfades. No custom frame-generation workaround or external repositories. Runtime integration is implemented; laptop installation and acceptance pending. References: https://github.com/danyspin97/wpaperd ; https://wiki.hypr.land/0.53.0/useful-utilities/wallpapers/ ; https://github.com/hyprwm/hyprpaper/pull/371 .

### Phase 05 implementation

`wallpaper.py` generates separate persistent desktop/lock TOML manifests and immutable PNG assets. `70-wallpaper-theme.conf` applies desktop border colors and Hyprpaper startup; Rofi consumes desktop colors, both lock profiles and media/battery/lock background/avatar renderers consume lock colors. The existing snapshot/restore path now includes the manifests and named backend config. `wallpaper-lifecycle.sh` checks exact process identity and session before signaling; rejects competing daemons. Hyprpaper restarts only for desktop config changes or missing process. Dispatch acknowledgement is not readiness. The existing lock policy and geometry remain unchanged; 24px blur and tint starting at 46% adapt for foreground contrast. No new shortcut, custom transitions or global application theme. See WALLPAPERS.md.

### Phase 06 window geometry

80-window-appearance.conf owns the three native border/gap dimensions. The separate 70-wallpaper-theme.conf retains ownership of palette-dependent border colors and wallpaper startup. The new module joins the existing generated overlay and is included in its snapshot/restore contract. No new managed destination, dependency or runtime service.

### Phases 06–07 appearance and motion

80-window-appearance.conf owns compact dimensions, decoration options and dynamic window rules. 70-wallpaper-theme.conf owns desktop border colors. Apply reads the validated desktop palette through wallpaper.py darkest and substitutes @DESKTOP_DARKEST@ from its existing four roles by minimum relative luminance. No additional palette swatch, manifest field or managed path. The separate 90-animations.conf owns native animation settings. Both modules use the existing staged overlay, snapshot and restore path. Application background theming remains deferred to later components.

### Phase 08 status bar (planned)

One desktop-palette consumer with compact exclusive top reservation, actual centered focused app name, workspace state/purpose icons, reactive media, bounded hardware telemetry and right status icons. Interactive hover popovers require a backend exposing pointer enter/leave and usable controls; native Waybar config alone does not satisfy this. Investigate official GTK Layer Shell/PyGObject and CAVA if approved, or a native bar with explicitly approved interaction compromises. Reuse existing MPRIS behavior and logind brightness API as appropriate; keep media/control UI outside lock acquisition. Add managed destinations, lifecycle, snapshot/recovery and tests before implementation. No global theme or lock palette changes.

### Phase 08 initial native bar implementation

95-status-bar.conf owns Waybar layer blur and startup. scripts/render-bar.py reads the staged desktop manifest and generates five owned files (JSONC, CSS, media/system menus, CAVA config); rice-ubuntu-1-bar.py is a managed session helper. All are in the existing Hyprland config directory and snapshot/restore inventory; no standard Waybar files are overwritten. Native Waybar receives explicit config/style arguments. Managed bar lifecycle validates argv and session ownership, refuses conflicting processes and restarts only if bar files changed. CAVA uses the default output monitor through PulseAudio compatibility, bounded 15fps raw ASCII stream; only active playing MPRIS launches it. No network or microphone capture. Native CSS uses validated palette-only colors and opacity, with slow content-fade trial. The click menus are discrete action lists; rich cards and staged geometry remain deferred. Dispatch acknowledgement is not readiness. See STATUS_BAR.md.

### Phase 08 right quick-settings popup

The named managed rice-ubuntu-1-quick-settings.py is an on-demand GTK3 Application on a non-exclusive overlay layer (namespace rice-quick-settings). It loads existing generated Waybar CSS, which now includes only scoped panel styles, and reads the same configured right margin. Waybar right-side modules launch it on left click; native menu on right click remains the fallback. Its session-specific D-Bus name supports a single popup, toggle and close request; no general process signaling. The layer is below lock and uses its own staged bounds/content animation rather than global compositor animations. Read-only local state and guarded explicit actions use bounded subprocesses and the existing bar helper; brightness uses the known logind API. Only while open does it sample state. The added managed helper is in snapshot/restore and bar change detection; close requested before updates. No new palette, daemon, service, lock changes or external framework. See STATUS_BAR.md.

Quick-settings animation refinement: a single reversible PopupMotion playhead drives opening and closing through the same animation function. Ordinary click/focus/Escape/successful dismissing actions request close; the GTK surface remains alive until the reverse playhead reaches zero. Duplicate close requests are idempotent, pending slider timers are canceled and no new actions are accepted during closing. Explicit deployment D-Bus close and observed lock state still destroy immediately. No added managed files or dependencies.

Outside-click refinement: temporary rice-quick-dismiss overlay windows use all four anchors and exclusive zone -1 on each active output, keyboard mode NONE, no blur and no lock coverage. The main panel retains its existing anchored geometry and zone 0. Hyprland 0.53.3 sorts layer order descending and hit-tests in reverse; order 1 for dismissal windows and -1 for the panel puts panel content above the transparent dismissal surfaces. Pointer events outside are consumed only during popup lifetime. Destroy all surfaces with the panel; output topology changes close immediately. Closing playhead skips the content fade and runs only the geometry stages (400ms). No global bindings, background listeners, new managed files or dependencies.

### Phase 08 focused application normalization

The existing scripts/render-bar.py generator owns all focused-name behavior through focused_app_rewrites(). It emits native hyprland/window rewrite rules with an explicit capture-free alias map and a nonoverlapping reverse-domain fallback. The module remains event-driven inside Waybar; no separate process, polling interval, managed destination, dependency or lifecycle change. The existing apply path generates the named bar config, detects changes and restarts the owned bar when required; rollback remains unchanged. See STATUS_BAR.md.

### Picture-in-picture defaults

80-window-appearance.conf owns the native initial-title float/pin rule for PiP; 40-keybindings.conf still owns the manual float and pin dispatchers. The new rule uses the existing generated overlay and snapshot/restore path. No additional process, package, managed path or window-title listener. Static matching is limited to recognized initial PiP titles; ordinary browser windows are not deliberately matched by class alone.

Firefox PiP sizing is a separate static rule in 80-window-appearance.conf using both initial_class and initial_title and native size 368 207. Generic PiP float/pin remains independent; no new file, service, browser modification or dynamic resize constraints. Existing apply and rollback own the rule.

### Quick-settings session actions

The tracked quick-settings helper's header_actions() provides ordered icon callbacks. The existing bar helper system_action() handles two explicit actions through normal systemd/logind commands: shutdown and termination of the calling login session. The existing async worker bounds execution and prevents concurrent button actions. Neither action is triggered by construction/deployment or added to the native fallback menu. No new managed paths or lifecycle changes; the existing apply/rollback inventories already include both helpers.
