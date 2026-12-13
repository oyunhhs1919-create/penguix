# Penguix paket deposu

Depo, GitHub Pages üzerinde statik olarak yayınlanır. 7/24 açıktır, sunucu
bakımı gerektirmez.

Durum: **yayında**

- Site: https://oyunhhs1919-create.github.io/penguix
- Kaynak dal: `main` · Yayın dalı: `gh-pages`
- Pages: `Deploy from a branch` → `gh-pages` / kök dizin, HTTPS zorunlu

## Yerleşim

| Yol | İçerik |
|---|---|
| `InRelease`, `Release`, `Release.gpg` | imzalı indeks |
| `Packages`, `Packages.gz` | paket listesi |
| `pool/` | `.deb` dosyaları |
| `penguix-archive-keyring.asc` | açık anahtar |
| `.nojekyll` | Jekyll işlemeyi kapatır (zorunlu) |

## Tek seferlik kurulum

1. GitHub'da boş, **public** bir `penguix` deposu aç.
2. Depoya imza anahtarını secret olarak ekle:
   - `Settings → Secrets and variables → Actions → New repository secret`
   - Ad: `PENGUIX_GPG_KEY`
   - Değer: `gpg --armor --export-secret-keys <KEYID>` çıktısı
3. `Settings → Pages → Build and deployment → Deploy from a branch`
   - Branch: `gh-pages`, klasör: `/ (root)`
4. `main` dalına push et. `repo-publish` iş akışı paketleri derler,
   imzalar ve `gh-pages` dalına yayınlar.

Elle yayın:

```bash
./packages/build-debs.sh
./repo/setup-repo.sh
git remote add origin https://github.com/<kullanici>/penguix.git
./tools/publish-repo.sh
```

## İstemci tarafı

```bash
sudo install -m 644 penguix-archive-keyring.asc \
  /usr/share/keyrings/penguix-archive-keyring.gpg

echo "deb [signed-by=/usr/share/keyrings/penguix-archive-keyring.gpg] \
https://<kullanici>.github.io/penguix ./" \
  | sudo tee /etc/apt/sources.list.d/penguix.list

sudo apt update
sudo apt install pengu-cli penguix-base-files
```

Penguix kurulu sistemlerde bu satır hazır gelir. `penguix-archive-keyring`
paketi anahtarı zaten `/usr/share/keyrings/` altına kurar.

## Özel alan adı: repo.penguix.org

1. DNS'te CNAME kaydı ekle:
   `repo.penguix.org  CNAME  <kullanici>.github.io`
2. Depoda `gh-pages` dalına `CNAME` dosyası ekle:

```bash
CNAME=repo.penguix.org ./tools/publish-repo.sh
```

3. `Settings → Pages → Custom domain` alanına `repo.penguix.org` yaz.
4. `Enforce HTTPS` seçeneğini aç.

DNS yayılımı 24 saate kadar sürebilir. Bu sırada `*.github.io` adresi çalışır.

## Sınırlar

- Depo boyutu: 1 GB (Pages sitesi), tek dosya 100 MB
- Bant genişliği: ayda 100 GB (yumuşak sınır)
- Daha büyük trafik için Cloudflare R2 veya kendi nginx sunucusuna geçilir.
  `out/repo` dizini olduğu gibi kopyalanır, yapı değişmez.
