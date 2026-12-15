#!/bin/bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="$ROOT/out/repo/arch/x86_64"
SIGN=()
if [ -n "${PENGUIX_GPG_KEY:-}" ]; then
    if printf '%s' "$PENGUIX_GPG_KEY" | base64 -d | gpg --batch --import; then
        SIGN=(--sign)
    fi
fi
mkdir -p "$OUT"
cd "$ROOT/arch/packages"
for d in */; do
    [ -f "$d/PKGBUILD" ] || continue
    ( cd "$d" && makepkg -f --noconfirm --nodeps "${SIGN[@]}" )
    cp "$d"/*.pkg.tar.zst "$OUT"/
done
cd "$OUT"
repo-add "${SIGN[@]}" --remove penguix.db.tar.gz ./*.pkg.tar.zst
