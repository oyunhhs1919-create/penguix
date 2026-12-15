#!/usr/bin/env python3
"""Build an APT-shaped pool from the Arch repo so the old site generator renders it."""
from __future__ import annotations

import datetime
import shutil
import subprocess
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT / "out/repo/arch/x86_64"
POOL = ROOT / "out/archpool"


def parse_desc(data: str) -> dict[str, list[str]]:
    fields: dict[str, list[str]] = {}
    key = None
    for line in data.splitlines():
        if line.startswith("%") and line.endswith("%"):
            key = line.strip("%")
            fields[key] = []
        elif key:
            fields[key].append(line)
    return fields


def packages() -> str:
    db = REPO / "penguix.db.tar.gz"
    if not db.exists():
        return ""
    stanzas: list[str] = []
    with tarfile.open(db) as tar:
        for member in tar.getmembers():
            if not member.name.endswith("/desc"):
                continue
            handle = tar.extractfile(member)
            if handle is None:
                continue
            d = parse_desc(handle.read().decode(errors="replace"))
            name = (d.get("NAME") or ["?"])[0]
            ver = (d.get("VERSION") or ["?"])[0]
            arch = (d.get("ARCH") or ["any"])[0]
            size = (d.get("CSIZE") or ["0"])[0]
            desc = (d.get("DESC") or [""])[0]
            deps = " ".join(d.get("DEPENDS") or [])
            stanzas.append(
                f"Package: {name}\nVersion: {ver}\nArchitecture: {arch}\n"
                f"Size: {size}\nDepends: {deps}\nDescription: {desc}\n"
            )
    return "\n".join(stanzas)


def main() -> None:
    POOL.mkdir(parents=True, exist_ok=True)
    (POOL / "meta").mkdir(exist_ok=True)
    (POOL / "Packages").write_text(packages())
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%a, %d %b %Y %H:%M:%S UTC")
    (POOL / "Release").write_text(
        "Origin: Penguix\nLabel: Penguix\nSuite: penguix\nCodename: penguix\n"
        f"Components: x86_64\nArchitectures: x86_64\nDate: {now}\n"
    )
    for meta in (ROOT / "arch/packages").glob("*/files/usr/share/penguix/meta/*.json"):
        shutil.copy2(meta, POOL / "meta" / meta.name)
    keyring = ROOT / "arch/packages/penguix-archive-keyring/files/usr/share/keyrings/penguix-archive-keyring.gpg"
    if keyring.exists():
        proc = subprocess.run(
            ["gpg", "--no-default-keyring", "--keyring", str(keyring), "--export", "--armor"],
            capture_output=True,
        )
        if proc.returncode == 0 and proc.stdout:
            (POOL / "penguix-archive-keyring.asc").write_bytes(proc.stdout)
    logo = ROOT / "arch/branding/penguix-logo.svg"
    if logo.exists():
        shutil.copy2(logo, POOL / "logo.svg")
    isos = sorted((ROOT / "out").glob("penguix-*-x86_64.iso"))
    if isos:
        iso = isos[-1]
        (POOL / "iso-name").write_text(iso.name)
        (POOL / "iso-size").write_text(str(iso.stat().st_size))
        sha = subprocess.check_output(["sha256sum", str(iso)], text=True).split()[0]
        (POOL / "iso-sha256").write_text(sha)
    print(f"pool ready: {POOL}")


if __name__ == "__main__":
    main()
