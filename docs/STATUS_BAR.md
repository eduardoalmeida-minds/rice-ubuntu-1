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

Left: ten purpose-based workspace icons and a live spectrum/track label. Center: friendly application class/name, not window title. Native Waybar rewrites retain the configured aliases and show the case-preserving last component of reverse-domain identifiers. Right: CPU utilization, passive NVIDIA runtime power status and CPU package temperature when available, RAM, date/time, actual app tray, Bluetooth, volume, network and battery. GPU on/slp denotes active/suspended runtime state, not a utilization percentage. No polling nvidia-smi or waking sleeping GPU just for bar telemetry.

CAVA reads only the default audio output monitor through PulseAudio compatibility, not a microphone, and starts only while MPRIS reports playing. Output is 12 bars at 15fps. Paused media retains the title; no playing/paused player hides it. Spectrum unavailable is reported rather than faked. Metadata and audio are not sent online or saved to files.

## Click menus

Click the media module: previous, play/pause, next, seek +/-10s, shuffle, repeat. A tooltip includes title, artist and elapsed/total time. Actions check MPRIS capabilities; unsupported actions fail safely rather than pretending to succeed. The native menu cannot dynamically disable every unsupported action or reproduce album artwork and a continuous slider.

Left-click Bluetooth, volume, Wi-Fi/network or battery opens the shared graphical quick-settings panel below the bar's right edge. Click the same icon again or click anywhere outside the panel to dismiss it with the shorter reverse geometry animation. Escape while focused or loss of acquired focus also animates dismissal. Additional clicks during closing are consumed/ignored until it completes. Temporary transparent pointer-only layers cover active outputs while the popup is present; the first outside click dismisses the popup rather than activating the app underneath. Right-click when the popup is closed retains the old native step-based menu as a fallback. Tray items retain their own native behavior. See the reference-layout section below.

## Animation trial

The right quick-settings layer animates its panel bounds on a fixed-size transparent surface: an 8px-wide strip extends downward for 200ms, widens from the right edge for 200ms, and reveals controls via 500ms opacity easing (900ms total). Closing skips the fade: controls disappear immediately, then the panel narrows toward the right edge for 200ms and contracts upward for 200ms before destruction (400ms total). Closing during opening reverses from the current geometry, skipping any remaining content fade. Controls do not accept actions until opening completes or after closing begins. Focus loss and a subsequent Waybar activation are idempotent dismissal requests, preventing premature destruction/reopening on the same click. Explicit deployment/rollback D-Bus --close and detected locking remain immediate. This is a purpose-built GTK widget animation, not a native GtkMenu geometry animation. The media menu retains the original experimental 600ms delay and 1200ms native CSS fade. Other compositor-wide and lock-screen animations stay unchanged. Actual Wayland frame timing, repeat openings, focus and placement require laptop validation.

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

Top row: battery percentage, screenshot placeholder, system settings, lock, sign out, and shutdown. Next two rows: continuous volume (0-100%) and internal display brightness (1-100%) sliders, plus mute on the speaker icon. Grid:

| Left | Right |
|---|---|
| Wi-Fi toggle + settings arrow | Bluetooth toggle + settings arrow |
| Power profile toggle + settings arrow | Night light (not configured) |
| Keyboard settings + arrow | Airplane mode (not configured) |
| GSConnect (not configured, inactive arrow) | Current tiling layout (read-only, inactive arrow) |

Wi-Fi, Bluetooth, battery, volume, brightness, power profile and tiling values use actual local state. Wi-Fi uses active connection profile, not a network scan. Unsupported/unconfigured controls remain visibly inactive. Screenshot, night light, airplane mode, device link and layout switching remain unconfigured. The owner has now approved actual shutdown and sign-out actions in the graphical header (see below); no reboot action is added. The battery and power-profile settings links remain unchanged. Optional commands/services (wpctl, nmcli, bluetoothctl, powerprofilesctl, gnome-control-center and the confirmed logind Intel backlight API) must be present and permitted. No sudo from the panel, no privilege changes or automatic radio/power changes. Reads are bounded and run off the GTK main thread; writes are explicit, serialized, debounced for sliders and bounded. The popup exists only while open. Its per-Hyprland-session D-Bus application identity supports toggling/dismissal without broad process killing. It never renders above the lock; a local Hyprlock process check additionally dismisses it. Apply/rollback requests close before mutation. Native right-click menu remains usable without the optional GTK bindings; apply warns if they are absent.

Tests: exact extracted pure logic (committed prefix and existing helper functions) and exact tests/quick-settings.py passed; animation stage boundaries/monotonicity, session IDs, parsing, unknown-state refusal, absolute volume and brightness commands, battery fixture. Exact bar-lifecycle.sh and tests/bar-lifecycle.sh passed mocked restart/rollback assertions. Extracted committed panel CSS parsed in GTK3 under Xvfb for light/dark samples at 85% and 100% opacity. No Python GI/GTK Layer Shell runtime in test container; installing test dependencies timed out. Actual widget construction, full GUI/helper execution, full integrated deployment suite, D-Bus focus/toggle, compositor placement, slider interaction and rendered animation remain unverified. The current source includes new deployment assertions and tests/bar.py checks for routing and style.

Official package and API references: https://packages.ubuntu.com/resolute/gir1.2-gtklayershell-0.1 ; https://wmww.github.io/gtk-layer-shell/ ; https://manpages.ubuntu.com/manpages/resolute/man5/waybar-menu.5.html ; https://wiki.hypr.land/0.53.0/configuring/window-rules/ .

## Approved timing refinement (2026-12-06)

Owner reports the reference panel and opening animation look great, and chooses permanent DOWN_MS, WIDE_MS, FADE_MS = 200, 200, 500 in config/hypr/session/rice-ubuntu-1-quick-settings.py. TOTAL_MS is computed from the three values. The original reverse-close trial took the same duration when fully open; the subsequent owner refinement below supersedes it. Local trial edits to the deployed copy are overwritten by apply; tracked source is authoritative. No stylesheet, geometry, dependency, media-menu, Waybar routing or lock policy changes.

Verification: exact committed excerpts of animation/PopupMotion, callback methods and updated motion assertions were fingerprint-matched and executed in the test container. Boundary/monotonicity, reverse order/duration, closing mid-opening, repeated close and mock GTK callbacks passed; mocked focus-out plus activation does not destroy or restart early, Escape starts close, pending slider edits cancel and window destruction happens at the end. Actual compositor/D-Bus event ordering and reverse rendering remain pending on laptop; full integrated deployment suite was not run.

## Faster close and outside-click dismissal (2026-12-06)

Owner requests removing the closing fade completely and closing on any outside click. Opening remains 200/200/500ms. Closing starts at min(current playhead, DOWN_MS + WIDE_MS), sets control opacity to zero immediately and reverses the geometry only (200ms narrow, 200ms upward when fully open). CLOSE_MS is derived from the two geometry durations. Ordinary outside clicks including the status bar are handled by one transparent non-keyboard-interactive layer per active output, with no reserved area. The panel and dismissal layers use the overlay layer; scoped Hyprland 0.53.3 order rules put the panel above the dismissal surfaces. Both remain below lock; the dismissal layer does not blur or dim. First outside click is consumed rather than forwarded or synthesized. All temporary layers are destroyed with the popup, including explicit close and output topology changes. Partial construction failures clean up. No global mouse remaps, input listeners, new dependencies or persistent service. Existing media popup, geometry, fonts and colors unchanged. Native right-click fallback is available when panel is closed.

Verification: exact extracted committed animation/motion and dismissal factory code (fingerprints 2dcebf05, c3f19f09) and callback excerpt (29dab9f0) passed targeted Python and mocked widget tests in the container, covering unchanged opening, 400ms geometry-only close, interruption, duplicate dismissal, per-output creation, consumed outside click, no keyboard grab/reservation, failure cleanup, canceled timers and destruction of all dismissal layers. Full test file, integration suite and actual GTK Layer Shell/Hyprland input routing were not run. Version-specific ordering verified in https://raw.githubusercontent.com/hyprwm/Hyprland/v0.53.3/src/render/Renderer.cpp and https://raw.githubusercontent.com/hyprwm/Hyprland/v0.53.3/src/Compositor.cpp ; exclusive-zone and keyboard semantics: https://github.com/wmww/gtk-layer-shell/blob/master/protocol/wlr-layer-shell-unstable-v1.xml .

## Focused application names (2026-12-06)

The center module remains native `hyprland/window`, with `format: "{class}"`, `max-length: 16`, disabled tooltip, and the existing fixed-center layout, margins, font and CSS. The tracked generator `scripts/render-bar.py` builds its rewrite rules through `focused_app_rewrites()`; never edit the generated JSONC to customize aliases.

Existing friendly aliases remain authoritative (Firefox including firefox variants and org.mozilla.firefox, Kitty, Files for Nautilus, VS Code for code, and Settings). A generic rule removes the reverse-domain prefix from identifier-shaped classes with at least three components and a final identifier containing a letter or underscore. For example com.libretro.RetroArch and org.libretro.RetroArch both display RetroArch, org.gnome.Loupe displays Loupe, org.gnome.TextEditor displays TextEditor, and io.github.example.FutureApp displays FutureApp. Preserve final-component case, digits, hyphens and underscores; do not title-case names. Unmatched classes, malformed identifiers, numeric versions, two-component names and empty classes remain unchanged by this normalization. Long results still use the existing Waybar truncation.

Waybar 0.15.0 uses case-insensitive ECMAScript regex matching against the original formatted value and replaces on the accumulated value. The generic negative lookahead is built from the existing anchored, capture-free alias patterns, so generic normalization never competes with an alias regardless of JSON iteration order. Keep aliases capture-free to preserve the generic $1 capture. No helper, polling, dependency, new managed destination or lifecycle change is needed. Use the existing pull/apply and rollback workflow.

Verification: the full tests/bar.py suite passed in the test container using exact Git-blob-verified copies of the renderer, regression tests, existing wallpaper helper and bar helper. All 31 naming cases also passed a separate C++ std::regex ECMAScript/ICASE check of the actual generated rules in lexicographic and reversed order. Deployment assertions were extended; full deployment and live Waybar rendering on the laptop remain pending.

Version references: https://raw.githubusercontent.com/Alexays/Waybar/0.15.0/src/modules/hyprland/window.cpp and https://raw.githubusercontent.com/Alexays/Waybar/0.15.0/src/util/rewrite_string.cpp .

## Session and power buttons (2026-12-08)

The owner requests the header power button to actually shut down the computer, with a separate sign-out button between Lock and Power. Header order: battery, screenshot placeholder, system settings, lock (Font Awesome f023), sign out (f08b), shutdown (f011). The added button retains the existing 34x34 minimum size, spacing, font and palette; no change to the opening/closing animation. header_actions() is the ordered callback source in the tracked quick-settings helper. Both actions are direct clicks without an extra confirmation dialog; save work before use.

- Shutdown requests `systemctl --no-ask-password --check-inhibitors=yes poweroff`. It is not forced and does not bypass shutdown inhibitors or authorization.
- Sign out requests `loginctl --no-ask-password terminate-session ""`, using logind's documented empty-ID convention for the calling process's login session. This terminates that session and its processes, rather than merely locking or terminating all sessions of the user. GDM should return to its login screen when the graphical session ends. If the popup process is not in a logind session or authorization fails, the action fails; no broad terminate-user or forced fallback.
- Both use the existing bounded worker and system_action() in rice-ubuntu-1-bar.py. The existing generic failure status is retained, with a ten-second command timeout for these two actions. No real shutdown or logout occurs during installation, apply, rollback or test execution. No password prompt, sudo, new permissions, service or package.
- The battery and power-mode settings links, native right-click menu, media menu, lock action and keybinds remain unchanged.

Verification: exact committed header_actions and system_action excerpts plus the added test excerpts were fingerprint-matched and executed with mocked external commands in the test container. Header order/callbacks, no action during construction, exact command arguments, success/failure handling and existing power-settings routing passed. Full test suites and real GTK layout, logind authorization, return to GDM and power-off behavior remain pending; no actual logout or shutdown was executed.

References: https://www.freedesktop.org/software/systemd/man/latest/systemctl.html ; https://www.freedesktop.org/software/systemd/man/latest/loginctl.html .
