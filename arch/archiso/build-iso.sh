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
    printf '\n[penguix]\nSigLevel = Optional\nServer = file://%s\n' \
        "$ROOT/out/repo/arch/x86_64" >> "$PROFILE/pacman.conf"
else
    cat "$ROOT/arch/archiso/penguix/pacman.extra" >> "$PROFILE/pacman.conf"
fi
# The live system needs the full repos (core/extra/multilib) plus [penguix].
cp "$ROOT/arch/archiso/penguix/pacman.conf.live" "$PROFILE/airootfs/etc/pacman.conf"
cat "$ROOT/arch/archiso/penguix/pacman.extra" >> "$PROFILE/airootfs/etc/pacman.conf"
[ -f "$PROFILE/airootfs/root/customize_airootfs.sh" ] || printf '#!/usr/bin/env bash\nset -e\n' > "$PROFILE/airootfs/root/customize_airootfs.sh"
chmod +x "$PROFILE/airootfs/root/customize_airootfs.sh"
cat >> "$PROFILE/airootfs/root/customize_airootfs.sh" <<'PENGUIX_PATCH'

# Penguix: rebrand archinstall UI strings in the live image (baked, /usr is writable here)
shopt -s globstar nullglob
for f in /usr/lib/python*/site-packages/archinstall/**/*.py; do
  sed -i \
    -e 's/Arch Linux/Penguix/g' \
    -e 's/ArchLinux/Penguix/g' \
    -e 's/Exit archinstall/Exit penguixinstall/g' \
    -e "s/'archinstall language'/'Penguix language'/g" \
    -e 's/"archinstall language"/"Penguix language"/g' \
    "$f" || true
done
PENGUIX_PATCH

export PENGUIX_BUILD="${GITHUB_SHA:0:7}"
[ -n "$PENGUIX_BUILD" ] || export PENGUIX_BUILD="$(git -C "$ROOT" rev-parse --short HEAD 2>/dev/null || echo r0)"
mkarchiso -v -w /tmp/penguix-work -o "$OUT" "$PROFILE"
iso=$(ls -1 "$OUT"/penguix-*.iso | head -1)
sha256sum "$iso" | awk '{print $1}' > "$iso.sha256"
