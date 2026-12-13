# Paketler

## Kendi paketlerimiz

| Paket | Icerik |
|---|---|
| `penguix-base-files` | os-release, issue, motd, fastfetch config, Tux ASCII, plymouth, GRUB ve SDDM temalari, duvar kagitlari |
| `penguix-desktop-settings` | dconf/GTK varsayilanlari, sysctl (BBR, fq_codel), zram, earlyoom, SDDM/LightDM ayarlari, kabuk aliaslari |
| `pengu-cli` | `pengu` ve `tux` komutlari, sched-ext servisi, bash completion |
| `penguix-welcome` | Ilk acilis yardimcisi (GTK4 + whiptail) |
| `penguix-update` | Guncelleme/bakim TUI'si |
| `penguix-archive-keyring` | Depo GPG anahtari |

## Yapilandirma dosyalari

| Yol | Amac |
|---|---|
| `/etc/fastfetch/config.jsonc` | Varsayilan fastfetch: Tux logosu, sari anahtarlar |
| `/usr/share/penguix/ascii/tux.txt` | Renkli Tux ASCII |
| `/etc/sysctl.d/99-penguix.conf` | BBR, fq_codel, swappiness |
| `/etc/default/zramswap` | zstd, %25 RAM |
| `/etc/default/earlyoom` | OOM onleme |
| `/etc/penguix/sched.conf` | sched-ext profili |
| `/etc/dconf/db/local.d/00-penguix` | Koyu tema + duvar kagidi |

## tasksel gorevleri

`installer/tasksel/tasks/` altinda 22 gorev var. Kurulumda bu liste
menu olarak gorunur.

## Derleme

```bash
make debs    # out/debs/*.deb
make repo    # out/repo (imzali)
```
