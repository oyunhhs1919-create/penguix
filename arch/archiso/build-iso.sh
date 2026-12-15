#!/bin/bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
PROFILE=/tmp/penguix-profile
OUT="$ROOT/out"
rm -rf "$PROFILE" /tmp/penguix-work
mkdir -p "$PROFILE" "$OUT"
cp -a /usr/share/archiso/configs/releng/. "$PROFILE/"
cp -a "$ROOT/arch/archiso/penguix/." "$PROFILE/"
cat "$ROOT/arch/archiso/penguix/packages.extra" >> "$PROFILE/packages.x86_64"
if [ -d "$ROOT/out/repo/arch/x86_64" ]; then
    for f in "$PROFILE/pacman.conf" "$PROFILE/airootfs/etc/pacman.conf"; do
        printf '\n[penguix]\nSigLevel = Optional\nServer = file://%s\n' \
            "$ROOT/out/repo/arch/x86_64" >> "$f"
    done
else
    cat "$ROOT/arch/archiso/penguix/pacman.extra" >> "$PROFILE/pacman.conf"
    cat "$ROOT/arch/archiso/penguix/pacman.extra" >> "$PROFILE/airootfs/etc/pacman.conf"
fi
mkarchiso -v -w /tmp/penguix-work -o "$OUT" "$PROFILE"
