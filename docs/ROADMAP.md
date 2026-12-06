# Roadmap

Phases use the following numbering from the architecture milestone onward. The older changelog references retain their historical numbering. See STATUS.md for live state.

| Phase | Focus | Exit condition |
|---|---|---|
| 00 | Project architecture | Agent rules, docs, reversible deployment tests |
| 01 | Desktop foundation | Hyprland runs, GNOME fallback preserved |
| 02 | Window behavior | Approved behavior and pt-BR keyboard accepted on device |
| 03 | Session security | Locker/idle tested before unattended use |
| 04 | Visual identity | Complete: owner-approved adaptive wallpaper-derived maximum-four-color palette, adaptive light/dark and consistent modern minimalist design specification |
| 05 | Wallpaper and independent palettes | Manual graphical static picker, independent lock artwork and palette, shared desktop image, native switching and automatic adaptive palette regeneration per context implemented with verified official packages (smooth crossfade deferred until native support becomes available in an appropriate official package); initial desktop/lock integration tested (implemented, device acceptance pending) |
| 06 | Window appearance | Approved compact geometry, rounding, selective opacity, blur and shadows implemented; device acceptance pending |
| 07 | Animations | Approved native window/workspace/pop-up transitions implemented; device acceptance pending (shared move/resize, scratchpad fade only) |
| 08 | Status bar | Waybar/CAVA plus reference-layout right quick settings accepted visually; 900ms opening, 400ms geometry-only closing and outside-click dismissal implemented, device testing of close/controls/remaining bar pending; richer media card still deferred |
| 09 | Typography | Fonts, icons, cursor |
| 10 | Terminal | Emulator, shell, prompt, appearance |
| 11 | Launcher and dock | Application navigation |
| 12 | Notifications | Notification center and quick settings |
| 13 | Status workspace | Dashboard and widgets |
| 14 | Media | Music integration and visualizer |
| 15 | Application theming | GTK, Qt, browser, IDE, file manager |
| 16 | Productivity | Clipboard, screenshots, application routing |
| 17 | System appearance | Login screen and boot (optional, explicit approval) |
| 18 | Optimization | Performance, battery, reproducibility |

Dependency order: validate existing foundation, secure session, establish theme, then visual components and productivity. Phases can be reordered explicitly by the owner. For each phase: approve decisions, implement, test, pull/apply, obtain owner acceptance, update STATUS.md. No later phase starts automatically.
