# Phase 08 — Native Waybar

## Install and apply

```bash
sudo apt install waybar cava fonts-font-awesome
cd ~/Workspace/rice-ubuntu-1
git pull --ff-only && bash scripts/apply.sh
```

Target official Waybar 0.15.0-1, CAVA 0.10.7+dfsg-1, packaged Font Awesome 4.7-compatible glyphs. No external repositories, source builds or GUI framework. Apply uses an explicit named configuration in ~/.config/hypr (or XDG config equivalent). A preexisting standard Waybar config is not overwritten. Stop an existing unmanaged bar yourself before apply. Install prerequisites separately; apply never installs packages.

## Bar

Top, 28 logical px target, symmetric 154px horizontal margins (approximately 80% of the 1536 logical-pixel internal panel), 1px top margin, 8px rounded corners, 1px border, 11px typography. Native fixed-center layout with truncated track/application names. Other monitor widths and a crowded tray may require tuning. Use only the four desktop palette colors; gradient endpoints mix surface with accents at 8%, with adaptive opacity >=85% and modeled text contrast >=4.5:1. App-provided tray icons may retain their original colors.

Left: ten purpose-based workspace icons and a live spectrum/track label. Center: application class/name, not window title. Right: CPU utilization, passive NVIDIA runtime power status and CPU package temperature when available, RAM, date/time, actual app tray, Bluetooth, volume, network and battery. GPU on/slp denotes active/suspended runtime state, not a utilization percentage. No polling nvidia-smi or waking sleeping GPU just for bar telemetry.

CAVA reads only the default audio output monitor through PulseAudio compatibility, not a microphone, and starts only while MPRIS reports playing. Output is 12 bars at 15fps. Paused media retains the title; no playing/paused player hides it. Spectrum unavailable is reported rather than faked. Metadata and audio are not sent online or saved to files.

## Click menus

Click the media module: previous, play/pause, next, seek +/-10s, shuffle, repeat. A tooltip includes title, artist and elapsed/total time. Actions check MPRIS capabilities; unsupported actions fail safely rather than pretending to succeed. The native menu cannot dynamically disable every unsupported action or reproduce album artwork and a continuous slider.

Click Bluetooth, volume, Wi-Fi/network or battery: shared menu with volume steps and mute, brightness steps, radio controls, balanced/power-saver profile, GNOME settings links and existing lock action. Optional commands and services (wpctl, nmcli, bluetoothctl, powerprofilesctl, GNOME settings) must exist and permit the requested action. Missing capability logs a failure, no sudo or permission changes. No shutdown/reboot command added. Tray items retain their own native behavior.

## Animation trial

Requested future geometry sequence: thin vertical slide down 800ms, widen 800ms, content fade 600ms (2.2s). Waybar native GtkMenu does not expose independently controllable popup geometry. Current supported CSS experiment is a 600ms delay followed by 1200ms ease-out opacity from 20% to 100%, avoiding totally invisible clickable controls. Actual repeated-open replay is unverified. Preserve previous compositor-wide and lock-screen animations. Full reference cards and staged expansion remain deferred; do not confuse tooltips or discrete native actions with a complete custom control center.

## Lifecycle and verification

```bash
bash scripts/check.sh
pgrep -ax waybar
tail -n 50 "$XDG_RUNTIME_DIR/rice-ubuntu-1-waybar.log"
```

Waybar starts in the current Hyprland session after apply and at login. The explicitly owned process is restarted only when its bar files change. Desktop selection regenerates its style; changing lock wallpaper alone leaves it unchanged. All six bar-related files participate in existing snapshots and rollback. Startup dispatch is not proof of readiness. Check that native menus open on every click; upstream versions after 0.15.0 include menu fixes, so report freezes rather than use unofficial upgrades.

```bash
python3 tests/bar.py
bash tests/bar-lifecycle.sh
bash tests/deployment.sh
```

Exact committed renderer passed GTK3 stylesheet/menu parse with six synthetic palette fixtures and modeled contrast with 150 additional multicolor fixtures using extracted palette functions. Exact lifecycle mock tests passed. Full bar/helper and deployment tests not executed; no actual laptop rendering, audio or actions verified. Check fit/centering, icons, tray, spectrum, native menus and repeated-open fade, all controls, fullscreen and attended lock/idle regression. Roll back if needed using bash scripts/rollback.sh.
