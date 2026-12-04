# Phase 05 — Wallpaper management

## First use

```bash
sudo apt install hyprpaper rofi
cd ~/Workspace/rice-ubuntu-1
git pull --ff-only && bash scripts/apply.sh
```

Supported package versions: Hyprpaper 0.8.3 and Rofi 2.0.0 from official Ubuntu repositories. Run in Hyprland. Place static images under ~/Pictures/Wallpapers; subdirectories supported. First apply prompts for desktop artwork. The previous pikachu_wallpaper.jpg lock image is retained if present; otherwise choose a separate lock image. Bootstrap Rofi may use its default theme before the desktop palette exists.

## Change either wallpaper

```bash
python3 scripts/wallpaper.py pick
python3 scripts/wallpaper.py pick desktop
python3 scripts/wallpaper.py pick lock
```

The first command presents a target selector, the others open the respective graphical thumbnail picker. Escape cancels. Subsequent ordinary applies reuse selections. To bypass the picker, pass `--desktop` or `--lock` and a quoted image path to scripts/apply.sh. No new shortcut or rotation. All desktop monitors use the same native Hyprpaper fallback image with cover fitting; instant switching until suitable official crossfade support exists. Desktop changes restart the identified managed daemon; a brief interruption of the wallpaper layer is possible. Lock-only changes do not restart a running managed Hyprpaper if its config is unchanged.

## Palette and assets

Two managed manifests in the Hyprland config directory (default ~/.config/hypr): rice-ubuntu-1-desktop-theme.toml and rice-ubuntu-1-lock-theme.toml. Each stores source, immutable image, mode and four color roles (surface, foreground, primary, secondary); maximum four RGB swatches, aliases permitted. Same adaptive Python/Pillow extraction, independent results; foreground contrast >=7:1 and accents >=4.5:1 against surface. The lock panel preserves geometry, uses 24px blur, adjusts tint from 46% upward if needed for >=4.5:1 foreground contrast, and uses a palette-derived avatar. Both lock profiles and media/battery widgets consume lock colors. Battery conveys status using percentage, proportional fill and text instead of unrelated colors. Wallpaper, photos, album art, opacity and antialiasing do not count toward base swatches. Desktop adapter scope: borders and Rofi picker, not yet bar, terminal or general application themes.

Static JPEG/PNG/WebP/BMP/TIFF are accepted; maximum 100 MiB and 40 million decoded pixels. Selected image is normalized to PNG (max dimension 4096), stored privately in state/assets by content hash. Ordinary apply reuses it even if original is moved; reselect a modified original to regenerate. Generation happens during apply, not locking. Images, generated config and manifests never enter Git.

## Recovery

Preparation validates both manifests and assets before mutation; cancellation or invalid selections leave live config untouched. Snapshots cover the manifests, named rice-ubuntu-1-hyprpaper.conf, overlay and session files. Reload/activation failure attempts restoration. Dispatch acceptance does not prove Hyprpaper readiness; verify its log. Only an explicitly owned current-session daemon can be stopped. Competing/unmanaged daemons are refused, not killed. Keep cached assets for older snapshots.

```bash
bash scripts/check.sh
pgrep -ax hyprpaper
tail -n 50 "$XDG_RUNTIME_DIR/rice-ubuntu-1-hyprpaper.log"
bash scripts/rollback.sh
```

For offline recovery exit the active Hyprland session and use an authenticated TTY or GNOME. See SESSION_SECURITY.md for lock recovery.

## Acceptance

- Install prerequisites and verify first picker previews, chosen desktop image and one managed Hyprpaper process.
- Select distinctly colored desktop and lock images. Confirm each palette has at most four colors; change either and verify the other manifest is unchanged. Check borders, picker and every lock element for readability.
- Cancel selection; apply again; log out/in; verify persistence, shared desktop image across monitors if available, rollback and recovery.
- While attended verify wrong/correct password, both lock profiles, idle dim/restore, lock, display off, suspend and wake.
- Run TESTING.md checks. Initial palette tests, exact lock renderer and wallpaper lifecycle passed offline; refined picker/media changes and the full integrated suite are not yet executed. Actual Rofi rendering and native Hyprpaper/Hyprlock behavior remain unverified on the laptop.
