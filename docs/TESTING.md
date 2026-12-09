# Testing

## Automated deployment checks

Run as a normal user from the checkout (no Hyprland required):

```bash
bash tests/deployment.sh
```

Uses temporary HOME/XDG paths, a copied repository config, and a fake hyprctl. Tests Bash syntax, unsupported version rejection, read-only diagnostics, unmanaged overlay and symlink protection, first apply/backup, repeated apply, simulated configuration-error rollback, invalid rollback path rejection and TTY-style restore. Mock tests do not validate actual Hyprland parsing, input, GPU behavior or visual results.

## Phase 02 acceptance checklist

Run inside Hyprland after applying. Save work before testing session exit.

```bash
bash scripts/check.sh
hyprctl devices
hyprctl binds
```

- [ ] No config errors.
- [ ] Keyboard layout is br (Portuguese/Brazil); test ç, ã, á, /, ?, AltGr and shortcuts with the physical keyboard.
- [ ] eDP-1 is 1920x1200 at 165 Hz and scale 1.25.
- [ ] Layout is dwindle; three Kitty windows tile automatically.
- [ ] Super+T opens Kitty; Super+Q closes the focused window.
- [ ] Super+V toggles floating and Super+F toggles fullscreen.
- [ ] After applying, close any existing PiP and open a new Firefox picture-in-picture window. Without shortcuts, verify it is floating and pinned (`hyprctl activewindow` should show `floating: 1` and `pinned: 1` when focused). Switch between normal workspaces by keyboard and touchpad; it should remain visible on the same monitor. Move and resize it normally. Refocus PiP and press Super+Shift+P; verify it no longer follows subsequent workspace changes. Press again to pin. Close and reopen PiP several times to confirm the static initial-title rule still applies; ordinary Firefox windows should keep their existing tiling behavior. If a PiP is missed, inspect `initialTitle`, `title` and `class` in `hyprctl clients` rather than broadening to all browser windows. A tiled or fullscreen window should not be pinned (use Super+V to float first if appropriate). Verify no change to scrolling or middle-click behavior. The owner rejected global middle-click remapping; three-finger media tap is deferred unless an independent implementation is approved.
- [ ] Hover over another window without clicking: keyboard focus stays on current window. Click the other window: focus changes.
- [ ] Super+arrows changes focus; Super+Shift+arrows moves the focused window.
- [ ] Super+1 through Super+0 visit workspaces 1-10; named labels are visible in hyprctl workspaces (existing workspace names may need a new session).
- [ ] Super+Shift+number moves the focused window to its target workspace.
- [ ] Super+Tab / Super+Shift+Tab visit adjacent open workspaces.
- [ ] Super+Ctrl+S sends a window to the scratchpad; Super+S shows/hides it.
- [ ] Super+left/right mouse drag moves/resizes windows.
- [ ] Existing volume/brightness and touchpad behavior remain functional.
- [ ] If Firefox and Nautilus are installed, Super+B and Super+E open them.
- [ ] Super+Shift+Escape returns to login, and GNOME is still available.

No screen locker is installed/configured by this phase. Test rollback only when ready (save work first; latest snapshot is the most recent pre-apply state): `bash scripts/rollback.sh`, check restored behavior, then apply again.

Record actual owner acceptance in STATUS.md. A successful mock suite or Git commit alone is not acceptance.

## Phase 03 manual acceptance (pending)

Follow SESSION_SECURITY.md in order. Check installed versions, no config errors, correct lock coverage and wrong/correct password behavior, clock/date, battery, local avatar or fallback, media controls for playing/paused players, solid background and native fades. Verify no keyboard indicator or private notifications. After manual authentication succeeds, verify managed background idle: dim/restore, 5min lock, 8min DPMS off/on, 15min battery suspend, AC no inactivity suspend, media inhibitors, explicit suspend/wake and lid closure. Keep the machine attended until complete. Mock tests extend file ownership, session template installation and rollback coverage; they do not exercise PAM or actual compositor behavior.

### Revised wallpaper and transition acceptance

Automated:
```bash
python3 tests/lock_background.py
bash tests/deployment.sh
```
The renderer uses a synthetic image and verifies exact size, rounded outer corner, sharp exterior, blurred interior, deterministic output and missing-file fallback. Deployment tests run a fake compositor and exercise both profile references, generated image reuse, rollback and existing safeguards. They do not prove real authentication or rendering.

On the actual laptop:
- Confirm the local Pikachu image is used full-screen, unblurred outside the inset panel and smoothly blurred inside it. Compare inset, width, height, large corners and spacing with the latest reference.
- Super+L starts the native manual fade, wrong password is rejected, correct password unlocks and the fade reverses. No separate timed blur stage is claimed.
- Super+Shift+L or direct quick-lock command locks immediately, with no fade.
- Confirm clock/date, avatar, username/password, cached weather, battery and media controls for playing/paused players. The keyboard layout label stays absent.
- Test at the target 1920x1200/125%; other aspect ratios and monitor hotplug require real checks.
- Verify managed background idle after the manual/fallback paths work.

### Media card and alternate binding

Run `python3 tests/lock_media.py` for fake player metadata, local-art/remote-art fallback, transparent inactive state, pause/resume and fixed action targeting. Then run deployment tests. Actual acceptance: verify weather is below date and above avatar, play a YouTube track in Firefox, pause on lock screen, observe retained card and play icon, resume, observe progress, close the player and verify disappearance. Verify the real UI card never covers the password field. Test no metadata/unknown length and local art when available. Browser controls and progress may be limited by MPRIS. Test both lock modes from a safe workspace, check logs for requested mode/profile and native fade messages; native fade works at 996bb32; shortened timing and physical-code keybind still require testing. Idle testing remains separate.

### Battery and visual tuning

Run `python3 tests/lock_media.py` for battery fixture parsing, invalid/missing data, proportional fill, low/charging colors and cached image updates. Run `python3 tests/lock_background.py` for the revised radius-24 renderer; deployment tests assert both battery placeholder references and updated 900/700ms fades and button positions. On device verify the three buttons sit inside the card, play/pause still works, the battery icon precedes its text and follows the actual charge level, and the reduced blur/fade matches preference. No changes to idle acceptance.

### Weather integration

Run `python3 tests/weather.py` (no live HTTP), followed by `bash tests/deployment.sh`. Verify that both deployed files exist, invalid TOML is rejected before mutation, both profiles use the same manual location and the worker dispatch is mocked in deployment tests. Actual acceptance: after apply, run the deployed helper's status/refresh commands from WEATHER.md. Confirm Miami, Florida and a realistic temperature, condition/icon, city-only line below the weather (no provider name) and no profile overlap. The offline regression test asserts the location command prints exactly Miami, Florida. Check that the next lock reads cache, weather remains readable offline with the correct Cached/expired behavior, and authentication remains independent. Verify a login starts one worker; rollback to before this milestone removes its startup rule and files, and worker exits on its next check. Do not change the actual city just to test; fixture tests cover mismatch. Idle remains untested.

### Avatar spacing

Deployment assertions cover the fallback silhouette/frame and an optional local .face photo in both generated profiles. On device, confirm the picture sits visibly closer to the username than to the city/weather, with no overlap. Other widgets must remain unchanged.

### Logind brightness correction

Run `python3 tests/brightness.py` for fake sysfs and mocked D-Bus tests. Deployment assertions verify the managed helper and both idle callbacks, with all four timeouts unchanged. On the laptop stop Hypridle, apply, use the direct dim/restore command in SESSION_SECURITY.md from a moderate brightness, and confirm it returns to exactly the prior level rather than 100%. Restart foreground Hypridle, wait 120s without activity, and verify dim and restore upon mouse movement. Also verify an already-low brightness is not raised. Owner already reports the other idle actions work; confirm the remaining AC/battery, wake authentication, lid and inhibitor cases before enabling autostart. The full updated deployment suite has not been run for this commit.

### Background idle lifecycle

Run `bash tests/idle-lifecycle.sh` for isolated ownership, stop/restore, dispatch and offline/disabled tests. Deployment tests assert the autostart rule and dispatch. On the laptop stop the old foreground trial once, apply, verify one daemon and its log, close the terminal and verify the daemon, then verify after next login. Apply again with managed Hypridle running; it should restart once. Rollback to a snapshot before autostart only when ready and verify it stops; apply again. Confirm exact restore, wake authentication, lid, inhibitors and AC no-suspend. Full deployment and real compositor lifecycle tests remain pending.

### Workspace swipe sensitivity

After apply, run scripts/check.sh and verify gestures:workspace_swipe_distance is 1000 and gestures:workspace_swipe_cancel_ratio is 0.0 (float representation can vary); no config errors. Test the existing touchpad workspace gesture with short left/right swipes between several workspaces, including a slow deliberate swipe, a quick flick, and a very small recognized swipe that may now complete with the zero cancellation ratio. Confirm no accidental switching during ordinary scrolling and unchanged workspace order, gesture direction and keyboard shortcuts. Adjust the two source values in 20-input-layout.conf only if requested. Deployment assertions check both generated settings; full deployment and physical gesture tests are pending.

### Shared theme acceptance (Phase 05 and later)

Test two distinct wallpapers and one low-contrast/limited-color wallpaper. Verify two generated palettes each have at most four distinct configured RGB swatches derived from their respective selected wallpapers (including approved brightness/saturation adjustments). Every managed desktop component uses only desktop swatches; both lock profiles, panel and widget renderers use only lock swatches, with optional opacity. Wallpaper/media imagery and composited pixel values are excluded. Verify readability and semantic status feedback, correct wallpaper/palette propagation and rollback on generation failure, no stale or independently generated component palettes, no theme generation during locking, and no regression in authentication/idle behavior. Apply these criteria to the initial implemented adapters and future desktop components.

For the approved adaptive extraction, include bright, dark, monochrome and low-contrast fixtures; verify adaptive light/dark selection, contrast of foreground against the actual composited surface, the four-color cap and palette-only gradients/monochrome theme icons. Reject unrelated fixed fallback swatches. Exact contrast thresholds and fixture tests will be specified with the generator. The final Phase 04 approval is documentation-only.

### Phase 05 wallpaper selection acceptance (device pending)

Verify a manual graphical picker with previews from ~/Pictures/Wallpapers and no automatic rotation or animated sources. Change the desktop image while keeping independent lock artwork; all monitors should show the same image, with native Hyprpaper switching (instant is accepted until suitable officially packaged crossfade support exists) and the desktop palette refreshed automatically in desktop components; lock artwork, palette and derived assets remain unchanged. Change only lock artwork; verify its own palette and all lock assets regenerate, desktop image and palette stay unchanged, and lock readability remains acceptable. Verify selection persists after login/apply, hotplug uses the shared image, cancellation does not change anything, invalid images or failed generation leave the previous working wallpaper/theme intact, and rollback preserves matching selections/palette. Verify all packages are from approved Ubuntu APT sources, no extra palette colors and no regression in lock/PAM/idle. These are planned tests, not executed runtime tests.

Include a desktop/lock pair with visibly different dominant colors and verify independent light/dark selection, per-context contrast and four-color limits, correct asset routing, persistence and failure recovery without cross-context palette changes. Implementation and test assertions are committed. Initial palette/picker, exact lock renderer and wallpaper lifecycle fixtures passed in isolation; refined picker/media and full integrated suite have not run.

Run `python3 tests/wallpaper.py`, `python3 tests/lock_background.py`, `bash tests/wallpaper-lifecycle.sh`, `python3 tests/lock_media.py`, `python3 tests/weather.py`, and `bash tests/deployment.sh`. Old missing-source solid fallback is superseded by Phase 05 pre-mutation rejection. Actual Rofi, Hyprpaper and locking require attended device acceptance. See WALLPAPERS.md.

### Phase 06 compact spacing

After apply, inspect `hyprctl getoption general:border_size`, `hyprctl getoption general:gaps_in`, `hyprctl getoption general:gaps_out` (gap values may be reported as four sides). Expect 1 for each setting. Tile two or three ordinary windows on an existing workspace; verify narrow separation and one-layout-pixel outer spacing relative to usable monitor area, not including reserved bar space. Check focus changes still use existing palette borders, floating and full-screen behavior are not intentionally changed, and configerrors is empty. At 125% scaling the physical pixel count may differ. Mock deployment assertions added; full suite and laptop tests not run for this change.

### Phases 06–07 acceptance

After pull/apply run scripts/check.sh, hyprctl configerrors and hyprctl animations. Verify the decoration options and all named animation nodes. Tile Kitty, Nautilus and Firefox; confirm compact spacing, 6px squircle corners, no tiled shadows, no inactive dimming, utility opacity change with focus and an opaque browser. Toggle Kitty floating with Super+V: expect 10px rounding, subtle shadow and 95% opacity both focus states. Check GNOME Settings, IDE, video player, image viewer, PiP including Super+Shift+P and fullscreen with Super+F. If a utility class does not match, inspect hyprctl activewindow and report its actual class; do not indiscriminately broaden transparency. Change only the desktop wallpaper: border and shadow colors must come from the new desktop palette and lock palette must stay unchanged. Open/close, move/resize, switch workspaces via keyboard and touchpad, toggle scratchpad, menus/popups; verify restrained timing without bounce. Confirm lock/idle behavior unchanged. The shared move/resize is 180ms, scratchpad fades for 200ms (no native scaling). Run python3 tests/wallpaper.py and bash tests/deployment.sh for palette selection and generated-overlay checks. Static assertions checked; full suite and live visual tests pending.

### Phase 08 acceptance criteria (planned)

Verify one slim continuous top gradient bar, with module order as specified in DECISIONS.md. At 1920x1200/125% and with long titles, the focused app name remains centered, with no module overlap; all ten workspace-purpose icons stay clickable and active/occupied/empty/urgent state is understandable. Check desktop palette propagation, maximum four base swatches and contrast, lock palette unaffected. Verify real audio drives visualizer; stopped/paused playback states, MPRIS supported controls, no fabricated metadata. Hover into either popup and move between trigger/popup and controls without dismissal; close on leave, fullscreen and locking. Verify right status icons and controls, no automatic location detection or unsupported app status claims, no unnecessary dGPU activation, no regressed idle/lock. Ensure apply/reload/rollback and session startup leave one managed bar, no collisions with existing bar or unmanaged config. No executable bar tests yet.

### Phase 08 native bar acceptance

Run python3 tests/bar.py, bash tests/bar-lifecycle.sh and bash tests/deployment.sh. The exact committed renderer passed offline GTK3 CSS and GtkBuilder menu loading under Xvfb for six fixture palettes, with 150 additional multicolor contrast fixtures using existing extraction logic. Exact lifecycle fixtures passed. Full tests/bar.py and deployment suite not executed. After apply, check scripts/check.sh, hyprctl layers and Waybar private log. Verify ten named workspace icons, state styles, 28px target height, symmetric width, focused app centered with long media titles/tray icons, fullscreen behavior and lock coverage. Play/pause/close MPRIS media; confirm real audio affects spectrum only while playing, correct metadata, and each click menu action. Check repeated opens for slow fade; geometry expansion is not implemented. Test volume/brightness/radios/settings individually; restore values after testing, do not test Wi-Fi off during remote-dependent work. Verify optional services fail safely. Compare style on desktop/lock wallpaper changes, then rollback and login. See STATUS_BAR.md.

### Phase 08 reference-layout right popup

Run `python3 tests/quick-settings.py`, `python3 tests/bar.py`, `bash tests/bar-lifecycle.sh`, and `bash tests/deployment.sh`. Verified extracted pure logic against the exact quick-settings test blob, exact mocked lifecycle tests, and GTK3 parse of exact new CSS fragment with dark/light sample palettes. GI/Layer Shell missing in test environment; full GUI and full integrated suite not run. Install official GUI bindings and use scripts/check.sh. Left-click any of the four right status modules. Verify battery/utility header, volume and brightness sliders, split-tile layout in reference order, existing font/colors, and right alignment beneath bar without reducing usable window area. Observe 200ms thin downward extension, 200ms widening and 500ms content fade on each open. Click the same bar icon again: expect controls to disappear immediately, 200ms narrowing, 200ms upward contraction, then disappearance, with no sudden reopen. Click empty wallpaper, a tiled window, the bar and another output to test outside-click dismissal; first click is consumed. Repeat while the panel has acquired keyboard focus and while it has not; click mid-opening to reverse without jumping, click multiple times during closing (ignore duplicates), Escape after focus, focus loss, lock coverage and output selection. Test slider endpoints and real state updates (brightness minimum 1%, avoid accidental radio disruption), toggle Wi-Fi/Bluetooth/power profile only when safe, restore original state. Inactive functions must not issue commands. Test right-click fallback and unchanged media menu. Change desktop vs lock wallpaper and compare colors, apply/rollback while popup open, check managed lifecycle. Actual Wayland behavior and package availability on laptop still pending.

### Quick-settings reverse timing

Run python3 tests/quick-settings.py. New assertions cover exact 900ms boundaries, monotonic opening, reversed stage order and interrupted opening, repeat-close idempotence and invisible initial close. Extracted exact committed animation/motion and test snippets (fingerprints fd1678c2 and 42878725) passed in container. Exact GTK callback excerpt (fingerprint 8e93b06c) passed mocked frame/close checks for focus-out plus activation, Escape, early reversal, one tick callback, canceled slider timers, and destruction only after close. Full GUI/Wayland and integration suite not executed. Test normal same-icon click and actual focus event ordering on laptop, including rapid clicks; check --close still closes immediately before apply/rollback.

### Geometry-only close and outside-click acceptance

Run python3 tests/quick-settings.py, python3 tests/bar.py and bash tests/deployment.sh. Exact committed motion/factory/callback excerpts (2dcebf05/c3f19f09/29dab9f0) passed targeted Python and mocked callback tests; full suite not run. On the laptop, confirm unchanged 900ms opening, instant control hide and 400ms full close. Click on the same bar icon, other bar regions, wallpaper and application windows, including another output if attached. Check no visible full-screen overlay, no extra reserved space, no new focus grab; the initial outside click is consumed and the next click after closing works normally. Test sliders and buttons inside remain usable, rapid/mid-opening clicks, Escape, hotplug, normal and immediate lock, and --close during deployment. Inspect hyprctl layers: rice-quick-dismiss should exist only while the panel is open/closing and never remain after close, rollback or monitor changes. If input is blocked unexpectedly, use keyboard/terminal to run `python3 ~/.config/hypr/rice-ubuntu-1-quick-settings.py --close`. Actual Wayland tests pending.

### Focused application name normalization

Run `python3 tests/bar.py`. The generated JSONC is checked across all six existing palette fixtures for class-only formatting, fixed-center module, unchanged 16-character limit and tooltip, one generic capture, nonoverlap and 31 expected names in both rule orders. Coverage includes RetroArch (com/org), Loupe, TextEditor, future/multicomponent IDs, capitalization, punctuation, existing aliases including case variants, empty, malformed, ordinary, numeric and version-shaped classes. Full bar suite passed using exact verified Git blobs. The actual generated regexes also passed a separate C++ ECMAScript/ICASE harness in lexicographic and reversed order, modeling Waybar 0.15.0 rewrite semantics. `tests/deployment.sh` additionally checks the generated native module and fallback/alias separation; full deployment suite has not been run for this change. After pull/apply focus RetroArch, Loupe, TextEditor, Firefox, Nautilus, Kitty, VS Code and an unknown application if available; verify expected names, unchanged centered appearance, truncation for long names, and updates on focus without showing document/window titles. Actual Waybar rendering remains pending.

### Automatic PiP regression

`tests/deployment.sh` checks the exact native rule, preservation of the manual toggle shortcuts, positive PiP title fixtures and negative ordinary/malformed title fixtures in the generated overlay. Static selector checks passed; full deployment and live PiP acceptance have not been run. Confirm `hyprctl configerrors` is empty after apply.

### Compact Firefox PiP size

After apply, reopen a seekable 16:9 Firefox video in PiP. Hover over the player and confirm its native progress/seek bar is available at the requested compact 368x207 logical-pixel initial size. Inspect hyprctl activewindow for actual size, floating and pinned state. Confirm manual resizing is allowed, regular Firefox windows and other apps are unaffected, and PiP follows workspaces as before. Test a differently proportioned video; client aspect/minimum size and scaling may adjust actual dimensions. If bar is absent, record actual size, Firefox version and viewport behavior before tuning. Static 12 class/title fixtures and dimension checks passed; full deployment and actual GUI behavior pending.

### Quick-settings session controls

Run `python3 tests/quick-settings.py` and `python3 tests/bar.py`; both new regression sections mock all external commands. Fingerprint-verified exact header/action and test excerpts (d9e8ac52, a01ce241, 87a8df83, 987e1358) passed targeted container tests, including both success/failure paths and unchanged power-settings action. Full suite not run. After apply, verify header order, icon fit, tooltips and unchanged controls; opening the menu must not cause logout/shutdown. Save all work before live tests. Verify sign-out ends the current Hyprland login session and returns to GDM, with no whole-user termination; log in again and verify normal startup. Test shutdown last when safe, with no unsaved work. It should request ordinary power-off and respect inhibitors/authorization. A policy or session-resolution failure should show the existing action failure message, not invoke a privileged fallback. No real power/session commands were executed in automated verification.
