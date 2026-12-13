# AGENTS.md — Penguix deposu

## Proje
Penguix: Debian Testing snapshot tabanlı, d-i metin kurulumlu, çok masaüstlü dağıtım.

## Değişmez kurallar
- Dağıtım adı **Penguix**. Komutlar: `pengu`, `penguix-update`, `penguix-welcome`.
- `neofetch` **asla** kurulmaz. Sadece `fastfetch`.
- fastfetch varsayılan logosu **builtin `linux`** (Tux). Anahtar renkleri **sarı**.
- Kurulum arayüzü İngilizce; Türkçe dil paketleri varsayılan kurulur.
- Debian markası/logo kullanılmaz.

## Build
```bash
make deps && make assets && make rootfs
```
`make iso` loop device ve root gerektirir; CI'da privileged container kullanılır.

## Doğrulama
Config değişince: `fastfetch -c branding/fastfetch/config.jsonc --logo none`
ve `tools/lint.sh` çalıştır.
