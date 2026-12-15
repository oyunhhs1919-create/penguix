# Mimari

## Katmanlar

```
 +-----------------------------------------------------+
 |  Kullanici araclari                                 |
 |  pengu  |  penguix-update  |  penguix-welcome       |
 +-----------------------------------------------------+
 |  Penguix paketleri (out/repo, GPG imzali)           |
 |  base-files, desktop-settings, cli, welcome, update |
 +-----------------------------------------------------+
 |  Cekirdek                                           |
 |  linux-image-penguix-lts (Debian)                   |
 |  linux-image-penguix-edge (mainline + fragment)     |
 +-----------------------------------------------------+
 |  Debian Testing snapshot (@SNAPSHOT@)               |
 +-----------------------------------------------------+
```

## Snapshot modeli (Kali)

`SNAPSHOT` degiskeni snapshot.debian.org uzerindeki bir zaman damgasidir.
Ayni damga ile her build ayni paket surumlerini alir. Boylece "en son surum"
ile "tekrarlanabilir build" celiskisi azalir.

```bash
make iso SNAPSHOT=20251201T000000Z
```

## Kurulum akisi

1. GRUB menusu -> `auto=true priority=critical preseed/file=/cdrom/preseed/penguix.cfg`
2. d-i preseed'i okur: dil en, klavye tr, mirror snapshot.
3. tasksel ekrani: kullanici masaustu veya profil secer.
4. d-i kurar, GRUB yazar, yeniden baslar.
5. Plymouth yuruyen Tux animasyonunu gosterir.
6. `penguix-welcome` ilk acilista calisir.

## fastfetch

- `/etc/fastfetch/config.jsonc` -> varsayilan. Logo: builtin `linux` (Tux).
- `/usr/share/fastfetch/presets/penguix.jsonc` -> ozel ASCII Tux.
- Anahtar rengi `display.color.keys = "yellow"`.
- `neofetch` kurulmaz.

## Guvenlik

- AppArmor profilleri acik.
- `ufw` kurulu ama kapali; `sudo ufw enable`.
- Tam disk sifreleme d-i icinde secilebilir (LUKS).
- `unattended-upgrades` guvenlik guncellemelerini alir.
