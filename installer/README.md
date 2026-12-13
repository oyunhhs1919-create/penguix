# Penguix installer

The installer is the **Debian Installer (d-i)** in text mode. There is no
graphical installer.

## Pieces

- `preseed/penguix.cfg` — automated answers. `@SNAPSHOT@` is replaced at build
  time with a snapshot.debian.org timestamp, so every build uses the same
  package set.
- `tasksel/tasks/*.desc` — the desktop / profile menu. These are copied to
  `/usr/share/tasksel/descs/` inside the installer initrd.
- `iso/boot/grub/grub.cfg` — boot menu of the install ISO.

## Desktop / profile menu

d-i shows the tasksel screen. Tasks named `penguix-*` appear there:

| Task | What it installs |
|---|---|
| `penguix-desktop-gnome` | GNOME (default) |
| `penguix-desktop-kde` | KDE Plasma |
| `penguix-desktop-xfce` | Xfce |
| `penguix-desktop-cosmic` | COSMIC (experimental) |
| `penguix-desktop-hyprland` | Hyprland |
| `penguix-desktop-sway` | Sway |
| `penguix-desktop-i3` | i3 |
| `penguix-desktop-cinnamon` | Cinnamon |
| `penguix-desktop-mate` | MATE |
| `penguix-desktop-lxqt` | LXQt |
| `penguix-desktop-lxde` | LXDE |
| `penguix-desktop-budgie` | Budgie |
| `penguix-desktop-enlightenment` | Enlightenment |
| `penguix-desktop-minimal` | Openbox only |
| `penguix-profile-potato` | Low-end PC profile |
| `penguix-profile-gaming` | Gaming profile |
| `penguix-profile-developer` | Developer profile |
| `penguix-profile-creator` | Creator profile |
| `penguix-base-essential` | Branding, fastfetch, zram, firewall |
| `penguix-base-btrfs` | Btrfs snapshots |
| `penguix-base-turkish` | Turkish language support |
| `penguix-extra-performance` | ananicy-cpp, sched-ext |

## Language

The installer UI is **English**. Turkish language support is installed as a
package task (`penguix-base-turkish`), so the installed system has Turkish
locale, fonts, spell check and translations.

## Branding d-i

d-i branding needs three small udeb patches:

1. `main-menu` — the title line at the top of the screen.
2. `debian-installer-launcher` / `iso-scan` — the logo shown on the splash.
3. `anna` — the "loading additional components" text.

Until those patches are applied the installer shows the stock Debian text.
This is tracked in ROADMAP.md as M2b.
