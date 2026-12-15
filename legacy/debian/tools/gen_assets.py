#!/usr/bin/env python3
"""Generate Penguix visual assets: Tux logo, boot frames, wallpapers, GRUB background.

Requires Pillow:  apt install python3-pil
Run:              python3 tools/gen_assets.py
"""
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BLACK = (22, 24, 30, 255)
BLACK_SOFT = (34, 37, 46, 255)
WHITE = (250, 250, 252, 255)
ORANGE = (243, 156, 18, 255)
YELLOW = (250, 200, 30, 255)

BG_TOP = (12, 13, 22)
BG_BOT = (4, 4, 9)
ACCENT = (242, 176, 30)


def _font(size, bold=True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


LOGO_SVG = os.path.join(ROOT, "branding", "penguix-logo.svg")
_tux_cache = {}


def render_logo(size):
    """Rasterize branding/penguix-logo.svg at the given size."""
    if size in _tux_cache:
        return _tux_cache[size].copy()
    import subprocess
    import tempfile

    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        out = tmp.name
    try:
        subprocess.run(
            ["rsvg-convert", "-w", str(size), LOGO_SVG, "-o", out],
            check=True,
        )
        img = Image.open(out).convert("RGBA")
    finally:
        os.unlink(out)
    _tux_cache[size] = img
    return img.copy()


def draw_tux(size=512):
    """Static Tux from the SVG logo. One image for every screen."""
    return render_logo(size)


def gradient(width, height):
    img = Image.new("RGB", (1, height))
    px = img.load()
    for y in range(height):
        t = y / max(height - 1, 1)
        px[0, y] = tuple(
            int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t) for i in range(3)
        )
    return img.resize((width, height), Image.BILINEAR)


def wallpaper(width, height, title=True):
    img = gradient(width, height).convert("RGBA")

    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    r = int(width * 0.34)
    gd.ellipse(
        [width // 2 - r, height // 2 - r, width // 2 + r, height // 2 + r],
        fill=(242, 176, 30, 26),
    )
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(width // 12)))

    tux_size = int(height * 0.46)
    tux = draw_tux(tux_size)
    tux.putalpha(tux.getchannel("A").point(lambda a: int(a * 0.92)))
    img.alpha_composite(
        tux, (int(width * 0.5 - tux_size * 0.5), int(height * 0.5 - tux_size * 0.55))
    )

    if title:
        d = ImageDraw.Draw(img)
        f = _font(int(height * 0.055))
        text = "Penguix"
        tw = d.textlength(text, font=f)
        d.text(
            ((width - tw) / 2, height * 0.80),
            text,
            font=f,
            fill=(250, 250, 252, 235),
        )
        f2 = _font(int(height * 0.022), bold=False)
        sub = "Debian snapshot  ·  Tux"
        sw = d.textlength(sub, font=f2)
        d.text(
            ((width - sw) / 2, height * 0.885),
            sub,
            font=f2,
            fill=(242, 176, 30, 210),
        )

    return img.convert("RGB")


def grub_background(width=1920, height=1080):
    img = gradient(width, height).convert("RGBA")

    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    r = int(height * 0.55)
    gd.ellipse(
        [int(width * 0.22) - r, int(height * 0.45) - r,
         int(width * 0.22) + r, int(height * 0.45) + r],
        fill=(242, 176, 30, 30),
    )
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(height // 6)))

    size = int(height * 0.50)
    tux = draw_tux(size)
    tx, ty = int(width * 0.055), int(height * 0.07)
    img.alpha_composite(tux, (tx, ty))

    d = ImageDraw.Draw(img)
    f = _font(int(height * 0.085))
    d.text((tx + 10, height * 0.615), "Penguix", font=f, fill=(250, 250, 252, 255))
    f2 = _font(int(height * 0.030))
    d.text((tx + 16, height * 0.715), "1.0  \u00b7  Debian-based Linux",
           font=f2, fill=(250, 200, 30, 235))
    f3 = _font(int(height * 0.022), bold=False)
    d.text((tx + 16, height * 0.775), "penguix.local", font=f3, fill=(150, 157, 170, 220))

    d.line([(int(width * 0.435), int(height * 0.12)),
            (int(width * 0.435), int(height * 0.88))],
           fill=(38, 43, 56, 255), width=2)
    return img.convert("RGB")


def boot_background(width=1600, height=900):
    img = Image.new("RGB", (width, height), BG_BOT)
    d = ImageDraw.Draw(img)
    for y in range(height):
        t = y / (height - 1)
        c = tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t) for i in range(3))
        d.line([(0, y), (width, y)], fill=c)
    glow = Image.new("L", (width, height), 0)
    ImageDraw.Draw(glow).ellipse(
        [width * 0.25, -height * 0.35, width * 0.75, height * 0.75], fill=70
    )
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    img = Image.composite(Image.new("RGB", (width, height), (28, 30, 44)), img, glow)
    return img


def wordmark():
    """Transparent 'Penguix' text for the boot screen."""
    f = _font(54)
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    w = int(probe.textlength("Penguix", font=f)) + 16
    h = 78
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.text((8, 6), "Penguix", font=f, fill=(250, 250, 252, 255))
    return img


def dot():
    """Small round dot for the spinner ring."""
    size = 44
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(img).ellipse([4, 4, size - 4, size - 4], fill=(250, 200, 30, 255))
    return img.resize((11, 11), Image.LANCZOS)


def bar(width=640, height=8, color=(250, 200, 30, 255)):
    img = Image.new("RGBA", (width, height), color + (255,))
    return img


def bar_states(steps=21, width=620, height=8):
    """Pre-rendered progress-bar fills (no runtime scaling)."""
    fill = (250, 200, 30, 255)
    out = []
    for i in range(steps):
        img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        w = int(width * i / (steps - 1))
        if w > 0:
            ImageDraw.Draw(img).rectangle([0, 0, w, height], fill=fill)
        out.append(img)
    return out


def splash_svg(path, width=640, height=480):
    """syslinux/GRUB boot menu background with the same Tux, self-contained."""
    import base64
    import io

    tux = draw_tux(150)
    buf = io.BytesIO()
    tux.save(buf, "PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    tw, th = tux.size
    tx = (width - tw) // 2
    ty = int(height * 0.03)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#12141c"/>
      <stop offset="1" stop-color="#07080d"/>
    </linearGradient>
  </defs>
  <rect width="{width}" height="{height}" fill="url(#bg)"/>
  <rect x="0" y="0" width="{width}" height="6" fill="#fac81e"/>
  <image x="{tx}" y="{ty}" width="{tw}" height="{th}" xlink:href="data:image/png;base64,{b64}" xmlns:xlink="http://www.w3.org/1999/xlink"/>
  <text x="{width // 2}" y="{height - 34}" text-anchor="middle" font-family="DejaVu Sans, sans-serif" font-size="24" font-weight="bold" fill="#fafafc">Penguix 1.0</text>
</svg>
"""
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(svg)


def main():
    wall_dir = os.path.join(ROOT, "branding", "wallpapers")
    ply_dir = os.path.join(ROOT, "branding", "plymouth", "penguix")
    grub_dir = os.path.join(ROOT, "branding", "grub")
    for path in (wall_dir, ply_dir, grub_dir):
        os.makedirs(path, exist_ok=True)

    draw_tux(200).save(os.path.join(ply_dir, "tux.png"))
    wordmark().save(os.path.join(ply_dir, "wordmark.png"))
    dot().save(os.path.join(ply_dir, "dot.png"))
    boot_background(width=1920, height=1080).convert("RGBA").save(
        os.path.join(ply_dir, "background.png")
    )
    bar(color=(35, 38, 48)).save(os.path.join(ply_dir, "bar-track.png"))
    for i, img in enumerate(bar_states()):
        img.save(os.path.join(ply_dir, "bar-%02d.png" % i))

    logo = draw_tux(512)
    logo.save(os.path.join(ROOT, "branding", "penguix-logo.png"))
    logo.resize((256, 256), Image.LANCZOS).save(
        os.path.join(ROOT, "branding", "penguix-logo-256.png")
    )

    wallpaper(1920, 1080).save(os.path.join(wall_dir, "penguix-1920x1080.png"))
    wallpaper(2560, 1440).save(os.path.join(wall_dir, "penguix-2560x1440.png"))
    wallpaper(3840, 2160).save(os.path.join(wall_dir, "penguix-3840x2160.png"))

    grub_background().save(os.path.join(grub_dir, "background.png"))
    splash_svg(os.path.join(ROOT, "installer", "iso", "boot", "splash.svg"))

    print("assets written")


if __name__ == "__main__":
    main()
