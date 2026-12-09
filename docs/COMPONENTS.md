# Component inventory

Status: confirmed installed/running, configured but unverified, provisional, or undecided. Package versions are not assumed.

| Component | Current selection / version | State | Config / integration |
|---|---|---|---|
| OS | Ubuntu 26.04.1 LTS | Confirmed | Outside project |
| Kernel | 7.0.0-44-generic (observed) | Confirmed | Outside project |
| Desktop fallback | GNOME 50.1 / Mutter | Installed | Do not manage |
| Login manager | GDM | Retained | Do not manage |
| Compositor | Hyprland 0.53.3, Ubuntu package 0.53.3+ds-4 | Running; overlay applied, manual acceptance pending | config/hypr/conf |
| Graphics | Intel i915 + NVIDIA RTX 5050 Mobile, 620.73.04 | Drivers working; PRIME on-demand | Outside project |
| Panel | eDP-1, 1920x1200@165 | 125% observed | 10-monitors.conf |
| Input | XKB br default ABNT2, click focus | Config values verified; manual tests pending | 20-input-layout.conf |
| Workspaces | Hyprland built-in 1-10 + scratchpad | Persistence verified; shortcut tests pending | 30-workspaces.conf |
| Terminal | Kitty | Installed, provisional appearance/choice | Super+T |
| Browser | Firefox | Provisional; verify installed | Super+B |
| File manager | Nautilus | Provisional; verify installed | Super+E |
| Shell | Bash 5.3.9 (observed) | Current, not final choice | Not managed |
| Desktop portal | xdg-desktop-portal-hyprland | Installation requested; runtime not tested | Outside current overlay |
| Network/audio | NetworkManager/PipeWire retained if present | Not managed | Outside project |
| Wallpaper backend / graphical picker | Hyprpaper 0.8.3-1 + Rofi 2.0.0-0.2 (selected) | Official APT candidates confirmed; integration implemented, device acceptance pending; instant switching, crossfade deferred | ~/Pictures/Wallpapers; separate desktop and lock selections |
| Bar/dock, notifications, launcher | Undecided | Not managed | Future |
| Screen locker | Hyprlock (Ubuntu candidate 0.9.2-1build4, confirmed) | Implemented; install/test pending | rice-ubuntu-1-lock.conf |
| Idle manager | Hypridle (Ubuntu candidate 0.1.7-2, confirmed) | Four idle actions reported working; background startup pending device acceptance | hypridle.conf; session helper idle-start; private runtime log |
| Brightness control | systemd-logind SetBrightness via existing busctl; brightnessctl retained for read-only/legacy use | Direct logind API confirmed; helper retest pending | intel_backlight, managed rice-ubuntu-1-brightness.py |
| Media controls | playerctl (version not confirmed) | Install/test pending | MPRIS rounded card, local art, title/artist, read-only progress and native clickable controls (playing/paused) |
| Weather | Open-Meteo public noncommercial API, Miami, Florida | Owner reports working; city-only label retest pending | Python standard library; manual TOML and private cache; Hyprland session worker |
| Lock wallpaper compositor | Python 3 + Ubuntu python3-pil | Implemented; install/acceptance pending | scripts/render-lock-background.py; local state/assets |
| Advanced lock UI | Quickshell | Rejected for current project | Not available in owner's official APT sources |
| Widgets, music, screenshot, clipboard, theme/fonts/icons | Undecided | Not managed | Future |

## Deployment dependencies
- Git for fetching; gh optional for private-repository authentication (SSH also works).
- Bash, coreutils (cp, mv, mktemp, date, sha256sum, etc.), grep, flock (util-linux), hyprctl.
- Kitty for terminal binding. Firefox/Nautilus bindings require those executables.
- Python 3 and python3-pil from the official Ubuntu repositories generate the wallpaper during apply and render local media and battery widgets at lock time. No npm, Docker, or custom UI framework.
- Version-match references: https://wiki.hypr.land/0.53.0/configuring/variables/, https://wiki.hypr.land/0.53.0/configuring/workspace-rules/, https://wiki.hypr.land/0.53.0/configuring/binds/, https://wiki.hypr.land/0.53.0/configuring/dwindle-layout/.
- XKB: the installed symbols file (normally /usr/share/X11/xkb/symbols/br) defines the default Brazilian ABNT2 symbols. See https://xkeyboard-config.freedesktop.org/doc/symbols/.

- The battery indicator uses the existing Python/Pillow widget renderer and Linux sysfs; no additional dependencies or icon fonts.

- Weather uses the existing Ubuntu Python 3 standard library (tomllib, urllib, JSON, fcntl); no additional packages or SDK.

- Idle brightness uses existing busctl and Python standard library; no privilege or package change. Device is explicitly the verified Intel internal panel, not a generic GPU selection.

- Independent dynamic palettes: implemented in scripts/wallpaper.py; independent four-role desktop and lock manifests, initial desktop borders and Rofi plus lock profile and widget adapters. Future component adapters and live acceptance pending. See WALLPAPERS.md.

- Window geometry: native Hyprland compact spacing in config/hypr/conf/80-window-appearance.conf (border_size/gaps_in/gaps_out all 1). Actual display acceptance pending; palette colors remain in 70-wallpaper-theme.conf.

- Window appearance and motion: native Hyprland 0.53.x decoration/rules in 80-window-appearance.conf and transitions in 90-animations.conf. No dependencies. Desktop palette supplies border and shadow colors; app-specific opacity uses class rules, actual classes and rendering to verify on device.

- Phase 08 bar: backend not yet selected. Official archive candidates Waybar 0.15.0-1 and CAVA 0.10.7+dfsg-1; exact native Waybar CAVA support and laptop APT candidates pending verification. Waybar passive tooltips/click actions do not fulfill interactive hover card requirement. Packaged Python/GTK Layer Shell bindings are a possible custom UI alternative; no dependency installation approved yet.

- Phase 08 initial status bar: Waybar 0.15.0-1, standalone CAVA 0.10.7+dfsg-1 and Ubuntu fonts-font-awesome selected; laptop installation and native acceptance pending. Generated named bar JSONC, CSS, GtkMenu XML and CAVA config under Hyprland config directory; helper uses existing Python/playerctl/logind. Native click menus, not rich hover cards. No custom GTK framework.

- Right quick settings: one on-demand GTK3 Layer Shell helper, official Ubuntu python3-gi / gir1.2-gtk-3.0 / gir1.2-gtklayershell-0.1 (resolute candidate 0.10.0-1). No second bar or persistent daemon. Reuses desktop palette and existing 11px typography; slider actions use PipeWire and verified Intel logind API. Native right-click system menu is fallback if GUI dependencies are absent. Actual device installation/acceptance pending.

- Quick-settings motion: owner-approved 200/200/500ms opening, reverse close and same-icon toggle. Existing helper and Waybar actions retained; no new dependency or component. Opening/layout positive owner feedback; reverse render and click ordering pending.

- Quick-settings dismissal: geometry-only closing, temporary transparent overlay per active output, no keyboard grab, no exclusive reservation or persistent listener. Existing GTK/Layer Shell dependency and popup helper reused. Actual Wayland input routing pending.

- Picture-in-picture: native Hyprland static float/pin defaults for recognized initial PiP titles in 80-window-appearance.conf; Firefox-only initial size 368x207 logical px for progress-bar visibility. Existing Super+V, Super+Shift+P and manual resizing remain available. No separate helper or dependency.

- Quick-settings session controls: existing GTK header, existing Python bar helper and built-in systemctl/loginctl. Direct sign-out targets the calling login session; shutdown respects normal inhibitor and authorization policy. No new packages or sudo.
