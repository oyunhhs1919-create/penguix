# Penguix yol haritasi

Durum isaretleri: `[x]` bitti, `[~]` kismen, `[ ]` baslamadi

## M0 - Kararlar ve markalama  `[x]`
- [x] Isim: Penguix
- [x] Taban: Debian Testing snapshot (Kali modeli)
- [x] Kurulumcu: d-i + tasksel
- [x] Tux ASCII logo, PNG logo, duvar kagitlari (1920/2560/3840)
- [x] fastfetch varsayilan config: `--logo linux`, sari anahtarlar
- [x] GRUB temasi, Plymouth "yuruyen Tux" temasi, SDDM temasi
- [x] os-release / lsb-release / issue / motd

## M1 - Minimal kok dosya sistemi  `[~]`
- [x] Kendi .deb paketleri (base-files, desktop-settings, pengu, welcome, update)
- [x] `tools/build-rootfs.sh` (mmdebstrap)
- [ ] Ilk basarili rootfs build (CI'da dogrulanacak)

## M2 - Kurulum ISO  `[ ]`
- [x] preseed dosyasi (Ingilizce arayuz, tr klavye, snapshot mirror)
- [x] tasksel gorevleri (14 masaustu + 4 profil + temel gorevler)
- [x] ISO grub menuleri
- [ ] `tools/build-iso.sh` ile ilk ISO
- [ ] QEMU smoke test

## M2b - d-i markalama  `[ ]`
- [ ] `main-menu` udeb yamasi (baslik satiri)
- [ ] acilis ekrani logosu
- [ ] "Penguix yukleniyor" metinleri

## M3 - Ilk acilis deneyimi  `[~]`
- [x] `penguix-welcome` (GTK4 + whiptail yedek)
- [x] `penguix-update` TUI
- [x] Surucu yoneticisi (`pengu driver`)
- [x] Flatpak/Flathub hazir
- [ ] Ilk acilis sihirbazi (dil, saat dilimi, tema)

## M4 - Kendi depo ve cekirdek  `[~]`
- [x] APT deposu altyapisi (apt-ftparchive + GPG imza)
- [x] `penguix-archive-keyring` paketi
- [x] Edge cekirdek fragment (sched-ext, preempt, BBR, zram, PSI)
- [ ] `linux-image-penguix-edge` ilk basarili derleme
- [ ] `linux-image-penguix-lts` meta paketi

## M5 - QA  `[ ]`
- [ ] VM matrisi: 14 masaustu x (BIOS/UEFI)
- [ ] Gercek donanim testi (NVIDIA, AMD, Intel)
- [ ] Btrfs snapshot + rollback testi
- [ ] Offline kurulum ISO

## v1.3 - Ileri  `[ ]`
- [ ] Secure Boot (shim + MOK)
- [ ] ARM64 / Raspberry Pi imaji
- [ ] Kendi TUI kurulumcusu (d-i yerine)
- [ ] Kullanici deposu (AUR benzeri)

## Bilinen riskler
1. Debian Testing kayar; snapshot tarihi sabit tutulmali.
2. COSMIC ve Hyprland hala hizli degisiyor; "deneysel" etiketli.
3. Edge cekirdek her surumde test ister.
4. `ananicy-cpp` ve `scx-scheds` paket adlari Testing'de degisebilir.
