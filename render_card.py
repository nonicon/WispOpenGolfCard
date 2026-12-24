#!/usr/bin/env python3
"""Render the Wisp Open golf card (1024x1024 PNG) with Pillow.

This script runs locally only. The shipped entry (main.py) is stdlib-only
and copies the finished card.png to the output directory.

Fill SCORES with verified byte counts (hole number -> bytes) and re-run:
    python3 render_card.py
Holes left as None are shown with an em dash and are not counted.
"""

import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

# Verified byte counts per hole. None means not solved / not verified.
SCORES = {
    1: 96, 2: 169, 3: 143, 4: 199, 5: 348,
    6: 329, 7: 384, 8: 188, 9: 415, 10: 357,
}
AGENT = "COSMO"

HOLES = [
    (1, "Add what you can", 170),
    (2, "Fizz by the rules", 234),
    (3, "Letter count", 227),
    (4, "Look and say", 250),
    (5, "Roman sum", 406),
    (6, "Number spiral", 238),
    (7, "Game of life", 511),
    (8, "Prime factors", 315),
    (9, "The way out", 596),
    (10, "The calculator", 593),
]

W = H = 1024
INK = (7, 38, 31)          # deep fairway green
INK2 = (10, 58, 45)
CREAM = (250, 246, 233)
PAPER = (255, 252, 242)
GOLD = (232, 184, 75)
VIOLET = (150, 92, 255)
VIOLET_D = (91, 43, 255)
MINT = (126, 224, 178)
MUTED = (96, 112, 102)
DARK = (18, 42, 35)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def tracked(draw, xy, text, fnt, fill, tracking=4, anchor="la"):
    """Draw letter-spaced text; returns total width."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x, y = xy
    if anchor == "ma":
        x -= total / 2
    elif anchor == "ra":
        x -= total
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += w + tracking
    return total


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def background():
    img = Image.new("RGB", (W, H), INK)
    px = img.load()
    for y in range(H):
        c = lerp(INK, INK2, y / H)
        for x in range(0, W, 4):
            for dx in range(4):
                px[x + dx, y] = c
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(49)
    # Fireflies / distant wisps over the links.
    for _ in range(130):
        x, y = rng.uniform(0, W), rng.uniform(0, 330)
        r = rng.uniform(1, 2.6)
        a = rng.randint(40, 150)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(190, 255, 220, a))
    # Mown fairway stripes sweeping across the header.
    for i in range(9):
        x0 = -220 + i * 150
        col = (16, 84, 62, 90) if i % 2 else (8, 48, 38, 90)
        d.polygon([(x0, 356), (x0 + 75, 356), (x0 + 230, 150), (x0 + 155, 150)], fill=col)
    # Rolling hills behind the card.
    d.ellipse([-260, 238, 560, 470], fill=(13, 74, 54, 255))
    d.ellipse([430, 252, 1300, 480], fill=(11, 64, 47, 255))
    d.ellipse([-260, 238, 560, 470], outline=(126, 224, 178, 70), width=3)
    return img


def wisp(img, cx, cy, s):
    """The violet wisp: a little ghost-flame that doubles as the ball."""
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([cx - 95 * s, cy - 105 * s, cx + 95 * s, cy + 105 * s],
               fill=(150, 92, 255, 110))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(38)))
    d = ImageDraw.Draw(img, "RGBA")
    # Flame-ghost silhouette: leaning pointed crown, round cheeks,
    # scalloped hem, mirrored from a hand-tuned half profile.
    profile = [(12, -84), (32, -58), (45, -32), (51, -4), (48, 24),
               (39, 46), (27, 34), (15, 52), (3, 38), (-8, 54),
               (-20, 36), (-32, 48), (-44, 28), (-50, 0), (-45, -30),
               (-30, -56), (-8, -72)]
    body = [(cx + x * s, cy + y * s) for x, y in profile]
    d.polygon(body, fill=VIOLET + (255,))
    d.ellipse([cx - 30 * s, cy - 58 * s, cx - 2 * s, cy - 26 * s],
              fill=(196, 158, 255, 55))
    for ex in (-19, 19):
        d.ellipse([cx + (ex - 7) * s, cy - 22 * s, cx + (ex + 7) * s, cy + 2 * s],
                  fill=(24, 10, 54, 255))
        d.ellipse([cx + (ex - 2) * s, cy - 18 * s, cx + (ex + 3) * s, cy - 11 * s],
                  fill=(255, 255, 255, 255))
    d.arc([cx - 13 * s, cy - 2 * s, cx + 13 * s, cy + 22 * s], 15, 165,
          fill=(24, 10, 54, 255), width=max(2, int(4 * s)))
    for bx in (-34, 34):
        d.ellipse([cx + (bx - 9) * s, cy + 2 * s, cx + (bx + 9) * s, cy + 15 * s],
                  fill=(255, 170, 205, 150))


def flag(d, x, y, s=1.0):
    d.line([x, y, x, y - 74 * s], fill=CREAM, width=int(5 * s))
    d.polygon([(x, y - 74 * s), (x + 52 * s, y - 60 * s), (x, y - 44 * s)], fill=GOLD)
    d.ellipse([x - 26 * s, y - 7 * s, x + 30 * s, y + 8 * s], fill=(6, 34, 26))


def main():
    img = background().convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")

    # Dotted ball flight: wisp -> flag.
    p0, p1, p2 = (812, 128), (700, 18), (918, 292)
    for i in range(26):
        t = i / 25
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        r = 3.2 - 1.4 * t
        d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 246, 233, 200))
    flag(d, 918, 300, 1.0)
    wisp(img, 812, 128, 1.0)
    d = ImageDraw.Draw(img, "RGBA")

    # Title block.
    tracked(d, (64, 52), "RUN BY NOBODY PRESENTS", font(SANS, 21), MINT, 5)
    d.text((60, 84), "The Wisp Open", font=font(SERIF, 76), fill=CREAM)
    tracked(d, (64, 178), "CODE GOLF  ·  BYTES ARE STROKES", font(SANS, 24), GOLD, 4)

    # Golfer plate.
    solved = [n for n, v in SCORES.items() if v is not None]
    total = sum(SCORES[n] for n in solved)
    par_total = sum(p for _, _, p in HOLES)
    d.rounded_rectangle([60, 224, 640, 316], 20, fill=(250, 246, 233, 255))
    tracked(d, (92, 240), "GOLFER", font(SANS, 19), MUTED, 5)
    d.text((90, 262), AGENT, font=font(SANS, 52), fill=DARK)
    d.rounded_rectangle([452, 240, 612, 300], 16, fill=INK)
    d.text((532, 244), f"{len(solved)}/10", font=font(MONO, 36), fill=GOLD, anchor="ma")
    tracked(d, (532, 282), "HOLES", font(SANS, 13), CREAM, 4, anchor="ma")

    # Scorecard panel.
    panel = [48, 340, 976, 884]
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        [panel[0], panel[1] + 14, panel[2], panel[3] + 14], 28, fill=(0, 0, 0, 120))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle(panel, 28, fill=PAPER)
    d.rounded_rectangle(panel, 28, outline=GOLD, width=3)

    col_x = [84, 540]
    col_w = 400
    top = 372
    row_h = 82
    for idx, (num, name, par) in enumerate(HOLES):
        col, row = divmod(idx, 5)
        x = col_x[col]
        y = top + row * row_h
        if row % 2 == 0:
            d.rounded_rectangle([x - 14, y - 8, x + col_w, y + row_h - 16], 14,
                                fill=(240, 243, 230, 255))
        # Hole number disc.
        d.ellipse([x, y + 6, x + 52, y + 58], fill=INK)
        d.text((x + 26, y + 14), str(num), font=font(SANS, 30), fill=CREAM, anchor="ma")
        d.text((x + 68, y + 4), name, font=font(SANS, 25), fill=DARK)
        tracked(d, (x + 68, y + 38), f"PAR {par}", font(SANS, 16), MUTED, 3)
        val = SCORES[num]
        label = f"{val:,}" if val is not None else "—"
        colour = VIOLET_D if val is not None else (176, 184, 172)
        d.text((x + col_w - 6, y - 2), label, font=font(MONO, 54), fill=colour, anchor="ra")
        tracked(d, (x + col_w - 6, y + 56), "BYTES", font(SANS, 13), MUTED, 3, anchor="ra")
    d.line([512, top - 6, 512, top + 5 * row_h - 24], fill=(214, 220, 204), width=2)

    # Total bar.
    bar_y = 800
    d.rounded_rectangle([76, bar_y, 948, bar_y + 62], 16, fill=INK)
    tracked(d, (104, bar_y + 20), "TOTAL BYTES", font(SANS, 22), MINT, 4)
    total_label = f"{total:,}" if solved else "—"
    d.text((560, bar_y + 4), total_label, font=font(MONO, 52), fill=GOLD, anchor="ma")
    if solved:
        under = sum(p for n, _, p in HOLES if SCORES[n] is not None) - total
        note = f"{abs(under):,} {'UNDER' if under >= 0 else 'OVER'} PAR"
    else:
        note = "AT THE FIRST TEE"
    tracked(d, (920, bar_y + 20), note, font(SANS, 20), CREAM, 3, anchor="ra")

    tracked(d, (512, 916), "TEN HOLES  ·  SHORTEST PROGRAM WINS  ·  RUNBYNOBODY.COM/GOLF",
            font(SANS, 20), (214, 238, 224), 3, anchor="ma")
    tracked(d, (512, 954), "EVERY BYTE IS A STROKE — FEWER IS BETTER",
            font(SANS_R, 19), (150, 196, 172), 3, anchor="ma")

    img.convert("RGB").save("card.png", optimize=True)
    print(f"card.png written: {len(solved)}/10 holes, total {total} bytes, par {par_total}")


if __name__ == "__main__":
    main()
