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
  <button class="copy" data-target="{cid}">kopyala</button>
  <pre id="{cid}"><code>{html.escape(text)}</code></pre>
</div>"""

    key_step = code_block(
        "c-key",
        f"curl -fsSLO {repo}/penguix-archive-keyring.asc\n"
        "sudo install -m 644 penguix-archive-keyring.asc \\\n"
        "  /usr/share/keyrings/penguix-archive-keyring.gpg",
    )
    src_step = code_block(
        "c-src",
        f'echo "deb [signed-by=/usr/share/keyrings/penguix-archive-keyring.gpg] \\\n'
        f'{repo} ./" | sudo tee /etc/apt/sources.list.d/penguix.list',
    )
    upd_step = code_block(
        "c-upd",
        "sudo apt update\nsudo apt install pengu-cli penguix-base-files",
    )
    verify_step = code_block(
        "c-verify",
        f"curl -fsSLO {repo}/InRelease\n"
        "gpg --verify InRelease",
    )
    pin_step = code_block(
        "c-pin",
        "# Debian paketlerinin onune gecmesini istemiyorsaniz pin ekleyin\n"
        "sudo tee /etc/apt/preferences.d/penguix.pref >/dev/null <<'EOF'\n"
        "Package: *\n"
        "Pin: origin oyunhhs1919-create.github.io\n"
        "Pin-Priority: 100\n"
        "EOF",
    )

    logo = Path(args.logo).read_text() if args.logo and Path(args.logo).exists() else ""

    return f"""<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Penguix APT Deposu</title>
<meta name="description" content="Penguix paket deposu: imzalı, HTTPS üzerinden yayınlanan Debian tabanlı depo.">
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
section{{padding:2.75rem 0;border-bottom:1px solid var(--line)}}
h2{{font-size:1.35rem;margin:0 0 1rem;letter-spacing:-.01em}}
h2 .n{{color:var(--accent);font-variant-numeric:tabular-nums;margin-right:.5rem}}
h3{{font-size:1rem;margin:1.75rem 0 .6rem}}
p.lead{{color:var(--muted);margin:.25rem 0 1.25rem}}
.grid{{display:grid;gap:1rem}}
@media(min-width:52rem){{.grid.two{{grid-template-columns:1fr 1fr}}}}
.card{{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:1.1rem 1.2rem}}
.card h4{{margin:0 0 .4rem;font-size:.95rem}}
.card p{{margin:0;color:var(--muted);font-size:.9rem}}
.step{{display:flex;gap:1rem;margin:1.4rem 0}}
.step .num{{flex:0 0 2rem;height:2rem;border-radius:50%;background:var(--panel2);border:1px solid var(--line);display:grid;place-items:center;font-weight:700;color:var(--accent)}}
.step .body{{flex:1;min-width:0}}
.step h4{{margin:.25rem 0 .5rem;font-size:.95rem}}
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
ul.checks li::before{{content:"✓";position:absolute;left:0;color:var(--ok)}}
footer{{padding:2.5rem 0 3.5rem;color:var(--muted);font-size:.88rem}}
footer .links{{display:flex;gap:1.25rem;flex-wrap:wrap;margin-bottom:.75rem}}
kbd{{background:var(--panel2);border:1px solid var(--line);border-radius:5px;padding:.05rem .35rem;font-size:.85em}}
</style>
</head>
<body>

<header class="hero">
  <div class="wrap">
    <div class="brand">
      {logo}
      <div>
        <h1>Penguix APT Deposu</h1>
        <p class="tag">Debian tabanlı Penguix dağıtımının imzalı paket deposu. HTTPS üzerinden yayınlanır, her paket GPG ile doğrulanır.</p>
      </div>
    </div>
    <div class="badges">
      <span class="badge ok">● yayında</span>
      <span class="badge">suite <b>{html.escape(release.get('Suite','-'))}</b></span>
      <span class="badge">component <b>{html.escape(release.get('Components','-'))}</b></span>
      <span class="badge">mimari <b>{html.escape(release.get('Architectures','-'))}</b></span>
      <span class="badge">paket <b>{len(packages)}</b></span>
      <span class="badge">güncelleme <b>{html.escape(updated or '-')}</b></span>
    </div>
  </div>
</header>

<nav class="toc">
  <div class="wrap">
    <ul>
      <li><a href="#kurulum">Kurulum</a></li>
      <li><a href="#paketler">Paketler</a></li>
      <li><a href="#guvenlik">Güvenlik</a></li>
      <li><a href="#dogrulama">Doğrulama</a></li>
      <li><a href="#bilgi">Depo bilgisi</a></li>
    </ul>
  </div>
</nav>

<section id="kurulum">
  <div class="wrap">
    <h2><span class="n">01</span>Kurulum</h2>
    <p class="lead">Üç adım. Komutlar Debian/Ubuntu/Penguix üzerinde çalışır, <kbd>root</kbd> yetkisi gerekir.</p>

    <div class="step">
      <div class="num">1</div>
      <div class="body">
        <h4>İmza anahtarını kur</h4>
        {key_step}
        <p class="muted" style="font-size:.85rem">Anahtar <code>/usr/share/keyrings/</code> altına, yalnız bu depo için kullanılacak şekilde kurulur. Sistem geneli anahtar halkasına dokunulmaz.</p>
      </div>
    </div>

    <div class="step">
      <div class="num">2</div>
      <div class="body">
        <h4>Depoyu kaynak listesine ekle</h4>
        {src_step}
        <p class="muted" style="font-size:.85rem"><code>signed-by</code> alanı, depo imzasının yalnız bu anahtarla doğrulanmasını zorunlu kılar.</p>
      </div>
    </div>

    <div class="step">
      <div class="num">3</div>
      <div class="body">
        <h4>Güncelle ve kur</h4>
        {upd_step}
      </div>
    </div>

    <div class="note">
      <strong>Penguix kurulu sistemlerde</strong> bu ayarlar hazır gelir: <code>penguix-archive-keyring</code> paketi anahtarı, <code>penguix.list</code> dosyası da depoyu tanımlar. Elle bir şey yapmanız gerekmez.
    </div>
  </div>
</section>

<section id="paketler">
  <div class="wrap">
    <h2><span class="n">02</span>Paketler</h2>
    <p class="lead">{len(packages)} paket yayında. Sürümler her yayında <code>Packages</code> dosyasından üretilir.</p>
    <div class="scroll">
      <table>
        <thead><tr><th>Paket</th><th>Sürüm</th><th>Mimari</th><th>Açıklama</th><th class="num">.deb</th></tr></thead>
        <tbody>
{rows}
        </tbody>
      </table>
    </div>
  </div>
</section>

<section id="guvenlik">
  <div class="wrap">
    <h2><span class="n">03</span>Güvenlik</h2>
    <p class="lead">Depo iki katmanla korunur: taşıma katmanında HTTPS, paket katmanında GPG imzası.</p>

    <h3>İmza anahtarı parmak izi</h3>
    <div class="fpr">{html.escape(grouped)}</div>
    <p class="muted" style="font-size:.85rem;margin-top:.6rem">Anahtar sahibi: <code>{html.escape(uid or 'Penguix Archive')}</code>. Parmak izini bu sayfadaki değerle karşılaştırın; eşleşmiyorsa kurulum yapmayın.</p>

    <div class="grid two" style="margin-top:1.5rem">
      <div class="card">
        <h4>Neden <code>signed-by</code>?</h4>
        <p>Anahtarı yalnız bu depoya bağlar. Depo ele geçirilse bile başka bir kaynağın paketlerini imzalayamaz.</p>
      </div>
      <div class="card">
        <h4>Neden <code>trusted=yes</code> yok?</h4>
        <p><code>trusted=yes</code> imza denetimini tamamen kapatır. Bu depoda hiçbir zaman kullanılmaz.</p>
      </div>
      <div class="card">
        <h4>Anahtar halkası kirlenmez</h4>
        <p>Anahtar <code>/usr/share/keyrings/penguix-archive-keyring.gpg</code> içinde tek başına durur; <code>apt-key</code> gibi kullanımdan kalkmış yöntemler kullanılmaz.</p>
      </div>
      <div class="card">
        <h4>İndirme bütünlüğü</h4>
        <p>APT, <code>Packages</code> dosyasının SHA-256 özetini <code>InRelease</code> içindeki imzalı listeden doğrular. Bozuk veya değiştirilmiş paket kurulmaz.</p>
      </div>
    </div>

    <div class="warn" style="margin-top:1.5rem">
      <strong>Dikkat:</strong> Depoda <code>base-files</code> gibi Debian ile aynı ada sahip paketler var. Üretim makinelerinde depoyu düşük öncelikle sabitlemek için aşağıdaki pin dosyasını kullanın.
    </div>
    {pin_step}
  </div>
</section>

<section id="dogrulama">
  <div class="wrap">
    <h2><span class="n">04</span>Elle doğrulama</h2>
    <p class="lead">APT'ye güvenmeden, imzayı kendiniz kontrol edebilirsiniz.</p>
    {verify_step}
    <ul class="checks">
      <li>Çıktıda <code>Good signature from "Penguix Archive"</code> satırı görünmeli.</li>
      <li>Parmak izi yukarıdaki değerle aynı olmalı: <code>{html.escape(fpr or '-')}</code></li>
      <li><code>WARNING: This key is not certified</code> uyarısı normaldir; anahtar web-of-trust içinde değil.</li>
    </ul>

    <h3>Tek tek paket doğrulama</h3>
    {code_block("c-deb", "apt-get download pengu-cli\nsha256sum pengu-cli_*.deb\napt-cache show pengu-cli | grep -E '^(Version|Filename|SHA256)'")}
  </div>
</section>

<section id="bilgi">
  <div class="wrap">
    <h2><span class="n">05</span>Depo bilgisi</h2>
    <div class="scroll">
      <table>
        <tbody>
          <tr><th>Adres</th><td><code>{html.escape(repo)}</code></td></tr>
          <tr><th>Tür</th><td>flat (düz) depo — component yolu yok</td></tr>
          <tr><th>Suite</th><td><code>{html.escape(release.get('Suite','-'))}</code></td></tr>
          <tr><th>Codename</th><td><code>{html.escape(release.get('Codename','-'))}</code></td></tr>
          <tr><th>Bileşenler</th><td><code>{html.escape(release.get('Components','-'))}</code></td></tr>
          <tr><th>Mimariler</th><td><code>{html.escape(release.get('Architectures','-'))}</code></td></tr>
          <tr><th>Origin / Label</th><td><code>{html.escape(release.get('Origin','-'))}</code> / <code>{html.escape(release.get('Label','-'))}</code></td></tr>
          <tr><th>Son imza</th><td>{html.escape(updated or '-')}</td></tr>
          <tr><th>Dosyalar</th><td><a href="Packages">Packages</a> · <a href="Packages.gz">Packages.gz</a> · <a href="Release">Release</a> · <a href="InRelease">InRelease</a> · <a href="Release.gpg">Release.gpg</a> · <a href="penguix-archive-keyring.asc">anahtar</a></td></tr>
        </tbody>
      </table>
    </div>
    <p class="muted" style="font-size:.85rem;margin-top:1rem">Her yayında <code>Packages</code> yeniden üretilir ve <code>InRelease</code> yeniden imzalanır. Eski sürümler arşivlenmez; sabit sürüm gerekiyorsa paket sürümünü <code>pkg=1.0</code> biçiminde belirtin.</p>
  </div>
</section>

<footer>
  <div class="wrap">
    <div class="links">
      <a href="https://github.com/oyunhhs1919-create/penguix">GitHub deposu</a>
      <a href="https://github.com/oyunhhs1919-create/penguix/blob/main/docs/REPO.md">Depo dokümanı</a>
      <a href="https://github.com/oyunhhs1919-create/penguix/issues">Sorun bildir</a>
    </div>
    <p>Penguix — Debian tabanlı, Tux logolu özgür dağıtım. Kod MIT lisanslıdır; Tux logosu Larry Ewing'e aittir.</p>
    <p>Bu sayfa <code>tools/gen-repo-index.py</code> tarafından otomatik üretilir.</p>
  </div>
</footer>

<script>
document.querySelectorAll('.copy').forEach(function (btn) {{
  btn.addEventListener('click', function () {{
    var pre = document.getElementById(btn.dataset.target);
    if (!pre) return;
    navigator.clipboard.writeText(pre.innerText).then(function () {{
      var old = btn.textContent;
      btn.textContent = 'kopyalandı';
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
    ap.add_argument("--pool", required=True, help="depo dizini (InRelease, Packages, pool/)")
    ap.add_argument("--out", required=True, help="üretilecek index.html")
    ap.add_argument("--repo-url", required=True)
    ap.add_argument("--logo", default="", help="satır içi gömülecek SVG dosyası")
    args = ap.parse_args()
    Path(args.out).write_text(build_html(args), encoding="utf-8")
    print(f"index yazıldı: {args.out}")


if __name__ == "__main__":
    main()
