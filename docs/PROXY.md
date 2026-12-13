# Debian proxy (isteğe bağlı)

Penguix normalde Debian paketlerini doğrudan `deb.debian.org` üzerinden alır.
Bu sayfa, tüm trafiği kendi alan adınız altından geçirmek isterseniz kullanılacak
yolu anlatır.

## Neden GitHub Pages yetmiyor

GitHub Pages yalnız statik dosya sunar. İstek alıp başka sunucuya yönlendiren bir
katman (proxy) çalıştıramaz. Bu yüzden proxy için küçük bir sunucusuz fonksiyon
gerekir.

## Çözüm: Cloudflare Worker

`tools/debian-proxy-worker.js` dosyası hazır bir Worker'dır:

- Yalnız `/debian/dists/*` ve `/debian/pool/*` yollarını açar.
- Gövdeyi bayt bayt aktarır; `InRelease` imzası bozulmaz.
- Yanıtları 6 saat önbelleğe alır, `Range` isteklerini geçirir.
- Ücretsiz katman: günde 100.000 istek.

### Yayınlama

```bash
npm install -g wrangler
wrangler login
wrangler deploy tools/debian-proxy-worker.js --name penguix-deb
```

Ardından `deb.penguix.org` alan adını Cloudflare'e ekleyip rotayı tanımlayın:

```
deb.penguix.org/debian/*  ->  penguix-deb
```

### İstemci tarafı

Penguix içindeki Debian kaynağını proxy'ye çevirmek için:

```bash
sudo sed -i 's|http://deb.debian.org/debian|https://deb.penguix.org/debian|' \
  /etc/apt/sources.list.d/debian.sources
```

İmza anahtarı değişmez; doğrulama aynı şekilde çalışır.

## Neden varsayılan değil

- Debian zaten CDN kullanır ve hızlıdır.
- Proxy tek hata noktası olur: Worker durursa güncelleme de durur.
- Debian arşivi tam ayna olarak 2 TB'ı aşar; tam ayna barındırmak gerekmez.

Bu yüzden varsayılan kurulum doğrudan Debian'ı kullanır. Proxy isteğe bağlıdır.
