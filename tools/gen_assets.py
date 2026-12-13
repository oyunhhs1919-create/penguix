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


def draw_tux(frame=0, size=512):
    """Draw a simplified Tux. frame 0..3 animates feet and body bob."""
    s = 4
    canvas = size * s
    img = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    k = canvas / 512.0

    def box(x1, y1, x2, y2):
        return [x1 * k, y1 * k, x2 * k, y2 * k]

    bob = [0, -5, 0, 5][frame]
    swing = [-12, 0, 12, 0][frame]

    d.ellipse(box(70, 235, 148, 390), fill=BLACK)
    d.ellipse(box(364, 235, 442, 390), fill=BLACK)

    d.ellipse(box(104, 424 + swing * 0.6, 252, 506 + swing * 0.6), fill=YELLOW)
    d.ellipse(box(260, 424 - swing * 0.6, 408, 506 - swing * 0.6), fill=YELLOW)

    d.ellipse(box(118, 150 + bob, 394, 472 + bob), fill=BLACK)
    d.ellipse(box(148, 28 + bob, 364, 300 + bob), fill=BLACK)

    d.ellipse(box(182, 232 + bob, 330, 454 + bob), fill=WHITE)

    d.ellipse(box(196, 108 + bob, 252, 186 + bob), fill=WHITE)
    d.ellipse(box(260, 108 + bob, 316, 186 + bob), fill=WHITE)
    d.ellipse(box(214, 134 + bob, 242, 170 + bob), fill=BLACK)
    d.ellipse(box(270, 134 + bob, 298, 170 + bob), fill=BLACK)
    d.ellipse(box(221, 139 + bob, 231, 149 + bob), fill=WHITE)
    d.ellipse(box(277, 139 + bob, 287, 149 + bob), fill=WHITE)

    d.ellipse(box(222, 182 + bob, 290, 228 + bob), fill=ORANGE)
    d.ellipse(box(232, 196 + bob, 280, 222 + bob), fill=(214, 128, 12, 255))

    return img.resize((size, size), Image.LANCZOS)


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
    tux = draw_tux(0, int(height * 0.75))
    tux.putalpha(tux.getchannel("A").point(lambda a: int(a * 0.10)))
    img.alpha_composite(tux, (int(width * 0.02), int(height * 0.22)))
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
