# Customization decisions

## Confirmed
- Ubuntu 26.04 LTS remains the OS; GNOME and GDM remain available as fallback.
- Hyprland 0.53.3, Wayland, Dwindle tiling with manual floating.
- Click-to-focus with directional keyboard navigation (follow_mouse = 0).
- Laptop panel eDP-1, 1920x1200 at 165 Hz, 125% scaling.
- Dedicated workspaces in order: status, browser, development, terminal, media, communications, others.
- Custom keyboard shortcuts, especially Super+T for terminal and Super+Q for closing windows.
- Brazilian Portuguese keyboard in Hyprland: XKB `br`, default ABNT2 variant. Do not change GNOME, console, or system-wide layout.
- GitHub is the source of truth. The laptop pulls and applies changes; AI agents maintain project code, docs and tests. Owner makes functional and aesthetic decisions.
- Preserve a simple, modular, reversible deployment architecture; no blind third-party installs. Session security before unattended use.
- Keep current Intel/NVIDIA PRIME on-demand drivers; don't force GPU selection without evidence.

## Workspace mapping

| ID | Label | Shortcut |
|---|---|---|
| 1 | Status | Super+1 |
| 2 | Browser | Super+2 |
| 3 | Development | Super+3 |
| 4 | Terminal | Super+4 |
| 5 | Media | Super+5 |
| 6 | Communications | Super+6 |
| 7 | Files | Super+7 |
| 8 | Other 1 | Super+8 |
| 9 | Other 2 | Super+9 |
| 10 | Other 3 | Super+0 |

Workspace 7 is provisionally reserved for files; 8-10 are miscellaneous. All ten are persistent. App-specific assignment rules are deferred until app choices/class names are known. Terminals can open anywhere. The scratchpad is named scratchpad.

## Keyboard mapping

| Shortcut | Action |
|---|---|
| Super+T | Kitty terminal (provisional terminal) |
| Super+Q | Close focused window |
| Super+B | Firefox (provisional browser) |
| Super+E | Nautilus (provisional file manager) |
| Super+F | Fullscreen |
| Super+V | Toggle floating |
| Super+1-0 | Workspace 1-10 |
| Super+Shift+1-0 | Move window to workspace |
| Super+arrows | Focus window |
| Super+Shift+arrows | Move window |
| Super+Tab / Super+Shift+Tab | Next / previous open workspace |
| Super+S | Toggle scratchpad |
| Super+Ctrl+S | Send window to scratchpad silently |
| Super+left/right mouse drag | Move/resize |
| Super+Shift+Escape | Exit Hyprland |
| Super+Space | Reserved: launcher |
| Super+L | Reserved: lock screen |
| Super+Shift+S | Reserved: selection screenshot |

Original Super+C (close) and Super+M (exit) are intentionally retired. Other original bindings not explicitly overridden are preserved.

## Provisional implementation choices

Persistent workspace labels, Files workspace 7, Kitty, Firefox and Nautilus bindings are initial defaults, subject to owner acceptance. No dedicated routing or application theming is implemented. The existing base config remains local and untouched except for the managed source directive.

## Deferred decisions

Colors, wallpaper, border/gap styling, opacity, animations, status bar, fonts, icon theme, cursor, terminal, shell, prompt, launcher, notifications, widgets, media, application themes, automatic app placement, lock screen, idle management, boot/login screen.

See DESIGN.md for inspiration only, COMPONENTS.md for inventory, STATUS.md for current evidence and ROADMAP.md for sequencing.

## Documentation for installed version

- https://wiki.hypr.land/0.53.0/configuring/variables/
- https://wiki.hypr.land/0.53.0/configuring/workspace-rules/
- https://wiki.hypr.land/0.53.0/configuring/binds/
