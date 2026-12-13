# Penguix

Debian Testing snapshot tabanlı, metin (d-i) kurulumlu, çok masaüstlü Linux dağıtımı.

> Durum: **iskelet + doğrulanmış parçalar**. Aşağıdaki "Doğrulama" bölümüne bak.

## Kararlar (kilitli)

| Konu | Karar |
|---|---|
| Taban | Debian Testing **snapshot** (Kali modeli), tarih `SNAPSHOT_DATE` ile sabit |
| Kurulumcu | Debian Installer (d-i) + `tasksel` |
| Kurulum dili | İngilizce arayüz, **Türkçe dil desteği** kurulur |
| Varsayılan çekirdek | `linux-image-penguix-lts` (Debian LTS) |
| İkinci çekirdek | `linux-image-penguix-edge` (mainline, bizim derleme — v1.2) |
| fastfetch | Varsayılan `--logo linux` (Tux), anahtarlar **sarı** |
| neofetch | **Kurulmaz** |
| Logo | Standart Linux pengueni (Tux) |
| ARM64 | v1.3 |

## Hızlı başlangıç

```bash
make deps        # derleme bağımlılıklarını kur (sudo)
make assets      # logo/duvar kağıdı/grub görsellerini üret
make rootfs      # minimal Penguix kök dosya sistemini üret (mmdebstrap)
make iso         # kurulabilir ISO üret (live-build)
make test        # QEMU smoke test
```

## Dizin yapısı

```
branding/     Tux ASCII, fastfetch, plymouth, grub, sddm, gdm, duvar kağıtları
installer/    d-i preseed, tasksel görevleri, ISO grub menüsü
packages/     kendi .deb paketlerimiz (base-files, keyring, pengu, welcome, update)
kernel/       edge çekirdek config + yamalar
repo/         imzalı APT deposu (GitHub Pages üzerinde yayınlanır)
tools/        build, test, asset üretim scriptleri
iso/          live-build yapılandırması
ci/           GitHub Actions
docs/         mimari ve paket dokümantasyonu
```

## Paket yönetimi

Penguix'te paket komutu `tux`'tur. Debian ve Penguix depolarını birlikte kullanır:

```bash
sudo tux install fastfetch      # Debian deposundan gelir
sudo tux install pengu-cli      # Penguix deposundan gelir
sudo tux update                 # depoları yenile + yükselt
tux search video editor
```

Penguix dışı bir Debian sisteminde depoyu elle eklemek isterseniz:

```bash
curl -fsSLO https://oyunhhs1919-create.github.io/penguix/penguix-archive-keyring.asc
sudo install -m 644 penguix-archive-keyring.asc \
  /usr/share/keyrings/penguix-archive-keyring.gpg
echo "deb [signed-by=/usr/share/keyrings/penguix-archive-keyring.gpg] \
https://oyunhhs1919-create.github.io/penguix ./" \
  | sudo tee /etc/apt/sources.list.d/penguix.list
sudo apt update && sudo apt install pengu-cli
```

Debian paketlerini kendi alan adınız üzerinden geçirmek isterseniz
[tools/debian-proxy-worker.js](tools/debian-proxy-worker.js) ve
[docs/PROXY.md](docs/PROXY.md) dosyalarına bakın.

`main` dalına yapılan her push'ta `repo-publish` iş akışı paketleri derler,
GPG ile imzalar ve `gh-pages` dalına yayınlar. Ayrıntı: [docs/REPO.md](docs/REPO.md).

## Doğrulama

Bu depoda gerçekten çalıştırılıp doğrulananlar:

- `fastfetch --logo linux` → Tux logosu ✔
- `display.color.keys = "yellow"` → sarı anahtarlar (`ESC[33m`) ✔
- fastfetch özel logo dosyasında ANSI renk desteği ✔
- `mmdebstrap` ile minimal kök dosya sistemi ✔ (bkz. `make rootfs`)

Henüz doğrulanmamış (CI'da test edilecek): ISO üretimi, d-i markalama, plymouth animasyonu.

## Lisans

Kod: MIT. Tux logosu: Larry Ewing (izinli, ticari kullanım serbest).
Debian markası kullanılmaz; "Debian tabanlı" ifadesi kullanılır.
