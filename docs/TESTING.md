# Phase 02 acceptance checklist

Run inside Hyprland after applying. Save work before testing session exit.

```bash
hyprctl configerrors
hyprctl monitors
hyprctl getoption general:layout
hyprctl getoption input:follow_mouse
hyprctl workspaces
hyprctl binds
```

- [ ] No config errors.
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

No screen locker is installed/configured by this phase. Test rollback only when ready: `bash scripts/rollback.sh`, check restored behavior, then apply again.
