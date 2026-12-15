#!/usr/bin/env python3
"""Port the archived Debian packages to Arch PKGBUILDs.

Reads legacy/debian/packages/<pkg>/DEBIAN/control and the package tree,
writes arch/packages/<pkg>/PKGBUILD + files/ + <pkg>.install.
"""
from __future__ import annotations

import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "legacy/debian/packages"
OUT = ROOT / "arch/packages"
BRAND = ROOT / "arch/branding"

SKIP = {"penguix-installer"}
REPO_URL = "https://oyunhhs1919-create.github.io/penguix"
KEY_FPR = "EF6791D20AB18EDB"

DEP_MAP = {
    "base-files": "filesystem",
    "apt": "pacman",
    "whiptail": "libnewt",
    "python3": "python",
    "python3-gi": "python-gobject",
    "gir1.2-gtk-4.0": "gtk4",
    "zram-tools": "zram-generator",
    "network-manager": "networkmanager",
    "grub2-common": "grub",
    "grub-pc": "grub",
    "grub-efi-amd64": "grub",
    "grub-efi-amd64-signed": "grub",
    "initramfs-tools": "mkinitcpio",
    "console-setup": "kbd",
    "keyboard-configuration": "kbd",
    "locales": "glibc",
    "systemd-sysv": "systemd",
    "net-tools": "iproute2",
    "preload": None,
    "openssh-client": "openssh",
    "openssh-server": "openssh",
    "bind9-dnsutils": "bind",
    "dnsutils": "bind",
    "netcat-openbsd": "openbsd-netcat",
}

# The Debian package Replaces values that must not become pacman replaces
# (they name real Arch packages we do not own).
SKIP_REPLACES = {"base-files", "filesystem", "zram-tools", "zram-generator", "earlyoom"}

REPL = [
    (r"\bapt-get\s+dist-upgrade\s+-y\b", "pacman -Syu --noconfirm"),
    (r"\bapt-get\s+dist-upgrade\b", "pacman -Syu"),
    (r"\bapt-get\s+upgrade\s+-y\b", "pacman -Su --noconfirm"),
    (r"\bapt-get\s+upgrade\b", "pacman -Su"),
    (r"\bapt-get\s+install\s+-y\b", "pacman -S --noconfirm"),
    (r"\bapt-get\s+install\b", "pacman -S"),
    (r"\bapt-get\s+remove\s+-y\b", "pacman -Rns --noconfirm"),
    (r"\bapt-get\s+remove\b", "pacman -Rns"),
    (r"\bapt-get\s+purge\b", "pacman -Rns"),
    (r"\bapt-get\s+autoremove\b", "pacman -Rns $(pacman -Qtdq 2>/dev/null)"),
    (r"\bapt-get\s+autoclean\b", "pacman -Sc"),
    (r"\bapt-get\s+clean\b", "pacman -Sc"),
    (r"\bapt-get\s+update\b", "pacman -Sy"),
    (r"\bapt-cache\s+search\b", "pacman -Ss"),
    (r"\bapt-cache\s+show\b", "pacman -Si"),
    (r"\bapt\s+install\s+-y\b", "pacman -S --noconfirm"),
    (r"\bapt\s+install\b", "pacman -S"),
    (r"\bapt\s+remove\b", "pacman -Rns"),
    (r"\bapt\s+update\b", "pacman -Sy"),
    (r"\bapt\s+upgrade\b", "pacman -Su"),
    (r"\bdpkg\s+--configure\s+-a\b", "pacman -S --needed"),
    (r"\bdpkg\s+-l\b", "pacman -Q"),
    (r"\bdpkg\s+-L\b", "pacman -Ql"),
    (r"\bdpkg\s+-S\b", "pacman -Qo"),
    (r"\bdpkg-query\b", "pacman -Q"),
    (r"\bupdate-initramfs\s+-u\b", "mkinitcpio -P"),
    (r"\bupdate-grub\b", "grub-mkconfig -o /boot/grub/grub.cfg"),
    (r"\bDebian\b", "Arch"),
    (r"\bdebian\b", "arch"),
]


def port_text(text: str) -> str:
    for pat, rep in REPL:
        text = re.sub(pat, rep, text)
    return text


def parse_control(path: Path) -> dict[str, str]:
    fields: dict[str, str] = {}
    key = None
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith((" ", "\t")) and key:
            if key == "Description":
                fields["DescriptionLong"] = fields.get("DescriptionLong", "") + " " + line.strip()
            else:
                fields[key] += " " + line.strip()
        elif ":" in line:
            key, val = line.split(":", 1)
            key = key.strip()
            fields[key] = val.strip()
    return fields


def split_deps(val: str | None) -> list[str]:
    out: list[str] = []
    for item in re.split(r",\s*", val or ""):
        name = re.split(r"[ (|<>=]", item.strip(), 1)[0]
        if not name:
            continue
        name = DEP_MAP.get(name, name)
        if name is None or name in out:
            continue
        out.append(name)
    return out


def install_func(name: str, content: str, mode: str) -> str:
    if not content.strip():
        return ""
    lines: list[str] = []
    for line in content.splitlines():
        s = line.strip()
        if s.startswith("#!") or s in {"set -e", "#DEBHELPER#"}:
            continue
        if re.fullmatch(r"exit\s+0?", s):
            continue
        line = re.sub(r"\bexit\s+1\b", "return 1", line)
        lines.append(line)
    body = port_text("\n".join(lines)).strip()
    return f"{name}() {{\n    set -- {mode}\n{body}\n}}\n"


def conffiles(pkg: str) -> list[str]:
    cf = SRC / pkg / "DEBIAN/conffiles"
    if not cf.exists():
        return []
    out = []
    for line in cf.read_text().splitlines():
        line = line.strip()
        if line.startswith("/etc/"):
            out.append("'" + line[1:] + "'")
    return out


def copy_tree(pkg: str) -> Path:
    dest = OUT / pkg / "files"
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    src = SRC / pkg
    for child in src.iterdir():
        if child.name == "DEBIAN":
            continue
        if child.is_dir() and child.name in {"etc", "usr", "var", "lib", "opt", "sbin", "bin"}:
            shutil.copytree(child, dest / child.name)
    binary = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".svg", ".ttf",
              ".woff", ".woff2", ".gz", ".xz", ".zst", ".webp"}
    for f in dest.rglob("*"):
        if not f.is_file() or f.suffix.lower() in binary:
            continue
        try:
            text = f.read_text()
        except (UnicodeDecodeError, OSError):
            continue
        ported = port_text(text)
        if ported != text:
            f.write_text(ported)
    return dest


def base_files_install(files: Path) -> str:
    # Arch has no dpkg-divert: ship the branding under /usr/share/penguix and
    # copy it over the filesystem-owned files from the .install hook.
    return f"""post_install() {{
    cp /usr/share/penguix/os-release /usr/lib/os-release
    cp /usr/share/penguix/lsb-release /etc/lsb-release
    cp /usr/share/penguix/issue /etc/issue
    cp /usr/share/penguix/issue /etc/issue.net
    cp /usr/share/penguix/motd /etc/motd
    mkdir -p /etc/fastfetch
    cp /usr/share/penguix/fastfetch/config.jsonc /etc/fastfetch/config.jsonc
    if command -v mkinitcpio >/dev/null 2>&1; then
        mkinitcpio -P >/dev/null 2>&1 || true
    fi
}}

post_upgrade() {{
    post_install
}}

pre_remove() {{
    rm -f /etc/lsb-release /etc/issue /etc/issue.net /etc/motd
    pacman -S --noconfirm filesystem >/dev/null 2>&1 || true
}}
"""


def keyring_install() -> str:
    return f"""post_install() {{
    chmod 644 /usr/share/keyrings/penguix-archive-keyring.gpg
    if command -v pacman-key >/dev/null 2>&1; then
        pacman-key --add /usr/share/keyrings/penguix-archive-keyring.gpg >/dev/null 2>&1 || true
        pacman-key --lsign-key {KEY_FPR} >/dev/null 2>&1 || true
    fi
}}

post_upgrade() {{
    post_install
}}
"""


def write_pkg(pkg: str) -> None:
    ctl = parse_control(SRC / pkg / "DEBIAN/control")
    name = ctl.get("Package", pkg)
    ver = ctl.get("Version", "1.0")
    desc = ctl.get("Description", "").replace('"', "'")

    files = copy_tree(pkg)
    install_text = ""

    if pkg == "penguix-base-files":
        # Arch: no /etc/os-release symlink dance. Keep branding in /usr/share.
        (files / "usr/share/penguix").mkdir(parents=True, exist_ok=True)
        for f in ("os-release", "lsb-release", "issue", "motd"):
            src = BRAND / f
            if src.exists():
                shutil.copy2(src, files / "usr/share/penguix" / f)
        (files / "usr/share/penguix/fastfetch").mkdir(parents=True, exist_ok=True)
        if (BRAND / "fastfetch/config.jsonc").exists():
            shutil.copy2(BRAND / "fastfetch/config.jsonc",
                         files / "usr/share/penguix/fastfetch/config.jsonc")
        # Remove the Debian /etc/fastfetch copy to avoid a pacman file conflict.
        deb_ff = files / "etc/fastfetch"
        if deb_ff.exists():
            shutil.rmtree(deb_ff)
        install_text = base_files_install(files)
    elif pkg == "penguix-archive-keyring":
        install_text = keyring_install()
    else:
        parts = []
        for fn, mode in (("postinst", "configure"), ("prerm", "remove"), ("postrm", "remove")):
            p = SRC / pkg / "DEBIAN" / fn
            if p.exists():
                fn_name = {"postinst": "post_install", "prerm": "pre_remove",
                           "postrm": "post_remove"}[fn]
                parts.append(install_func(fn_name, p.read_text(), mode))
        install_text = "\n".join(parts)

    deps = split_deps(ctl.get("Depends"))
    if pkg == "penguix-archive-keyring":
        deps = ["pacman", "gnupg"]
    opts = split_deps(ctl.get("Recommends"))
    provides = split_deps(ctl.get("Provides"))
    conflicts = split_deps(ctl.get("Conflicts"))
    replaces = [r for r in split_deps(ctl.get("Replaces")) if r not in SKIP_REPLACES]
    backup = conffiles(pkg)

    lines = [
        f"# Maintainer: Penguix <root@penguix.local>",
        f"pkgname={name}",
        f"pkgver={ver}",
        "pkgrel=1",
        f'pkgdesc="{desc}"',
        "arch=('any')",
        f'url="{REPO_URL}"',
        "license=('MIT')",
    ]
    if deps:
        lines.append("depends=(" + " ".join(f"'{d}'" for d in deps) + ")")
    if opts:
        lines.append("optdepends=(" + " ".join(f"'{d}'" for d in opts) + ")")
    if provides:
        lines.append("provides=(" + " ".join(f"'{p}'" for p in provides) + ")")
    if conflicts:
        lines.append("conflicts=(" + " ".join(f"'{c}'" for c in conflicts) + ")")
    if replaces:
        lines.append("replaces=(" + " ".join(f"'{r}'" for r in replaces) + ")")
    if backup:
        lines.append("backup=(" + " ".join(backup) + ")")
    if install_text:
        lines.append(f"install={name}.install")
    lines += [
        "options=('!strip')",
        "source=()",
        "",
        "package() {",
        '    cp -a "$startdir/files/." "$pkgdir/"',
        "}",
        "",
    ]
    pkgdir = OUT / pkg
    pkgdir.mkdir(parents=True, exist_ok=True)
    (pkgdir / "PKGBUILD").write_text("\n".join(lines))
    if install_text:
        (pkgdir / f"{name}.install").write_text(install_text)
    print(f"ported {name} {ver}")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    count = 0
    for pkg_dir in sorted(SRC.iterdir()):
        if not pkg_dir.is_dir() or pkg_dir.name in SKIP:
            continue
        if not (pkg_dir / "DEBIAN/control").exists():
            continue
        write_pkg(pkg_dir.name)
        count += 1
    print(f"ported {count} packages into {OUT}")


if __name__ == "__main__":
    main()
