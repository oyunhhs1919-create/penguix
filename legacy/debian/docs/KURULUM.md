# Penguix kurulum rehberi

## 1. ISO'yu yaz

```bash
sudo dd if=penguix-1.0-amd64.iso of=/dev/sdX bs=4M status=progress oflag=sync
```

`/dev/sdX` yerine kendi USB aygıtını yaz. Yanlış aygıt tüm veriyi siler.

## 2. Açılış

Bilgisayarı USB'den başlat. GRUB menüsünde:

- **Install Penguix 1.0 (text installer)** — otomatik, preseed ile
- **Install Penguix 1.0 (manual text installer)** — her adımı sen seçersin
- **Expert mode** — en ince ayar

Kurulum arayüzü İngilizce, klavye Türkçe (tr) gelir.

## 3. Masaüstü / profil seçimi

tasksel ekranında tek bir masaüstü veya bir profil seç:

| Seçim | Kimin için |
|---|---|
| GNOME | Varsayılan, modern |
| KDE Plasma | En çok özelleştirme |
| Xfce | Dengeli, hafif |
| **Potato PC profile** | 1 GB RAM, çok hafif (LXQt + NetSurf) |

`penguix-base-turkish` görevini de işaretlersen Türkçe dil desteği kurulur
(locale, fontlar, yazım denetimi, LibreOffice çevirisi).

## 4. Disk

- **Sadece /** — ext4 (tek seçenek)

## 5. İlk açılış

1. Plymouth "yürüyen Tux" animasyonu görünür.
2. Oturum açınca `penguix-welcome` açılır.
3. Terminalde `fastfetch` yaz: Tux logosu ve sarı başlıklarla sistem bilgisi.

## 6. Kurulum sonrası

```bash
sudo penguix-update      # güncelleme TUI
sudo tux driver          # GPU sürücüsü (NVIDIA/AMD/Intel)
```

## Sorun giderme

- **Wi-Fi yok**: `sudo tux install firmware-iwlwifi`
- **NVIDIA siyah ekran**: GRUB'da `nomodeset` ile aç, sonra `sudo tux driver`
- **Snapshot'a dön**: GRUB menüsünde "Penguix snapshots" girdisi
