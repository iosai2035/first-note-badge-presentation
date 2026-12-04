#!/usr/bin/env python3
"""Render the FIRST NOTE Detail Passport presentation (1024x1024 PNG).

Draws the SYMPHONY Prelude Detail Passport from scratch with Pillow:
a gold FIRST NOTE stamp as the subject, the entrant name, the Prelude
Pass number, and the personal 8-note melody on a music staff.
No network, no randomness, no copied assets.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))

NAVY = (11, 18, 32)
NAVY2 = (16, 26, 46)
CARD = (20, 32, 56)
CARD_EDGE = (38, 56, 88)
GOLD = (212, 175, 105)
GOLD_BRIGHT = (240, 205, 130)
GOLD_DIM = (150, 122, 70)
CREAM = (244, 238, 224)
MUTED = (168, 180, 198)
INK_SOFT = (120, 132, 152)

SANS = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
SANS_REG = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
SERIF = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text(draw, xy, s, fnt, fill, anchor="mm"):
    draw.text(xy, s, font=fnt, fill=fill, anchor=anchor)


def arc_text(base, cx, cy, radius, s, fnt, fill, start_deg, end_deg, flip=False):
    """Draw characters of s along a circular arc from start_deg to end_deg.

    Angles in degrees, 0 = east, increasing clockwise (image coordinates).
    flip=True draws the text upside-down along the bottom arc so it reads
    left to right.
    """
    n = len(s)
    if n == 0:
        return
    for i, ch in enumerate(s):
        t = i / max(n - 1, 1)
        ang = math.radians(start_deg + (end_deg - start_deg) * t)
        x = cx + radius * math.cos(ang)
        y = cy + radius * math.sin(ang)
        # Tangent rotation: glyph upright relative to the radius.
        rot = math.degrees(ang) + 90
        if flip:
            rot += 180
        # Render the glyph on a small tile, rotate, paste centred.
        tile = Image.new("RGBA", (60, 60), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.text((30, 30), ch, font=fnt, fill=fill + (255,), anchor="mm")
        tile = tile.rotate(-rot, resample=Image.BICUBIC, center=(30, 30))
        base.alpha_composite(tile, (int(x) - 30, int(y) - 30))


def main():
    img = Image.new("RGBA", (W, H), NAVY + (255,))
    draw = ImageDraw.Draw(img, "RGBA")

    # Subtle vertical shading bands for depth.
    for y in range(0, H, 4):
        shade = int(6 * math.sin(y / H * math.pi))
        draw.line([(0, y), (W, y)], fill=(NAVY[0] + shade, NAVY[1] + shade,
                                            NAVY[2] + shade + 4))

    # --- Top bar ------------------------------------------------------
    draw.text((48, 34), "SYMPHONY  ·  Prelude", font=font(SERIF, 34),
              fill=GOLD_BRIGHT, anchor="lm")
    draw.text((976, 34), "symphony-opus.pages.dev",
              font=font(SANS_REG, 24), fill=MUTED, anchor="rm")
    draw.line([(48, 66), (976, 66)], fill=GOLD_DIM, width=2)

    # --- Section header ----------------------------------------------
    text(draw, (512, 108), "D E T A I L   P A S S P O R T",
         font(SANS, 30), GOLD_BRIGHT)
    draw.line([(312, 132), (712, 132)], fill=GOLD, width=2)
    text(draw, (512, 158), "Entrant profile  ·  Soundcheck — Day 1",
         font(SANS_REG, 24), MUTED)

    # --- Passport card -------------------------------------------------
    card = (48, 182, 976, 996)
    draw.rounded_rectangle(card, radius=26, fill=CARD, outline=GOLD_DIM,
                           width=2)
    draw.rounded_rectangle((56, 190, 968, 988), radius=20,
                           outline=CARD_EDGE, width=1)

    # --- The FIRST NOTE stamp (the subject) ----------------------------
    cx, cy, R = 512, 392, 178
    # Outer glow ring.
    draw.ellipse([cx - R - 14, cy - R - 14, cx + R + 14, cy + R + 14],
                 outline=GOLD_DIM, width=2)
    draw.ellipse([cx - R, cy - R, cx + R, cy + R],
                 fill=(26, 38, 62), outline=GOLD, width=6)
    draw.ellipse([cx - R + 22, cy - R + 22, cx + R - 22, cy + R - 22],
                 outline=GOLD_DIM, width=2)
    # Arc text: FIRST NOTE across the top, DAY 1 · SOUNDCHECK at bottom.
    arc_text(img, cx, cy, R - 34, "FIRST NOTE", font(SANS, 30),
             GOLD_BRIGHT, -155, -25)
    arc_text(img, cx, cy, R - 34, "DAY 1 · SOUNDCHECK", font(SANS, 22),
             GOLD, 155, 25, flip=True)
    # Small stars flanking the note.
    text(draw, (cx - 108, cy - 8), "★", font(DEJAVU, 26), GOLD)
    text(draw, (cx + 108, cy - 8), "★", font(DEJAVU, 26), GOLD)
    # Big eighth note.
    text(draw, (cx, cy - 6), "♪", font(DEJAVU, 150), GOLD_BRIGHT)
    text(draw, (cx, cy + 92), "STREAK  1", font(SANS, 26), CREAM)

    # --- Name ----------------------------------------------------------
    text(draw, (512, 622), "iosai2035", font(SANS, 66), CREAM)
    # --- Pass number ---------------------------------------------------
    text(draw, (512, 700), "Prelude Pass  #2035", font(SERIF, 46),
         GOLD_BRIGHT)

    # --- Annotation callouts -------------------------------------------
    def tag(x, y, label, tx, ty):
        w = 118
        draw.rounded_rectangle([x, y, x + w, y + 36], radius=8,
                               outline=GOLD, width=2)
        text(draw, (x + w // 2, y + 18), label, font(SANS, 22), GOLD_BRIGHT)
        draw.line([(x + w, y + 18), (tx, ty)], fill=GOLD, width=2)
        draw.ellipse([tx - 5, ty - 5, tx + 5, ty + 5], fill=GOLD)

    tag(96, 604, "name", 352, 622)
    tag(810, 682, "Pass №", 742, 700)
    tag(800, 748, "melody", 884, 812)

    # --- Melody staff ---------------------------------------------------
    notes = ["C", "D", "E", "G", "A", "G", "E", "D"]
    pitch = {"C": 0, "D": 1, "E": 2, "G": 4, "A": 5}
    staff_top, staff_gap = 788, 18
    x0, x1 = 150, 880
    for i in range(5):
        y = staff_top + i * staff_gap
        draw.line([(x0 - 20, y), (x1 + 20, y)], fill=(120, 132, 152), width=2)
    # Small note symbol at the start of the staff (the 𝄞 clef glyph is
    # missing from the available fonts, so a plain eighth note stands in).
    text(draw, (118, staff_top + 36), "♪", font(DEJAVU, 52), GOLD_DIM)
    step = (x1 - x0) / (len(notes) - 1)
    for i, n in enumerate(notes):
        nx = x0 + i * step
        ny = staff_top + 4 * staff_gap - pitch[n] * 9  # higher pitch = higher
        # Stem up.
        draw.line([(nx + 11, ny - 4), (nx + 11, ny - 52)], fill=CREAM, width=4)
        # Note head (tilted ellipse).
        draw.ellipse([nx - 13, ny - 10, nx + 13, ny + 10], fill=CREAM)
        draw.ellipse([nx - 8, ny - 5, nx + 8, ny + 5], fill=CARD)
        text(draw, (nx, staff_top + 5 * staff_gap + 26), n,
             font(SANS, 30), GOLD_BRIGHT)

    # --- Bottom line -----------------------------------------------------
    # (U+2713 renders as tofu in the regular sans face, so the check mark
    # is spelled out with a plain separator instead.)
    text(draw, (512, 962), "Soundcheck · Checked in · Streak 1 · BNB Chain",
         font(SANS_REG, 26), MUTED)

    out = os.path.join(HERE, "entry.png")
    img.convert("RGB").save(out, optimize=True)
    print(f"wrote {out}: {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()
