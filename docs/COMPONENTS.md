# Component inventory

Status: confirmed installed/running, configured but unverified, provisional, or undecided. Package versions are not assumed.

| Component | Current selection / version | State | Config / integration |
|---|---|---|---|
| OS | Ubuntu 26.04.1 LTS | Confirmed | Outside project |
| Kernel | 7.0.0-44-generic (observed) | Confirmed | Outside project |
| Desktop fallback | GNOME 50.1 / Mutter | Installed | Do not manage |
| Login manager | GDM | Retained | Do not manage |
| Compositor | Hyprland 0.53.3, Ubuntu package 0.53.3+ds-4 | Running; overlay pending acceptance | config/hypr/conf |
| Graphics | Intel i915 + NVIDIA RTX 5050 Mobile, 620.73.04 | Drivers working; PRIME on-demand | Outside project |
| Panel | eDP-1, 1920x1200@165 | 125% target pending | 10-monitors.conf |
| Input | XKB br default ABNT2, click focus | Pending | 20-input-layout.conf |
| Workspaces | Hyprland built-in 1-10 + scratchpad | Pending | 30-workspaces.conf |
| Terminal | Kitty | Installed, provisional appearance/choice | Super+T |
| Browser | Firefox | Provisional; verify installed | Super+B |
| File manager | Nautilus | Provisional; verify installed | Super+E |
| Shell | Bash 5.3.9 (observed) | Current, not final choice | Not managed |
| Desktop portal | xdg-desktop-portal-hyprland | Installation requested; runtime not tested | Outside current overlay |
| Network/audio | NetworkManager/PipeWire retained if present | Not managed | Outside project |
| Bar/dock, wallpaper, notifications, launcher | Undecided | Not managed | Future |
| Lock screen/idle | Undecided | Not implemented | Priority after Phase 02 |
| Widgets, music, screenshot, clipboard, theme/fonts/icons | Undecided | Not managed | Future |

## Deployment dependencies
- Git for fetching; gh optional for private-repository authentication (SSH also works).
- Bash, coreutils (cp, mv, mktemp, date, etc.), grep, flock (util-linux), hyprctl.
- Kitty for terminal binding. Firefox/Nautilus bindings require those executables.
- No npm, Python, Docker, custom framework, or additional packages needed for the current scripts.
- Version-match references: https://wiki.hypr.land/0.53.0/configuring/variables/, https://wiki.hypr.land/0.53.0/configuring/workspace-rules/, https://wiki.hypr.land/0.53.0/configuring/binds/, https://wiki.hypr.land/0.53.0/configuring/dwindle-layout/.
- XKB: the installed symbols file (normally /usr/share/X11/xkb/symbols/br) defines the default Brazilian ABNT2 symbols. See https://xkeyboard-config.freedesktop.org/doc/symbols/.
