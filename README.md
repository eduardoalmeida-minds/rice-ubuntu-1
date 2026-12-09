# rice-ubuntu-1

Personal Ubuntu / Hyprland dotfiles. GitHub is the source of truth; the laptop pulls and applies reviewed changes. Target: Ubuntu 26.04.1 LTS, Hyprland 0.53.3 (hyprlang, not Lua).

## Start here

For AI coding agents, [AGENTS.md](AGENTS.md) is mandatory. Read [architecture](docs/ARCHITECTURE.md), [confirmed decisions](docs/DECISIONS.md), [current status](docs/STATUS.md), [component inventory](docs/COMPONENTS.md), and [roadmap](docs/ROADMAP.md) before making changes. Visual references and open choices are tracked in [design notes](docs/DESIGN.md).

## First installation (as your normal user)

If needed, install Git and GitHub CLI with `sudo apt install git gh`, then authenticate using `gh auth login` and `gh auth setup-git` (or use an existing SSH configuration).

```bash
git clone https://github.com/eduardoalmeida-minds/rice-ubuntu-1.git ~/Workspace/rice-ubuntu-1
cd ~/Workspace/rice-ubuntu-1
bash scripts/apply.sh
```

Run apply from a terminal inside Hyprland. No root privileges, package installs, driver changes, or network downloads are performed by the scripts. Review changes before applying.

## Phase 03 and 05 prerequisites

```bash
sudo apt install hyprlock hypridle brightnessctl playerctl python3-pil hyprpaper rofi
```

Read [session security](docs/SESSION_SECURITY.md) before first lock and idle trial. Apply will refuse missing or incompatible dependencies. Hypridle now starts in the background after apply and at Hyprland login. Stop the old foreground trial with Ctrl+C before the first update.

## Every update

```bash
cd ~/Workspace/rice-ubuntu-1
git pull --ff-only && bash scripts/apply.sh
```

To download without applying: `git pull --ff-only`.

## Diagnostics and tests

```bash
bash scripts/check.sh
python3 tests/wallpaper.py
bash tests/wallpaper-lifecycle.sh
python3 tests/lock_background.py
python3 tests/lock_media.py
python3 tests/weather.py
python3 tests/brightness.py
bash tests/idle-lifecycle.sh
bash tests/deployment.sh
```

The diagnostic reads current configuration/runtime information without applying changes. The tests run in temporary directories with mocked hyprctl; they do not test the actual desktop. See [acceptance tests](docs/TESTING.md).

## Recovery

```bash
cd ~/Workspace/rice-ubuntu-1
bash scripts/rollback.sh
```

Rollback restores the main config, managed overlay and session configuration files from the most recent apply snapshot. If the desktop is unusable, press Ctrl+Alt+F3, log in, run the same rollback command, then return to Hyprland or log into Ubuntu/GNOME. Backups are in `$XDG_STATE_HOME/rice-ubuntu-1/backups` (default `~/.local/state/rice-ubuntu-1/backups`), never in Git. You may pass an earlier snapshot directory name to rollback. A snapshot captures the pre-apply state; repeated rollback without selecting a different snapshot restores the same state.

## Scope

- Existing GNOME/GDM, graphics drivers, base Hyprland configuration, touchpad bindings and multimedia settings stay intact. Workspace swipe distance and completion threshold are explicitly tuned in 20-input-layout.conf.
- Existing hyprland.conf is retained. The installer appends a marked source directive and generates one managed overlay from the modular files in config/hypr/conf.
- Explicitly overridden shortcuts are unbound before rebinding. Other original bindings remain.
- No third-party dotfile scripts, secrets, VPN materials, or personal credentials belong in this repository.
- Manual locking and all four idle actions are owner-reported working; background startup and remaining security checks need device verification; application routing, launcher and screenshot tools remain unimplemented. **Do not leave this Hyprland session unattended without a working locker.**
- Firefox and Nautilus are provisional shortcuts; if not installed, those shortcuts won't launch anything.
- This initial configuration requires testing on the actual laptop. See [test checklist](docs/TESTING.md).

See [troubleshooting](docs/TROUBLESHOOTING.md) for recovery and [changelog](CHANGELOG.md) for history.

## Lock screen

Super+L starts the redesigned manual lock with native fades. Super+Shift+L (or the direct quick-lock wrapper command) is the immediate fallback. The full-screen background is generated locally from the independent lock wallpaper and palette, with an inset rounded frosted module. Change it with the picker. Generated images remain in private state/assets for rollback. The manual native fade can briefly show the previous desktop and resource gathering may take up to two seconds; use the quick lock when privacy is important. Exact independently timed blur/fade is not supported by Hyprlock 0.9.2. See [session security](docs/SESSION_SECURITY.md#revised-wallpaper-design-and-manual-animations). Managed idle autostart is enabled.

The lock screen now includes a local player card which stays present when playback is paused. Track information and local artwork are visible while locked. Weather sits below the date. The quick-lock shortcut uses the physical L key code; `scripts/check.sh` reports available per-mode launch diagnostics. Native fade is owner-confirmed at 996bb32; current tuning is 900ms in and 700ms out, not an exact staged blur. The battery icon reflects charge and the media buttons are aligned for the native 1920px viewport.

## Weather

Miami, Florida is the manually configured city. The separate Hyprland worker refreshes Open-Meteo data; the lock screen reads the local cache only. No automatic location detection or extra package. Change city and coordinates together in the tracked location TOML, then apply. See [weather integration](docs/WEATHER.md) for controls, attribution and offline behavior.

Idle dimming uses the existing systemd-logind SetBrightness API on the confirmed intel_backlight device. No sudo, permissions or driver changes. See SESSION_SECURITY.md for the quick dim/restore test and background startup and recovery.

## Visual identity (Phase 04)

Owner-approved: two independent wallpaper-derived palettes, each with at most four colors: a shared desktop palette and a separate lock-screen palette. Adaptive dominant-color extraction with brightness/saturation adjustments for contrast, adaptive light/dark appearance, and four shared roles (surface, foreground, primary and secondary accents). Modern minimalism, moderate frosted-glass transparency, soft blur, subtle borders/shadows, rounded corners, balanced spacing, monochrome icons, palette-only gradients and smooth decelerating animations without exaggerated bounce. Both independent palette pipelines and initial adapters for desktop borders, Rofi and the lock screen are implemented; later desktop components will adopt the desktop palette in their own phases. See [visual direction](docs/DESIGN.md#phase-04--approved-visual-identity) and [architecture](docs/ARCHITECTURE.md#planned-shared-theme-contract-phase-04).

## Wallpaper management (Phase 05)

Owner-approved: manual graphical picker with image previews, static images for now, library ~/Pictures/Wallpapers, one shared desktop wallpaper across monitors, independently selected lock-screen wallpaper, instant desktop wallpaper switching for now (smooth crossfade deferred until available through suitable official Ubuntu packages), and automatic palette propagation on wallpaper change. The desktop and lock-screen images are independent palette sources. Changing either image automatically regenerates its own palette without changing the other image or palette. Hyprpaper 0.8.3-1 and Rofi 2.0.0-0.2 are the selected official package candidates. Initial integration is implemented; laptop acceptance is pending. Install prerequisites separately with `sudo apt install hyprpaper rofi`. First apply prompts for the desktop image and retains the existing Pikachu lock image if present, otherwise prompts for the lock image too.

To change either wallpaper later:

```bash
python3 scripts/wallpaper.py pick
# Direct target selection:
python3 scripts/wallpaper.py pick desktop
python3 scripts/wallpaper.py pick lock
```

See [wallpaper management](docs/WALLPAPERS.md) for recovery and acceptance. No new shortcut assigned.

## Window appearance and animations (Phases 06–07)

One-pixel borders/gaps, squircle rounding, selective utility glass, wallpaper-derived floating shadows and short native ease-out transitions. Unknown apps retain full compositor opacity and content-first apps stay opaque. See docs/DECISIONS.md and docs/TESTING.md for the approved settings and native limitations. Device acceptance pending.

## Status bar (Phase 08 — initial native implementation)

Waybar with a continuous palette gradient, purpose-based workspace icons, real CAVA visualizer, centered friendly app name (native aliases and reverse-domain normalization) and telemetry/date/right status icons. Install `sudo apt install waybar cava fonts-font-awesome python3-gi gir1.2-gtk-3.0 gir1.2-gtklayershell-0.1` for the bar and reference-layout right quick-settings popup. The right panel uses two sliders, two-column tiles and 900ms staged opening and 400ms geometry-only closing; click the same status icon or anywhere outside the panel to dismiss it. The outside click is consumed; right-click when closed for the native fallback. The graphical header has distinct lock, sign-out and shutdown buttons; sign-out ends the current login session, shutdown powers off the computer. These are direct actions, so save work before clicking. The media menu remains unchanged. See [status bar](docs/STATUS_BAR.md) for setup, limitations and acceptance.

Run `python3 tests/bar.py`, `python3 tests/quick-settings.py` and `bash tests/bar-lifecycle.sh` for isolated assertions.

### Picture-in-picture

New windows with recognized Picture-in-Picture/PiP initial titles open floating and pinned, so they follow workspace changes on their current monitor. Firefox PiP targets a compact 368x207 logical-pixel opening size above Firefox's native seek-bar visibility thresholds; manual resizing remains available. Super+V and Super+Shift+P remain manual toggles; reopen an existing PiP after applying the rule.
