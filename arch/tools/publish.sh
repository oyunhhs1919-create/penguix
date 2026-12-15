#!/bin/bash
# Publish the pacman repo into gh-pages without touching the site pages.
set -euo pipefail
git config --global --add safe.directory '*' 2>/dev/null || true
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
SITE="$ROOT/out/site"
rm -rf "$SITE"
git clone -q --depth 1 -b gh-pages \
    "https://x-access-token:${GITHUB_TOKEN}@github.com/oyunhhs1919-create/penguix.git" "$SITE"
mkdir -p "$SITE/arch/x86_64"
cp -a "$ROOT/out/repo/arch/x86_64/." "$SITE/arch/x86_64/"
cd "$SITE"
git add -A
git -c user.name=openhands -c user.email=openhands@all-hands.dev \
    commit -qm "repo: update [penguix] arch/x86_64" || true
git push origin gh-pages
