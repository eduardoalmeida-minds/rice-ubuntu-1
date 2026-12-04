# Phase 03 session security

## Install and apply

From Ubuntu/Hyprland, install reviewed packages from Ubuntu repositories:

```bash
sudo apt install hyprlock hypridle brightnessctl playerctl python3-pil hyprpaper rofi
cd ~/Workspace/rice-ubuntu-1
git pull --ff-only
bash scripts/apply.sh
bash scripts/check.sh
```

Hyprlock 0.9.2 and hypridle 0.1.7 are the supported versions. The former uses a named config, the latter uses its standard config. If a personal hypridle.conf exists, apply refuses rather than replacing it. Managed Hypridle and weather start after apply; no system-wide PAM/logind configuration is modified.

## Manual acceptance first

Save work. Press Super+L. Confirm the lock surface covers the entire monitor, input to the previous desktop is blocked, a wrong password does not unlock, and the correct account password works. Confirm the visual layout and media widgets. If unable to unlock, use an authenticated TTY and return to GNOME by ending the affected session safely; do not bypass authentication or use kill/unlock signals as normal recovery. Recheck /etc/pam.d/hyprlock and version; do not leave an unvalidated session unattended.

## Idle management

The owner reported dimming, automatic lock, display off and inactivity suspend working. Hypridle launches at login and after successful apply, without a terminal. For first migration only, stop the old foreground trial with Ctrl+C. Verify with:

```bash
pgrep -ax hypridle
bash scripts/check.sh
```

Expect one managed daemon with the explicit deployed config. Read the private log with `tail -n 50 "$XDG_RUNTIME_DIR/rice-ubuntu-1-hypridle.log"`. Close the terminal and verify the process stays running; verify again after next login. If missing, request startup:

```bash
hyprctl dispatch exec "bash $HOME/.config/hypr/rice-ubuntu-1-session.sh idle-start"
```

Adjust for a customized XDG config path. Do not launch a second foreground daemon. Future apply/rollback stops and restarts only the verified managed instance, restoring brightness before mutation. Foreign/manual or other-session processes must be stopped explicitly. Rollback before autostart removes the rule and does not restart Hypridle.

The 120/300/480/900 second actions remain dim/lock/display-off/suspend on battery. Inhibitors are respected; AC inactivity never requests suspend. Test exact restore, wake authentication, lid, AC no-suspend and media inhibitors while attended. Sleep inhibition is delay-limited; lid locking remains contingent on existing logind behavior. No system policy changed.

## Appearance and data

- Inset rounded wallpaper-based glass panel. Localized blur is prepared once at apply; no desktop capture is used as the persistent lock background. Automatic/sleep and fallback lock skip animations. Manual mode uses native desktop-to-wallpaper fades. True staged blur/unblur and animated image not implemented.
- Local ~/.face (PNG/JPEG/WebP) if present at apply; otherwise generic avatar. The profile image is private and not copied into Git.
- Date uses English abbreviations and correct ordinal suffix. Clock is 24h. Battery reads sysfs and draws a proportional fill icon before the centered percentage/status text; palette foreground with proportional fill and explicit Low/Critical status at <=20%/<=10%. No icon font or network required. The widget polls every 2 seconds and rewrites only on change.
- Weather uses manually selected Miami, Florida via Open-Meteo; the separate Hyprland worker refreshes a private cache. Lock screen only reads it. See WEATHER.md for exact configuration, stale/expiry rules and offline behavior.
- Media card remains visible for Playing and Paused. It shows title, artist, local cover art or generic icon, elapsed/total time and read-only progress; previous/play-pause/next target the selected player. Metadata is deliberately visible on the lock screen per owner request. Remote artwork is not downloaded. If the browser does not expose a capability it may ignore that action.
- Colors derive from independent lock palette; Ubuntu Sans remains provisional. Exact layout and widget rendering must be checked on the actual panel.

## Recovery and testing

Stop a legacy foreground trial before first apply. Deployment handles the managed background process; other running instances require explicit stopping. If the trial has left brightness dimmed, use `python3 ~/.config/hypr/rice-ubuntu-1-brightness.py restore` after unlocking and before applying/rolling back. Rollback restores the main config, overlay and session files from the selected snapshot; it does not uninstall packages or restore runtime state. See TESTING.md.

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

The full-screen wallpaper comes from the independent lock selection. The previous Pikachu wallpaper is retained on first migration if present. The renderer uses local wallpaper and palette; invalid selections abort before active configuration mutation. Use the picker in WALLPAPERS.md. The generated image is content-addressed in the private state assets directory; keep it for rollback.

Native 900ms fade-in and 700ms fade-out crossfade the captured desktop and wallpaper plus UI on one shared opacity timeline. Exact blur-first sequencing is unavailable in Hyprlock 0.9.2. The manual mode may acquire resources for up to two seconds before locking; no artificial delay or grace period is added. Test while attended and on a non-sensitive workspace, since native fades can reveal the previous screen. Quick and automatic paths avoid animation and use immediate render. No fake lock or authentication changes.

Test the layout at 1920x1200/125%, wrong/correct password, transition in both directions, the immediate fallback and idle separately. The first rejected visual trial remains historical only. Idle autostart is now configured. Native implementation details: https://github.com/hyprwm/hyprlock/blob/v0.9.2/src/renderer/widgets/Background.cpp and https://github.com/hyprwm/hyprlock/blob/v0.9.2/src/renderer/Renderer.cpp .

## Widget and shortcut refinement

Super+Shift+L now binds the physical L key (code:46 in standard evdev XKB) instead of the shifted keysym. Super+L remains the normal lock. Check both profiles separately with the direct wrapper commands if necessary:

```bash
bash ~/.config/hypr/rice-ubuntu-1-session.sh lock
bash ~/.config/hypr/rice-ubuntu-1-session.sh quick-lock
```

After shortcut attempts, use scripts/check.sh or inspect $XDG_RUNTIME_DIR/rice-ubuntu-1-lock.log and $XDG_RUNTIME_DIR/rice-ubuntu-1-quick-lock.log. They include the requested mode and selected config path. The owner confirmed native fade at 996bb32; shortened timing awaits retest. The physical-code change remains unverified. If no quick-lock log appears, the shortcut never reached the wrapper. If both launch correctly but look the same, native screencopy/opacity behavior needs investigation; do not add artificial pre-lock sleeps. Exact staged blur is unsupported. Test with nonsensitive content.

Test Firefox YouTube: play, lock, pause, wait for play icon and retained card, resume, check elapsed/progress. Previous/next may be unsupported by a single video or playlist. Stop/close the player and ensure card hides when MPRIS no longer reports Playing or Paused. Media artwork is drawn from local file URI only; online covers show the generic music tile. Private runtime card files are removed when the wrapper exits. No daemon or network dependency added.

## Weather integration

The two weather labels do not access the network or participate in authentication. A separate bounded user-session worker uses only explicitly selected city coordinates. Miami, Florida is the initial selection; no automatic location. See WEATHER.md. This does not start hypridle or change suspension/locking policy.

## Idle brightness correction

The laptop has one intel_backlight device, maximum 19200. brightnessctl reads it but cannot write it as the user. Direct logind Session.SetBrightness calls succeeded without sudo. The new 120s listener uses the managed Python helper, with private per-session saved brightness and read-only sysfs. The helper uses the maximum dynamically, avoids increasing a level already at/below 10%, and restores the exact original level unless changed manually. Do not add group membership or alter device permissions. For direct helper testing from Hyprland, avoid concurrent idle callbacks:

```bash
python3 ~/.config/hypr/rice-ubuntu-1-brightness.py dim && {
    sleep 5
    python3 ~/.config/hypr/rice-ubuntu-1-brightness.py restore
}
```

If interrupted, run the restore command separately. If needed, the owner-confirmed emergency manual command is `busctl --system call org.freedesktop.login1 /org/freedesktop/login1/session/auto org.freedesktop.login1.Session SetBrightness ssu backlight intel_backlight 19200` (100% on this laptop). No normal operation requires root. With managed Hypridle running, test 120 seconds of inactivity, then move the mouse and verify restoration. No other timer or inhibitor changes.
