"""Draws the small pictures that aren't tiles: the icons of our items (media/textures) and the lamps of the control board
(media/ui). They are part of the repository, as they hardly ever change:

    python Tools/make_pictures.py
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from paths import MOD_MEDIA

MEDIA = Path(MOD_MEDIA)
BIG = 12                                # each picture is drawn this much bigger first


def shade(c, k):
    return tuple(max(0, min(255, round(v * k))) for v in c)


class Icon:
    """A picture of 32 x 32, in its own units, with an outline like the game's icons."""
    def __init__(self, size=32):
        self.size = size
        self.image = Image.new("RGBA", (size * BIG,) * 2)
        self.draw = ImageDraw.Draw(self.image)

    def at(self, points):
        return [(x * BIG, y * BIG) for x, y in points]

    def polygon(self, points, colour):
        self.draw.polygon(self.at(points), fill=(*colour, 255))

    def ellipse(self, x, y, rx, ry, colour):
        self.draw.ellipse([v * BIG for v in (x - rx, y - ry, x + rx, y + ry)], fill=(*colour, 255))

    def line(self, points, colour, width):
        self.draw.line(self.at(points), fill=(*colour, 255), width=round(width * BIG), joint="curve")
        for x, y in points:
            self.ellipse(x, y, width / 2, width / 2, colour)

    def done(self, name, outline=0.6):
        alpha = self.image.getchannel("A")
        dark = Image.new("RGBA", self.image.size, (18, 18, 20, 0))
        dark.putalpha(alpha.filter(ImageFilter.MaxFilter(2 * round(outline * BIG) + 1)))
        dark.alpha_composite(self.image)
        dark.resize((self.size,) * 2, Image.LANCZOS).save(MEDIA / "textures" / f"Item_{name}.png")


def loop(cx, cy, rx, ry, turn, n=72):
    """Points of an oval that is turned, and pinched in the middle like a belt that nothing holds."""
    out = []
    for k in range(n + 1):
        t = 2 * math.pi * k / n
        x, y = rx * math.cos(t), ry * math.sin(t) * (0.72 + 0.28 * abs(math.cos(t)))
        out.append((cx + x * math.cos(turn) - y * math.sin(turn), cy + x * math.sin(turn) + y * math.cos(turn)))
    return out


def belt():
    i, rubber = Icon(), (52, 52, 56)
    i.line(loop(16, 16.8, 12, 7.2, -0.5), shade(rubber, 0.62), 3.6)
    i.line(loop(16, 15.6, 12, 7.2, -0.5), rubber, 3.2)
    i.line(loop(16, 15.0, 12, 7.2, -0.5), shade(rubber, 1.6), 0.9)
    i.done("KhruschBelt")


def coupling():
    """Two discs of steel with bolts through them, and the bore."""
    i, steel = Icon(), (136, 142, 148)
    for cx, cy, r in ((19.5, 18.5, 11), (13, 14.5, 11)):
        for k in range(24):                                     # the rim
            i.ellipse(cx + 3.2 * (1 - k / 23), cy + 2.0 * (1 - k / 23), r * 0.8, r, shade(steel, 0.5 + 0.2 * k / 23))
        i.ellipse(cx, cy, r * 0.8, r, shade(steel, 0.98))
        i.ellipse(cx - 0.4, cy - 0.5, r * 0.72, r * 0.9, shade(steel, 1.16))
    cx, cy, r = 13, 14.5, 11
    for k in range(6):
        t = math.pi / 3 * k + 0.3
        x, y = cx + 0.8 * 0.68 * r * math.cos(t), cy + 0.68 * r * math.sin(t)
        i.ellipse(x + 0.3, y + 0.3, 1.25, 1.5, shade(steel, 0.55))
        i.ellipse(x, y, 1.05, 1.25, (176, 150, 84))
    i.ellipse(cx, cy, 3.5, 4.4, shade(steel, 0.75))
    i.ellipse(cx + 0.2, cy + 0.2, 2.7, 3.5, (28, 29, 32))
    i.polygon([(cx - 0.8, cy - 4.6), (cx + 0.8, cy - 4.6), (cx + 0.8, cy - 2.6), (cx - 0.8, cy - 2.6)], (28, 29, 32))
    i.done("KhruschCoupling")


def relay():
    """A coil and its contacts under a clear cap, on a brown socket with pins."""
    i = Icon()
    glass, copper, socket, brass = (168, 186, 190), (184, 104, 52), (84, 48, 32), (202, 176, 102)
    for x in (9.5, 13, 16.5, 20):                               # pins
        i.polygon([(x, 25), (x + 1.3, 25.6), (x + 1.3, 30.5), (x, 30)], brass)
    i.polygon([(6, 20), (16, 24), (26, 20), (26, 24), (16, 28.4), (6, 24)], shade(socket, 0.8))
    i.polygon([(6, 20), (16, 15.6), (26, 20), (16, 24.4)], socket)
    i.polygon([(7.5, 6), (16, 9.6), (16, 23), (7.5, 19.4)], shade(glass, 0.86))       # the cap
    i.polygon([(24.5, 6), (16, 9.6), (16, 23), (24.5, 19.4)], shade(glass, 0.66))
    i.polygon([(7.5, 6), (16, 2.4), (24.5, 6), (16, 9.6)], shade(glass, 1.16))
    for k in range(7):                                          # the coil behind it
        y = 11.2 + 1.25 * k
        i.line([(9.2, y - 0.3), (14.4, y + 1.8)], shade(copper, 1.15 if k % 2 else 0.85), 1.0)
    i.polygon([(17.6, 11.2), (22.8, 9), (22.8, 10.2), (17.6, 12.4)], brass)
    i.polygon([(17.6, 15.6), (22.8, 13.4), (22.8, 14.4), (17.6, 16.6)], shade(brass, 0.8))
    i.line([(19.4, 12), (19.9, 15.2)], (60, 62, 66), 0.9)
    i.line([(8.4, 7.4), (8.4, 17.8)], (236, 244, 246), 0.5)
    i.done("KhruschRelay")


def hand():
    """A hand of plaster, broken off at the wrist."""
    i, plaster = Icon(), (214, 210, 200)
    light, mid, dim = shade(plaster, 1.08), shade(plaster, 0.9), shade(plaster, 0.68)
    for (x0, y0), (x1, y1), w in (((13, 15), (10.6, 4.6), 3.1), ((16, 14), (15.2, 2.8), 3.2), ((19, 14.4), (20, 3.8), 3.1),
                                  ((21.4, 16.4), (24.6, 7.4), 2.7), ((11.6, 20), (5.2, 14.2), 3.3)):
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        i.line([(x0, y0), (xm, ym), (x1, y1)], dim, w)
        i.line([(x0 - 0.4, y0), (xm - 0.4, ym), (x1 - 0.3, y1 + 0.2)], mid, w * 0.72)
        i.line([(x0 - 0.7, y0), (xm - 0.7, ym), (x1 - 0.6, y1 + 0.4)], light, w * 0.34)
    i.polygon([(10.6, 14), (21.6, 13.4), (23.2, 18), (21, 24), (20, 29), (13.2, 29), (12, 24), (9.4, 20)], dim)
    i.polygon([(10.6, 14), (20.4, 13.4), (21.8, 17.8), (19.6, 23.6), (18.8, 28), (13.2, 28.4), (12, 24), (9.4, 20)], mid)
    i.polygon([(11.4, 14.8), (16.4, 14), (16.6, 19), (14.6, 24), (13.6, 24), (10.8, 19.6)], light)
    i.polygon([(13, 27.4), (14.6, 29.8), (16, 27.8), (17.6, 30.2), (20, 27.4), (20, 29.6), (13.4, 30)], (120, 112, 104))
    i.line([(17.6, 18), (16.4, 21), (17.8, 24)], (96, 92, 86), 0.45)
    i.done("KhruschHand")


def lamp():
    """A round glass in a ring, white: the board gives it its colour. And its light."""
    n = 64
    big, mid = n * 4, n * 2
    image = Image.new("RGBA", (big, big))
    d = ImageDraw.Draw(image)

    def disc(r, colour, dx=0, dy=0):
        d.ellipse([mid - r + dx, mid - r + dy, mid + r + dx, mid + r + dy], fill=colour)
    disc(mid - 6, (38, 42, 38, 255))
    disc(mid - 18, (92, 98, 92, 255))
    disc(mid - 30, (30, 33, 30, 255))
    for k in range(40):
        v = 165 + round(80 * k / 39)
        disc((mid - 38) * (1 - 0.8 * k / 39), (v, v, v, 255), -14 * k / 39, -16 * k / 39)
    image.resize((n, n), Image.LANCZOS).save(MEDIA / "ui" / "khrusch_lamp.png")
    glow = Image.new("L", (n, n))
    glow.putdata([round(255 * max(0, 1 - math.hypot(x - n / 2 + 0.5, y - n / 2 + 0.5) / (n / 2)) ** 2) for y in range(n) for x in range(n)])
    white = Image.new("RGBA", (n, n), (255, 255, 255, 0))
    white.putalpha(glow)
    white.save(MEDIA / "ui" / "khrusch_glow.png")


if __name__ == "__main__":
    for folder in ("textures", "ui"):
        (MEDIA / folder).mkdir(exist_ok=True)
    belt(), coupling(), relay(), hand(), lamp()
