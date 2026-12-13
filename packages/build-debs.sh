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
  dpkg-deb --build --root-owner-group "$dir" "$OUT/${name}_1.0_all.deb"
  built=$((built + 1))
done

echo "built $built packages in $OUT"
