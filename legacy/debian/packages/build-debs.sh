#!/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/out/debs"
mkdir -p "$OUT"

built=0
for dir in "$ROOT"/packages/*/; do
  [ -f "$dir/DEBIAN/control" ] || continue
  name="$(basename "$dir")"

  if [ "$name" = "penguix-archive-keyring" ] && \
     [ ! -f "$dir/usr/share/keyrings/penguix-archive-keyring.gpg" ]; then
    echo "skip $name (no key yet, run repo/setup-repo.sh)"
    continue
  fi

  chmod -R go-w "$dir"
  find "$dir" -type d -exec chmod g-s {} +
  # Executables under usr/bin and usr/sbin must keep the exec bit.
  for bin in "$dir"/usr/bin/* "$dir"/usr/sbin/*; do
    [ -f "$bin" ] && chmod 755 "$bin"
  done
  version="$(awk '/^Version:/{print $2; exit}' "$dir/DEBIAN/control")"
  arch="$(awk '/^Architecture:/{print $2; exit}' "$dir/DEBIAN/control")"
  dpkg-deb --build --root-owner-group "$dir" "$OUT/${name}_${version:-1.0}_${arch:-all}.deb"
  built=$((built + 1))
done

echo "built $built packages in $OUT"
