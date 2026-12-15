#!/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SUITE="${SUITE:-forky}"
SNAPSHOT="${SNAPSHOT:-20251201T000000Z}"
MIRROR="${MIRROR:-http://snapshot.debian.org/archive/debian/$SNAPSHOT}"
OUT="$ROOT/build/rootfs"
DEBS="$ROOT/out/debs"

INCLUDE="fastfetch,whiptail,python3,zram-tools,earlyoom,ufw,apparmor,apparmor-profiles,flatpak,bash-completion,ca-certificates,gnupg,locales,console-setup"

cleanup_mounts() {
  local round m p
  for round in $(seq 1 10); do
    mapfile -t m < <(mount | awk -v t="$OUT" '$3 ~ "^"t {print $3}' | awk '{print length, $0}' | sort -rn | cut -d' ' -f2-)
    [ "${#m[@]}" -eq 0 ] && break
    for p in "${m[@]}"; do sudo umount -l "$p" 2>/dev/null || true; done
    sleep 0.3
  done
}

cleanup_mounts
sudo rm -rf "$OUT"
sudo mkdir -p "$OUT"

sudo mmdebstrap \
  --aptopt='Acquire::Check-Valid-Until "false"' \
  --variant=minbase \
  --components="main,contrib,non-free-firmware" \
  --include="$INCLUDE" \
  "$SUITE" "$OUT" "$MIRROR"

if [ -d "$DEBS" ] && ls "$DEBS"/*.deb >/dev/null 2>&1; then
  sudo mkdir -p "$OUT/tmp/penguix-debs"
  sudo cp "$DEBS"/*.deb "$OUT/tmp/penguix-debs/"

  sudo mount --bind /dev  "$OUT/dev"
  sudo mount --bind /proc "$OUT/proc"
  sudo mount --bind /sys  "$OUT/sys"
  sudo cp /etc/resolv.conf "$OUT/etc/resolv.conf" || true

  sudo chroot "$OUT" bash -c 'dpkg -i /tmp/penguix-debs/*.deb || apt-get -f install -y'

  cleanup_mounts
  sudo rm -rf "$OUT/tmp/penguix-debs"
else
  echo "warning: no local .deb files, run 'make debs' first" >&2
fi

echo "rootfs ready: $OUT"
echo "test it:  sudo chroot $OUT fastfetch"
