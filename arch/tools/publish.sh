#!/bin/bash
# Publish the pacman repo and the old-design site with the Arch package list.
set -euo pipefail
git config --global --add safe.directory '*' 2>/dev/null || true
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"

mkdir -p "$ROOT/out/ghpages"
python3 "$ROOT/arch/tools/build-arch-pool.py"
python3 "$ROOT/arch/tools/gen-repo-index.py" \
    --pool "$ROOT/out/archpool" \
    --out "$ROOT/out/ghpages/index.html" \
    --repo-url "https://oyunhhs1919-create.github.io/penguix/arch/x86_64" \
    --logo "$ROOT/out/archpool/logo.svg"

mkdir -p "$ROOT/out/ghpages/arch/x86_64"
cp -a "$ROOT/out/repo/arch/x86_64/." "$ROOT/out/ghpages/arch/x86_64/"
touch "$ROOT/out/ghpages/.nojekyll"

cd "$ROOT/out/ghpages"
rm -rf .git
git init -q
git checkout -q -b gh-pages
git add -A
git -c user.name=openhands -c user.email=openhands@all-hands.dev \
    commit -qm "site: old design with Arch packages" || true
git push -f "https://x-access-token:${GITHUB_TOKEN}@github.com/oyunhhs1919-create/penguix.git" gh-pages
