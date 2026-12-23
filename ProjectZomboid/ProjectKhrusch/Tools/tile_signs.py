"""Words painted on the walls through a stencil: names of crossings, floor letters, flat numbers,
notices.

The letters are strokes of our own, so the build needs no font. A stencil's letters have small breaks
where its bridges were: CUTS. Everything here is drawn flat, on a strip of wall seen straight on (s
along the wall, t up from the floor), and then laid on a W or N wall."""
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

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


# Where a stencil's bridges cross each letter: lines in the same box, cut out of its strokes
_MID = [(2, -1.5), (2, 7.5)]
_STEM = [(1.02, -1.5), (1.02, 7.5)]
CUTS = {
    "0": [_MID], "2": [[(2.8, 4.1), (5, 3.7)], [(-1, 0.98), (2.2, 0.98)]], "3": [_MID],
    "4": [[(2.25, 0.9), (2.25, 2.7)], [(2.15, 7), (2.15, 4.2)]], "5": [[(-1, 5.0), (1.4, 5.0)], [(2, -1), (2, 1.3)]],
    "6": [_MID], "7": [[(2.4, 5.0), (5, 5.0)]], "8": [_MID], "9": [_MID],
    "A": [[(2, 4.6), (2, 7.5)], [(2, 1.2), (2, 3)]], "B": [_STEM], "C": [_MID], "D": [_STEM], "E": [_STEM],
    "F": [_STEM], "G": [_MID], "H": [_MID], "J": [[(1.8, -1), (1.8, 1.2)]], "K": [[(0.95, -1), (0.95, 7)]],
    "L": [_STEM], "M": [[(0.95, 2.6), (0.95, 7)], [(3.05, 2.6), (3.05, 7)]],
    "N": [[(0.95, 2.6), (0.95, 7)], [(3.05, -1), (3.05, 3.4)]], "O": [_MID], "P": [_STEM], "Q": [_MID],
    "R": [_STEM], "S": [_MID], "T": [[(-1, 5.0), (5, 5.0)]], "U": [_MID], "V": [_MID],
    "W": [[(0.9, -1), (0.9, 1.7)], [(3.1, -1), (3.1, 1.7)]], "X": [[(-1, 3), (5, 3)]],
    "Y": [[(-1, 2.55), (5, 2.55)]], "Z": [[(2.2, 5.02), (5, 5.02)], [(-1, 0.98), (1.8, 0.98)]],
    "Б": [_STEM], "Г": [_STEM], "Д": [[(-1, 0.95), (5, 0.95)]],
    "Ж": [[(1.2, -1), (1.2, 7)], [(2.8, -1), (2.8, 7)]], "З": [_MID],
    "И": [[(0.95, -1), (0.95, 3.4)], [(3.05, 2.6), (3.05, 7)]],
    "Й": [[(0.95, -1), (0.95, 3.4)], [(3.05, 2.6), (3.05, 6.6)]], "Л": [[(3.0, 4.5), (3.0, 7)]],
    "П": [[(1.02, 4.5), (1.02, 7)], [(2.98, 4.5), (2.98, 7)]], "У": [[(0.6, 1.5), (2.6, 3.9)]],
    "Ф": [[(1.15, 0.5), (1.15, 5.9)], [(2.85, 0.5), (2.85, 5.9)]], "Ц": [[(1.0, -0.8), (1.0, 1)], [(2.65, -0.8), (2.65, 1)]],
    "Ч": [[(3.0, 1.8), (3.0, 3.8)]], "Ш": [[(1, -1), (1, 1)], [(3, -1), (3, 1)]],
    "Щ": [[(0.95, -0.8), (0.95, 1)], [(2.85, -0.8), (2.85, 1)]], "Ы": [[(0.95, -1), (0.95, 4)]],
    "Ь": [[(1.02, -1), (1.02, 4.2)]], "Э": [_MID], "Ю": [[(0.85, 2), (0.85, 4)], [(2.75, -1), (2.75, 7)]],
    "Я": [[(2.98, 1.8), (2.98, 7)]],
}
for _cyrillic, _latin in zip("АВЕКМНОРСТХ", "ABEKMHOPCTX"):
    CUTS[_cyrillic] = CUTS[_latin]
TAILS = {"Д": -1.0, "Ц": -1.0, "Щ": -1.0, "Q": -0.7, ",": -1.4}        # letters that hang below the line


def _outline(points, width):
    """The polygons of a stroke with sharp corners and square ends."""
    pts = [np.array(q, np.float64) for q in points]
    closed = np.allclose(pts[0], pts[-1]) and len(pts) > 2
    r = width / 2
    out = []
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        d = (b - a) / np.linalg.norm(b - a)
        nrm = np.array((-d[1], d[0])) * r
        a = a if closed or i else a - d * r
        b = b if closed or i < len(pts) - 2 else b + d * r
        out.append([a + nrm, b + nrm, b - nrm, a - nrm])
    corners = [(pts[-2], pts[0], pts[1])] if closed else []
    corners += list(zip(pts, pts[1:], pts[2:]))
    for a, v, b in corners:
        d1, d2 = (v - a) / np.linalg.norm(v - a), (b - v) / np.linalg.norm(b - v)
        turn = d1[0] * d2[1] - d1[1] * d2[0]
        if abs(turn) < 1e-6:
            continue
        side = -np.sign(turn) * r                       # the outer side of the corner
        n1, n2 = np.array((-d1[1], d1[0])) * side, np.array((-d2[1], d2[0])) * side
        tip = (n1 + n2) / (1 + np.dot(d1, d2)) if np.dot(d1, d2) > -0.6 else (n1 + n2) / 2
        out.append([v, v + n1, v + tip, v + n2])
    return out


class Strip:
    """A strip of wall some squares long, to paint on through stencils."""

    def __init__(self, squares=1):
        self.w = squares * SPAN
        self.img = Image.new("L", (self.w * SS, TALL * SS), 0)

    def _px(self, points):
        return [(s * SS, (TALL - t) * SS) for s, t in points]

    def shape(self, strokes, width, cuts=(), gap=0.0, low=None, high=None):
        """Strokes (lists of points in s, t), minus the bridges, minus what is below low or above
        high."""
        layer = Image.new("L", self.img.size, 0)
        d = ImageDraw.Draw(layer)
        for points in strokes:
            for polygon in _outline(points, width):
                d.polygon(self._px(polygon), fill=255)
        for points in cuts:
            for a, b in zip(points, points[1:]):
                d.line(self._px((a, b)), fill=0, width=max(1, round(gap * SS)))
        if low is not None:
            d.rectangle([0, (TALL - low) * SS, self.w * SS, TALL * SS], fill=0)
        if high is not None:
            d.rectangle([0, 0, self.w * SS, (TALL - high) * SS], fill=0)
        self.img = ImageChops.lighter(self.img, layer)

    def text(self, text, centre, t0, height, width, gap, stroke, fit=False):
        """Letters `height` tall and `width` wide in all, standing on t0, centred on s = centre.
        fit: squeeze a letter that hangs below the line into the height."""
        s = centre - (len(text) * width + (len(text) - 1) * gap) / 2
        kx, bridge = (width - stroke) / 4, max(1.15, 0.42 * stroke)
        top = t0 + height
        if fit:
            t0 -= TAILS.get(text, 0) * (height - stroke) / (6 - TAILS.get(text, 0))
        ky = (top - t0 - stroke) / 6
        for ch in text:
            def at(q, s=s):
                return s + stroke / 2 + q[0] * kx, t0 + stroke / 2 + q[1] * ky
            self.shape([[at(q) for q in points] for points in GLYPHS[ch]], stroke,
                       [[at(q) for q in points] for points in CUTS.get(ch, ())], bridge,
                       t0 + TAILS.get(ch, 0) * ky, None if ch == "Й" else top)
            s += width + gap


def brushed(strip, name, strength=0.94):
    """The paint that came through, as an (TALL, w) mask from 0 to 1, t down: crisp edges, thin in
    places, worn off here and there."""
    rng = seeded(name)
    w = strip.w
    mask = np.asarray(strip.img.resize((w, TALL), Image.BOX)).astype(np.float32) / 255
    worn = 0.90 + 0.12 * noise(rng, 9, 9, (TALL, w)) - 0.34 * smooth(
        noise(rng, 1.3, 1.3, (TALL, w)) + 0.35 * noise(rng, 7, 7, (TALL, w)), 0.55, 1.15)
    streaks = 1 - 0.20 * smooth(noise(rng, 60, 1.3, (TALL, w)), 0.3, 1.1)
    # A little paint got under the edges of the stencil
    haze = Image.fromarray((mask * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(1.6))
    mask = np.maximum(mask, np.asarray(haze).astype(np.float32) / 255 * 0.16)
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
MIDDLE = "HVS", 374              # the crossing in the middle of the map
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
    """The letters of the k-th row of crossings south of the middle one: HVR, HVS, HVT..."""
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


CODE_T, CODE_H, CODE_GAP = 90, 28, 6            # a crossing's name: letters over numbers


def _code(text, t0):
    return 1, lambda p: p.text(text, 32, t0, CODE_H, 17, 3.2, 4.9)


def _floor(letter):
    """The floor's letter, as tall as both lines of the name to its left."""
    return 1, lambda p: p.text(letter, 24, CODE_T, 2 * CODE_H + CODE_GAP, 34, 0, 9.4, fit=True)


def _notice(lines, top=121):
    def paint(p):
        longest = max(len(line) for line in lines)
        w = min(10.5, (118 + 2.4) / longest - 2.4)
        for i, line in enumerate(lines):
            p.text(line, 64, top - 19 * i, 14.5, w, 2.4, 2.9)
    return 2, paint


def _arrow(left):
    def paint(p):
        a, b = (10, 54) if left else (54, 10)
        k = 10 if left else -10
        p.shape([[(b, 138), (a + 1.5 * k, 138)]], 4.6)
        p.shape([[(a + k, 148), (a, 138), (a + k, 128)]], 4.6, [[(a - k, 138), (a + 2 * k, 138)]], 1.9)
    return 1, paint


def signs():
    """{name: (squares, painter)} in tile order."""
    out = {}
    for k in REACH:
        out[f"row {row_name(k)}"] = _code(row_name(k), CODE_T + CODE_H + CODE_GAP)
        out[f"column {column_name(k)}"] = _code(column_name(k), CODE_T)
    for ch in FLOORS:
        out[f"floor {ch}"] = _floor(ch)
        out[f"flat on {ch}"] = 1, lambda p, ch=ch: p.text(ch, 51, 118, 19, 12, 0, 3.4)
    for n in FLATS:
        out[f"flat {n}"] = 1, lambda p, n=n: p.text(f"{n:02d}", 25.5, 118, 19, 12, 2.8, 3.4)
    for side in ("left", "right"):
        out[f"arrow {side}"] = _arrow(side == "left")
    for name, lines in NOTICES.items():
        out[name] = _notice(lines, 150) if name == "mail" else _notice(lines)      # over the boxes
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
