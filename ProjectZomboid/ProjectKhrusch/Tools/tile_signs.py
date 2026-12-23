"""Words painted on the walls with a brush: names of crossings, floor letters, flat numbers, notices.

The letters are strokes of our own, so the build needs no font. Everything here is drawn flat, on a
strip of wall seen straight on (s along the wall, t up from the floor), and then laid on a W or N
wall."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import tilepack as T
from tile_base import WALL_FACES, WALL_PLANES, noise, seeded, smooth

PAINT = (224, 223, 210)
SPAN, TALL = 64, 200                    # one square of wall
SS = 4

# Strokes in a box 4 wide and 6 high
_O = [(1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5), (4, 1), (3, 0), (1, 0)]
_BOWL = [(0, 3.4), (3, 3.4), (4, 2.6), (4, 0.9), (3, 0), (0, 0)]
_P = [(0, 0), (0, 6), (3, 6), (4, 5.2), (4, 3.6), (3, 2.7), (0, 2.7)]
GLYPHS = {
    "0": [_O],
    "1": [[(0.7, 4.8), (2.2, 6), (2.2, 0)]],
    "2": [[(0, 5), (1, 6), (3, 6), (4, 5), (4, 3.9), (0, 0), (4, 0)]],
    "3": [[(0, 5.1), (1, 6), (3, 6), (3.8, 5.2), (3.8, 4), (3, 3.2), (1.6, 3.2)],
          [(3, 3.2), (4, 2.4), (4, 0.9), (3, 0), (1, 0), (0, 0.9)]],
    "4": [[(3, 0), (3, 6), (0, 1.8), (4, 1.8)]],
    "5": [[(3.8, 6), (0.4, 6), (0.2, 3.3), (2.9, 3.6), (4, 2.7), (4, 1), (3, 0), (1, 0), (0, 0.8)]],
    "6": [[(3.7, 5.3), (2.9, 6), (1.1, 6), (0, 5), (0, 1), (1, 0), (3, 0), (4, 1), (4, 2.5), (3, 3.4),
           (0.2, 3.2)]],
    "7": [[(0, 6), (4, 6), (1.4, 0)]],
    "8": [[(1, 3.2), (0.2, 4), (0.2, 5.2), (1, 6), (3, 6), (3.8, 5.2), (3.8, 4), (3, 3.2), (1, 3.2),
           (0, 2.3), (0, 0.9), (1, 0), (3, 0), (4, 0.9), (4, 2.3), (3, 3.2)]],
    "9": [[(0.3, 0.7), (1.1, 0), (2.9, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 3.5), (1, 2.6),
           (3.8, 2.8)]],
    # Latin, for the names of crossings
    "A": [[(0, 0), (1.7, 6), (2.3, 6), (4, 0)], [(0.7, 2.1), (3.3, 2.1)]],
    "B": [[(0, 3.4), (0, 6), (2.8, 6), (3.6, 5.3), (3.6, 4.1), (2.8, 3.4)], _BOWL + [(0, 3.4)]],
    "C": [[(4, 4.9), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0), (3, 0), (4, 1.1)]],
    "D": [[(0, 0), (0, 6), (2.6, 6), (4, 4.7), (4, 1.3), (2.6, 0), (0, 0)]],
    "E": [[(3.7, 6), (0, 6), (0, 0), (3.7, 0)], [(0, 3.1), (3, 3.1)]],
    "F": [[(3.7, 6), (0, 6), (0, 0)], [(0, 3.1), (3, 3.1)]],
    "G": [[(4, 4.9), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0), (3, 0), (4, 1), (4, 2.8), (2.4, 2.8)]],
    "H": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3.1), (4, 3.1)]],
    "I": [[(2, 0), (2, 6)]],
    "J": [[(3.6, 6), (3.6, 1), (2.6, 0), (1, 0), (0, 1)]],
    "K": [[(0, 0), (0, 6)], [(3.8, 6), (0.1, 2.9), (4, 0)]],
    "L": [[(0, 6), (0, 0), (3.7, 0)]],
    "M": [[(0, 0), (0, 6), (2, 2.4), (4, 6), (4, 0)]],
    "N": [[(0, 0), (0, 6), (4, 0), (4, 6)]],
    "O": [_O],
    "P": [_P],
    "Q": [_O, [(2.4, 1.6), (4.3, -0.4)]],
    "R": [_P, [(1.8, 2.7), (4, 0)]],
    "S": [[(3.8, 5.1), (3, 6), (1, 6), (0, 5.1), (0, 4), (1, 3.3), (3, 2.8), (4, 2.1), (4, 0.9), (3, 0),
           (1, 0), (0, 0.9)]],
    "T": [[(0, 6), (4, 6)], [(2, 6), (2, 0)]],
    "U": [[(0, 6), (0, 1), (1, 0), (3, 0), (4, 1), (4, 6)]],
    "V": [[(0, 6), (2, 0), (4, 6)]],
    "W": [[(0, 6), (0.9, 0), (2, 4.4), (3.1, 0), (4, 6)]],
    "X": [[(0, 0), (4, 6)], [(0, 6), (4, 0)]],
    "Y": [[(0, 6), (2, 2.9), (4, 6)], [(2, 2.9), (2, 0)]],
    "Z": [[(0, 6), (4, 6), (0, 0), (4, 0)]],
    # Cyrillic, for floors and notices
    "Б": [[(3.7, 6), (0, 6), (0, 0)], _BOWL],
    "Г": [[(0, 0), (0, 6), (3.7, 6)]],
    "Д": [[(-0.2, -1), (-0.2, 0), (4.2, 0), (4.2, -1)], [(0.5, 0), (1.3, 6), (3.5, 6), (3.5, 0)]],
    "Ж": [[(2, 0), (2, 6)], [(-0.3, 6), (1.9, 3.1), (-0.4, 0)], [(4.3, 6), (2.1, 3.1), (4.4, 0)]],
    "З": [[(0, 5.1), (1, 6), (3, 6), (3.8, 5.2), (3.8, 4), (3, 3.2), (1.6, 3.2)],
          [(3, 3.2), (4, 2.4), (4, 0.9), (3, 0), (1, 0), (0, 0.9)]],
    "И": [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    "Й": [[(0, 6), (0, 0), (4, 6), (4, 0)], [(1.2, 7.4), (2, 7), (2.8, 7.4)]],
    "Л": [[(0, 0), (0.7, 0.5), (1.3, 6), (4, 6), (4, 0)]],
    "П": [[(0, 0), (0, 6), (4, 6), (4, 0)]],
    "У": [[(0, 6), (2.2, 2.4)], [(4, 6), (1.7, 0.6), (0.9, 0), (0.2, 0)]],
    "Ф": [[(2, -0.2), (2, 6.2)], [(1, 1.4), (0, 2.2), (0, 4.2), (1, 5), (3, 5), (4, 4.2), (4, 2.2),
                                   (3, 1.4), (1, 1.4)]],
    "Ц": [[(0, 6), (0, 0), (4.4, 0), (4.4, -1)], [(3.6, 0), (3.6, 6)]],
    "Ч": [[(0, 6), (0, 3.7), (0.9, 2.8), (4, 2.8)], [(4, 6), (4, 0)]],
    "Ш": [[(0, 6), (0, 0), (4, 0), (4, 6)], [(2, 0), (2, 6)]],
    "Щ": [[(0, 6), (0, 0), (4.5, 0), (4.5, -1)], [(1.9, 0), (1.9, 6)], [(3.8, 0), (3.8, 6)]],
    "Ы": [[(0, 6), (0, 0), (1.8, 0), (2.5, 0.8), (2.5, 2.6), (1.8, 3.4), (0, 3.4)], [(4, 0), (4, 6)]],
    "Ь": [[(0, 6), (0, 0)], _BOWL],
    "Э": [[(0, 5), (1, 6), (3, 6), (4, 5), (4, 1), (3, 0), (1, 0), (0, 1)], [(4, 3.1), (1.5, 3.1)]],
    "Ю": [[(0, 0), (0, 6)], [(0, 3.1), (1.5, 3.1)],
          [(2.2, 0), (1.5, 0.9), (1.5, 5.1), (2.2, 6), (3.3, 6), (4, 5.1), (4, 0.9), (3.3, 0), (2.2, 0)]],
    "Я": [[(4, 0), (4, 6), (1, 6), (0, 5.2), (0, 3.6), (1, 2.7), (4, 2.7)], [(2, 2.7), (0, 0)]],
    "!": [[(2, 6), (2, 1.9)], [(2, 0.1), (2, 0)]],
    ",": [[(1.6, 0.4), (1.1, -1)]],
    "-": [[(0.6, 3), (3.4, 3)]],
    " ": [],
}
for _cyrillic, _latin in zip("АВЕКМНОРСТХ", "ABEKMHOPCTX"):
    GLYPHS[_cyrillic] = GLYPHS[_latin]


class Strip:
    """A strip of wall some squares long, to paint on."""

    def __init__(self, squares=1):
        self.w = squares * SPAN
        self.img = Image.new("L", (self.w * SS, TALL * SS), 0)
        self.draw = ImageDraw.Draw(self.img)

    def line(self, points, width):
        px = [(s * SS, (TALL - t) * SS) for s, t in points]
        self.draw.line(px, fill=255, width=round(width * SS), joint="curve")
        r = width * SS / 2
        for x, y in px:
            self.draw.ellipse((x - r, y - r, x + r, y + r), fill=255)

    def text(self, text, centre, t0, height, width, gap, stroke):
        """Letters `height` tall and `width` wide standing on t0, centred on s = centre."""
        s = centre - (len(text) * width + (len(text) - 1) * gap) / 2
        for ch in text:
            for points in GLYPHS[ch]:
                self.line([(s + x * width / 4, t0 + y * height / 6) for x, y in points], stroke)
            s += width + gap

    def ring(self, centre, t, r, stroke):
        a = np.linspace(0, 2 * np.pi, 41)
        self.line([(centre + r * np.cos(v), t + r * np.sin(v)) for v in a], stroke)


def brushed(strip, name, strength=0.92):
    """What the brush left, as an (TALL, w) mask from 0 to 1, t down: worn, thin in places, with a few
    runs of paint below the letters."""
    rng = seeded(name)
    w = strip.w
    mask = np.asarray(strip.img.resize((w, TALL), Image.BOX)).astype(np.float32) / 255
    ys, xs = np.nonzero(mask > 0.8)
    runs = Image.new("L", (w * SS, TALL * SS), 0)
    d = ImageDraw.Draw(runs)
    for i in rng.choice(len(ys), size=min(len(ys) // 260 + 1, 9), replace=False) if len(ys) else ():
        x, y, length = xs[i] + 0.5, ys[i], rng.uniform(5, 20)
        d.line([(x * SS, y * SS), (x * SS, (y + length) * SS)], fill=int(rng.uniform(70, 150)),
               width=round(rng.uniform(1.0, 1.7) * SS))
    runs = runs.filter(ImageFilter.GaussianBlur(0.4 * SS)).resize((w, TALL), Image.BOX)
    mask = np.maximum(mask, np.asarray(runs).astype(np.float32) / 255 * 0.8)
    worn = 0.86 + 0.14 * noise(rng, 9, 9, (TALL, w)) - 0.20 * smooth(noise(rng, 1.2, 1.2, (TALL, w)), 0.4, 1.0)
    streaks = 1 - 0.22 * smooth(noise(rng, 60, 1.3, (TALL, w)), 0.3, 1.1)
    return np.clip(mask * worn * streaks * strength, 0, 1)


def on_wall(mask, facing, square=0, colour=PAINT):
    """Lay one square of a flat mask (t down) on a W or N wall. -> a tile's picture"""
    ox, oy = WALL_FACES[facing]
    slope = WALL_PLANES[facing][1][1]
    flat = Image.fromarray((mask[:, square * SPAN:(square + 1) * SPAN] * 255).astype(np.uint8), "L")
    # Output pixel (x, y) shows s = x - ox, t = oy + slope * s - y of the wall
    out = flat.resize((SPAN * SS, TALL * SS), Image.BILINEAR).transform(
        (T.FRAME_W * SS, T.FRAME_H * SS), Image.AFFINE,
        (1, 0, -ox * SS, -slope, 1, (TALL - oy + slope * ox) * SS), Image.BILINEAR)
    alpha = out.resize((T.FRAME_W, T.FRAME_H), Image.BOX)
    img = Image.new("RGBA", alpha.size, colour + (0,))
    img.putalpha(alpha)
    return img


# ---------------------------------------------------------------------------------------
# The signs, in the order of khrusch_signs_01. Each takes 2 tiles (W, N) for every square it is
# long, square 0 on the left as you look at the wall.
# ---------------------------------------------------------------------------------------
MIDDLE = "YYY", 555              # the crossing in the middle of the map
REACH = range(-5, 7)             # crossings drawn on either side of it
FLOORS = "АБВГДЕЖЗ"              # from the ground up
FLATS = range(1, 14, 2)          # numbers on the side of a corridor that we see
NOTICES = {                      # name -> lines, two squares wide
    "doors": ("ЗАКРЫВАЙТЕ", "ДВЕРЬ!"),
    "quiet": ("СОБЛЮДАЙТЕ", "ТИШИНУ"),
    "light": ("УХОДЯ,", "ГАСИ СВЕТ"),
    "smoking": ("НЕ КУРИТЬ",),
    "warmth": ("БЕРЕГИТЕ", "ТЕПЛО"),
    "siren": ("ПО СИРЕНЕ", "НЕ ВЫХОДИТЬ"),
    "yard": ("ВЫХОД", "ВО ДВОР"),
    "mail": ("ПОЧТА",),
    "laundry": ("ПРАЧЕЧНАЯ",),
    "rubbish": ("МУСОР",),
    "electrical": ("ЩИТОВАЯ",),
    "storage": ("КЛАДОВЫЕ",),
}


def row_name(k):
    """The letters of the k-th row of crossings south of the middle one: YYX, YYY, YYZ, YZA..."""
    n = 0
    for ch in MIDDLE[0]:
        n = 26 * n + ord(ch) - ord("A")
    n = (n + k) % 26 ** len(MIDDLE[0])
    out = ""
    for _ in MIDDLE[0]:
        n, r = divmod(n, 26)
        out = chr(ord("A") + r) + out
    return out


def column_name(k):
    """The number of the k-th column of crossings east of the middle one."""
    return f"{MIDDLE[1] + k:03d}"


def _code(text, t0):
    return 1, lambda p: p.text(text, 32, t0, 27, 14.5, 4.8, 3.9)


def _floor(letter):
    def paint(p):
        p.ring(32, 121, 25, 3.2)
        p.text(letter, 32, 107.5, 27, 17, 0, 4.4)
    return 1, paint


def _notice(lines, top=122):
    def paint(p):
        longest = max(len(line) for line in lines)
        w = min(9.5, (116 + 2.8) / longest - 2.8)
        for i, line in enumerate(lines):
            p.text(line, 64, top - 19 * i, 13.5, w, 2.8, 2.3)
    return 2, paint


def _arrow(left):
    def paint(p):
        a, b = (10, 54) if left else (54, 10)
        k = 9 if left else -9
        p.line([(b, 138), (a, 138)], 3.6)                       # over the light switch
        p.line([(a + k, 147), (a, 138), (a + k, 129)], 3.6)
    return 1, paint


def signs():
    """{name: (squares, painter)} in tile order."""
    out = {}
    for k in REACH:
        out[f"row {row_name(k)}"] = _code(row_name(k), 124)
        out[f"column {column_name(k)}"] = _code(column_name(k), 90)
    for ch in FLOORS:
        out[f"floor {ch}"] = _floor(ch)
        out[f"flat on {ch}"] = 1, lambda p, ch=ch: p.text(ch, 50, 118, 18, 10.5, 0, 2.7)
    for n in FLATS:
        out[f"flat {n}"] = 1, lambda p, n=n: p.text(f"{n:02d}", 25, 118, 18, 10.5, 4, 2.7)
    for side in ("left", "right"):
        out[f"arrow {side}"] = _arrow(side == "left")
    for name, lines in NOTICES.items():
        out[name] = _notice(lines, 151) if name == "mail" else _notice(lines)      # over the boxes
    return out


def sign_index():
    """{name: (first tile, squares)}"""
    out, at = {}, 0
    for name, (squares, _) in signs().items():
        out[name] = at, squares
        at += 2 * squares
    return out


def sign_props(facing):
    return {"WallOverlay": "", "attached" + facing: ""}
