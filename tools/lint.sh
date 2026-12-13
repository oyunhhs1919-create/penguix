#!/bin/bash
set -uo pipefail
cd "$(dirname "$0")/.."
fail=0

echo "== shell syntax =="
while IFS= read -r f; do
  bash -n "$f" || { echo "FAIL $f"; fail=1; }
done < <(find . -name '*.sh' -not -path './build/*' -not -path './.git/*')
bash -n packages/pengu-cli/usr/bin/pengu || fail=1
bash -n packages/penguix-update/usr/bin/penguix-update || fail=1
for f in packages/*/DEBIAN/postinst packages/*/DEBIAN/prerm; do
  [ -f "$f" ] && { sh -n "$f" || { echo "FAIL $f"; fail=1; }; }
done

echo "== python syntax =="
/usr/bin/python3 -m py_compile tools/gen_assets.py || fail=1
/usr/bin/python3 -m py_compile packages/penguix-welcome/usr/bin/penguix-welcome || fail=1

echo "== fastfetch config =="
fastfetch -c branding/fastfetch/config.jsonc --logo none --pipe </dev/null >/dev/null \
  || { echo "FAIL fastfetch config"; fail=1; }

echo "== debian control files =="
for d in packages/*/DEBIAN/control; do
  [ -f "$d" ] || continue
  grep -q '^Package:' "$d" || { echo "FAIL $d"; fail=1; }
  grep -q '^Version:' "$d" || { echo "FAIL $d"; fail=1; }
done

echo "== tasksel task files =="
for t in installer/tasksel/tasks/*.desc; do
  grep -q '^Task:' "$t" || { echo "FAIL $t"; fail=1; }
  grep -q '^Packages:' "$t" || { echo "FAIL $t"; fail=1; }
done

if [ "$fail" -eq 0 ]; then echo "lint OK"; else echo "lint FAILED"; fi
exit "$fail"
