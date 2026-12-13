#!/bin/bash
set -euo pipefail

VER="${1:?usage: build-kernel.sh <kernel-version> e.g. 6.12.4}"
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(dirname "$HERE")"
WORK="$ROOT/build/kernel"
OUT="$ROOT/out/kernel"
JOBS="$(nproc)"

mkdir -p "$WORK" "$OUT"
cd "$WORK"

if [ ! -d "linux-$VER" ]; then
  curl -fLO "https://cdn.kernel.org/pub/linux/kernel/v${VER%%.*}.x/linux-$VER.tar.xz"
  tar -xf "linux-$VER.tar.xz"
fi

cd "linux-$VER"

if [ ! -f .config ]; then
  # start from the running Debian config, then merge our fragment
  if [ -r "/boot/config-$(uname -r)" ]; then
    cp "/boot/config-$(uname -r)" .config
  else
    make defconfig
  fi
  scripts/kconfig/merge_config.sh -m .config "$HERE/config-edge.fragment"
  make olddefconfig
fi

if [ "${BORE:-0}" = "1" ]; then
  for p in "$HERE"/patches/*.patch; do
    [ -e "$p" ] && patch -p1 < "$p"
  done
fi

make -j"$JOBS" bindeb-pkg LOCALVERSION="-penguix-edge" KDEB_PKGVERSION="1.0"
cp -v ../linux-image-*penguix-edge*.deb ../linux-headers-*penguix-edge*.deb "$OUT/" 2>/dev/null || true
echo "kernel packages in $OUT"
