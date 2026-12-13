# AGENTS.md — Penguix deposu

## Proje
Penguix: Debian Testing snapshot tabanlı, d-i metin kurulumlu, çok masaüstlü dağıtım.

## Değişmez kurallar
- Dağıtım adı **Penguix**. Paket komutu **`tux`** (`pengu` sembolik bağ); ayrıca `penguix-update`, `penguix-welcome`.
- `neofetch` **asla** kurulmaz. Sadece `fastfetch`.
- fastfetch varsayılan logosu **builtin `linux`** (Tux). Anahtar renkleri **sarı**.
- Kurulum arayüzü İngilizce; Türkçe dil paketleri varsayılan kurulur.
- Debian markası/logo kullanılmaz.

## APT deposu
- Yayın: https://oyunhhs1919-create.github.io/penguix (`gh-pages`, Pages legacy, HTTPS zorunlu)
- İmza anahtarı: `Penguix Archive <archive@penguix.local>`, parmak izi `EF6791D20AB18EDB`
- Yayın akışı: `main` push → `.github/workflows/repo-publish.yml` → `repo/setup-repo.sh` + `tools/publish-repo.sh`
- CI imzası için repo secret: `PENGUIX_GPG_KEY` (armored secret key)
- Sayfa `tools/gen-repo-index.py` ile `Packages`/`Release` dosyalarından üretilir; elle HTML düzenlenmez.
- Debian paketleri ayrı gelir (`deb.debian.org`); bu depo yalnız Penguix paketlerini taşır.
- GitHub Pages proxy yapamaz; tam proxy istenirse `tools/debian-proxy-worker.js` (Cloudflare) kullanılır.

## Build
```bash
make deps && make assets && make rootfs
```
`make iso` loop device ve root gerektirir; CI'da privileged container kullanılır.
`--loadlin false` zorunlu (forky'de `loadlin` paketi yok).

## Doğrulama
Config değişince: `fastfetch -c branding/fastfetch/config.jsonc --logo none`
ve `tools/lint.sh` çalıştır.
