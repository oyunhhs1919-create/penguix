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
  --debian-installer live \
  --debian-installer-gui false \
  --debian-installer-preseedfile "$ROOT/build/penguix-preseed.cfg" \
  --apt-options "--yes -o Acquire::Check-Valid-Until=false" \
  --bootappend-live "boot=live components quiet splash" \
  --iso-application "Penguix 1.0" \
  --iso-publisher "Penguix <root@penguix.local>" \
  --iso-volume "PENGUIX" \
  --linux-flavours amd64 \
  --memtest none \
  --loadlin false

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

mkdir -p config/package-lists
cat > config/package-lists/penguix.list.chroot <<'EOF'
penguix-base-files
penguix-desktop-settings
penguix-welcome
penguix-update
pengu-cli
fastfetch
flatpak
zram-tools
earlyoom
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
