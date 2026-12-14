"""Draws the Headroom icon in every size the apps need: two gauge arcs (Claude outside, ChatGPT inside),
each partly filled, on a dark tile. The unfilled part of each arc is the headroom.

    python scripts/make-icons.py      (needs Pillow: pip install pillow)
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
TILE = (20, 20, 22)
CLAUDE, CHATGPT = (212, 112, 74), (22, 163, 125)       # the chart colours (dark mode)
TRACK = (52, 52, 56)
START, SWEEP = 135, 270                                # gauge opens at the bottom
FILL = {"outer": 0.72, "inner": 0.46}


def arc(d, cx, cy, r, w, a0, a1, color):
    """An arc with round ends, angles in degrees clockwise from 3 o'clock."""
    d.arc([cx - r, cy - r, cx + r, cy + r], a0, a1, fill=color, width=w)
    for a in (a0, a1):
        x, y = cx + (r - w / 2) * math.cos(math.radians(a)), cy + (r - w / 2) * math.sin(math.radians(a))
        d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=color)


def glyph(size, scale, color_outer=CLAUDE, color_inner=CHATGPT, track=TRACK):
    """The two arcs, transparent background. scale: arc diameter as a share of the image."""
    big = size * 4                                     # drawn large, then scaled down for smooth edges
    im = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r_out = big * scale / 2
    c, cy = big / 2, big / 2 + r_out * 0.14           # the gauge is open at the bottom: sit it a little lower
    w = r_out * 0.24
    r_in = r_out - w * 1.55
    for r, f, col in ((r_out, FILL["outer"], color_outer), (r_in, FILL["inner"], color_inner)):
        if track:
            arc(d, c, cy, r, int(w), START, START + SWEEP, track)
        arc(d, c, cy, r, int(w), START, START + SWEEP * f, col)
    return im.resize((size, size), Image.LANCZOS)


def tile(size, scale=0.62, radius=0.225, opaque=False):
    big = size * 4
    im = Image.new("RGBA", (big, big), TILE + (255,) if opaque else (0, 0, 0, 0))
    if not opaque:
        ImageDraw.Draw(im).rounded_rectangle([0, 0, big - 1, big - 1], radius=big * radius, fill=TILE + (255,))
    im = im.resize((size, size), Image.LANCZOS)
    im.alpha_composite(glyph(size, scale))
    return im


icons = ROOT / "icons"
tile(512).save(icons / "icon-512.png")
tile(192).save(icons / "icon-192.png")
tile(64, scale=0.7).save(icons / "favicon.png")
tile(180, opaque=True).convert("RGB").save(icons / "apple-touch-icon.png")       # iOS adds its own corners
tile(512, scale=0.5, opaque=True).save(icons / "icon-maskable-512.png")          # inside the maskable safe zone
fg = glyph(432, 0.5)                                                             # Android adaptive foreground
fg.save(icons / "android-foreground.png")
fg.save(ROOT / "android/app/src/main/res/drawable-nodpi/ic_launcher_fg.png")
tile(256, scale=0.7).save(icons / "app.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print("icons written")
