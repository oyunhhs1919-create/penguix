#!/bin/bash
# Publish out/repo to the gh-pages branch (GitHub Pages static hosting).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
POOL="$ROOT/out/repo"
STAGE="$ROOT/out/ghpages"
BRANCH="${BRANCH:-gh-pages}"
CNAME_VALUE="${CNAME:-}"

cd "$ROOT"

[ -f "$POOL/InRelease" ] || { echo "run repo/setup-repo.sh first" >&2; exit 1; }

rm -rf "$STAGE"
mkdir -p "$STAGE"
cp -r "$POOL"/. "$STAGE"/
touch "$STAGE/.nojekyll"

cat > "$STAGE/index.html" <<'HTML'
<!doctype html>
<html lang="tr">
<meta charset="utf-8">
<title>Penguix apt deposu</title>
<style>
body{font:16px/1.6 system-ui,sans-serif;max-width:44rem;margin:3rem auto;padding:0 1rem;background:#16181e;color:#e8e8ea}
a{color:#fac81e}pre{background:#0e1014;padding:1rem;border-radius:8px;overflow:auto}
h1{color:#fac81e}
</style>
<h1>Penguix apt deposu</h1>
<p>Bu adres Penguix paket deposudur. Kurulum:</p>
<pre>sudo install -m 644 penguix-archive-keyring.asc /usr/share/keyrings/penguix-archive-keyring.gpg
echo "deb [signed-by=/usr/share/keyrings/penguix-archive-keyring.gpg] \
REPO_URL ./" | sudo tee /etc/apt/sources.list.d/penguix.list
sudo apt update
sudo apt install pengu-cli penguix-base-files</pre>
<p><a href="Packages">Packages</a> · <a href="Release">Release</a> · <a href="InRelease">InRelease</a> ·
<a href="penguix-archive-keyring.asc">penguix-archive-keyring.asc</a></p>
HTML

if [ -n "${REPO_URL:-}" ]; then
  sed -i "s|REPO_URL|${REPO_URL}|" "$STAGE/index.html"
fi

if [ -n "$CNAME_VALUE" ]; then
  echo "$CNAME_VALUE" > "$STAGE/CNAME"
fi

cd "$STAGE"
git init -q -b "$BRANCH"
git add -A
git -c user.name="Penguix Repo" -c user.email="repo@penguix.local" \
  commit -qm "repo: $(date -u +%Y-%m-%dT%H:%M:%SZ) ($(grep -c '^Package:' Packages) packages)"
git push -f "${REMOTE:-origin}" "$BRANCH"

echo "published to $BRANCH"
