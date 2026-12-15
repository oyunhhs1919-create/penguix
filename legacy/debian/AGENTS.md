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

## 2026-12-13 guncelleme (v1.1 hazirligi)

- Boot menusu: `installer/iso/boot/syslinux_common/` altindaki dosyalar lb sablonlarini ezer.
  Menu girisi: "Graphical install" + "Install (text mode)". Baslik "Penguix 1.0".
- Splash: `installer/iso/boot/splash.svg` (Tux + Penguix yazisi).
- Preseed: `--bootappend-install "preseed/file=/cdrom/penguix-preseed.cfg"` ve dosya
  `config/includes.binary/` ile ISO kokune kopyalanir (eski `--debian-installer-preseedfile`
  mutlak yol uretiyordu, kurulumda "Debian conf on yapilandirma dosyasi alinamadi" hatasi).
- Kimlik: 0995-penguix-identity hook'u /etc/hostname=penguix, /etc/issue, /etc/motd,
  /etc/os-release, /etc/lsb-release yazar. Motd `tux` komutunu gosterir.
- Plymouth: `plymouth` + `plymouth-themes` paket listesinde; 0996 hook tema secip initramfs kurar.
  Tema: siyah zemin, kosan Tux, sari ilerleme cubugu (`penguix.script`).
- `penguix-base-files` artik `/etc/plymouth/plymouthd.conf` tasimaz (plymouth paketiyle cakisiyordu).
- GRUB temasi: `branding/grub/background.png` Tux + "Penguix 1.0"; tema sagda menu, altta ilerleme cubugu.
- Site: `index.html` = Kaynaklar/Guvenlik/Dogrulama/Depo bilgisi; paket listesi ayri `paketler.html`.

## ISO indirme sunucusu

ISO'yu tarayicidan indirilebilir yapmak icin:

```bash
mkdir -p /workspace/downloads
ln -f out/penguix-1.0-amd64.iso /workspace/downloads/   # veya ln -sf
cp out/penguix-1.0-amd64.iso.sha256 /workspace/downloads/
cp downloads/index.html /workspace/downloads/index.html
setsid nohup python3 tools/serve-downloads.py /workspace/downloads 12000 \
  > /tmp/dl-server.log 2>&1 < /dev/null &
```

Adres: https://work-1-bsskfcnztzyvphfz.prod-runtime.all-hands.dev/
(tools/serve-downloads.py Range destekler; 1.6 GB dosya duraklatilip devam ettirilebilir.)

## GitHub Pages yayin notu

Sayfa `gh-pages` dalindan yayinlanir ama Pages "pages build and deployment"
workflow'u ile derlenir. Ust uste hizli push edilirse onceki run `cancelled`
olur ve son run `in_progress` durumunda takilabilir. Yayin sonrasi dogrulama:

```bash
curl -s -H "Authorization: token $GITHUB_TOKEN" \
  "https://api.github.com/repos/oyunhhs1919-create/penguix/actions/runs?per_page=1" \
  | python3 -c "import json,sys; r=json.load(sys.stdin)['workflow_runs'][0]; print(r['status'], r['conclusion'])"
```

`completed success` olmadan canli sayfayi kontrol etme. Takilirsa bos bir push
ile yeniden tetikle; `.nojekyll` gh-pages kokunde duruyor.

## ISO derleme notlari (2026-12)

- `live-build` gerekli: `sudo apt-get install -y live-build debootstrap squashfs-tools xorriso`.
- Bu sandbox'ta `/sys` mount edilemiyor (CapEff=0). `/usr/lib/live/build/chroot_sysfs`
  icine `|| true` eklendi; derleme icin `/sys` gerekmiyor, `/proc` ve `/dev/pts` yeterli.
- Derleme ~20-30 dk surer: `sudo bash tools/build-iso.sh > /tmp/iso-build.log 2>&1 &`
- Kurulum hatasi teshisi: `/var/log/penguix-install.log` ve `/tmp/penguix-apt.log`
  (hedef sistem icinde degil, canli ortamda).

## Kurulum dili

`penguix-install` iki dilli: `PENGUIX_LANG=en|tr`. Menude "Language" satiri var.
Secim `LOCALE`, `KEYMAP`, motd ve dil paketlerini (task-turkish-desktop /
task-english, firefox-esr-l10n-tr, libreoffice-l10n-tr) birlikte ayarlar.

## Cift isletim sistemi (dual boot)

Kurulumda disk adimi iki mod sunar: `erase` ve `alongside`.

- `alongside` modu mevcut EFI bolumunu (`find_esp`) yeniden kullanir, bicimlendirmez.
- Bos alan `parted -m unit MiB print free` ile bulunur; en az 20 GiB gerekir.
- Yeni kok bolumu bos alana `mkpart` ile acilir; mevcut bolumlere dokunulmaz.
- BIOS/MBR disklerde ESP zorunlu degil; GRUB MBR'ye yazilir.
- `os-prober` ve `efibootmgr` her zaman kurulur; `GRUB_DISABLE_OS_PROBER=false`.
- Cift boot'ta `GRUB_TIMEOUT=10`, tek sistemde 5.
- Yardimcilar: `find_esp`, `free_region`, `free_space_gb`, `disk_os`, `esp_oses`.
  Birim testi: `bash /tmp/test-disk.sh` (fake `parted`/`lsblk` ile).

## Site uretimi

`tools/gen-repo-index.py` ISO boyutunu ve SHA256'yi `out/` altindan okur (yoksa
`.sha256`/`.size` dosyalarindan); repo-publish workflow'u bunlari release'ten indirir; sayfada
sabit deger yok. Indirme dugmesi nav'da `a.btn-nav` (sari kapsul) ve hero'da
`.hero-cta` olarak durur; kaldirma.

## Logo ve gorsel uretim (2026-12)

- Tek kaynak: `branding/tux.svg` (klasik Tux, Larry Ewing, kamu mali). `branding/penguix-logo.svg`
  ayni dosyanin kopyasidir; site bu SVG'yi sayfaya gomer.
- Uretim: `/usr/bin/python3 tools/gen_assets.py` (PIL yalniz sistem python'unda).
  Uretir: `penguix-logo.png/-256`, `branding/plymouth/penguix/tux.png`, duvar kagitlari,
  `branding/grub/background.png`, `installer/iso/boot/splash.svg` (Tux base64 gomulu).
- Plymouth: `tux.png` + `dot.png`; yuruyen kare (tux-0..3) yok. Logo %30, noktalar altinda,
  ilerleme cubugu %84.
- `live-build` yeniden kurulursa `/usr/lib/live/build/chroot_sysfs` icindeki sysfs mount
  satirina tekrar `|| true` ekle, yoksa derleme "permission denied" ile duser.
- ISO derlemesi xorriso, debootstrap, squashfs-tools ve rsvg-convert ister.


## 2026-12 Plymouth 26 cokusu (feedback)

- forky'nin plymouth 26 script eklentisinde `script_lib_sprite_refresh` SEGV:
  `Window.SetBackgroundTopColor/BottomColor`, `Image.Scale`, buyuk tam ekran
  PNG'ler ve hatta minimal sprite scriptleri `ply_boot_splash_show` sirasinda
  cokuyor (bochs/VGA erken framebuffer). `details` (metin) teması calisiyor.
- Karar: varsayilan tema **`details`** (0996 hook). `penguix` script temasi pakette
  duruyor; DRM'li sistemlerde `plymouth-set-default-theme -R penguix` ile acilabilir.
- Tema varliklari artik PNG tabanli ve animasyonsuz Scale/SetImage kullanmiyor
  (background.png RGBA 1920x1080, bar-track.png, bar-00..20.png, tux, wordmark, dot).
  Eski `bar-bg.png`/`bar-fill.png` kaldirildi.
- Kurulumciyi bloke eden hucre: `penguix-install` pakete mode 600 giriyordu
  (systemd 203/EXEC). `packages/build-debs.sh` usr/bin ve usr/sbin icin
  `chmod 755` zorluyor; ayrica `installer-launch` wrapper + TERM/LANG varsayilanlari
  eklendi.
- Kurulumci v1.6: masaustu seciminde 10 profil var (xfce, gnome, kde, cinnamon,
  mate, lxqt, budgie, cosmic, hyprland, i3); her biri task-* meta paketiyle
  kurulur, olmazsa acik paket listesine duser. QEMU'da menude dogrulandi.
- ISO `installer/iso/boot/syslinux_common/live.cfg.in`: 1) "Install Penguix"
  (default, penguix.installer=1) 2) "Rescue shell" (single). Canli masaustu
  giris yok; ISO dogrudan kurulumcuya acilir.
- ISO GitHub Pages'e KONULAMAZ: Pages tek dosyada 100 MB, site toplaminda 1 GB
  siniri koyar (ISO ~940 MB). Cozum: ISO'yu GitHub **Release** asset'i olarak
  yayinla (2 GB/asset) ve indir.html'i `releases/latest/download/...` adresine
  yonlendir. `tools/gen-repo-index.py` ISO_URL varsayilani bu release adresidir;
  PENGUIX_ISO_URL / PENGUIX_ISO_MIRROR ile ezilebilir.
- `.github/workflows/publish-iso.yml`: workflow_dispatch ile ISO'yu indirir,
  Release'e yukler ve gh-pages'i release linkiyle yeniden yayinlar.
- Kurulumcu v1.7: tam ekran ilerleme ekrani (ui_draw) — bar + "X / Y MB" +
  MB/sn + paket sayaci, 1 sn'de bir; alt panelde canli GUNLUK (apt ve adim
  ciktilari). apt oncesi `dpkg --configure -a` + `apt-get -f install -y`
  onarimi ve tek sefer yeniden deneme ("not fully installed" hatasini cozer).
  Basarisizlik ekrani artik secenekli menu (log / kabuk / cik), OK takilmasi yok.
- Disk secimi once: disk_kind() (empty|windows|linux|unalloc|data). Windows
  diskleri korumali (secilemez). Bos disk = otomatik sil; dolu disk = bos alana
  yanina kur. Sonra auto/manual. Diger disklerdeki OS'ler os-prober ile GRUB'a
  eklenir (GRUB_DISABLE_OS_PROBER=false), o diskler bicimlendirilmez.

- Kurulumcu v1.11: profiller XFCE (Standart), LXQt (Hafif), Patates (1 GB RAM:
  LXQt + NetSurf + mpv + zram/earlyoom/preload/htop). Sadece ext4. LUKS, BTRFS,
  snapshot, cekirdek secimi ve Flatpak kaldirildi. BIOS: GPT + bios_grub
  varsayilan, MBR (msdos) secenegi; UEFI: shim-signed + grub-efi-amd64-signed
  ve `grub-install --signed`. Hiz: DPkg --force-unsafe-io, Acquire::Languages
  none, nodoc/noman, mmdebstrap, tek cekirdek initramfs, noatime, zram.
  Dayaniklilik: Acquire::Retries 5 + timeout, apt_install 3 deneme (dpkg
  onarimi ile), apt-get update 3 deneme, taban sistem 3 deneme (temiz hedef),
  require_network on kontrolu, imzasiz grub yedegi, kritik olmayan adimlar
  (locale-gen, zram, plymouth, yazilim profili) uyari verip devam eder.
- v1.11 kurulum arayuzu: satirlar mutlak konumlandirilir (`\033[r;1H`),
  autowrap kapali; 24 satirin tamami kullanilir, her satir `cols-1`'e
  kirpilir (tasma/yukari kayma yok). Log `stdbuf -oL -eL` + `tee`/`awk`
  sayaci ile satir-satir ve 0.1 sn'de akar; tum log her turda taranmaz.
- v1.11 hiz: `--no-install-recommends` + `APT::Install-Recommends/Suggests
  false`, `Dpkg::Use-Pty=0`, HTTP pipeline; XFCE/LXQt cekirdek paketleri
  acikca listelenir; mmdebstrap `--aptopt` + `--dpkgopt=force-unsafe-io`.
- v1.11 bitis: `force_unmount_target` (swapoff + lazy umount), `sync`,
  `reboot -f`; `apt-get clean` hatasi kurulumu durdurmaz; "device busy"
  takilmasi giderildi.
- v1.10 kurulum arayuzu: apt `APT::Status-Fd` ile gercek indirme/kurulum
  yuzdesi, paket sayisi ve ETA; 0.1 sn yenileme; tam ekran canli log. Tek
  paketlik adimda "1 package", onbellekten gelen adimda "no download
  (package cache)", bos adimda "nothing to install" yazar.
- v1.10 acilis: UEFI'de efivarfs baglanir, `BOOTX64.EFI` yedegi kopyalanir ve
  Penguix NVRAM girdisi basa alinir; BIOS'ta GPT+bios_grub. Kurulum sonu
  "USB/CD'yi cikar, OK" uyarisi ve firmware boot menusu ipucu verilir.
- v1.10 masaustu: masaustu kurulumundan sonra `lightdm` etkinlestirilir ve
  `graphical.target` varsayilan yapilir (metin girisi yerine LightDM).
- ISO derleme: konteynerde `lb build` mount izni vermedigi icin mevcut
  squashfs'e yeni `penguix-install` kopyalanip `mksquashfs` + `xorriso
  -boot_image any replay` ile yeniden paketlendi.
- Oyun/flatpak/snapper/btrfs referanslari tux, penguix-update, welcome, motd,
  tasks ve docs'tan temizlendi; kernel/ agaci kaldirildi.

## TEST (v1.11, 2026-12-15)
- UI kurulumu: taban sistem %66 (49/146 paket, ETA 49 sn), XFCE %100 (1061
  paket); log tam ekran ve canli.
- AUTO potato: kurulum tamam; diskten GRUB -> LightDM -> `penguix` girisi ->
  LXQt masaustu.

## TEST (tam kurulum, 2026-12-13)
- QEMU BIOS/GPT, 16 GB disk, `penguix.auto=1 penguix.disk=/dev/vda
  penguix.profile=potato` ile **tam otomatik kurulum** basarili:
  taban sistem -> cekirdek/GRUB -> LXQt (Patates) -> profil -> kullanici ->
  swap/zram -> initramfs -> temizlik. Kurulum sonunda "installation complete".
- Kurulan diskten GRUB acildi -> LightDM giris -> `penguix` kullanicisi ->
  LXQt masaustu. TTY2'de `fastfetch` penguen logosuyla calisti
  (OS: Penguix 1.0 (Tux), kernel 7.3.8+deb14-amd64).
- Bu testte bulunan ve duzeltilen hatalar:
  - `preload` forky'de yok; Patates listesinden cikarildi ve desktop
    kurulumuna "olmayan paketi atla" filtresi eklendi.
  - `mount_chroot` debootstrap'ten ONCE calisiyordu; `/mnt` dolu oldugu icin
    mmdebstrap "E: /mnt is not empty" veriyordu. Artik once debootstrap, sonra
    ESP + chroot bind mount.
  - Taban sistem retry'i `umount -R /mnt` yapip tekrar mount etmiyordu; ikinci
    deneme canli RAM diskine yaziyordu. Retry artik root'u yeniden baglar,
    icerigi temizler ve ESP/bind'lari debootstrap sonrasina birakir.
  - AUTO modda ag yoksa nmtui aciliyordu; artik AUTO'da nmcli ile DHCP denenir,
    nmtui acilmaz.
  - `installer-launch` kernel cmdline'dan `penguix.auto/disk/profile/user/
    password/...` okur (otomatik kurulum).
- Kalan kozmetik: LightDM greeter alt yazisi hala "Debian snapshot - Tux";
  Penguix markasiyla degistirilecek.
- Son ISO (1.11): `out/penguix-1.0-amd64.iso`, 925,171,712 bayt, SHA256
  `1909531e2c0b01cd508205adcb6bdc5656e8d596ee0f6ad19a12e8d49decda4f`
