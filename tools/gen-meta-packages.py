#!/usr/bin/env python3
"""Generate Penguix meta packages and their documentation from a manifest.

Every entry in packages/meta-packages.json becomes:
  packages/<name>/DEBIAN/control
  packages/<name>/usr/share/doc/<name>/README
  packages/<name>/usr/share/penguix/meta/<name>.json

Entries with "generated": false only refresh the metadata file, so packages
that are maintained by hand (tux, penguix-update, ...) also get site docs.
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "packages" / "meta-packages.json"
MARKER = ".generated-by-gen-meta-packages"


def control_text(entry):
    depends = ", ".join(entry["depends"])
    desc = entry["description"].replace("\n", " ")
    lines = [
        f"Package: {entry['name']}",
        "Version: 1.0",
        f"Section: {'utils' if entry.get('bin') else 'metapackages'}",
        "Priority: optional",
        "Architecture: all",
        f"Depends: {depends}",
        "Maintainer: Huseyin Deger <root@penguix.local>",
        f"Description: {entry['summary']}",
        f" {desc}",
        " .",
        " This is a meta package: it installs the listed programs and ships",
        " documentation for them. Removing it does not remove the programs.",
        "",
    ]
    return "\n".join(lines)


def readme_text(entry):
    out = [
        entry["name"],
        "=" * len(entry["name"]),
        "",
        entry["summary"],
        "",
        entry["description"],
        "",
        "Packages installed by this meta package",
        "---------------------------------------",
    ]
    out += [f"  - {d}" for d in entry["depends"]]
    out += ["", "Usage", "-----"]
    for cmd in entry["commands"]:
        out.append(f"  {cmd['title']}")
        out.append(f"    $ {cmd['cmd']}")
        if cmd.get("note"):
            out.append(f"    {cmd['note']}")
        out.append("")
    out += [
        "Install or remove",
        "-----------------",
        f"  sudo tux install {entry['name']}",
        f"  sudo tux remove {entry['name']}",
        "",
        "Maintainer: Huseyin Deger <root@penguix.local>",
        "",
    ]
    return "\n".join(out)


def write_meta(entry):
    meta_dir = ROOT / "packages" / entry["name"] / "usr" / "share" / "penguix" / "meta"
    meta_dir.mkdir(parents=True, exist_ok=True)
    data = {
        "name": entry["name"],
        "group": entry.get("group", "tools"),
        "summary": entry["summary"],
        "description": entry["description"],
        "depends": entry["depends"],
        "commands": entry["commands"],
    }
    (meta_dir / f"{entry['name']}.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def install_source(entry):
    source = entry.get("source")
    binary = entry.get("bin")
    if not source or not binary:
        return
    src = ROOT / source
    if not src.is_file():
        raise SystemExit(f"missing source: {src}")
    dst = ROOT / "packages" / entry["name"] / "usr" / "bin" / binary
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    dst.chmod(0o755)


def generate(entry):
    pkg = ROOT / "packages" / entry["name"]
    install_source(entry)
    if entry.get("generated", True):
        (pkg / "DEBIAN").mkdir(parents=True, exist_ok=True)
        (pkg / "DEBIAN" / "control").write_text(control_text(entry), encoding="utf-8")
        (pkg / MARKER).write_text("generated\n", encoding="utf-8")
        doc = pkg / "usr" / "share" / "doc" / entry["name"]
        doc.mkdir(parents=True, exist_ok=True)
        (doc / "README").write_text(readme_text(entry), encoding="utf-8")
    write_meta(entry)


def cleanup(names):
    packages = ROOT / "packages"
    for path in packages.iterdir():
        if not path.is_dir() or not (path / MARKER).exists():
            continue
        if path.name not in names:
            shutil.rmtree(path)
            print(f"removed stale package: {path.name}")


def main():
    entries = json.loads(MANIFEST.read_text(encoding="utf-8"))
    names = {e["name"] for e in entries}
    for entry in entries:
        generate(entry)
    cleanup(names)
    generated = sum(1 for e in entries if e.get("generated", True))
    commands = sum(len(e["commands"]) for e in entries)
    print(f"meta packages: {len(entries)} ({generated} generated, "
          f"{len(entries) - generated} documented only), {commands} commands")
    return 0


if __name__ == "__main__":
    sys.exit(main())
