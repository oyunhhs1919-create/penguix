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
        "# Penguix paketleri Debian'in onune gecmesin\n"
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
<meta name="description" content="Penguix paket deposu: imzali, HTTPS uzerinden yayinlanan Debian tabanli depo.">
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
        <h1>Penguix APT Deposu</h1>
        <p class="tag">Penguix'in imzali paket deposu. Kurulumda hazir gelir; <code>tux install</code> komutu Debian ve Penguix kaynaklarini birlikte kullanir.</p>
      </div>
    </div>
    <div class="badges">
      <span class="badge ok">&#9679; yayinda</span>
      <span class="badge">suite <b>{html.escape(release.get('Suite','-'))}</b></span>
      <span class="badge">bilesen <b>{html.escape(release.get('Components','-'))}</b></span>
      <span class="badge">mimari <b>{html.escape(release.get('Architectures','-'))}</b></span>
      <span class="badge">penguix paketi <b>{len(packages)}</b></span>
      <span class="badge">guncelleme <b>{html.escape(updated or '-')}</b></span>
    </div>
  </div>
</header>

<nav class="toc">
  <div class="wrap">
    <ul>
      <li><a href="#indir">Indir</a></li>
      <li><a href="#kullanim">Kullanim</a></li>
      <li><a href="#paketler">Paketler</a></li>
      <li><a href="#kaynaklar">Kaynaklar</a></li>
      <li><a href="#guvenlik">Guvenlik</a></li>
      <li><a href="#dogrulama">Dogrulama</a></li>
      <li><a href="#bilgi">Depo bilgisi</a></li>
    </ul>
  </div>
</nav>

<section id="indir">
  <div class="wrap">
    <h2><span class="n">00</span>Indir</h2>
    <p class="lead">Penguix 1.0 amd64 &mdash; 2,26 GB. GitHub tek dosyada 2 GB siniri koydugu icin ISO iki parca halinde yayinlanir.</p>

    <p><a class="btn" href="https://github.com/oyunhhs1919-create/penguix/releases/tag/v1.0">Penguix 1.0 surum sayfasi &rarr;</a></p>

    <div class="scroll" style="margin-top:1.25rem">
      <table>
        <thead><tr><th>Dosya</th><th class="num">Boyut</th><th>Baglanti</th></tr></thead>
        <tbody>
          <tr><td><code>penguix-1.0-amd64.iso.part00</code></td><td class="num">1,2 GB</td><td><a href="https://github.com/oyunhhs1919-create/penguix/releases/download/v1.0/penguix-1.0-amd64.iso.part00">indir</a></td></tr>
          <tr><td><code>penguix-1.0-amd64.iso.part01</code></td><td class="num">1,1 GB</td><td><a href="https://github.com/oyunhhs1919-create/penguix/releases/download/v1.0/penguix-1.0-amd64.iso.part01">indir</a></td></tr>
          <tr><td><code>INDIRME.txt</code></td><td class="num">1 KB</td><td><a href="https://github.com/oyunhhs1919-create/penguix/releases/download/v1.0/INDIRME.txt">indir</a></td></tr>
          <tr><td><code>penguix-1.0-amd64.iso.sha256</code></td><td class="num">92 B</td><td><a href="https://github.com/oyunhhs1919-create/penguix/releases/download/v1.0/penguix-1.0-amd64.iso.sha256">indir</a></td></tr>
        </tbody>
      </table>
    </div>

    <h3>Birlestirme</h3>
    {join_step}

    <div class="note" style="margin-top:1rem">
      Beklenen ozet: <code>2aafacace9f669d8107f8a757f2f9665dec049334e039e18a1144443d8c856b4</code><br>
      Parcalar ayni klasorde olmali; <code>cat</code> sirasi part00 &rarr; part01.
    </div>
  </div>
</section>

<section id="kullanim">
  <div class="wrap">
    <h2><span class="n">01</span>Kullanim</h2>
    <p class="lead">Penguix'te bu depo ve imza anahtari kurulumla birlikte gelir. Elle depo eklemeniz gerekmez.</p>

    {use_main}

    <div class="grid two" style="margin-top:1.5rem">
      <div class="card hl">
        <h4>Kurulum yok, hazir</h4>
        <p>Anahtar <code>/usr/share/keyrings/penguix-archive-keyring.gpg</code> icinde, kaynak <code>/etc/apt/sources.list.d/penguix.list</code> icinde onyuklu gelir.</p>
      </div>
      <div class="card">
        <h4>Debian paketleri de gelir</h4>
        <p><code>tux install fastfetch</code> yazdiginizda fastfetch Debian deposundan, Penguix'e ozel paketler bu depodan alinir. Ikisi tek komutta birlesir.</p>
      </div>
    </div>

    <h3>Komutlar</h3>
    <div class="scroll">
      <table>
        <thead><tr><th>Komut</th><th>Is</th></tr></thead>
        <tbody>
          <tr><td><code>sudo tux install &lt;paket&gt;</code></td><td>Paket kur (Debian + Penguix)</td></tr>
          <tr><td><code>sudo tux remove &lt;paket&gt;</code></td><td>Paket kaldir</td></tr>
          <tr><td><code>sudo tux purge &lt;paket&gt;</code></td><td>Ayarlariyla kaldir</td></tr>
          <tr><td><code>tux search &lt;kelime&gt;</code></td><td>Depolarda ara</td></tr>
          <tr><td><code>tux show &lt;paket&gt;</code></td><td>Paket bilgisi</td></tr>
          <tr><td><code>tux list</code></td><td>Kurulu paketler</td></tr>
          <tr><td><code>sudo tux update</code></td><td>Depolari yenile, sistemi yukselt</td></tr>
          <tr><td><code>tux info</code></td><td>fastfetch calistir</td></tr>
        </tbody>
      </table>
    </div>
  </div>
</section>

<section id="paketler">
  <div class="wrap">
    <h2><span class="n">02</span>Penguix paketleri</h2>
    <p class="lead">{len(packages)} paket bu depoda. Liste her yayinda <code>Packages</code> dosyasindan uretilir.</p>
    <div class="scroll">
      <table>
        <thead><tr><th>Paket</th><th>Surum</th><th>Mimari</th><th>Aciklama</th><th class="num">.deb</th></tr></thead>
        <tbody>
{rows}
        </tbody>
      </table>
    </div>
  </div>
</section>

<section id="kaynaklar">
  <div class="wrap">
    <h2><span class="n">03</span>Paket kaynaklari</h2>
    <p class="lead">Penguix uc kaynaktan beslenir. Bu sayfa yalniz ucuncusunu barindirir.</p>

    <div class="grid three">
      <div class="card">
        <h4>Debian forky</h4>
        <p>Yaklasik 64.000 paket. <code>deb.debian.org</code> uzerinden dogrudan, imzali olarak cekilir.</p>
        <div class="meta">main &middot; contrib &middot; non-free-firmware</div>
      </div>
      <div class="card hl">
        <h4>Penguix deposu</h4>
        <p>Dagitima ozel {len(packages)} paket: kimlik, masaustu ayarlari, <code>tux</code> komutu, guncelleme araclari.</p>
        <div class="meta">bu sayfa &middot; GPG imzali</div>
      </div>
      <div class="card">
        <h4>Flathub</h4>
        <p>Masaustu uygulamalari icin Flatpak kaynagi. <code>tux flatpak-setup</code> ile eklenir.</p>
        <div class="meta">istege bagli</div>
      </div>
    </div>

    <div class="note" style="margin-top:1.5rem">
      <strong>Neden tum Debian paketleri burada yok?</strong> Debian arsivinin tamami ikili paketlerde 2 TB'i asar ve surekli buyur. Aynasi hem gereksiz hem yavas olur. Debian deposu zaten imzali ve hizli; Penguix onu oldugu gibi kullanir. Bu depo yalniz Debian'da bulunmayan paketleri tasir.
    </div>
  </div>
</section>

<section id="guvenlik">
  <div class="wrap">
    <h2><span class="n">04</span>Guvenlik</h2>
    <p class="lead">Iki katman: tasima katmaninda HTTPS, paket katmaninda GPG imzasi.</p>

    <h3>Imza anahtari parmak izi</h3>
    <div class="fpr">{html.escape(grouped)}</div>
    <p class="muted" style="font-size:.85rem;margin-top:.6rem">Anahtar sahibi: <code>{html.escape(uid or 'Penguix Archive')}</code>. Imza denetimi her <code>apt update</code> sirasinda otomatik yapilir; ayrica bir sey yapmaniz gerekmez.</p>

    <div class="grid two" style="margin-top:1.5rem">
      <div class="card">
        <h4>Neden <code>signed-by</code>?</h4>
        <p>Anahtari yalniz bu depoya baglar. Depo ele gecirilse bile baska bir kaynagin paketlerini imzalayamaz.</p>
      </div>
      <div class="card">
        <h4>Neden <code>trusted=yes</code> yok?</h4>
        <p><code>trusted=yes</code> imza denetimini tamamen kapatir. Bu depoda hicbir zaman kullanilmaz.</p>
      </div>
      <div class="card">
        <h4>Anahtar halkasi kirlenmez</h4>
        <p>Anahtar tek basina durur; <code>apt-key</code> gibi kullanimdan kalkmis yontemler kullanilmaz.</p>
      </div>
      <div class="card">
        <h4>Indirme butunlugu</h4>
        <p>APT, <code>Packages</code> dosyasinin SHA-256 ozetini imzali <code>InRelease</code> icinden dogrular. Bozuk veya degistirilmis paket kurulmaz.</p>
      </div>
    </div>

    <div class="warn" style="margin-top:1.5rem">
      <strong>Dikkat:</strong> Depoda <code>base-files</code> gibi Debian ile ayni ada sahip paketler var. Penguix disi bir sisteme eklerseniz depoyu dusuk oncelikle sabitleyin.
    </div>
    {pin_step}
  </div>
</section>

<section id="dogrulama">
  <div class="wrap">
    <h2><span class="n">05</span>Elle dogrulama</h2>
    <p class="lead">APT'ye guvenmeden imzayi kendiniz kontrol edebilirsiniz.</p>
    {verify_step}
    <ul class="checks">
      <li>Ciktida <code>Good signature from "Penguix Archive"</code> satiri gorunmeli.</li>
      <li>Parmak izi yukaridaki degerle ayni olmali: <code>{html.escape(fpr or '-')}</code></li>
      <li><code>WARNING: This key is not certified</code> uyarisi normaldir; anahtar web-of-trust icinde degil.</li>
    </ul>
  </div>
</section>

<section id="bilgi">
  <div class="wrap">
    <h2><span class="n">06</span>Depo bilgisi</h2>
    <div class="scroll">
      <table>
        <tbody>
          <tr><th>Adres</th><td><code>{html.escape(repo)}</code></td></tr>
          <tr><th>Tur</th><td>flat (duz) depo &mdash; component yolu yok</td></tr>
          <tr><th>Suite</th><td><code>{html.escape(release.get('Suite','-'))}</code></td></tr>
          <tr><th>Codename</th><td><code>{html.escape(release.get('Codename','-'))}</code></td></tr>
          <tr><th>Bilesenler</th><td><code>{html.escape(release.get('Components','-'))}</code></td></tr>
          <tr><th>Mimariler</th><td><code>{html.escape(release.get('Architectures','-'))}</code></td></tr>
          <tr><th>Origin / Label</th><td><code>{html.escape(release.get('Origin','-'))}</code> / <code>{html.escape(release.get('Label','-'))}</code></td></tr>
          <tr><th>Son imza</th><td>{html.escape(updated or '-')}</td></tr>
          <tr><th>Dosyalar</th><td><a href="Packages">Packages</a> &middot; <a href="Packages.gz">Packages.gz</a> &middot; <a href="Release">Release</a> &middot; <a href="InRelease">InRelease</a> &middot; <a href="Release.gpg">Release.gpg</a> &middot; <a href="penguix-archive-keyring.asc">anahtar</a></td></tr>
        </tbody>
      </table>
    </div>
    <p class="muted" style="font-size:.85rem;margin-top:1rem">Her yayinda <code>Packages</code> yeniden uretilir ve <code>InRelease</code> yeniden imzalanir. Sabit surum gerekiyorsa <code>paket=1.1</code> biciminde belirtin.</p>
  </div>
</section>

<footer>
  <div class="wrap">
    <div class="links">
      <a href="https://github.com/oyunhhs1919-create/penguix">GitHub deposu</a>
      <a href="https://github.com/oyunhhs1919-create/penguix/blob/main/docs/REPO.md">Depo dokumani</a>
      <a href="https://github.com/oyunhhs1919-create/penguix/issues">Sorun bildir</a>
    </div>
    <p>Penguix &mdash; Debian tabanli, Tux logolu ozgur dagitim. Kod MIT lisanslidir; Tux logosu Larry Ewing'e aittir.</p>
    <p>Bu sayfa <code>tools/gen-repo-index.py</code> tarafindan otomatik uretilir.</p>
  </div>
</footer>

<script>
document.querySelectorAll('.copy').forEach(function (btn) {{
  btn.addEventListener('click', function () {{
    var pre = document.getElementById(btn.dataset.target);
    if (!pre) return;
    navigator.clipboard.writeText(pre.innerText).then(function () {{
      var old = btn.textContent;
      btn.textContent = 'kopyalandi';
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
    ap.add_argument("--out", required=True, help="uretilecek index.html")
    ap.add_argument("--repo-url", required=True)
    ap.add_argument("--logo", default="", help="satir ici gomulecek SVG dosyasi")
    args = ap.parse_args()
    Path(args.out).write_text(build_html(args), encoding="utf-8")
    print(f"index yazildi: {args.out}")


if __name__ == "__main__":
    main()
