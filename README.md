# rice-ubuntu-1

Personal Ubuntu / Hyprland dotfiles. GitHub is the source of truth; the laptop pulls and applies reviewed changes. Target: Ubuntu 26.04.1 LTS, Hyprland 0.53.3 (hyprlang, not Lua).

## First installation (as your normal user)

If needed, install Git and GitHub CLI with `sudo apt install git gh`, then authenticate using `gh auth login` and `gh auth setup-git` (or use an existing SSH configuration).

```bash
git clone https://github.com/eduardoalmeida-minds/rice-ubuntu-1.git ~/rice-ubuntu-1
cd ~/rice-ubuntu-1
bash scripts/apply.sh
```

Run apply from a terminal inside Hyprland. No root privileges, package installs, driver changes, or network downloads are performed by the scripts. Review changes before applying.

## Every update

```bash
cd ~/rice-ubuntu-1
git pull --ff-only && bash scripts/apply.sh
```

To download without applying: `git pull --ff-only`.

## Recovery

```bash
cd ~/rice-ubuntu-1
bash scripts/rollback.sh
```

Rollback restores the main config and managed overlay from the most recent apply snapshot. If the desktop is unusable, press Ctrl+Alt+F3, log in, run the same rollback command, then return to Hyprland or log into Ubuntu/GNOME. Backups are in `$XDG_STATE_HOME/rice-ubuntu-1/backups` (default `~/.local/state/rice-ubuntu-1/backups`), never in Git. You may pass an earlier snapshot directory name to rollback. A snapshot captures the pre-apply state; repeated rollback without selecting a different snapshot restores the same state.

## Scope

- Existing GNOME/GDM, graphics drivers and Hyprland startup, touchpad, and multimedia settings stay intact.
- Existing hyprland.conf is retained. The installer appends a marked source directive and generates one managed overlay from the modular files in config/hypr/conf.
- Explicitly overridden shortcuts are unbound before rebinding. Other original bindings remain.
- No third-party dotfile scripts, secrets, VPN materials, or personal credentials belong in this repository.
- Screen locking/idle management, application routing, aesthetics, launcher and screenshot tools are not implemented yet. **Do not leave this Hyprland session unattended without a working locker.**
- Firefox and Nautilus are provisional shortcuts; if not installed, those shortcuts won't launch anything.
- This initial configuration requires testing on the actual laptop. See [test checklist](docs/TESTING.md).

See [decisions](docs/DECISIONS.md), [roadmap](docs/ROADMAP.md), and [changelog](CHANGELOG.md).
