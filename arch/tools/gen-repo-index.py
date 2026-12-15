#!/usr/bin/env python3
"""Generate the Penguix site from the Arch repo db and the built ISO."""
from __future__ import annotations

import subprocess
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "arch/site"
REPO = ROOT / "out/repo/arch/x86_64"
OUT = ROOT / "out/ghpages"
REPO_URL = "https://oyunhhs1919-create.github.io/penguix/arch/x86_64"
RELEASE_URL = "https://github.com/oyunhhs1919-create/penguix/releases/latest/download"


def packages() -> list[tuple[str, str, str]]:
    db = REPO / "penguix.db.tar.gz"
    if not db.exists():
        return []
    rows: list[tuple[str, str, str]] = []
    with tarfile.open(db) as tar:
        for member in tar.getmembers():
            if not member.name.endswith("/desc"):
                continue
            handle = tar.extractfile(member)
            if handle is None:
                continue
            fields: dict[str, list[str]] = {}
            key = None
            for line in handle.read().decode(errors="replace").splitlines():
                if line.startswith("%") and line.endswith("%"):
                    key = line.strip("%")
                    fields[key] = []
                elif key:
                    fields[key].append(line)
            name = (fields.get("NAME") or ["?"])[0]
            ver = (fields.get("VERSION") or ["?"])[0]
            desc = (fields.get("DESC") or [""])[0]
            rows.append((name, ver, desc))
    return sorted(rows)


def latest_iso() -> Path | None:
    found = sorted((ROOT / "out").glob("penguix-*-x86_64.iso"))
    return found[-1] if found else None


def main() -> None:
    rows = packages()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.html").write_text((SITE / "index.html").read_text())

    cards = "\n".join(
        f"<tr><td><code>{n}</code></td><td>{v}</td><td>{d}</td></tr>" for n, v, d in rows
    ) or '<tr><td colspan="3">repo not built yet</td></tr>'
    (OUT / "paketler.html").write_text(
        f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Penguix packages</title>
<style>body{{font-family:system-ui,sans-serif;max-width:900px;margin:2rem auto;padding:0 1rem}}
table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #ddd;padding:.4rem;text-align:left}}
code{{background:#f2f2f2;padding:.1rem .3rem}}</style></head><body>
<h1>Penguix packages</h1><p>{len(rows)} packages in the <code>[penguix]</code> repository.</p>
<pre>pacman-key --init
pacman-key --populate archlinux
pacman-key --add /usr/share/keyrings/penguix-archive-keyring.gpg
pacman-key --lsign-key EF6791D20AB18EDB
printf '\\n[penguix]\\nSigLevel = Required DatabaseOptional\\nServer = {REPO_URL}\\n' >> /etc/pacman.conf
pacman -Sy
pacman -S penguix-base-files pengu-cli</pre>
<table><tr><th>Package</th><th>Version</th><th>Description</th></tr>{cards}</table>
</body></html>"""
    )

    iso = latest_iso()
    if iso:
        sha = subprocess.check_output(["sha256sum", str(iso)], text=True).split()[0]
        size = f"{iso.stat().st_size / 1048576:.0f} MB"
        iso_name = iso.name
    else:
        sha, size, iso_name = "unknown", "", "penguix-x86_64.iso"
    (OUT / "indir.html").write_text(
        f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Penguix download</title>
<style>body{{font-family:system-ui,sans-serif;max-width:900px;margin:2rem auto;padding:0 1rem}}</style></head><body>
<h1>Download Penguix</h1>
<p><a href="{RELEASE_URL}/{iso_name}">{iso_name}</a> {size}</p>
<p>SHA256: <code>{sha}</code></p>
<p>Boot the ISO, run <code>archinstall</code>, choose a desktop.</p>
</body></html>"""
    )
    print(f"site ready: {OUT} ({len(rows)} packages)")


if __name__ == "__main__":
    main()
