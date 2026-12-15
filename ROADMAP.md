# Penguix yol haritası (Arch)

Durum: `[x]` bitti, `[~]` kısmen, `[ ]` başlamadı

## M0 - Arch'a geçiş  `[x]`
- [x] Debian kodu `legacy/debian` altına arşivlendi
- [x] 36 Debian paketi Arch PKGBUILD'ine çevrildi
- [x] `penguix-archinstall` (archinstall profili) eklendi
- [x] Tux ASCII/PNG, duvar kağıtları, fastfetch (sarı anahtarlar), GRUB/Plymouth/SDDM
- [x] os-release / lsb-release / issue / motd → Arch (`ID_LIKE=arch`)

## M1 - pacman deposu  `[x]`
- [x] `repo-add` ile `penguix.db.tar.gz` üretimi (yerel: 37 paket)
- [x] `penguix-archive-keyring` + `pacman-key`
- [x] `[penguix]` pacman.conf
- [x] CI `arch-repo` workflow

## M2 - ISO  `[~]`
- [x] archiso profili (releng + Penguix katmanı)
- [x] `archinstall` + `/root/penguix.json` + tty1 otomatik başlatma
- [ ] CI'da `mkarchiso` ile ilk ISO
- [ ] QEMU smoke test

## M3 - Masaüstü profilleri  `[x]`
- [x] GNOME, XFCE, KDE Plasma, LXQt, COSMIC, Hyprland, i3wm (archinstall profilleri)
- [x] LightDM/SDDM/GDM markalama
- [ ] Her masaüstü için VM testi

## M4 - İlk açılış  `[~]`
- [x] `penguix-welcome`, `penguix-update` (pacman)
- [x] `tux` CLI (pacman)
- [ ] İlk açılış sihirbazı

## M5 - QA  `[ ]`
- [ ] VM matrisi: masaüstleri × (BIOS/UEFI)
- [ ] Gerçek donanım (NVIDIA/AMD/Intel)
- [ ] Btrfs snapshot + rollback

## Riskler
1. archinstall JSON şeması sürümle değişebilir; CI'da test edilmeli.
2. archiso `mkarchiso` root/loop ister; CI'da `--privileged` şart.
3. Penguix GPG anahtarı CI secret olarak yönetilmeli.
