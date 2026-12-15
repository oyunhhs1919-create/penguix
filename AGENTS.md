# AGENTS.md — Penguix deposu

## Proje
Penguix: **Arch Linux** tabanlı, `archinstall` ile kurulan, çok masaüstlü dağıtım.

## Değişmez kurallar
- Dağıtım adı **Penguix**. Paket komutu **`tux`**; ayrıca `penguix-update`, `penguix-welcome`.
- `neofetch` **asla** kurulmaz. Sadece `fastfetch`.
- fastfetch varsayılan logosu **builtin `linux`** (Tux). Anahtar renkleri **sarı**.
- Kurulum **Arch'ın kendi `archinstall`'ı** ile yapılır; özel kurulumcu yok.
- Arch/Debian markası/logo kullanılmaz.

## pacman deposu
- Yayın: https://oyunhhs1919-create.github.io/penguix (`gh-pages`, `arch/x86_64`)
- İmza anahtarı: `Penguix Archive <archive@penguix.local>`, parmak izi `EF6791D20AB18EDB`
- Yayın: `main` push → `.github/workflows/arch-repo.yml` → `arch/repo/build-repo.sh` + `arch/tools/publish.sh`
- CI imzası için repo secret: `PENGUIX_GPG_KEY` (base64 armored secret key)
- Site `arch/tools/gen-repo-index.py` ile `penguix.db.tar.gz` ve ISO'dan üretilir; elle HTML düzenlenmez.
- Arch paketleri `archlinux.org`'dan gelir; bu depo yalnız Penguix paketlerini taşır.

## Build
```bash
./arch/repo/build-repo.sh
./arch/archiso/build-iso.sh
```
`mkarchiso` loop device ve root ister; CI'da `--privileged` archlinux container kullanılır.
Yerel iç içe konteynerde mount izni olmayabilir; ISO'yu CI'da derleyin.

## Archinstall profili
- `arch/packages/penguix-archinstall/files/etc/archinstall/penguix.json`
- Masaüstü: `profile_config.profile` (`Desktop` + `Xfce`/`GNOME`/`KDE Plasma`/`LXQt`/`COSMIC`/`Hyprland`/`i3-wm` ...)
- `custom-commands`: `[penguix]` deposu + keyring + `penguix-*` paketleri + `fastfetch` + `mkinitcpio -P`

## Doğrulama
Config değişince: `fastfetch -c arch/branding/fastfetch/config.jsonc --logo none`
ve `bash -n` ile betikleri kontrol et.

## Eski sürüm
Debian tabanlı uygulama `legacy/debian` altında arşivlidir (apt repo, d-i, live-build).
