#!/usr/bin/env python3
"""Penguix APT deposu icin statik tanitim sayfasi uretir."""
import argparse
import datetime
import email.utils
import html
import re
import subprocess
from pathlib import Path


def parse_stanzas(text):
    stanzas, cur = [], {}
    for line in text.splitlines():
        if not line.strip():
            if cur:
                stanzas.append(cur)
                cur = {}
            continue
        if line[0] in " \t" and cur:
            key = next(reversed(cur))
            cur[key] += "\n" + line.strip()
        elif ":" in line:
            k, v = line.split(":", 1)
            cur[k.strip()] = v.strip()
    if cur:
        stanzas.append(cur)
    return stanzas


def parse_release(path):
    data = {}
    for line in path.read_text().splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            data[k.strip()] = v.strip()
    return data


def key_fingerprint(keyring):
    try:
        out = subprocess.run(
            ["gpg", "--show-keys", "--with-colons", str(keyring)],
            capture_output=True, text=True, check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return "", ""
    fpr = uid = ""
    for line in out.splitlines():
        parts = line.split(":")
        if parts[0] == "fpr" and not fpr:
            fpr = parts[9]
        elif parts[0] == "uid" and not uid:
            uid = parts[9]
    return fpr, uid


def human_size(num):
    n = float(num or 0)
    for unit in ("B", "KiB", "MiB"):
        if n < 1024 or unit == "MiB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} MiB"


def short_desc(stanza):
    desc = stanza.get("Description", "")
    return desc.splitlines()[0] if desc else ""


def build_html(args):
    pool = Path(args.pool)
    release = parse_release(pool / "Release")
    packages = parse_stanzas((pool / "Packages").read_text())
    packages.sort(key=lambda s: s.get("Package", ""))

    fpr, uid = key_fingerprint(pool / "penguix-archive-keyring.asc")
    grouped = " ".join(re.findall("..", fpr)) if fpr else "bilinmiyor"
    repo = args.repo_url.rstrip("/")
    updated = release.get("Date", "")
    try:
        dt = email.utils.parsedate_to_datetime(updated)
        updated = dt.astimezone(datetime.timezone.utc).strftime("%d.%m.%Y %H:%M UTC")
    except (TypeError, ValueError):
        pass

    rows = "\n".join(
        f"""        <tr>
          <td title="{html.escape(p.get('Depends',''))}"><code>{html.escape(p.get('Package',''))}</code></td>
          <td class="muted">{html.escape(p.get('Version',''))}</td>
          <td class="muted">{html.escape(p.get('Architecture',''))}</td>
          <td>{html.escape(short_desc(p))}</td>
          <td class="muted num">{human_size(p.get('Size'))}</td>
        </tr>"""
        for p in packages
    )

    def code_block(cid, text):
        return f"""<div class="code">
  <button class="copy" data-target="{cid}">copy</button>
  <pre id="{cid}"><code>{html.escape(text)}</code></pre>
</div>"""

    use_main = code_block(
        "c-use",
        "sudo tux install fastfetch\n"
        "sudo tux install steam mangohud\n"
        "tux search video editor\n"
        "sudo tux update",
    )
    join_step = code_block(
        "c-join",
        "cat penguix-1.0-amd64.iso.part00 penguix-1.0-amd64.iso.part01 \\\n"
        "  > penguix-1.0-amd64.iso\n"
        "sha256sum penguix-1.0-amd64.iso",
    )
    verify_step = code_block(
        "c-verify",
        f"curl -fsSLO {repo}/InRelease\n"
        "gpg --verify InRelease",
    )
    pin_step = code_block(
        "c-pin",
        "# Keep Penguix packages from overriding Debian ones\n"
        "sudo tee /etc/apt/preferences.d/penguix.pref >/dev/null <<'EOF'\n"
        "Package: *\n"
        "Pin: origin oyunhhs1919-create.github.io\n"
        "Pin-Priority: 100\n"
        "EOF",
    )

    logo = Path(args.logo).read_text() if args.logo and Path(args.logo).exists() else ""

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Penguix APT Repository</title>
<meta name="description" content="Penguix package repository: signed, HTTPS served, Debian based.">
<style>
:root{{--bg:#0f1116;--panel:#161922;--panel2:#1c202b;--line:#262b38;--fg:#e9ebf0;--muted:#9aa3b2;--accent:#fac81e;--ok:#4ade80}}
*{{box-sizing:border-box}}
html{{scroll-behavior:smooth}}
body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.65 ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif}}
a{{color:var(--accent);text-decoration:none}}
a:hover{{text-decoration:underline}}
.wrap{{max-width:64rem;margin:0 auto;padding:0 1.25rem}}
header.hero{{padding:3.5rem 0 2.5rem;border-bottom:1px solid var(--line);background:radial-gradient(60rem 24rem at 50% -30%,rgba(250,200,30,.10),transparent)}}
.brand{{display:flex;gap:1.25rem;align-items:center;flex-wrap:wrap}}
.brand svg,.brand img{{width:88px;height:88px;flex:0 0 auto;filter:drop-shadow(0 6px 18px rgba(0,0,0,.5))}}
h1{{margin:0;font-size:2.1rem;letter-spacing:-.02em}}
.tag{{color:var(--muted);margin:.35rem 0 0;max-width:38rem}}
.badges{{display:flex;flex-wrap:wrap;gap:.5rem;margin-top:1.5rem}}
.badge{{background:var(--panel);border:1px solid var(--line);border-radius:999px;padding:.3rem .8rem;font-size:.82rem;color:var(--muted)}}
.badge b{{color:var(--fg);font-weight:600}}
.badge.ok{{border-color:rgba(74,222,128,.35);color:var(--ok)}}
nav.toc{{position:sticky;top:0;z-index:5;background:rgba(15,17,22,.92);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}}
nav.toc ul{{display:flex;gap:1.25rem;list-style:none;margin:0;padding:.85rem 0;overflow-x:auto;font-size:.9rem}}
nav.toc a{{color:var(--muted)}}
nav.toc a:hover{{color:var(--accent)}}
nav.toc li.spacer{{margin-left:auto}}
nav.toc a.btn-nav{{background:var(--accent);color:#161922;font-weight:700;padding:.35rem .9rem;border-radius:999px}}
section{{padding:2.75rem 0;border-bottom:1px solid var(--line)}}
h2{{font-size:1.35rem;margin:0 0 1rem;letter-spacing:-.01em}}
h2 .n{{color:var(--accent);font-variant-numeric:tabular-nums;margin-right:.5rem}}
h3{{font-size:1rem;margin:1.75rem 0 .6rem}}
p.lead{{color:var(--muted);margin:.25rem 0 1.25rem}}
.grid{{display:grid;gap:1rem}}
@media(min-width:52rem){{.grid.two{{grid-template-columns:1fr 1fr}}.grid.three{{grid-template-columns:repeat(3,1fr)}}}}
.card{{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:1.1rem 1.2rem}}
.card h4{{margin:0 0 .4rem;font-size:.95rem}}
.card p{{margin:0;color:var(--muted);font-size:.9rem}}
.card .meta{{margin-top:.6rem;font-size:.78rem;color:var(--muted)}}
.card.hl{{border-color:rgba(250,200,30,.35);background:linear-gradient(180deg,rgba(250,200,30,.06),transparent 60%)}}
.code{{position:relative}}
.code pre{{margin:0;background:#0b0d12;border:1px solid var(--line);border-radius:12px;padding:1rem 3.6rem 1rem 1rem;overflow:auto;font:13.5px/1.6 ui-monospace,SFMono-Regular,Menlo,monospace}}
.code code{{color:#dfe3ea}}
.copy{{position:absolute;top:.55rem;right:.55rem;background:var(--panel2);color:var(--muted);border:1px solid var(--line);border-radius:8px;padding:.25rem .6rem;font-size:.75rem;cursor:pointer}}
.copy:hover{{color:var(--accent);border-color:rgba(250,200,30,.4)}}
table{{width:100%;border-collapse:collapse;font-size:.9rem}}
th,td{{text-align:left;padding:.6rem .7rem;border-bottom:1px solid var(--line);vertical-align:top}}
th{{color:var(--muted);font-weight:600;font-size:.78rem;text-transform:uppercase;letter-spacing:.06em}}
td code{{background:var(--panel2);padding:.1rem .4rem;border-radius:6px;font-size:.85em}}
.muted{{color:var(--muted)}}
.num{{text-align:right;white-space:nowrap}}
.scroll{{overflow-x:auto;border:1px solid var(--line);border-radius:12px}}
.fpr{{font:14px ui-monospace,Menlo,monospace;background:#0b0d12;border:1px dashed rgba(250,200,30,.35);border-radius:12px;padding:1rem;word-break:break-all;color:var(--accent)}}
.warn{{border-left:3px solid #f87171;background:rgba(248,113,113,.07);padding:.85rem 1rem;border-radius:0 10px 10px 0;font-size:.9rem;color:#f3d6d6}}
.note{{border-left:3px solid var(--accent);background:rgba(250,200,30,.07);padding:.85rem 1rem;border-radius:0 10px 10px 0;font-size:.9rem}}
ul.checks{{list-style:none;padding:0;margin:.5rem 0 0}}
ul.checks li{{padding:.35rem 0 .35rem 1.7rem;position:relative;color:var(--muted);font-size:.92rem}}
ul.checks li::before{{content:"\2713";position:absolute;left:0;color:var(--ok)}}
footer{{padding:2.5rem 0 3.5rem;color:var(--muted);font-size:.88rem}}
footer .links{{display:flex;gap:1.25rem;flex-wrap:wrap;margin-bottom:.75rem}}
.btn{{display:inline-block;background:var(--accent);color:#161922;font-weight:700;padding:.7rem 1.3rem;border-radius:10px}}
.btn:hover{{text-decoration:none;filter:brightness(1.08)}}
kbd{{background:var(--panel2);border:1px solid var(--line);border-radius:5px;padding:.05rem .35rem;font-size:.85em}}
</style>
</head>
<body>

<header class="hero">
  <div class="wrap">
    <div class="brand">
      {logo}
      <div>
        <h1>Penguix APT Repository</h1>
        <p class="tag">The signed package repository for Penguix. It ships with the system, and <code>tux install</code> uses the Debian and Penguix sources together.</p>
      </div>
    </div>
    <div class="badges">
      <span class="badge ok">&#9679; online</span>
      <span class="badge">suite <b>{html.escape(release.get('Suite','-'))}</b></span>
      <span class="badge">components <b>{html.escape(release.get('Components','-'))}</b></span>
      <span class="badge">arch <b>{html.escape(release.get('Architectures','-'))}</b></span>
      <span class="badge">penguix packages <b>{len(packages)}</b></span>
      <span class="badge">updated <b>{html.escape(updated or '-')}</b></span>
    </div>
  </div>
</header>

<nav class="toc">
  <div class="wrap">
    <ul>
      <li><a href="#kaynaklar">Sources</a></li>
      <li><a href="#guvenlik">Security</a></li>
      <li><a href="#dogrulama">Verification</a></li>
      <li><a href="#bilgi">Repository info</a></li>
      <li class="spacer"></li>
      <li><a class="btn-nav" href="paketler.html">Packages &rarr;</a></li>
    </ul>
  </div>
</nav>

<section id="kaynaklar">
  <div class="wrap">
    <h2><span class="n">01</span>Package sources</h2>
    <p class="lead">Penguix is built from three sources. This page hosts the third one.</p>

    <div class="grid three">
      <div class="card">
        <h4>Debian forky</h4>
        <p>About 64,000 packages, fetched directly from <code>deb.debian.org</code> with signatures.</p>
        <div class="meta">main &middot; contrib &middot; non-free-firmware</div>
      </div>
      <div class="card hl">
        <h4>Penguix repository</h4>
        <p>{len(packages)} packages specific to this distribution: identity, desktop settings, the <code>tux</code> command and update tools.</p>
        <div class="meta">this page &middot; GPG signed</div>
      </div>
      <div class="card">
        <h4>Flathub</h4>
        <p>Flatpak source for desktop applications. Added with <code>tux flatpak-setup</code>.</p>
        <div class="meta">optional</div>
      </div>
    </div>

    <div class="note" style="margin-top:1.5rem">
      <strong>Why are not all Debian packages here?</strong> The full Debian archive is over 2 TB of binary packages and keeps growing. Mirroring it would be wasteful and slow. The Debian archive is already signed and fast, so Penguix uses it directly. This repository carries only the packages Debian does not provide.
    </div>
  </div>
</section>

<section id="guvenlik">
  <div class="wrap">
    <h2><span class="n">02</span>Security</h2>
    <p class="lead">Two layers: HTTPS for transport, GPG signatures for packages.</p>

    <h3>Signing key fingerprint</h3>
    <div class="fpr">{html.escape(grouped)}</div>
    <p class="muted" style="font-size:.85rem;margin-top:.6rem">Key owner: <code>{html.escape(uid or 'Penguix Archive')}</code>. Signature checks run automatically on every <code>apt update</code>; you do not need to do anything else.</p>

    <div class="grid two" style="margin-top:1.5rem">
      <div class="card">
        <h4>Why <code>signed-by</code>?</h4>
        <p>It binds the key to this repository only. Even if the repository is compromised, the key cannot sign packages from another source.</p>
      </div>
      <div class="card">
        <h4>Why no <code>trusted=yes</code>?</h4>
        <p><code>trusted=yes</code> turns signature checking off completely. It is never used for this repository.</p>
      </div>
      <div class="card">
        <h4>Keyring stays clean</h4>
        <p>The key lives on its own; deprecated methods such as <code>apt-key</code> are not used.</p>
      </div>
      <div class="card">
        <h4>Download integrity</h4>
        <p>APT checks the SHA-256 digest of the <code>Packages</code> file from the signed <code>InRelease</code>. A broken or modified package is never installed.</p>
      </div>
    </div>

    <div class="warn" style="margin-top:1.5rem">
      <strong>Caution:</strong> this repository contains packages with the same names as Debian ones, such as <code>base-files</code>. If you add it to a non-Penguix system, pin it with a low priority.
    </div>
    {pin_step}
  </div>
</section>

<section id="dogrulama">
  <div class="wrap">
    <h2><span class="n">03</span>Manual verification</h2>
    <p class="lead">You can check the signature yourself without trusting APT.</p>
    {verify_step}
    <ul class="checks">
      <li>The output must contain a <code>Good signature from "Penguix Archive"</code> line.</li>
      <li>The fingerprint must match the value above: <code>{html.escape(fpr or '-')}</code></li>
      <li>The <code>WARNING: This key is not certified</code> message is expected; the key is not part of a web of trust.</li>
    </ul>
  </div>
</section>

<section id="bilgi">
  <div class="wrap">
    <h2><span class="n">04</span>Repository info</h2>
    <div class="scroll">
      <table>
        <tbody>
          <tr><th>Address</th><td><code>{html.escape(repo)}</code></td></tr>
          <tr><th>Type</th><td>flat repository &mdash; no component path</td></tr>
          <tr><th>Suite</th><td><code>{html.escape(release.get('Suite','-'))}</code></td></tr>
          <tr><th>Codename</th><td><code>{html.escape(release.get('Codename','-'))}</code></td></tr>
          <tr><th>Components</th><td><code>{html.escape(release.get('Components','-'))}</code></td></tr>
          <tr><th>Architectures</th><td><code>{html.escape(release.get('Architectures','-'))}</code></td></tr>
          <tr><th>Origin / Label</th><td><code>{html.escape(release.get('Origin','-'))}</code> / <code>{html.escape(release.get('Label','-'))}</code></td></tr>
          <tr><th>Last signature</th><td>{html.escape(updated or '-')}</td></tr>
          <tr><th>Files</th><td><a href="Packages">Packages</a> &middot; <a href="Packages.gz">Packages.gz</a> &middot; <a href="Release">Release</a> &middot; <a href="InRelease">InRelease</a> &middot; <a href="Release.gpg">Release.gpg</a> &middot; <a href="penguix-archive-keyring.asc">key</a></td></tr>
        </tbody>
      </table>
    </div>
    <p class="muted" style="font-size:.85rem;margin-top:1rem">Every publish regenerates <code>Packages</code> and re-signs <code>InRelease</code>. To pin a version, write <code>package=1.1</code>.</p>
  </div>
</section>

<footer>
  <div class="wrap">
    <div class="links">
      <a href="https://github.com/oyunhhs1919-create/penguix">GitHub repository</a>
      <a href="https://github.com/oyunhhs1919-create/penguix/blob/main/docs/REPO.md">Repository docs</a>
      <a href="https://github.com/oyunhhs1919-create/penguix/issues">Report an issue</a>
    </div>
    <p>Penguix &mdash; a Debian-based, Tux-branded free distribution. Code is MIT licensed. Maintainer: <b>Huseyin Deger</b>. Tux logo by Larry Ewing.</p>
    <p>This page is generated automatically by <code>tools/gen-repo-index.py</code>.</p>
  </div>
</footer>

<script>
document.querySelectorAll('.copy').forEach(function (btn) {{
  btn.addEventListener('click', function () {{
    var pre = document.getElementById(btn.dataset.target);
    if (!pre) return;
    navigator.clipboard.writeText(pre.innerText).then(function () {{
      var old = btn.textContent;
      btn.textContent = 'copied';
      setTimeout(function () {{ btn.textContent = old; }}, 1400);
    }});
  }});
}});
</script>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pool", required=True, help="repository directory (InRelease, Packages, pool/)")
    ap.add_argument("--out", required=True, help="index.html to generate")
    ap.add_argument("--repo-url", required=True)
    ap.add_argument("--logo", default="", help="SVG file to inline")
    args = ap.parse_args()
    html_main = build_html(args)
    out = Path(args.out)
    out.write_text(html_main, encoding="utf-8")
    print(f"index written: {out}")

    head = html_main.split("<body>")[0].replace("<title>Penguix APT deposu</title>",
                                                 "<title>Penguix - packages</title>")
    packages = parse_stanzas((Path(args.pool) / "Packages").read_text())
    packages.sort(key=lambda x: x.get("Package", ""))
    rows = "\n".join(
        f"""        <tr>
          <td title="{html.escape(p.get('Depends',''))}"><code>{html.escape(p.get('Package',''))}</code></td>
          <td class="muted">{html.escape(p.get('Version',''))}</td>
          <td class="muted">{html.escape(p.get('Architecture',''))}</td>
          <td>{html.escape(short_desc(p))}</td>
          <td class="muted num">{human_size(p.get('Size'))}</td>
        </tr>"""
        for p in packages
    )
    page = head + """<body>
<nav class="toc">
  <div class="wrap">
    <ul>
      <li><a href="index.html">&larr; Home</a></li>
      <li><a href="index.html#kaynaklar">Sources</a></li>
      <li><a href="index.html#guvenlik">Security</a></li>
      <li><a href="index.html#dogrulama">Verification</a></li>
      <li><a href="index.html#bilgi">Repository info</a></li>
    </ul>
  </div>
</nav>

<section id="paketler">
  <div class="wrap">
    <h2><span class="n">01</span>Packages</h2>
    <p class="lead">""" + str(len(packages)) + """ packages in this repository. The list is generated from the <code>Packages</code> file on every publish.</p>
    <p class="muted" style="font-size:.9rem">Install: <code>sudo tux install &lt;package&gt;</code> &mdash; the Debian and Penguix repositories are searched together in one command.</p>
    <div class="scroll">
      <table>
        <thead><tr><th>Package</th><th>Version</th><th>Architecture</th><th>Description</th><th class="num">.deb</th></tr></thead>
        <tbody>
""" + rows + """
        </tbody>
      </table>
    </div>
  </div>
</section>

<footer>
  <div class="wrap">
    <p>Penguix &mdash; a Debian-based, Tux-branded free distribution. Maintainer: <b>Huseyin Deger</b>.</p>
    <p>This page is generated automatically by <code>tools/gen-repo-index.py</code>.</p>
  </div>
</footer>
</body>
</html>
"""
    (out.parent / "paketler.html").write_text(page, encoding="utf-8")
    print(f"packages page written: {out.parent / 'paketler.html'}")


if __name__ == "__main__":
    main()
