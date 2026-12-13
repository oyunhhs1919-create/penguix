#!/usr/bin/env python3
"""Bootstrap: writes the 10 Penguix terminal animations into src/anim/."""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "src" / "anim"

HEAD = '''#!/usr/bin/env python3
import signal, sys

def _cleanup(*_):
    sys.stdout.write("\\x1b[0m\\x1b[?25h\\x1b[?1049l")
    sys.stdout.flush()
    raise SystemExit(0)
'''

FILES = {}

FILES["prain"] = HEAD + '''"""prain - Matrix-style rain for the terminal."""
import random, shutil, time


def main():
    signal.signal(signal.SIGINT, _cleanup)
    signal.signal(signal.SIGTERM, _cleanup)
    sys.stdout.write("\\x1b[?1049h\\x1b[?25l\\x1b[2J")
    w, h = shutil.get_terminal_size(fallback=(80, 24))
    drops = [random.randint(-h, 0) for _ in range(w)]
    glyphs = "0123456789ABCDEF#$%&*+=<>"
    shades = ("\\x1b[38;5;22m", "\\x1b[38;5;34m", "\\x1b[38;5;46m")
    while True:
        buf = []
        for x in range(w):
            y = drops[x]
            if 0 <= y < h:
                buf.append(f"\\x1b[{y+1};{x+1}H{shades[2]}{random.choice(glyphs)}")
            if 0 <= y - 1 < h:
                buf.append(f"\\x1b[{y};{x+1}H{shades[1]}{random.choice(glyphs)}")
            if 0 <= y - 2 < h:
                buf.append(f"\\x1b[{y-1};{x+1}H{shades[0]}{random.choice(glyphs)}")
            drops[x] += 1
            if drops[x] > h + random.randint(0, 20):
                drops[x] = random.randint(-30, -1)
        sys.stdout.write("".join(buf))
        sys.stdout.flush()
        time.sleep(0.05)


if __name__ == "__main__":
    main()
'''

FILES["plava"] = HEAD + '''"""plava - a lava lamp made of characters."""
import math, random, shutil, time

RAMP = " .:-=+*#%@"


def main():
    signal.signal(signal.SIGINT, _cleanup)
    signal.signal(signal.SIGTERM, _cleanup)
    sys.stdout.write("\\x1b[?1049h\\x1b[?25l\\x1b[2J")
    w, h = shutil.get_terminal_size(fallback=(80, 24))
    w = max(20, min(w, 100))
    h = max(8, h)
    blobs = [{"x": random.uniform(0, w), "y": random.uniform(0, h),
              "vx": random.uniform(-0.35, 0.35), "vy": random.uniform(-0.18, 0.18),
              "r": random.uniform(5, 11)} for _ in range(6)]
    t = 0.0
    while True:
        t += 0.05
        for b in blobs:
            b["x"] += b["vx"]
            b["y"] += b["vy"]
            if b["x"] < 0 or b["x"] > w:
                b["vx"] *= -1
            if b["y"] < 0 or b["y"] > h:
                b["vy"] *= -1
        buf = []
        for row in range(h):
            for col in range(w):
                v = 0.0
                for b in blobs:
                    dx = (col - b["x"]) / (b["r"] * 0.9)
                    dy = (row - b["y"]) / (b["r"] * 0.45)
                    v += 1.0 / (1.0 + dx * dx + dy * dy)
                v += 0.25 * math.sin((col + t * 6) * 0.08) * math.cos((row - t * 4) * 0.12)
                idx = max(0, min(len(RAMP) - 1, int(v * 2.2)))
                color = 196 if v > 1.6 else 202 if v > 1.0 else 208 if v > 0.6 else 52
                buf.append(f"\\x1b[{row+1};{col+1}H\\x1b[38;5;{color}m{RAMP[idx]}")
        sys.stdout.write("".join(buf))
        sys.stdout.flush()
        time.sleep(0.06)


if __name__ == "__main__":
    main()
'''

FILES["pfire"] = HEAD + '''"""pfire - a fire made of characters."""
import random, shutil, time

RAMP = " .:-=+*#%@"


def main():
    signal.signal(signal.SIGINT, _cleanup)
    signal.signal(signal.SIGTERM, _cleanup)
    sys.stdout.write("\\x1b[?1049h\\x1b[?25l\\x1b[2J")
    w, h = shutil.get_terminal_size(fallback=(80, 24))
    w = max(20, min(w, 120))
    h = max(8, h)
    fire = [[0] * w for _ in range(h)]
    while True:
        for x in range(w):
            fire[h - 1][x] = random.randint(6, 9) if random.random() > 0.25 else 0
        for y in range(h - 1, 0, -1):
            for x in range(w):
                v = fire[y][x]
                if v == 0:
                    continue
                nx = max(0, min(w - 1, x + random.randint(-1, 1)))
                fire[y - 1][nx] = max(0, v - random.randint(0, 2))
        buf = []
        for y in range(h):
            for x in range(w):
                v = fire[y][x]
                ch = RAMP[min(len(RAMP) - 1, v)]
                color = 196 if v >= 7 else 202 if v >= 5 else 208 if v >= 3 else 88
                buf.append(f"\\x1b[{y+1};{x+1}H\\x1b[38;5;{color}m{ch}")
        sys.stdout.write("".join(buf))
        sys.stdout.flush()
        time.sleep(0.07)


if __name__ == "__main__":
    main()
'''

FILES["pstars"] = HEAD + '''"""pstars - warp starfield."""
import random, shutil, time

CHARS = " .:+*#@"


def main():
    signal.signal(signal.SIGINT, _cleanup)
    signal.signal(signal.SIGTERM, _cleanup)
    sys.stdout.write("\\x1b[?1049h\\x1b[?25l\\x1b[2J")
    w, h = shutil.get_terminal_size(fallback=(80, 24))
    cx, cy = w / 2, h / 2
    stars = [[random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(0.05, 1.0)]
             for _ in range(140)]
    while True:
        buf = ["\\x1b[2J"]
        for s in stars:
            s[2] -= 0.035
            if s[2] <= 0.02:
                s[0] = random.uniform(-1, 1)
                s[1] = random.uniform(-1, 1)
                s[2] = 1.0
                continue
            px = int(cx + s[0] / s[2] * (w / 6))
            py = int(cy + s[1] / s[2] * (h / 6))
            if 0 <= px < w and 0 <= py < h:
                idx = max(0, min(len(CHARS) - 1, int((1 - s[2]) * len(CHARS))))
                color = 231 if s[2] < 0.3 else 250 if s[2] < 0.6 else 240
                buf.append(f"\\x1b[{py+1};{px+1}H\\x1b[38;5;{color}m{CHARS[idx]}")
        sys.stdout.write("".join(buf))
        sys.stdout.flush()
        time.sleep(0.06)


if __name__ == "__main__":
    main()
'''

FILES["ppipes"] = HEAD + '''"""ppipes - endless pipe screensaver."""
import random, shutil, time

DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]
GLYPH = {(1, 0): "-", (-1, 0): "-", (0, 1): "|", (0, -1): "|"}


def main():
    signal.signal(signal.SIGINT, _cleanup)
    signal.signal(signal.SIGTERM, _cleanup)
    sys.stdout.write("\\x1b[?1049h\\x1b[?25l\\x1b[2J")
    w, h = shutil.get_terminal_size(fallback=(80, 24))
    x, y = w // 2, h // 2
    d = random.choice(DIRS)
    color = random.randint(1, 15)
    while True:
        nd = random.choice(DIRS)
        if nd[0] == -d[0] and nd[1] == -d[1]:
            nd = d
        d = nd
        x = (x + d[0]) % w
        y = (y + d[1]) % h
        if random.random() < 0.02:
            color = random.randint(1, 15)
        sys.stdout.write(f"\\x1b[{y+1};{x+1}H\\x1b[38;5;{color}m{GLYPH[d]}")
        sys.stdout.flush()
        time.sleep(0.02)


if __name__ == "__main__":
    main()
'''

FILES["paqua"] = HEAD + '''"""paqua - a small aquarium with swimming penguins."""
import random, shutil, time

FISH = [">><>", "<><", "><>"]
PENGUIN = ["  .--.", " (o o)", " /(  )\\\\", "  ^^^"]


def main():
    signal.signal(signal.SIGINT, _cleanup)
    signal.signal(signal.SIGTERM, _cleanup)
    sys.stdout.write("\\x1b[?1049h\\x1b[?25l\\x1b[2J")
    w, h = shutil.get_terminal_size(fallback=(80, 24))
    w, h = max(30, w), max(12, h)
    fish = [{"x": random.randint(0, w - 4), "y": random.randint(1, h - 5),
             "d": random.choice((-1, 1)), "g": random.choice(FISH),
             "c": random.choice([208, 220, 39, 213])} for _ in range(8)]
    peng = {"x": w // 2, "y": h // 2, "d": 1}
    bubbles = [{"x": random.randint(0, w - 1), "y": random.randint(0, h - 1)} for _ in range(12)]
    while True:
        out = ["\\x1b[2J"]
        for b in bubbles:
            b["y"] -= 1
            if b["y"] < 0:
                b["y"] = h - 1
                b["x"] = random.randint(0, w - 1)
            out.append(f"\\x1b[{b['y']+1};{b['x']+1}H\\x1b[38;5;45mo")
        for f in fish:
            f["x"] += f["d"]
            if f["x"] < 0 or f["x"] > w - len(f["g"]):
                f["d"] *= -1
                f["x"] = max(0, min(w - len(f["g"]), f["x"]))
            out.append(f"\\x1b[{f['y']+1};{f['x']+1}H\\x1b[38;5;{f['c']}m{f['g']}")
        peng["x"] += peng["d"]
        if peng["x"] <= 0 or peng["x"] >= w - 9:
            peng["d"] *= -1
        for i, line in enumerate(PENGUIN):
            out.append(f"\\x1b[{peng['y']+i+1};{peng['x']+1}H\\x1b[38;5;15m{line}")
        out.append(f"\\x1b[{h};1H\\x1b[38;5;240m" + "~" * w)
        sys.stdout.write("".join(out))
        sys.stdout.flush()
        time.sleep(0.15)


if __name__ == "__main__":
    main()
'''

FILES["pclock"] = HEAD + '''"""pclock - a large clock for the terminal."""
import datetime, shutil, time

DIGITS = {
    "0": ["###", "# #", "# #", "# #", "###"],
    "1": ["  #", "  #", "  #", "  #", "  #"],
    "2": ["###", "  #", "###", "#  ", "###"],
    "3": ["###", "  #", "###", "  #", "###"],
    "4": ["# #", "# #", "###", "  #", "  #"],
    "5": ["###", "#  ", "###", "  #", "###"],
    "6": ["###", "#  ", "###", "# #", "###"],
    "7": ["###", "  #", "  #", "  #", "  #"],
    "8": ["###", "# #", "###", "# #", "###"],
    "9": ["###", "# #", "###", "  #", "###"],
    ":": ["   ", " # ", "   ", " # ", "   "],
    " ": ["   ", "   ", "   ", "   ", "   "],
}


def render(text):
    return [" ".join(DIGITS.get(ch, DIGITS[" "])[i] for ch in text) for i in range(5)]


def main():
    signal.signal(signal.SIGINT, _cleanup)
    signal.signal(signal.SIGTERM, _cleanup)
    sys.stdout.write("\\x1b[?1049h\\x1b[?25l\\x1b[2J")
    last = None
    while True:
        now = datetime.datetime.now()
        text = now.strftime("%H:%M")
        if text != last:
            last = text
            rows = render(text)
            w = shutil.get_terminal_size(fallback=(80, 24)).columns
            pad = max(0, (w - len(rows[0])) // 2)
            out = ["\\x1b[2J"]
            for i, row in enumerate(rows):
                out.append(f"\\x1b[{i * 2 + 2};{pad + 1}H\\x1b[38;5;220m{row}")
            out.append(f"\\x1b[{13};{pad + 1}H\\x1b[38;5;244m{now.strftime('%A %d %B %Y')}")
            sys.stdout.write("".join(out))
            sys.stdout.flush()
        time.sleep(1)


if __name__ == "__main__":
    main()
'''

FILES["pbounce"] = HEAD + '''"""pbounce - a bouncing logo."""
import random, shutil, time

TEXT = "PENGUIX"
COLORS = [196, 202, 220, 39, 201, 46, 51]


def main():
    signal.signal(signal.SIGINT, _cleanup)
    signal.signal(signal.SIGTERM, _cleanup)
    sys.stdout.write("\\x1b[?1049h\\x1b[?25l\\x1b[2J")
    w, h = shutil.get_terminal_size(fallback=(80, 24))
    x, y = 2, 2
    dx, dy = 1, 1
    color = random.choice(COLORS)
    while True:
        sys.stdout.write(f"\\x1b[{y+1};{x+1}H" + " " * len(TEXT))
        x += dx
        y += dy
        if x <= 0 or x >= w - len(TEXT):
            dx *= -1
            color = random.choice(COLORS)
        if y <= 0 or y >= h - 1:
            dy *= -1
            color = random.choice(COLORS)
        x = max(0, min(w - len(TEXT), x))
        y = max(0, min(h - 1, y))
        sys.stdout.write(f"\\x1b[{y+1};{x+1}H\\x1b[1m\\x1b[38;5;{color}m{TEXT}\\x1b[0m")
        sys.stdout.flush()
        time.sleep(0.05)


if __name__ == "__main__":
    main()
'''

FILES["pplasma"] = HEAD + '''"""pplasma - animated plasma field."""
import math, shutil, time

RAMP = " .:-=+*#%@"


def main():
    signal.signal(signal.SIGINT, _cleanup)
    signal.signal(signal.SIGTERM, _cleanup)
    sys.stdout.write("\\x1b[?1049h\\x1b[?25l\\x1b[2J")
    w, h = shutil.get_terminal_size(fallback=(80, 24))
    w = max(20, min(w, 120))
    h = max(8, h)
    t = 0.0
    while True:
        t += 0.15
        buf = []
        for y in range(h):
            for x in range(w):
                v = (math.sin(x * 0.10 + t) + math.sin(y * 0.16 - t * 0.8)
                     + math.sin((x + y) * 0.07 + t * 0.6)
                     + math.sin(math.hypot(x - w / 2, y - h / 2) * 0.14 - t))
                idx = max(0, min(len(RAMP) - 1, int((v + 4) / 8 * (len(RAMP) - 1))))
                buf.append(f"\\x1b[{y+1};{x+1}H\\x1b[38;5;{21 + idx * 3}m{RAMP[idx]}")
        sys.stdout.write("".join(buf))
        sys.stdout.flush()
        time.sleep(0.09)


if __name__ == "__main__":
    main()
'''

FILES["psnake"] = '''#!/usr/bin/env python3
"""psnake - snake for the terminal."""
import random, select, shutil, signal, sys, termios, time, tty

OLD = None


def cleanup(*_):
    sys.stdout.write("\\x1b[0m\\x1b[?25h\\x1b[?1049l")
    sys.stdout.flush()
    if OLD is not None:
        try:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, OLD)
        except Exception:
            pass
    raise SystemExit(0)


def main():
    global OLD
    OLD = termios.tcgetattr(sys.stdin)
    tty.setcbreak(sys.stdin.fileno())
    signal.signal(signal.SIGINT, cleanup)
    signal.signal(signal.SIGTERM, cleanup)
    sys.stdout.write("\\x1b[?1049h\\x1b[?25l\\x1b[2J")
    w, h = shutil.get_terminal_size(fallback=(60, 20))
    w, h = min(w, 100), max(10, h - 2)
    snake = [(w // 2, h // 2), (w // 2 - 1, h // 2), (w // 2 - 2, h // 2)]
    d = (1, 0)
    food = (random.randrange(1, w - 1), random.randrange(1, h - 1))
    score = 0
    delay = 0.12

    def draw():
        out = ["\\x1b[2J", f"\\x1b[1;1H\\x1b[38;5;220mpsnake  score {score}  (q to quit)"]
        fx, fy = food
        out.append(f"\\x1b[{fy+2};{fx+1}H\\x1b[38;5;196m@")
        for i, (x, y) in enumerate(snake):
            ch = "O" if i == 0 else "o"
            color = 46 if i == 0 else 34
            out.append(f"\\x1b[{y+2};{x+1}H\\x1b[38;5;{color}m{ch}")
        sys.stdout.write("".join(out))
        sys.stdout.flush()

    while True:
        if select.select([sys.stdin], [], [], 0)[0]:
            key = sys.stdin.read(1)
            if key in "qQ":
                break
            if key == "\\x1b":
                seq = sys.stdin.read(2)
                d = {"[A": (0, -1), "[B": (0, 1), "[C": (1, 0), "[D": (-1, 0)}.get(seq, d)
        hx, hy = snake[0]
        nx, ny = (hx + d[0]) % w, (hy + d[1]) % h
        if (nx, ny) in snake[1:]:
            sys.stdout.write(f"\\x1b[{h+3};1H\\x1b[31mGame over. score {score}\\x1b[0m\\n")
            break
        snake.insert(0, (nx, ny))
        if (nx, ny) == food:
            score += 10
            while True:
                food = (random.randrange(1, w - 1), random.randrange(1, h - 1))
                if food not in snake:
                    break
            delay = max(0.05, delay - 0.003)
        else:
            snake.pop()
        draw()
        time.sleep(delay)
    cleanup()


if __name__ == "__main__":
    main()
'''


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, text in FILES.items():
        path = OUT / name
        path.write_text(text, encoding="utf-8")
        path.chmod(0o755)
    print(f"wrote {len(FILES)} animations to {OUT}")


if __name__ == "__main__":
    main()
