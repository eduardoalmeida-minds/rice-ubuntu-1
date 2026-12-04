# Phase 03 session security

## Install and apply

From Ubuntu/Hyprland, install reviewed packages from Ubuntu repositories:

```bash
sudo apt install hyprlock hypridle brightnessctl playerctl python3-pil
cd ~/Workspace/rice-ubuntu-1
git pull --ff-only
bash scripts/apply.sh
bash scripts/check.sh
```

Hyprlock 0.9.2 and hypridle 0.1.7 are the supported versions. The former uses a named config, the latter uses its standard config. If a personal hypridle.conf exists, apply refuses rather than replacing it. No daemon is started or system-wide PAM/logind configuration modified.

## Manual acceptance first

Save work. Press Super+L. Confirm the lock surface covers the entire monitor, input to the previous desktop is blocked, a wrong password does not unlock, and the correct account password works. Confirm the visual layout and media widgets. If unable to unlock, use an authenticated TTY and return to GNOME by ending the affected session safely; do not bypass authentication or use kill/unlock signals as normal recovery. Recheck /etc/pam.d/hyprlock and version; do not leave an unvalidated session unattended.

## Idle trial (only after successful manual lock/unlock)

Start hypridle in the foreground from a spare terminal in Hyprland:

```bash
hypridle
```

Stop it with Ctrl+C when finished (after unlocking). A normal login does not start it yet. Check startup output for configuration errors and sleep inhibition mode. No competing idle manager should run. The 120/300/480/900 second actions are dim/lock/display-off/suspend on battery. Inhibitors are respected. Test brightness restoration first, then idle lock and DPMS, and only after successful manual lock test explicit suspend and lid closure while attended. logind sleep inhibition is delay-limited; verify authentication before resume, do not assume immunity to a failed locker. Lid locking is contingent on existing logind sleep behavior; no unconditional lid hook is installed yet. AC inactivity never calls suspend. No system policy was changed.

## Appearance and data

- Inset rounded wallpaper-based glass panel. Localized blur is prepared once at apply; no desktop capture is used as the persistent lock background. Automatic/sleep and fallback lock skip animations. Manual mode uses native desktop-to-wallpaper fades. True staged blur/unblur and animated image not implemented.
- Local ~/.face (PNG/JPEG/WebP) if present at apply; otherwise generic avatar. The profile image is private and not copied into Git.
- Date uses English abbreviations and correct ordinal suffix. Clock is 24h. Battery reads sysfs.
- Weather is an offline placeholder until provider/location are approved. Cache path is `$XDG_CACHE_HOME/rice-ubuntu-1/weather` (default ~/.cache/rice-ubuntu-1/weather); planned writer format `23|cloudy` with clear/cloudy/rain/snow/fog/storm. No provider, automatic fetch, stale-data policy or location has been chosen. The initial reader is not a live weather service.
- Media labels show previous/pause/next only while a player reports Playing. After pausing, controls disappear by design; resume via supported media keys or unlock. Only fixed MPRIS actions, no media metadata, arbitrary commands or remote input.
- Initial color and Ubuntu Sans are provisional. Exact layout and widget rendering must be checked on the actual panel.

## Recovery and testing

Stop the foreground idle process before applying or rolling back. If the trial has left brightness dimmed, use `brightnessctl -c backlight -r` after unlocking. Rollback restores the main config, overlay and session files from the selected snapshot; it does not uninstall packages or restore runtime state. See TESTING.md.

Upstream implementation checked against:
- https://github.com/hyprwm/hyprlock/blob/v0.9.2/src/config/ConfigManager.cpp
- https://github.com/hyprwm/hyprlock/blob/v0.9.2/src/main.cpp
- https://github.com/hyprwm/hypridle/blob/v0.1.7/src/config/ConfigManager.cpp

## Revised wallpaper design and manual animations

The normal Super+L shortcut launches the redesigned animated lock. Super+Shift+L is the immediate fallback. If the Shift shortcut still does not work, invoke it directly with:

```bash
bash ~/.config/hypr/rice-ubuntu-1-session.sh quick-lock
```

To debug the normal manual shortcut, run the wrapper directly in a terminal or inspect the private runtime log at $XDG_RUNTIME_DIR/rice-ubuntu-1-lock.log (shortcut launches). Do not share passwords or private log contents.

The full-screen wallpaper comes from ~/Pictures/Wallpapers/pikachu_wallpaper.jpg and is not copied into Git. The renderer prepares an opaque composited image with the localized blurred, tinted and rounded panel; missing/invalid wallpaper uses a solid fallback. Change the source file and rerun apply to regenerate. The generated image is content-addressed in the private state assets directory; keep it for rollback.

Native 700ms fade-in and 500ms fade-out crossfade the captured desktop and wallpaper plus UI on one shared opacity timeline. Exact blur-first sequencing is unavailable in Hyprlock 0.9.2. The manual mode may acquire resources for up to two seconds before locking; no artificial delay or grace period is added. Test while attended and on a non-sensitive workspace, since native fades can reveal the previous screen. Quick and automatic paths avoid animation and use immediate render. No fake lock or authentication changes.

Test the layout at 1920x1200/125%, wrong/correct password, transition in both directions, the immediate fallback and idle separately. The first rejected visual trial remains historical only. Idle is still not autostarted. Native implementation details: https://github.com/hyprwm/hyprlock/blob/v0.9.2/src/renderer/widgets/Background.cpp and https://github.com/hyprwm/hyprlock/blob/v0.9.2/src/renderer/Renderer.cpp .
