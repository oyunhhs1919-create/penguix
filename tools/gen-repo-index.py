#!/usr/bin/env python3
"""Penguix APT deposu icin statik tanitim sayfasi uretir."""
import argparse
import datetime
import email.utils
import html
import os
import json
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
        "sudo tux install fastfetch\n"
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
.brand svg,.brand img{{height:96px;width:auto;max-width:96px;flex:0 0 auto;filter:drop-shadow(0 6px 18px rgba(0,0,0,.5))}}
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
nav.toc a.btn-nav:hover{{color:#161922;filter:brightness(1.08)}}
.hero-cta{{margin-top:1.5rem;display:flex;align-items:center;gap:1rem;flex-wrap:wrap}}
.btn.big{{padding:.75rem 1.35rem;font-size:1.02rem;font-weight:700}}
.hero-cta .meta{{font-size:.9rem}}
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
.filter{{width:100%;margin:1.1rem 0 1.3rem;padding:.65rem .9rem;border-radius:10px;border:1px solid var(--line);background:#0b0d12;color:var(--fg);font:15px ui-sans-serif,system-ui,sans-serif}}
.filter:focus{{outline:none;border-color:rgba(250,200,30,.5)}}
.exp{{background:transparent;border:1px solid var(--line);color:var(--muted);border-radius:6px;width:22px;height:22px;margin-right:.55rem;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;vertical-align:middle;transition:transform .15s,color .15s,border-color .15s}}
.exp:hover{{color:var(--accent);border-color:rgba(250,200,30,.45)}}
.exp.open{{transform:rotate(90deg);color:var(--accent)}}
tr.detail>td{{padding:0;border-bottom:1px solid var(--line);background:#0b0d12}}
.panel{{padding:1rem 1.1rem 1.25rem}}
.pdesc{{margin:0 0 .85rem;color:var(--muted);font-size:.92rem;max-width:60rem}}
.deps{{display:flex;flex-wrap:wrap;gap:.4rem;align-items:center;margin-bottom:1rem}}
.deps .lbl{{color:var(--muted);font-size:.75rem;text-transform:uppercase;letter-spacing:.06em;margin-right:.25rem}}
.chip{{background:var(--panel2);border:1px solid var(--line);border-radius:999px;padding:.15rem .6rem;font:12px ui-monospace,Menlo,monospace;color:#cfd5e0}}
.cmdgrid{{display:grid;gap:.7rem}}
@media(min-width:60rem){{.cmdgrid{{grid-template-columns:1fr 1fr}}}}
.cmd{{position:relative;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:.85rem 2.7rem .85rem .9rem}}
.cmdtitle{{display:block;font-size:.8rem;color:var(--muted);font-weight:600;margin-bottom:.45rem}}
.cmd pre{{margin:0;background:#0b0d12;border:1px solid var(--line);border-radius:8px;padding:.6rem .8rem;overflow:auto;font:13px/1.55 ui-monospace,SFMono-Regular,Menlo,monospace}}
.cmd code{{color:#dfe3ea;white-space:pre}}
.cmdcopy{{position:absolute;top:.5rem;right:.5rem;display:inline-flex;align-items:center;justify-content:center;width:28px;height:28px;background:var(--panel2);border:1px solid var(--line);border-radius:8px;color:var(--muted);cursor:pointer;transition:color .15s,border-color .15s}}
.cmdcopy:hover{{color:var(--accent);border-color:rgba(250,200,30,.45)}}
.cmdcopy.copied{{color:var(--ok);border-color:rgba(74,222,128,.45)}}
.cmdcopy .i-check{{display:none}}
.cmdcopy.copied .i-copy{{display:none}}
.cmdcopy.copied .i-check{{display:block}}
.cmdnote{{margin:.45rem 0 0;font-size:.8rem;color:var(--muted)}}
.grp{{display:inline-block;font-size:.68rem;text-transform:uppercase;letter-spacing:.07em;padding:.12rem .45rem;border-radius:5px;margin-right:.5rem;vertical-align:middle;border:1px solid var(--line)}}
.grp.tools{{color:#4ade80;border-color:rgba(74,222,128,.35);background:rgba(74,222,128,.08)}}
.grp.visual{{color:#c084fc;border-color:rgba(192,132,252,.35);background:rgba(192,132,252,.08)}}
.grp.system{{color:#60a5fa;border-color:rgba(96,165,250,.35);background:rgba(96,165,250,.08)}}
.grpfilter{{display:flex;flex-wrap:wrap;gap:.5rem;margin:0 0 1rem}}
.grpfilter button{{background:var(--panel);border:1px solid var(--line);color:var(--muted);border-radius:999px;padding:.35rem .9rem;font-size:.85rem;cursor:pointer}}
.grpfilter button:hover{{color:var(--fg);border-color:rgba(250,200,30,.4)}}
.grpfilter button.active{{background:var(--accent);border-color:var(--accent);color:#161922;font-weight:700}}
.grpsec{{margin:0 0 2rem}}
.sechead{{display:flex;align-items:baseline;gap:.6rem;margin:0 0 .75rem;font-size:1.05rem}}
.sechead .count{{color:var(--muted);font-size:.85rem;font-weight:400}}
.sechead .bar{{flex:1;height:1px;background:var(--line)}}
.sechead.tools .dot,.sechead.visual .dot,.sechead.system .dot{{width:8px;height:8px;border-radius:50%;display:inline-block}}
.sechead.tools .dot{{background:#4ade80}}
.sechead.visual .dot{{background:#c084fc}}
.sechead.system .dot{{background:#60a5fa}}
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
    <div class="hero-cta">
      <a class="btn big" href="indir.html">Download Penguix 1.0 ISO &darr;</a>
      <span class="meta">{iso_size_text()} &middot; amd64 &middot; UEFI + BIOS &middot; kernel 7.3.8</span>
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
      <li><a href="paketler.html">Packages</a></li>
      <li class="spacer"></li>
      <li><a class="btn-nav" href="indir.html">Download</a></li>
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
        <h4>Driver Hub</h4>
        <p>Detects NVIDIA, AMD and Intel hardware and installs the matching driver with <code>sudo tux driver</code>.</p>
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


COPY_ICON = """<svg class="i-copy" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/></svg><svg class="i-check" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="m5 13 4 4L19 7"/></svg>"""

GROUP_LABEL = {"tools": "tool", "visual": "animation", "system": "system"}

CHEVRON = """<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg>"""


def load_meta(pool):
    meta = {}
    mdir = Path(pool) / "meta"
    if not mdir.is_dir():
        return meta
    for path in sorted(mdir.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if data.get("name"):
            meta[data["name"]] = data
    return meta


def dep_chips(depends):
    items = [d.strip().split(" ")[0] for d in (depends or "").split(",") if d.strip()]
    return "".join(f'<span class="chip">{html.escape(i)}</span>' for i in items)


def command_box(cmd):
    note = f'<p class="cmdnote">{html.escape(cmd["note"])}</p>' if cmd.get("note") else ""
    return f"""<div class="cmd">
  <span class="cmdtitle">{html.escape(cmd['title'])}</span>
  <button class="cmdcopy" type="button" title="Copy command" aria-label="Copy command">{COPY_ICON}</button>
  <pre><code>{html.escape(cmd['cmd'])}</code></pre>
  {note}
</div>"""


def dedupe_packages(packages):
    def vkey(v):
        return tuple((0, int(x)) if x.isdigit() else (1, x)
                     for x in re.split(r"(\d+)", v or "") if x)
    best = {}
    for p in packages:
        name = p.get("Package", "")
        if not name:
            continue
        cur = best.get(name)
        if cur is None or vkey(p.get("Version")) > vkey(cur.get("Version")):
            best[name] = p
    return list(best.values())


def package_sections(packages, meta):
    groups = [("system", "System"), ("tools", "Helper tools"), ("visual", "Terminal animations")]
    by_group = {key: [] for key, _ in groups}
    for p in packages:
        info = meta.get(p.get("Package", ""), {})
        key = info.get("group", "tools")
        by_group.setdefault(key, []).append(p)

    out = []
    for key, label in groups:
        items = by_group.get(key, [])
        if not items:
            continue
        rows = "\n".join(package_row(p, meta) for p in items)
        out.append(f"""<div class="grpsec" data-group="{key}">
  <h3 class="sechead {key}"><span class="dot"></span>{label}<span class="count">{len(items)} packages</span><span class="bar"></span></h3>
  <div class="scroll">
    <table>
      <thead><tr><th>Package</th><th>Version</th><th>Arch</th><th>Description</th><th class="num">.deb</th></tr></thead>
      <tbody>
{rows}
      </tbody>
    </table>
  </div>
</div>""")
    return "\n".join(out)


def package_row(p, meta):
    name = p.get("Package", "")
    info = meta.get(name, {})
    summary = info.get("summary") or short_desc(p)
    desc = info.get("description") or short_desc(p)
    commands = info.get("commands") or [
        {"title": "Install", "cmd": f"sudo tux install {name}", "note": ""}
    ]
    boxes = "\n".join(command_box(c) for c in commands)
    group = info.get("group", "tools")
    search = f"{name} {summary} {' '.join(info.get('depends', []))}".lower()
    return f"""        <tr class="pkg" data-group="{html.escape(group)}" data-search="{html.escape(search)}">
          <td><button class="exp" type="button" aria-expanded="false" aria-controls="d-{html.escape(name)}" title="Show commands">{CHEVRON}</button><code>{html.escape(name)}</code></td>
          <td class="muted">{html.escape(p.get('Version',''))}</td>
          <td class="muted">{html.escape(p.get('Architecture',''))}</td>
          <td>{html.escape(summary)}</td>
          <td class="muted num">{human_size(p.get('Size'))}</td>
        </tr>
        <tr class="detail" id="d-{html.escape(name)}" hidden>
          <td colspan="5">
            <div class="panel">
              <p class="pdesc">{html.escape(desc)}</p>
              <div class="deps"><span class="lbl">installs</span>{dep_chips(p.get('Depends',''))}</div>
              <div class="cmdgrid">
{boxes}
              </div>
            </div>
          </td>
        </tr>"""


SCRIPT = """
<script>
(function () {
  document.querySelectorAll('.exp').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var row = document.getElementById(btn.getAttribute('aria-controls'));
      if (!row) return;
      var opening = row.hasAttribute('hidden');
      if (opening) { row.removeAttribute('hidden'); } else { row.setAttribute('hidden', ''); }
      btn.setAttribute('aria-expanded', opening ? 'true' : 'false');
      btn.classList.toggle('open', opening);
    });
  });

  document.querySelectorAll('.cmdcopy').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var pre = btn.parentElement.querySelector('pre');
      if (!pre) return;
      var text = pre.innerText;
      var done = function () {
        btn.classList.add('copied');
        setTimeout(function () { btn.classList.remove('copied'); }, 1400);
      };
      var fallback = function () {
        var ta = document.createElement('textarea');
        ta.value = text;
        ta.style.position = 'fixed';
        ta.style.opacity = '0';
        document.body.appendChild(ta);
        ta.select();
        try { document.execCommand('copy'); done(); } catch (e) {}
        document.body.removeChild(ta);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done).catch(fallback);
      } else {
        fallback();
      }
    });
  });

  var filter = document.getElementById('pkgfilter');
  var groupBar = document.getElementById('grpfilter');
  var activeGroup = 'all';

  function applyFilters() {
    var q = filter ? filter.value.toLowerCase().trim() : '';
    document.querySelectorAll('.grpsec').forEach(function (sec) {
      sec.style.display = (activeGroup === 'all' || sec.dataset.group === activeGroup) ? '' : 'none';
    });
    document.querySelectorAll('tr.pkg').forEach(function (tr) {
      var okGroup = activeGroup === 'all' || tr.dataset.group === activeGroup;
      var okText = !q || tr.dataset.search.indexOf(q) !== -1;
      var hit = okGroup && okText;
      tr.style.display = hit ? '' : 'none';
      var d = document.getElementById(tr.querySelector('.exp').getAttribute('aria-controls'));
      if (d) { d.style.display = hit ? '' : 'none'; }
    });
  }

  if (filter) { filter.addEventListener('input', applyFilters); }
  if (groupBar) {
    groupBar.querySelectorAll('button').forEach(function (btn) {
      btn.addEventListener('click', function () {
        groupBar.querySelectorAll('button').forEach(function (b) { b.classList.remove('active'); });
        btn.classList.add('active');
        activeGroup = btn.dataset.group;
        applyFilters();
      });
    });
  }
})();
</script>
"""


ISO_URL = os.environ.get(
    "PENGUIX_ISO_URL",
    "https://github.com/oyunhhs1919-create/penguix/releases/latest/download/penguix-1.0-amd64.iso",
)
ISO_MIRROR = os.environ.get(
    "PENGUIX_ISO_MIRROR",
    "https://work-1-bsskfcnztzyvphfz.prod-runtime.all-hands.dev/penguix-1.0-amd64.iso",
)


def iso_sha256(root=Path("out")):
    for name in ("penguix-1.0-amd64.iso.sha256",):
        path = root / name
        if path.is_file():
            return path.read_text().split()[0]
    return ""


def iso_size_text(root=Path("out")):
    path = root / "penguix-1.0-amd64.iso"
    if path.is_file():
        size = path.stat().st_size
    else:
        size_file = root / "penguix-1.0-amd64.iso.size"
        try:
            size = int(size_file.read_text().strip()) if size_file.is_file() else 0
        except ValueError:
            size = 0
    if size <= 0:
        return "unknown"
    mb = size / 1048576
    return f"{mb / 1024:.1f} GB" if mb >= 1024 else f"{mb:.0f} MB"


def build_download_page(head, args):
    digest = iso_sha256() or "unknown"
    size = iso_size_text()
    pkg_file = Path(args.pool) / "Packages"
    pkg_count = 0
    if pkg_file.is_file():
        pkg_count = len({
            line.split(":", 1)[1].strip()
            for line in pkg_file.read_text(errors="ignore").splitlines()
            if line.startswith("Package: ")
        })
    page = head + f"""<body>
<nav class="toc">
  <div class="wrap">
    <ul>
      <li><a href="index.html">&larr; Home</a></li>
      <li><a href="paketler.html">Packages</a></li>
      <li><a href="index.html#kaynaklar">Sources</a></li>
      <li><a href="index.html#guvenlik">Security</a></li>
      <li><a href="index.html#dogrulama">Verification</a></li>
      <li class="spacer"></li>
      <li><a class="btn-nav" href="indir.html">Download</a></li>
    </ul>
  </div>
</nav>

<section id="indir">
  <div class="wrap">
    <h2><span class="n">01</span>Download</h2>
    <p class="lead">Penguix 1.0 installer ISO. Built on Debian Testing (forky), with its own package repository and the <code>tux</code> command. It boots straight into the guided installer; there is no live session.</p>

    <div class="card hl">
      <div class="grid" style="grid-template-columns:1fr auto;align-items:center;gap:1rem">
        <div>
          <h4 style="font-size:1.05rem">penguix-1.0-amd64.iso</h4>
          <p class="muted">{size} &middot; amd64 &middot; UEFI + BIOS &middot; kernel 7.3.8</p>
        </div>
        <div><a class="btn big" href="{html.escape(ISO_URL)}">Download ISO &darr;</a></div>
      </div>
      <div class="meta">Served as a GitHub Release asset, because GitHub Pages caps a file at 100&nbsp;MB.</div>
    </div>

    <h4 style="margin:1.6rem 0 .6rem">SHA256</h4>
    <div class="code">
      <button class="copy" data-target="sha-iso">copy</button>
      <pre id="sha-iso"><code>{html.escape(digest)}</code></pre>
    </div>
    <div class="code" style="margin-top:.8rem">
      <button class="copy" data-target="sha-check">copy</button>
      <pre id="sha-check"><code>sha256sum -c penguix-1.0-amd64.iso.sha256</code></pre>
    </div>

    <div class="note" style="margin-top:1.2rem">Write the image to a USB stick with <code>sudo tux install penguix-pusb</code>, then <code>sudo pusb penguix-1.0-amd64.iso /dev/sdX</code>. On Windows use Rufus or balenaEtcher.</div>
  </div>
</section>

<section id="ozellikler">
  <div class="wrap">
    <h2><span class="n">02</span>What is inside</h2>
    <div class="scroll">
      <table>
        <thead><tr><th>Item</th><th>Detail</th></tr></thead>
        <tbody>
          <tr><td>Desktops</td><td>XFCE (Standard), LXQt (Light) and Patates (1 GB RAM: LXQt + NetSurf) &mdash; pick one during setup</td></tr>
          <tr><td>Dual boot</td><td>Install alongside Windows or another Linux; the EFI partition is reused, never formatted, and GRUB lists the other systems. BIOS (GPT + bios_grub or MBR) and UEFI/Secure Boot are supported.</td></tr>
          <tr><td>Filesystem</td><td>ext4 only &mdash; simple, fast and reliable</td></tr>
          <tr><td>Install profile</td><td>Software: Minimal, Standard, Developer &middot; desktop: Standard (XFCE), Light (LXQt), Patates (1 GB RAM)</td></tr>
          <tr><td>Extras</td><td>Multimedia codecs, ufw firewall, SSD TRIM &mdash; chosen with a checklist</td></tr>
          <tr><td>Installer</td><td>English or Turkish interface, disk preview with detected systems, erase or alongside, real progress with package count and time left</td></tr>
          <tr><td>Package manager</td><td><code>tux</code> &mdash; install, driver, profile, power, doctor</td></tr>
          <tr><td>Our repository</td><td>{pkg_count} packages &mdash; see <a href="paketler.html">packages</a></td></tr>
        </tbody>
      </table>
    </div>
  </div>
</section>

<footer>
  <div class="wrap">
    <p>Penguix &mdash; a Debian-based, Tux-branded free distribution. Maintainer: <b>Huseyin Deger</b>.</p>
    <p>ISO host: <code>{html.escape(ISO_URL)}</code></p>
  </div>
</footer>

<script>
  document.querySelectorAll('.copy').forEach(function (btn) {{
    btn.addEventListener('click', async function () {{
      const el = document.getElementById(btn.dataset.target);
      try {{
        await navigator.clipboard.writeText(el.textContent.trim());
        btn.textContent = 'copied';
      }} catch (e) {{ btn.textContent = 'error'; }}
      setTimeout(function () {{ btn.textContent = 'copy'; }}, 1400);
    }});
  }});
</script>
</body>
</html>
"""
    path = Path(args.out).parent / "indir.html"
    path.write_text(page, encoding="utf-8")
    print(f"download page written: {path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pool", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--repo-url", required=True)
    ap.add_argument("--logo", default="")
    args = ap.parse_args()

    html_main = build_html(args)
    out = Path(args.out)
    out.write_text(html_main, encoding="utf-8")
    print(f"index written: {out}")

    head = html_main.split("<body>")[0].replace("<title>Penguix APT deposu</title>",
                                                 "<title>Penguix - packages</title>")
    pool = Path(args.pool)
    packages = dedupe_packages(parse_stanzas((pool / "Packages").read_text()))
    packages.sort(key=lambda x: x.get("Package", ""))
    meta = load_meta(pool)
    documented = sum(1 for p in packages if p.get("Package") in meta)
    sections = package_sections(packages, meta)

    page = head + f"""<body>
<nav class="toc">
  <div class="wrap">
    <ul>
      <li><a href="index.html">&larr; Home</a></li>
      <li><a href="index.html#kaynaklar">Sources</a></li>
      <li><a href="index.html#guvenlik">Security</a></li>
      <li><a href="index.html#dogrulama">Verification</a></li>
      <li><a href="index.html#bilgi">Repository info</a></li>
      <li class="spacer"></li>
      <li><a class="btn-nav" href="indir.html">Download</a></li>
    </ul>
  </div>
</nav>

<section id="paketler">
  <div class="wrap">
    <h2><span class="n">01</span>Packages</h2>
    <p class="lead">{len(packages)} packages in this repository, {documented} with command documentation. Click the arrow next to a package to open its commands.</p>
    <p class="muted" style="font-size:.9rem">Every command sits in its own box; the icon in the corner copies it. Install with <code>sudo tux install &lt;package&gt;</code> &mdash; the Debian and Penguix repositories are searched together.</p>
    <div class="grpfilter" id="grpfilter">
      <button type="button" data-group="all" class="active">All packages</button>
      <button type="button" data-group="tools">Helper tools</button>
      <button type="button" data-group="visual">Terminal animations</button>
      <button type="button" data-group="system">System</button>
    </div>
    <input class="filter" id="pkgfilter" type="search" placeholder="Filter by name, description or dependency..." autocomplete="off">
{sections}
  </div>
</section>

<footer>
  <div class="wrap">
    <p>Penguix &mdash; a Debian-based, Tux-branded free distribution. Maintainer: <b>Huseyin Deger</b>.</p>
    <p>This page is generated automatically by <code>tools/gen-repo-index.py</code>.</p>
  </div>
</footer>
{SCRIPT}
</body>
</html>
"""
    (out.parent / "paketler.html").write_text(page, encoding="utf-8")
    print(f"packages page written: {out.parent / 'paketler.html'}")

    dl_head = html_main.split("<body>")[0].replace("<title>Penguix APT deposu</title>",
                                                   "<title>Penguix - download</title>")
    build_download_page(dl_head, args)


if __name__ == "__main__":
    main()
