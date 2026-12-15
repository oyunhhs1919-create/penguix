#!/bin/bash
# Publish out/repo to the gh-pages branch (GitHub Pages static hosting).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
POOL="$ROOT/out/repo"
STAGE="$ROOT/out/ghpages"
BRANCH="${BRANCH:-gh-pages}"
REPO_URL="${REPO_URL:-https://oyunhhs1919-create.github.io/penguix}"
CNAME_VALUE="${CNAME:-}"

cd "$ROOT"

[ -f "$POOL/InRelease" ] || { echo "run repo/setup-repo.sh first" >&2; exit 1; }

rm -rf "$STAGE"
mkdir -p "$STAGE"
cp -r "$POOL"/. "$STAGE"/
touch "$STAGE/.nojekyll"

python3 "$ROOT/tools/gen-repo-index.py" \
  --pool "$STAGE" \
  --out "$STAGE/index.html" \
  --repo-url "$REPO_URL" \
  --logo "$ROOT/branding/penguix-logo.svg"

if [ -n "$CNAME_VALUE" ]; then
  echo "$CNAME_VALUE" > "$STAGE/CNAME"
fi

cd "$STAGE"
git init -q -b "$BRANCH"
git remote add origin "$(git -C "$ROOT" remote get-url "${REMOTE:-origin}")" 2>/dev/null || \
  git remote set-url origin "$(git -C "$ROOT" remote get-url "${REMOTE:-origin}")"
git add -A
git -c user.name="Penguix Repo" -c user.email="repo@penguix.local" \
  commit -qm "repo: $(date -u +%Y-%m-%dT%H:%M:%SZ) ($(grep -c '^Package:' Packages) packages)"
CRED="${GIT_CREDENTIAL_STORE:-/tmp/.git-credentials}"
if [ -f "$CRED" ]; then
  git -c credential.helper= -c credential.helper="store --file=$CRED" \
    push -f "${REMOTE:-origin}" "$BRANCH"
else
  git push -f "${REMOTE:-origin}" "$BRANCH"
fi

echo "published to $BRANCH"
