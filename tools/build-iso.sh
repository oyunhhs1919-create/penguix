#!/bin/bash
set -euo pipefail

[ "$(id -u)" -eq 0 ] || exec sudo -- "$0" "$@"

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SUITE="${SUITE:-forky}"
SNAPSHOT="${SNAPSHOT:-20251201T000000Z}"
WORK="$ROOT/build/live"
OUT="$ROOT/out"

command -v lb >/dev/null 2>&1 || { echo "live-build missing" >&2; exit 1; }

"$ROOT/packages/build-debs.sh"
"$ROOT/repo/setup-repo.sh"

mkdir -p "$ROOT/build"
sed "s|@SNAPSHOT@|$SNAPSHOT|g" "$ROOT/installer/preseed/penguix.cfg" \
  > "$ROOT/build/penguix-preseed.cfg"

rm -rf "$WORK"
mkdir -p "$WORK"
cd "$WORK"

lb config \
  --distribution "$SUITE" \
  --archive-areas "main contrib non-free-firmware" \
  --apt-options "--yes -o Acquire::Check-Valid-Until=false" \
  --bootappend-live "boot=live components quiet splash" \
  --iso-application "Penguix 1.0" \
  --iso-publisher "Penguix - Huseyin Deger <root@penguix.local>" \
  --iso-volume "PENGUIX" \
  --linux-flavours amd64 \
  --memtest none \
  --loadlin false


mkdir -p config/bootloaders/syslinux_common
cp "$ROOT"/installer/iso/boot/syslinux_common/* config/bootloaders/syslinux_common/
cp "$ROOT"/installer/iso/boot/splash.svg config/bootloaders/syslinux_common/splash.svg

mkdir -p config/includes.chroot/usr/share/tasksel/descs
cp "$ROOT"/installer/tasksel/tasks/*.desc config/includes.chroot/usr/share/tasksel/descs/

mkdir -p config/includes.chroot/opt/penguix-repo
cp -r "$ROOT/out/repo/." config/includes.chroot/opt/penguix-repo/

mkdir -p config/archives
echo "deb [trusted=yes] file://$ROOT/out/repo ./" > config/archives/penguix.list.chroot

mkdir -p config/includes.chroot/etc/apt/sources.list.d config/includes.chroot/usr/share/keyrings
cp "$ROOT/packages/penguix-archive-keyring/usr/share/keyrings/penguix-archive-keyring.gpg" \
  config/includes.chroot/usr/share/keyrings/
cat > config/includes.chroot/etc/apt/sources.list.d/penguix-online.list <<EOF
deb [signed-by=/usr/share/keyrings/penguix-archive-keyring.gpg] ${REPO_URL:-https://oyunhhs1919-create.github.io/penguix} ./
EOF

mkdir -p config/hooks/normal
cat > config/hooks/normal/0990-penguix-sources.hook.chroot <<'HOOK'
#!/bin/sh
set -e
echo "deb [trusted=yes] file:///opt/penguix-repo ./" > /etc/apt/sources.list.d/penguix.list
HOOK
chmod 755 config/hooks/normal/0990-penguix-sources.hook.chroot

cat > config/hooks/normal/0995-penguix-identity.hook.chroot <<'HOOK'
#!/bin/sh
set -e
echo penguix > /etc/hostname
printf 'Penguix 1.0 \\n \\l\n' > /etc/issue
printf 'Penguix 1.0\n' > /etc/issue.net
cat > /etc/motd <<'MOTD'

  Welcome to Penguix 1.0

  * Update system     : sudo penguix-update
  * Install packages  : sudo tux install <package>
  * Gaming setup      : sudo tux gaming-setup
  * Driver manager    : sudo tux driver
  * System info       : fastfetch

MOTD
cat > /etc/os-release <<'OSREL'
PRETTY_NAME="Penguix 1.0"
NAME="Penguix"
VERSION_ID="1.0"
VERSION="1.0"
VERSION_CODENAME=penguix
ID=penguix
ID_LIKE=debian
HOME_URL="https://oyunhhs1919-create.github.io/penguix/"
SUPPORT_URL="https://github.com/oyunhhs1919-create/penguix/issues"
BUG_REPORT_URL="https://github.com/oyunhhs1919-create/penguix/issues"
LOGO=penguix-logo
ANSI_COLOR="1;33"
OSREL
cat > /etc/lsb-release <<'LSB'
DISTRIB_ID=Penguix
DISTRIB_RELEASE=1.0
DISTRIB_CODENAME=penguix
DISTRIB_DESCRIPTION="Penguix 1.0"
LSB
HOOK
chmod 755 config/hooks/normal/0995-penguix-identity.hook.chroot

cat > config/hooks/normal/0996-penguix-plymouth.hook.chroot <<'HOOK'
#!/bin/sh
set -e
# Default to the "details" text theme: the script-based penguix theme uses the
# new plymouth 26 script plugin, which segfaults on early-boot VGA/bochs
# framebuffers (Window colors, Image.Scale and even plain sprites crash in
# script_lib_sprite_refresh). details is reliable everywhere; penguix stays
# installed and can be enabled on working DRM systems:
#   plymouth-set-default-theme -R penguix
if command -v plymouth-set-default-theme >/dev/null 2>&1; then
  plymouth-set-default-theme -R details || plymouth-set-default-theme details || true
fi
HOOK
chmod 755 config/hooks/normal/0996-penguix-plymouth.hook.chroot

cat > config/hooks/normal/0999-penguix-slim.hook.chroot <<'HOOK'
#!/bin/sh
set -e
# Penguix is a small installer image: keep firmware for common laptops and
# desktops, drop the rest, then strip docs and unused locales.
apt-get purge -y \
  firmware-linux firmware-qcom-dsp firmware-netronome firmware-marvell-prestera \
  firmware-nvidia-graphics firmware-mediatek firmware-qlogic firmware-cavium \
  firmware-myricom firmware-netxen firmware-bnx2x firmware-bnx2 firmware-libertas \
  firmware-cirrus firmware-ipw2x00 firmware-siano firmware-ivtv firmware-intel-misc \
  firmware-misc-nonfree || true
apt-mark manual firmware-iwlwifi firmware-realtek firmware-atheros firmware-brcm80211 \
  firmware-amd-graphics firmware-intel-graphics firmware-sof-signed firmware-intel-sound \
  firmware-linux-free >/dev/null 2>&1 || true
apt-get autoremove -y || true
apt-get clean
rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*.deb
find /usr/share/doc -mindepth 2 -maxdepth 2 ! -name copyright -delete 2>/dev/null || true
find /usr/share/locale -mindepth 1 -maxdepth 1 ! -name 'en*' ! -name 'tr*' -exec rm -rf {} + 2>/dev/null || true
HOOK
chmod 755 config/hooks/normal/0999-penguix-slim.hook.chroot

cat > config/hooks/normal/0997-penguix-installer.hook.chroot <<'HOOK'
#!/bin/sh
set -e
systemctl enable penguix-installer.service >/dev/null 2>&1 || true
HOOK
chmod 755 config/hooks/normal/0997-penguix-installer.hook.chroot

mkdir -p config/package-lists
cat > config/package-lists/penguix.list.chroot <<'EOF'
penguix-base-files
penguix-desktop-settings
penguix-welcome
penguix-update
penguix-installer
pengu-cli
debootstrap
parted
dosfstools
e2fsprogs
btrfs-progs
gdisk
whiptail
network-manager
snapper
zram-tools
firmware-iwlwifi
firmware-realtek
lshw
pciutils
usbutils
plymouth
fastfetch
zram-tools
earlyoom
console-setup
EOF

lb build

mkdir -p "$OUT"
for iso in live-image-amd64.hybrid.iso live-image-amd64.iso; do
  [ -f "$iso" ] && mv "$iso" "$OUT/penguix-1.0-amd64.iso" && break
done

if [ -f "$OUT/penguix-1.0-amd64.iso" ]; then
  cd "$OUT" && sha256sum penguix-1.0-amd64.iso > SHA256SUMS
  echo "iso: $OUT/penguix-1.0-amd64.iso"
else
  echo "iso build finished without a known iso name" >&2
  ls -1 "$WORK"/*.iso 2>/dev/null || true
fi
