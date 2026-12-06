#!/usr/bin/env python3
"""Render 'Mochi' — an original cute orange tabby kitten illustration.

Draws at 2x supersampling (2048x2048) with Pillow, then downscales to
1024x1024 for a smooth, print-clean result. Output: entry.png next to
this script. Pure Pillow, no external assets.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SS = 2                      # supersampling factor
W = H = 1024 * SS
OUT = os.path.join(HERE, "entry.png")

random.seed(7)

# ---------- palette ----------
CREAM_TOP = (255, 246, 232)
CREAM_BOT = (255, 224, 188)
GLOW = (255, 214, 160)
FUR = (246, 165, 92)        # orange tabby
FUR_DARK = (224, 123, 57)   # stripes / outline
FUR_LIGHT = (255, 205, 150) # muzzle / chest
PINK = (244, 143, 164)      # inner ear / nose
PINK_SOFT = (250, 180, 190)
EYE = (74, 44, 26)
BROWN = (122, 74, 38)
WHITE = (255, 255, 255)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

img = Image.new("RGB", (W, H), CREAM_TOP)
d = ImageDraw.Draw(img, "RGBA")


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------- background: vertical gradient + warm glow ----------
for y in range(H):
    d.line([(0, y), (W, y)], fill=lerp(CREAM_TOP, CREAM_BOT, y / H))
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([W * 0.18, H * 0.10, W * 0.82, H * 0.78],
           fill=GLOW + (90,))
img.paste(Image.alpha_composite(img.convert("RGBA"), glow.filter(
    ImageFilter.GaussianBlur(120 * SS)).convert("RGBA")).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# soft polka dots
for _ in range(46):
    x = random.uniform(0, W)
    y = random.uniform(0, H)
    r = random.uniform(6, 16) * SS
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 46))

# tiny floating hearts (top corners, away from the cat)
def heart(cx, cy, s, color):
    pts = []
    for t in [i * 0.05 for i in range(126)]:
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * s / 16, cy - y * s / 16))
    d.polygon(pts, fill=color)

for (hx, hy, hs) in [(0.12, 0.14, 26), (0.88, 0.11, 20), (0.90, 0.30, 15),
                      (0.10, 0.32, 15), (0.85, 0.72, 14)]:
    heart(W * hx, H * hy, hs * SS, PINK_SOFT + (150,))

# ---------- ground shadow ----------
shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd = ImageDraw.Draw(shadow)
sd.ellipse([W * 0.22, H * 0.845, W * 0.78, H * 0.905], fill=(120, 70, 30, 70))
img.paste(Image.alpha_composite(img.convert("RGBA"),
          shadow.filter(ImageFilter.GaussianBlur(18 * SS)).convert("RGBA")).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")

CX = W // 2  # horizontal centre


def ellipse(cx, cy, rx, ry, **kw):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], **kw)


# ---------- tail (resting on the ground, curled around the left side) ----------
# drawn before the body so its base tucks behind the body
d.line([(CX - 200 * SS, 905 * SS), (CX - 300 * SS, 930 * SS),
        (CX - 365 * SS, 895 * SS), (CX - 385 * SS, 825 * SS)],
       fill=FUR, width=58 * SS, joint="curve")
ellipse(CX - 386 * SS, 812 * SS, 32 * SS, 32 * SS, fill=FUR)
for (tx, ty) in [(CX - 330 * SS, 922 * SS), (CX - 372 * SS, 872 * SS)]:
    d.arc([tx - 30 * SS, ty - 30 * SS, tx + 30 * SS, ty + 30 * SS],
          250, 340, fill=FUR_DARK, width=10 * SS)

# ---------- body (sitting, chest forward) ----------
ellipse(CX, 800 * SS, 235 * SS, 185 * SS, fill=FUR,
        outline=FUR_DARK, width=6 * SS)
# cream chest patch
ellipse(CX, 800 * SS, 130 * SS, 130 * SS, fill=(255, 240, 220))

# ---------- ears ----------
def ear(side):
    ex = CX + side * 165 * SS
    ey = 265 * SS
    pts = [(ex - 78 * SS, ey + 95 * SS), (ex - 30 * SS, ey - 55 * SS),
           (ex + 62 * SS, ey + 30 * SS), (ex + 78 * SS, ey + 105 * SS)]
    d.polygon(pts, fill=FUR, outline=FUR_DARK)
    inner = [(ex - 42 * SS, ey + 70 * SS), (ex - 18 * SS, ey - 8 * SS),
             (ex + 38 * SS, ey + 38 * SS), (ex + 44 * SS, ey + 78 * SS)]
    d.polygon(inner, fill=PINK)

ear(-1)
ear(1)

# ---------- head ----------
ellipse(CX, 470 * SS, 250 * SS, 225 * SS, fill=FUR, outline=FUR_DARK,
        width=7 * SS)
# muzzle area (lighter)
ellipse(CX, 545 * SS, 150 * SS, 95 * SS, fill=FUR_LIGHT)

# forehead stripes
for (sx, ex_) in [(-70, -30), (-18, 18), (30, 70)]:
    d.arc([CX + sx * SS, 260 * SS, CX + ex_ * SS + 60 * SS, 380 * SS],
          250, 290, fill=FUR_DARK, width=13 * SS)
# cheek stripes
for side in (-1, 1):
    for (yy, ln) in [(430, 46), (470, 52)]:
        d.line([(CX + side * 218 * SS, yy * SS),
                (CX + side * (218 - ln) * SS, (yy + 14) * SS)],
               fill=FUR_DARK, width=11 * SS)

# blush
for side in (-1, 1):
    ellipse(CX + side * 165 * SS, 545 * SS, 34 * SS, 22 * SS,
            fill=(250, 140, 150, 110))

# ---------- eyes: big, glossy, curious ----------
def eye(ex, ey):
    ellipse(ex, ey, 52 * SS, 66 * SS, fill=WHITE)
    ellipse(ex, ey, 44 * SS, 58 * SS, fill=EYE)
    ellipse(ex - 6 * SS, ey - 12 * SS, 16 * SS, 20 * SS, fill=WHITE)
    ellipse(ex + 16 * SS, ey + 18 * SS, 8 * SS, 10 * SS,
            fill=(255, 255, 255, 220))
    # upper lash line
    d.arc([ex - 52 * SS, ey - 66 * SS, ex + 52 * SS, ey + 20 * SS],
          195, 345, fill=BROWN, width=8 * SS)

eye(CX - 108 * SS, 430 * SS)
eye(CX + 108 * SS, 430 * SS)

# ---------- nose + mouth ----------
nose = [(CX - 30 * SS, 505 * SS), (CX + 30 * SS, 505 * SS),
        (CX, 540 * SS)]
d.polygon(nose, fill=PINK, outline=(214, 96, 120))
d.line([(CX, 540 * SS), (CX, 562 * SS)], fill=BROWN, width=7 * SS)
d.arc([CX - 34 * SS, 545 * SS, CX, 585 * SS], 10, 170, fill=BROWN,
      width=7 * SS)
d.arc([CX, 545 * SS, CX + 34 * SS, 585 * SS], 10, 170, fill=BROWN,
      width=7 * SS)

# ---------- whiskers ----------
for side in (-1, 1):
    for (wy, dy) in [(520, -18), (545, 0), (568, 18)]:
        d.line([(CX + side * 130 * SS, wy * SS),
                (CX + side * 245 * SS, (wy + dy) * SS)],
               fill=(255, 255, 255, 235), width=6 * SS)

# ---------- front paws (together, sitting pretty) ----------
for side in (-1, 1):
    ellipse(CX + side * 78 * SS, 905 * SS, 62 * SS, 46 * SS,
            fill=FUR_LIGHT, outline=FUR_DARK, width=5 * SS)
    for k in (-1, 0, 1):
        d.line([(CX + side * 78 * SS + k * 20 * SS, 880 * SS),
                (CX + side * 78 * SS + k * 20 * SS, 905 * SS)],
               fill=FUR_DARK, width=4 * SS)

# ---------- red yarn ball with a loose thread ----------
bx, by = CX + 330 * SS, 880 * SS
ellipse(bx, by, 52 * SS, 52 * SS, fill=(232, 84, 96),
        outline=(180, 50, 66), width=5 * SS)
for ang in (20, 70, 120, 170):
    d.arc([bx - 52 * SS, by - 52 * SS, bx + 52 * SS, by + 52 * SS],
          ang, ang + 55, fill=(180, 50, 66), width=7 * SS)
d.line([(bx - 45 * SS, by + 10 * SS), (bx - 120 * SS, by + 55 * SS),
        (bx - 190 * SS, by + 30 * SS)], fill=(232, 84, 96), width=8 * SS,
       joint="curve")

# ---------- caption pill: "Mochi — my own little sunshine" ----------
label = "Mochi  \u2661  my own little sunshine"
fsize = 40 * SS
font = ImageFont.truetype(FONT, fsize)
tb = d.textbbox((0, 0), label, font=font)
tw, th = tb[2] - tb[0], tb[3] - tb[1]
px, py = CX - tw // 2 - 28 * SS, 950 * SS
d.rounded_rectangle([px, py, px + tw + 56 * SS, py + th + 30 * SS],
                    radius=34 * SS, fill=(255, 255, 255, 215),
                    outline=(232, 164, 110), width=3 * SS)
d.text((CX - tw // 2, py + 12 * SS), label, font=font, fill=(122, 74, 38))

# ---------- finish: downscale + save ----------
img = img.resize((1024, 1024), Image.LANCZOS)
img.save(OUT, format="PNG", optimize=True)
print("wrote", OUT, os.path.getsize(OUT), "bytes")
