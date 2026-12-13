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
            ["rsvg-convert", "-w", str(size), "-h", str(size), LOGO_SVG, "-o", out],
            check=True,
        )
        img = Image.open(out).convert("RGBA")
    finally:
        os.unlink(out)
    _tux_cache[size] = img
    return img.copy()


def draw_tux(frame=0, size=512):
    """Tux from the SVG logo; frame 0..3 bobs up and down for the boot animation."""
    img = render_logo(size)
    shift = [0, -int(size * 0.018), 0, int(size * 0.018)][frame % 4]
    if shift:
        moved = Image.new("RGBA", img.size, (0, 0, 0, 0))
        moved.alpha_composite(img, (0, shift))
        img = moved
    return img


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
    tux = draw_tux(0, tux_size)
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
    tux = draw_tux(0, size)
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


def main():
    wall_dir = os.path.join(ROOT, "branding", "wallpapers")
    ply_dir = os.path.join(ROOT, "branding", "plymouth", "penguix")
    grub_dir = os.path.join(ROOT, "branding", "grub")
    for path in (wall_dir, ply_dir, grub_dir):
        os.makedirs(path, exist_ok=True)

    for frame in range(4):
        draw_tux(frame, 160).save(os.path.join(ply_dir, f"tux-{frame}.png"))

    logo = draw_tux(0, 512)
    logo.save(os.path.join(ROOT, "branding", "penguix-logo.png"))
    logo.resize((256, 256), Image.LANCZOS).save(
        os.path.join(ROOT, "branding", "penguix-logo-256.png")
    )

    wallpaper(1920, 1080).save(os.path.join(wall_dir, "penguix-1920x1080.png"))
    wallpaper(2560, 1440).save(os.path.join(wall_dir, "penguix-2560x1440.png"))
    wallpaper(3840, 2160).save(os.path.join(wall_dir, "penguix-3840x2160.png"))

    grub_background().save(os.path.join(grub_dir, "background.png"))

    print("assets written")


if __name__ == "__main__":
    main()
