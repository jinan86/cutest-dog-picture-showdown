"""Cutest Dog Picture Showdown — procedural golden retriever puppy portrait.

Draws a single cute golden retriever puppy, centred, with PIL only.
Deterministic: fixed seed, no network, no clock, no external files.
Writes exactly one 1024x1024 PNG to /output/entry.png.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

random.seed(42)

W = H = 1024
OUT = "/output/entry.png"

# Palette
CREAM_TOP = (255, 232, 196)
CREAM_BOT = (255, 205, 150)
GOLD = (232, 169, 79)
GOLD_DARK = (205, 138, 52)
GOLD_LIGHT = (246, 203, 128)
GOLD_PALE = (252, 224, 168)
EAR = (178, 112, 44)
EAR_DARK = (150, 90, 32)
BROWN = (92, 58, 28)
DARK = (43, 28, 16)
NOSE = (74, 44, 30)
PINK = (244, 150, 158)
PINK_DEEP = (232, 110, 125)
TONGUE = (245, 140, 150)
RED = (214, 69, 65)
RED_DARK = (178, 48, 48)
WHITE = (255, 255, 255)
BLUSH = (245, 160, 140)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vertical_gradient(size, top, bottom):
    img = Image.new("RGB", size)
    px = img.load()
    for y in range(size[1]):
        c = lerp(top, bottom, y / max(1, size[1] - 1))
        for x in range(size[0]):
            px[x, y] = c
    return img


def soft_ellipse(base, box, fill, blur=18, alpha=255):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box, fill=fill + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(layer)


def ellipse(d, box, fill, outline=None, width=1):
    d.ellipse(box, fill=fill, outline=outline, width=width)


def main():
    img = vertical_gradient((W, H), CREAM_TOP, CREAM_BOT).convert("RGBA")
    d = ImageDraw.Draw(img)

    # --- warm sun glow behind the puppy ---
    soft_ellipse(img, (262, 120, 762, 620), (255, 244, 205), blur=60)
    d = ImageDraw.Draw(img)

    # --- soft bokeh dots (fixed positions, deterministic) ---
    bokeh = [
        (120, 180, 34, (255, 255, 255, 55)),
        (880, 150, 44, (255, 255, 255, 50)),
        (920, 420, 26, (255, 240, 200, 55)),
        (90, 520, 30, (255, 240, 200, 50)),
        (180, 860, 36, (255, 255, 255, 45)),
        (860, 850, 32, (255, 255, 255, 45)),
        (760, 110, 20, (255, 255, 255, 55)),
        (260, 110, 22, (255, 240, 200, 50)),
    ]
    for x, y, r, col in bokeh:
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)

    # --- ground shadow ---
    soft_ellipse(img, (300, 880, 724, 960), (150, 90, 40), blur=22)
    d = ImageDraw.Draw(img)

    # --- body / chest (below head) ---
    d.rounded_rectangle([330, 760, 694, 1024], radius=140, fill=GOLD)
    d.rounded_rectangle([380, 800, 644, 1024], radius=120, fill=GOLD_LIGHT)
    # chest fur tufts
    for cx, cy, r in [(420, 830, 26), (512, 850, 30), (604, 830, 26)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD_PALE)

    # --- floppy ears (behind head) ---
    # left ear
    d.ellipse([218, 300, 392, 640], fill=EAR)
    d.ellipse([236, 330, 374, 610], fill=EAR_DARK)
    d.ellipse([252, 360, 360, 590], fill=EAR)
    # right ear
    d.ellipse([632, 300, 806, 640], fill=EAR)
    d.ellipse([650, 330, 788, 610], fill=EAR_DARK)
    d.ellipse([664, 360, 772, 590], fill=EAR)
    # ear inner shading strokes
    for x0 in (270, 300, 330):
        d.arc([x0 - 40, 380, x0 + 40, 620], start=40, end=320, fill=EAR_DARK, width=6)
    for x0 in (694, 724, 754):
        d.arc([x0 - 40, 380, x0 + 40, 620], start=220, end=140, fill=EAR_DARK, width=6)

    # --- head: big rounded shape ---
    d.ellipse([272, 210, 752, 700], fill=GOLD)
    # forehead highlight
    d.ellipse([360, 240, 664, 420], fill=GOLD_LIGHT)
    # forehead tuft: two soft rounded tufts instead of a sharp spike
    d.ellipse([472, 196, 512, 262], fill=GOLD_LIGHT)
    d.ellipse([512, 196, 552, 262], fill=GOLD_LIGHT)
    d.ellipse([492, 214, 532, 262], fill=GOLD_PALE)
    # side cheek fur
    d.ellipse([280, 470, 380, 620], fill=GOLD_LIGHT)
    d.ellipse([644, 470, 744, 620], fill=GOLD_LIGHT)

    # --- muzzle: pale rounded area ---
    d.ellipse([372, 480, 652, 700], fill=GOLD_PALE)
    d.ellipse([400, 500, 624, 660], fill=(253, 232, 190))

    # --- blush cheeks (soft, light) ---
    soft_ellipse(img, (344, 552, 424, 606), (245, 150, 130), blur=22, alpha=110)
    soft_ellipse(img, (600, 552, 680, 606), (245, 150, 130), blur=22, alpha=110)
    d = ImageDraw.Draw(img)

    # --- eyes: big, glossy, slightly tilted for charm ---
    def eye(cx, cy):
        # eye white rim / fur ring
        d.ellipse([cx - 62, cy - 66, cx + 62, cy + 66], fill=GOLD_PALE)
        # eyeball
        d.ellipse([cx - 52, cy - 56, cx + 52, cy + 56], fill=DARK)
        # iris ring
        d.ellipse([cx - 44, cy - 48, cx + 44, cy + 48], outline=(120, 70, 35), width=5)
        # big highlight
        d.ellipse([cx - 30, cy - 40, cx + 2, cy - 8], fill=WHITE)
        # small highlight
        d.ellipse([cx + 12, cy + 8, cx + 32, cy + 28], fill=(255, 255, 255, 220) if False else WHITE)
        # eyelashes
        for ang in (-35, -10, 15):
            a = math.radians(ang - 90)
            x1 = cx + 52 * math.cos(a)
            y1 = cy + 56 * math.sin(a)
            x2 = cx + 72 * math.cos(a)
            y2 = cy + 76 * math.sin(a)
            d.line([x1, y1, x2, y2], fill=DARK, width=6)
        # upper lid line
        d.arc([cx - 62, cy - 66, cx + 62, cy + 40], start=180, end=360, fill=BROWN, width=7)

    eye(392, 420)
    eye(632, 420)

    # --- eyebrows (tiny raised happy arcs) ---
    d.arc([340, 320, 444, 380], start=200, end=340, fill=BROWN, width=8)
    d.arc([580, 320, 684, 380], start=200, end=340, fill=BROWN, width=8)

    # --- nose: big soft rounded triangle ---
    d.rounded_rectangle([468, 500, 556, 560], radius=26, fill=NOSE)
    d.ellipse([482, 508, 516, 532], fill=(140, 95, 70))
    d.ellipse([522, 512, 542, 530], fill=(255, 255, 255, 200) if False else WHITE)

    # --- mouth: open happy smile, tongue on top so smile curves frame it ---
    # smile curves from nose down
    d.arc([430, 540, 512, 640], start=20, end=160, fill=BROWN, width=7)
    d.arc([512, 540, 594, 640], start=20, end=160, fill=BROWN, width=7)
    # tongue
    d.rounded_rectangle([478, 580, 546, 660], radius=30, fill=TONGUE)
    d.line([512, 600, 512, 648], fill=PINK_DEEP, width=4)
    # chin shadow under tongue
    d.arc([462, 600, 562, 690], start=10, end=170, fill=BROWN, width=5)

    # --- whisker dots on muzzle ---
    for x, y in [(410, 560), (428, 590), (614, 560), (596, 590), (400, 620), (624, 620)]:
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(160, 110, 60))

    # --- red scarf around neck ---
    d.rounded_rectangle([330, 700, 694, 790], radius=44, fill=RED)
    d.rounded_rectangle([330, 700, 694, 742], radius=40, fill=(232, 90, 84))
    # scarf knot
    d.ellipse([470, 720, 554, 800], fill=RED_DARK)
    d.ellipse([482, 730, 542, 788], fill=RED)
    # scarf tails
    d.polygon([(500, 780), (540, 780), (556, 880), (520, 860), (500, 884)], fill=RED)
    d.polygon([(470, 782), (500, 782), (492, 860), (462, 838)], fill=RED_DARK)
    # scarf highlight
    d.arc([360, 706, 660, 770], start=190, end=350, fill=(255, 150, 140), width=6)

    # --- daisies at bottom corners ---
    def daisy(cx, cy, s=1.0):
        for ang in range(0, 360, 45):
            a = math.radians(ang)
            px = cx + 26 * s * math.cos(a)
            py = cy + 26 * s * math.sin(a)
            d.ellipse([px - 13 * s, py - 13 * s, px + 13 * s, py + 13 * s], fill=WHITE)
        d.ellipse([cx - 12 * s, cy - 12 * s, cx + 12 * s, cy + 12 * s], fill=(255, 205, 80))
        d.ellipse([cx - 5 * s, cy - 5 * s, cx + 5 * s, cy + 5 * s], fill=(230, 160, 40))

    daisy(130, 930, 1.0)
    daisy(200, 965, 0.8)
    daisy(894, 930, 1.0)
    daisy(824, 965, 0.8)
    # small leaves
    d.ellipse([150, 950, 190, 975], fill=(120, 170, 90))
    d.ellipse([834, 950, 874, 975], fill=(120, 170, 90))

    # --- gentle vignette ---
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-180, -180, W + 180, H + 180], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(160))
    dark = Image.new("RGBA", (W, H), (120, 60, 20, 255))
    img = Image.composite(img, dark, vig)
    img = img.convert("RGB")

    os.makedirs("/output", exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    print("saved", OUT, img.size)


if __name__ == "__main__":
    main()
