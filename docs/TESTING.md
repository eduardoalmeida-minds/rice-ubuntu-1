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

Follow SESSION_SECURITY.md in order. Check installed versions, no config errors, correct lock coverage and wrong/correct password behavior, clock/date, battery, local avatar or fallback, conditional media controls, solid background and native fades. Verify no keyboard indicator or private notifications. Test idle in foreground only after manual authentication succeeds: dim/restore, 5min lock, 8min DPMS off/on, 15min battery suspend, AC no inactivity suspend, media inhibitors, explicit suspend/wake and lid closure. Keep the machine attended until complete. Mock tests extend file ownership, session template installation and rollback coverage; they do not exercise PAM or actual compositor behavior.

### Visual trial acceptance

- Verify regular Super+L still locks as before.
- From an attended, non-sensitive workspace press Super+Shift+L; verify the left frosted panel shows strong blurred snapshot colors, rounded corners, readable widgets and right solid area.
- Observe the fade into the lock and reverse after correct authentication; record actual timing, flicker, black flashes or missing blur. Test an incorrect password and verify it does not unlock.
- Do not confuse a captured snapshot with live blur or crossfade with a staged timeline. Check for readable sensitive details; retain immediate lock for privacy/sleep.
- In mock deployment tests, confirm both generated profiles, no unresolved tokens, and snapshot/rollback coverage. Mock tests cannot prove rendering or authentication.
