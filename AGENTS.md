# AI agent instructions

Read this file before making changes. This repository is the single source of truth for a personal Ubuntu/Hyprland rice. The owner chooses the user experience; agents implement approved choices. Work in small, reversible commits on the requested branch. Do not expand scope silently.

## Start here
1. Read README.md, docs/ARCHITECTURE.md, docs/DECISIONS.md, docs/STATUS.md, docs/COMPONENTS.md and docs/ROADMAP.md.
2. Inspect relevant config/scripts and docs/TESTING.md. Verify the current Git branch and latest commit before editing.
3. Establish the requested scope and check its compatibility with confirmed decisions. Consult version-matched upstream documentation where needed.
4. If a preference or component is not decided, propose options rather than committing an arbitrary selection. Small implementation choices may be made within approved scope; document them.
5. Implement, run relevant tests, review the diff, update documentation and commit only the intended files. Never force-push or overwrite unrelated work. Keep the user informed of untested behavior.

## Non-negotiable constraints
- Ubuntu 26.04 LTS and Hyprland 0.53.3 (hyprlang) are the current targets. Do not assume current upstream syntax is compatible.
- Preserve GNOME/GDM, working Intel/NVIDIA PRIME on-demand setup, original local Hyprland config, touchpad and multimedia controls. No driver, kernel, firmware, boot, system-wide input, or login-manager changes without explicit approval.
- Use software from official Ubuntu repositories. PPAs, source builds, external package repositories and replacement desktop frameworks require explicit owner approval; do not introduce workarounds merely for aesthetics. Never execute unreviewed remote scripts. Privileged package installation is separate from ordinary configuration deployment.
- No passwords, tokens, certificates, VPN files, user-specific secrets, raw system logs or full home-directory dumps in Git. Do not commit proprietary/reference images without permission. Do not change repository visibility.
- No direct edits to generated config; modify the tracked modules. Do not add application directories, frameworks, generators or dependencies without a concrete need.
- New PiP windows should default to floating and pinned via a scoped native initial-title rule, retaining manual float/pin toggles and avoiding broad browser-class matches or polling helpers. Firefox PiP additionally targets an initial 368x207 logical-pixel size to retain the native seek bar; apply the size only to recognized Firefox PiP initial class/title pairs and preserve manual resizing.
- Preserve normal middle-click functionality, including the physical mouse middle button. The owner explicitly rejected a global middle-click remap for three-finger media control; defer the touchpad tap request unless an independent implementation is approved.
- Preserve the pull/apply and rollback workflow. New managed files require explicit ownership, destination, backup, failure recovery and tests. Never use broad destructive sync commands.
- Weather locations are always explicitly chosen by the owner. Never detect or infer them; change the tracked manual city and coordinates together only on request. Keep weather network access separate from locking/authentication.
- Maintain two independent wallpaper-derived palettes, one for all project-controlled desktop components and one for all lock-screen components. Each palette contains at most four distinct base RGB colors and is derived exclusively from its own selected wallpaper. Phase 05 uses manually selected static images from ~/Pictures/Wallpapers via a graphical picker; all monitors share the desktop image, and lock artwork is independently selected. Changing either wallpaper automatically regenerates only its corresponding palette and dependent assets. Never propagate one palette into the other. Smooth wallpaper crossfade remains a future requirement; the owner explicitly accepts instant switching while no suitable native crossfade backend is available in official Ubuntu packages. Use Hyprpaper and Rofi for Phase 05; do not add unofficial packages, source builds or custom transition workarounds. Do not add further component-specific palettes, fixed accent/neutral/status colors, or additional gradient stops outside the applicable palette. Reuse palette colors with opacity and blur; wallpaper, photos, media artwork and application content are not palette swatches. Use adaptive extraction (owner-selected option B): dominant wallpaper colors may be adjusted in brightness and saturation for contrast, with an adaptive light/dark theme. Use the four shared roles surface, foreground, primary accent and secondary accent/border (roles may alias). Modern minimalism, moderate frosted-glass transparency, soft consistent blur, subtle borders and shadows, rounded corners, balanced spacing, monochrome minimalist icons, palette-only gradients and smooth decelerating animations without exaggerated bounce are owner-approved. Preserve readability and non-color status cues. Implement this progressively; do not claim existing components already comply. Consult DESIGN.md and DECISIONS.md before styling any component.
- Phase 08 retains Waybar, click activation, semantic workspace icons, fixed-center application name, real audio visualization and the desktop palette only. Owner now explicitly requests the right quick-settings reference layout, keeping current style/font. Use the small official GTK3 Layer Shell popup helper for that panel only; the media menu remains native Waybar. Left-click toggles the panel; repeat click, any ordinary outside click, Escape and focus loss dismiss it. Right-click retains the native fallback when the panel is closed. The graphical header places a real current-session sign-out button between lock and shutdown; power-off must use normal systemd policy and inhibitors without force or sudo, and sign-out must target only the invoking login session. Opening is 200ms downward, 200ms widening, 500ms content fade. Closing hides controls immediately, narrows for 200ms and contracts upward for 200ms with no fade-out. Use temporary transparent pointer-only dismissal layers, not global mouse hooks or persistent input capture. The outside click is consumed as a modal dismissal, not replayed. Repeated dismissal while closing must not reopen the popup. Explicit deployment/rollback close and detected locking remain immediate. Do not replace Waybar, introduce a shell framework, add unofficial packages, alter other animations or fabricate unsupported actions. The centered name uses the native hyprland/window class format and native rewrites generated by scripts/render-bar.py. Preserve explicit friendly aliases, capitalization of the final component of reverse-domain IDs, unchanged fallback for other classes, fixed-center layout and the existing truncation. Keep aliases anchored and capture-free; the generic rule excludes them, independent of JSON order. See DECISIONS.md and STATUS_BAR.md.
- No unattended device use until an actual locker and idle behavior have been configured and tested.

## Documentation contracts
- DECISIONS.md: approved preferences, provisional defaults and open decisions. Do not convert recommendations into decisions.
- ARCHITECTURE.md: current system boundaries and future extension contract; distinguish implemented from planned.
- COMPONENTS.md: installed/managed/undecided inventory, dependencies, locations and versions (unknown stays unknown).
- STATUS.md: current milestone, blockers, evidence and next actions. Distinguish committed, locally tested with mocks, and accepted on the laptop.
- ROADMAP.md: sequencing and dependencies, not a substitute for status.
- TESTING.md: automated and manual acceptance checks.
- TROUBLESHOOTING.md: diagnosis and safe recovery.
- CHANGELOG.md: append historical changes; do not rewrite prior history.
- DESIGN.md: visual inspiration and unresolved aesthetics.

## Definition of done
- [ ] User choices respected and documented.
- [ ] Target version and dependencies verified/documented.
- [ ] Configuration ownership, backup and rollback preserved.
- [ ] Relevant tests run; limitations recorded honestly.
- [ ] Docs and status synchronized with the actual diff.
- [ ] Commit made only within requested scope.
- [ ] Owner accepts behavior on the actual laptop before calling a phase complete.

The normal laptop workflow is `git pull --ff-only && bash scripts/apply.sh`. Report any exceptions and manual install steps clearly. Do not claim remote changes have been installed on the laptop.
