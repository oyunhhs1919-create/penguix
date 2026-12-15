# Penguix

Arch Linux tabanlı, Tux kimlikli, **Arch'ın kendi `archinstall`'ı** ile kurulan dağıtım.

## Kararlar

| Konu | Karar |
|---|---|
| Taban | Arch Linux (archiso ile derlenen canlı ISO) |
| Kurulum | Arch'ın kendi `archinstall`'ı; Penguix profili `/root/penguix.json` |
| Masaüstü | archinstall profilleri: GNOME, XFCE, KDE Plasma, LXQt, COSMIC, Hyprland, i3wm ve daha fazlası |
| fastfetch | Tux logosu, **sarı** anahtarlar |
| Paket | pacman + imzalı `[penguix]` deposu |
| Logo | Standart Linux pengueni (Tux) |

## Dizin yapısı

```
arch/packages   PKGBUILD'ler (36 port + penguix-archinstall)
arch/archiso    archiso profili (releng + Penguix katmanı)
arch/repo       pacman deposu (repo-add, pacman.conf)
arch/site       index / paketler / indir
arch/tools      Debian→PKGBUILD üretici, site üretici, yayın
arch/branding   Tux, fastfetch, plymouth, grub, sddm, duvar kağıtları
legacy/debian   eski Debian tabanlı sürüm (arşiv)
```

## Derleme

Arch container içinde:

```bash
./arch/repo/build-repo.sh      # makepkg + repo-add
./arch/archiso/build-iso.sh    # mkarchiso
```

CI: `.github/workflows/arch-repo.yml` ve `arch-iso.yml`.

## Kurulum

ISO'yu aç, `archinstall` çalıştır. Penguix profili `/root/penguix.json` içinde hazır;
masaüstünü archinstall menüsünden seç.

## Paket yönetimi

```bash
sudo pacman -Syu
sudo tux install fastfetch
sudo tux update
```

Depoyu elle eklemek için `arch/repo/pacman.conf` dosyasına bakın.

## Lisans

Kod: MIT. Tux logosu: Larry Ewing (izinli, ticari kullanım serbest).
