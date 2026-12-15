#!/bin/bash
set -euo pipefail
git config --global --add safe.directory '*' 2>/dev/null || true
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
python3 "$ROOT/arch/tools/build-arch-pool.py"
python3 "$ROOT/arch/tools/gen-repo-index.py" \
    --pool "$ROOT/out/archpool" \
    --out "$ROOT/out/ghpages/index.html" \
    --repo-url "https://oyunhhs1919-create.github.io/penguix/arch/x86_64" \
    --logo "$ROOT/out/archpool/logo.svg"
cd "$ROOT/out/ghpages"
git init -q
git checkout -q -B gh-pages
git add -A
git -c user.name=openhands -c user.email=openhands@all-hands.dev commit -qm "site: Arch repo and ISO"
git push -f "https://x-access-token:${GITHUB_TOKEN}@github.com/oyunhhs1919-create/penguix.git" gh-pages
