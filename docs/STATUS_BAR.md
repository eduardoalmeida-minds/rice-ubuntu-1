# Phase 08 — Native Waybar

## Install and apply

```bash
sudo apt install waybar cava fonts-font-awesome python3-gi gir1.2-gtk-3.0 gir1.2-gtklayershell-0.1
cd ~/Workspace/rice-ubuntu-1
git pull --ff-only && bash scripts/apply.sh
```

Target official Waybar 0.15.0-1, CAVA 0.10.7+dfsg-1, packaged Font Awesome 4.7-compatible glyphs. No external repositories or source builds. The new on-demand right popup uses packaged PyGObject, GTK3 and GTK Layer Shell (Ubuntu resolute gir1.2-gtklayershell-0.1 0.10.0-1); it is not a replacement bar or shell framework. Local installation must be checked on the laptop. Apply uses an explicit named configuration in ~/.config/hypr (or XDG config equivalent). A preexisting standard Waybar config is not overwritten. Stop an existing unmanaged bar yourself before apply. Install prerequisites separately; apply never installs packages.

## Bar

Top, 28 logical px target, symmetric 154px horizontal margins (approximately 80% of the 1536 logical-pixel internal panel), 1px top margin, 8px rounded corners, 1px border, 11px typography. Native fixed-center layout with truncated track/application names. Other monitor widths and a crowded tray may require tuning. Use only the four desktop palette colors; gradient endpoints mix surface with accents at 8%, with adaptive opacity >=85% and modeled text contrast >=4.5:1. App-provided tray icons may retain their original colors.

Left: ten purpose-based workspace icons and a live spectrum/track label. Center: application class/name, not window title. Right: CPU utilization, passive NVIDIA runtime power status and CPU package temperature when available, RAM, date/time, actual app tray, Bluetooth, volume, network and battery. GPU on/slp denotes active/suspended runtime state, not a utilization percentage. No polling nvidia-smi or waking sleeping GPU just for bar telemetry.

CAVA reads only the default audio output monitor through PulseAudio compatibility, not a microphone, and starts only while MPRIS reports playing. Output is 12 bars at 15fps. Paused media retains the title; no playing/paused player hides it. Spectrum unavailable is reported rather than faked. Metadata and audio are not sent online or saved to files.

## Click menus

Click the media module: previous, play/pause, next, seek +/-10s, shuffle, repeat. A tooltip includes title, artist and elapsed/total time. Actions check MPRIS capabilities; unsupported actions fail safely rather than pretending to succeed. The native menu cannot dynamically disable every unsupported action or reproduce album artwork and a continuous slider.

Left-click Bluetooth, volume, Wi-Fi/network or battery opens the shared graphical quick-settings panel below the bar's right edge. Click again to toggle; Escape while focused or loss of acquired focus dismisses it. Right-click retains the old native step-based menu as a fallback. Tray items retain their own native behavior. See the reference-layout section below.

## Animation trial

The new right quick-settings layer animates its panel bounds on a fixed-size transparent surface: an 8px-wide strip extends downward for 800ms, widens from the right edge for 800ms, and reveals controls via 600ms opacity easing (2.2s total). Controls do not accept actions until opening completes. This is a purpose-built GTK widget animation, not a native GtkMenu geometry animation. The media menu retains the original experimental 600ms delay and 1200ms native CSS fade. Other compositor-wide and lock-screen animations stay unchanged. Actual Wayland frame timing, repeat openings, focus and placement require laptop validation.

## Lifecycle and verification

```bash
bash scripts/check.sh
pgrep -ax waybar
tail -n 50 "$XDG_RUNTIME_DIR/rice-ubuntu-1-waybar.log"
```

Waybar starts in the current Hyprland session after apply and at login. The explicitly owned process is restarted only when its bar files change. Desktop selection regenerates its style; changing lock wallpaper alone leaves it unchanged. All seven bar-related files (including the new quick-settings helper) participate in existing snapshots and rollback. Apply and rollback request dismissal of the current session's popup before changing files. Startup dispatch is not proof of readiness. Check that native menus open on every click; upstream versions after 0.15.0 include menu fixes, so report freezes rather than use unofficial upgrades.

```bash
python3 tests/bar.py
python3 tests/quick-settings.py
bash tests/bar-lifecycle.sh
bash tests/deployment.sh
```

Exact committed renderer passed GTK3 stylesheet/menu parse with six synthetic palette fixtures and modeled contrast with 150 additional multicolor fixtures using extracted palette functions. Exact lifecycle mock tests passed. Full bar/helper and deployment tests not executed; no actual laptop rendering, audio or actions verified. Check fit/centering, icons, tray, spectrum, native menus and repeated-open fade, all controls, fullscreen and attended lock/idle regression. Roll back if needed using bash scripts/rollback.sh.

## Right quick-settings reference layout (2026-12-06)

Reference: menu_status_icons_right(1).webp. The image remains outside Git. Approximate 334 x 356 logical px minimum, current Waybar 11px Ubuntu Sans / FontAwesome / DejaVu Sans typography, 8px rounded panel, current desktop palette and opacity. It opens below the bar and aligns to the configured right margin; no additional exclusive screen reservation. Actual minimum size can expand for text, theme metrics and scaling.

Top row: battery percentage, screenshot placeholder, system settings, lock and power settings. Next two rows: continuous volume (0-100%) and internal display brightness (1-100%) sliders, plus mute on the speaker icon. Grid:

| Left | Right |
|---|---|
| Wi-Fi toggle + settings arrow | Bluetooth toggle + settings arrow |
| Power profile toggle + settings arrow | Night light (not configured) |
| Keyboard settings + arrow | Airplane mode (not configured) |
| GSConnect (not configured, inactive arrow) | Current tiling layout (read-only, inactive arrow) |

Wi-Fi, Bluetooth, battery, volume, brightness, power profile and tiling values use actual local state. Wi-Fi uses active connection profile, not a network scan. Unsupported/unconfigured controls remain visibly inactive. No new screenshot, night-light, airplane, device-link, layout-switching or shutdown/reboot behavior has been approved; the top power icon opens power settings. Optional commands/services (wpctl, nmcli, bluetoothctl, powerprofilesctl, gnome-control-center and the confirmed logind Intel backlight API) must be present and permitted. No sudo from the panel, no privilege changes or automatic radio/power changes. Reads are bounded and run off the GTK main thread; writes are explicit, serialized, debounced for sliders and bounded. The popup exists only while open. Its per-Hyprland-session D-Bus application identity supports toggling/dismissal without broad process killing. It never renders above the lock; a local Hyprlock process check additionally dismisses it. Apply/rollback requests close before mutation. Native right-click menu remains usable without the optional GTK bindings; apply warns if they are absent.

Tests: exact extracted pure logic (committed prefix and existing helper functions) and exact tests/quick-settings.py passed; animation stage boundaries/monotonicity, session IDs, parsing, unknown-state refusal, absolute volume and brightness commands, battery fixture. Exact bar-lifecycle.sh and tests/bar-lifecycle.sh passed mocked restart/rollback assertions. Extracted committed panel CSS parsed in GTK3 under Xvfb for light/dark samples at 85% and 100% opacity. No Python GI/GTK Layer Shell runtime in test container; installing test dependencies timed out. Actual widget construction, full GUI/helper execution, full integrated deployment suite, D-Bus focus/toggle, compositor placement, slider interaction and rendered animation remain unverified. The current source includes new deployment assertions and tests/bar.py checks for routing and style.

Official package and API references: https://packages.ubuntu.com/resolute/gir1.2-gtklayershell-0.1 ; https://wmww.github.io/gtk-layer-shell/ ; https://manpages.ubuntu.com/manpages/resolute/man5/waybar-menu.5.html ; https://wiki.hypr.land/0.53.0/configuring/window-rules/ .
