"""Civil defense posters, a plan of the block and a duty roster.

Paper on walls, drawn flat like the signs (tile_signs.py: s along the wall, t up from the floor), but in
colour, and laid on a W or N wall."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import tile_signs as T
import tilepack
from tile_base import WALL_FACES, WALL_PLANES, noise, seeded, smooth

SS = 8
PAPER, INK, RED = (214, 203, 172), (38, 36, 34), (164, 42, 34)
BLUE, GREEN, OCHRE, WHITE = (44, 74, 104), (58, 88, 70), (196, 150, 66), (232, 226, 206)


class Sheet:
    """A strip of wall some squares long with a sheet of paper on it. Drawing is in the paper's own
    coordinates: x to the right, y up from its lower left corner, in pixels of the wall."""

    def __init__(self, squares, w, h, t=88, paper=PAPER):
        self.strip = squares * T.SPAN
        self.w, self.h, self.s0, self.t0 = w, h, (self.strip - w) / 2, t
        self.img = Image.new("RGBA", (self.strip * SS, T.TALL * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)
        self.box(0, 0, w, h, paper)

    def px(self, points):
        return [((self.s0 + x) * SS, (T.TALL - self.t0 - y) * SS) for x, y in points]

    def poly(self, points, fill):
        self.d.polygon(self.px(points), fill=fill)

    def box(self, x, y, w, h, fill):
        self.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], fill)

    def disc(self, x, y, r, fill, squash=1.0):
        (x0, y0), (x1, y1) = self.px([(x - r, y + r * squash), (x + r, y - r * squash)])
        self.d.ellipse([x0, y0, x1, y1], fill=fill)

    def line(self, points, fill, width):
        self.d.line(self.px(points), fill=fill, width=max(1, round(width * SS)), joint="curve")

    def arc(self, x, y, r, a, b, fill, width):
        """a, b: degrees, counted against the clock from the right"""
        self.line([(x + r * np.cos(q), y + r * np.sin(q)) for q in np.radians(np.linspace(a, b, 24))],
                  fill, width)

    def text(self, text, x, y, height, fill=INK, width=None, most=None, align="centre"):
        """Letters as on the walls, without a stencil's breaks. (x, y): the bottom line at `align`"""
        w = width or 0.62 * height
        gap, stroke = 0.2 * height, 0.19 * height
        wide, most = T.text_width(text, w, gap), most or self.w - 5
        if wide > most:
            w, gap = w * most / wide, gap * most / wide
            stroke, wide = min(stroke, 0.3 * w), most
        x -= {"left": 0, "centre": 0.5, "right": 1}[align] * wide
        for ch in text:
            cw = w * T.WIDTHS.get(ch, 1)
            for points in T.GLYPHS[ch]:
                self.line([(x + stroke / 2 + px * (cw - stroke) / 4, y + stroke / 2 + py * (height - stroke) / 6)
                           for px, py in points], fill, stroke)
            x += cw + gap

    def aged(self, name, wear=1.0):
        """The finished strip, (TALL, strip, 4): yellowed, creased, with a shadow and torn edges."""
        rng = seeded(f"poster/{name}")
        a = np.asarray(self.img.resize((self.strip, T.TALL), Image.LANCZOS)).astype(np.float32)
        shape = a.shape[:2]
        solid = a[..., 3] / 255
        a[..., :3] *= (1 + 0.05 * noise(rng, 9, 9, shape) + 0.03 * noise(rng, 1.2, 1.2, shape))[..., None]
        fold = np.exp(-((np.arange(T.TALL) - (T.TALL - self.t0 - self.h / 2)) / 0.8) ** 2)[:, None]
        a[..., :3] *= (1 - 0.10 * fold)[..., None]
        t, s = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32)
        x, y = s - self.s0, T.TALL - self.t0 - t                    # y: up from the paper's lower edge
        edge = np.minimum(np.minimum(x, self.w - x), np.minimum(y, self.h - y))
        a[..., :3] *= (1 - 0.16 * smooth(5 - edge, 0, 5))[..., None]
        corner = np.minimum(x, self.w - x) + np.minimum(y, self.h - y)
        torn = (corner < 3.2 + 5 * wear * noise(rng, 6, 6, shape)) & (corner < 9)
        solid = np.where(torn, 0, solid)
        shadow = np.asarray(Image.fromarray((np.roll(solid, (2, 1), (0, 1)) * 255).astype(np.uint8), "L").filter(
            ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255 * 0.42
        out = np.zeros_like(a)
        total = solid + shadow * (1 - solid)
        out[..., :3] = a[..., :3] * (solid / np.maximum(total, 1e-6))[..., None]
        out[..., 3] = total * 255
        return np.clip(out, 0, 255)


def on_wall(flat, facing, square=0):
    """Lay one square of a flat colour picture (t down) on a W or N wall. -> a tile's picture"""
    ox, oy = WALL_FACES[facing]
    slope = WALL_PLANES[facing][1][1]
    k = 4
    img = Image.fromarray(flat[:, square * T.SPAN:(square + 1) * T.SPAN].astype(np.uint8), "RGBA")
    size = tilepack.FRAME_W * k, tilepack.FRAME_H * k
    out = img.resize((T.SPAN * k, T.TALL * k), Image.BILINEAR).transform(
        size, Image.AFFINE, (1, 0, -ox * k, -slope, 1, (T.TALL - oy + slope * ox) * k), Image.BILINEAR)
    a = np.asarray(out.resize((tilepack.FRAME_W, tilepack.FRAME_H), Image.BOX)).astype(np.float32).copy()
    a[..., :3] *= 0.80 if facing == "W" else 0.90                   # the light on vanilla's walls
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


# ---------------------------------------------------------------------------------------
# Posters, one square wide
# ---------------------------------------------------------------------------------------
def gas_mask():
    p = Sheet(1, 46, 64)
    p.box(0, 52, 46, 12, RED)
    p.text("ПРОТИВОГАЗ", 23, 55, 6.6, WHITE)
    p.disc(23, 33, 13, GREEN, 1.12)                                 # the face
    p.poly([(12, 28), (34, 28), (29, 17), (17, 17)], GREEN)
    p.disc(23, 34, 13, (70, 102, 82), 1.0)
    for x in (17, 29):
        p.disc(x, 35, 5.2, INK)
        p.disc(x, 35, 3.9, (150, 172, 168))
        p.disc(x - 1.3, 36.4, 1.1, WHITE)
    p.disc(23, 24, 4.6, INK)
    for k in range(5):                                              # the hose
        p.disc(23 + 0.9 * k * (k > 1), 20 - 2.4 * k, 3.2, (54, 60, 56) if k % 2 else (82, 90, 84))
    p.text("НОСИ С СОБОЙ", 23, 3.4, 4.6)
    return p


def shelter():
    p = Sheet(1, 46, 64, paper=BLUE)
    p.text("УБЕЖИЩЕ", 23, 54, 6.8, WHITE)
    for k in range(5):                                              # steps down to a door
        p.box(6 + 5.4 * k, 6, 5.5, 26 - 4.6 * k, WHITE)
    p.box(33, 6, 9, 17, (24, 42, 62))
    p.line([(33, 6), (33, 23), (42, 23), (42, 6)], WHITE, 1.4)
    for x, y in ((9, 33), (20, 24)):                                # people on them
        p.disc(x, y + 9.6, 2.2, OCHRE)
        p.line([(x, y + 7), (x + 0.6, y + 3)], OCHRE, 2.8)
        p.line([(x + 0.6, y + 3), (x - 1.6, y)], OCHRE, 1.5)
        p.line([(x + 0.6, y + 3), (x + 2.8, y - 1)], OCHRE, 1.5)
    return p


POSTERS = {"poster gas mask": gas_mask, "poster shelter": shelter}


# ---------------------------------------------------------------------------------------
# Two squares wide: the plan of the block, and whose turn it is to wash the stairs
# ---------------------------------------------------------------------------------------
def block_plan():
    """The real one: where the police are, the factory and the farms."""
    p = Sheet(2, 112, 84, t=80)
    p.line([(1, 1), (111, 1), (111, 83), (1, 83), (1, 1)], INK, 1)
    p.text("СХЕМА", 93, 71, 7, most=30)
    p.text("МАССИВА", 93, 61, 7, most=30)
    import khrusch_block                                            # it needs this module's tiles itself
    plan = khrusch_block.standard()
    x0, y0, last = 5, 7, plan.courts
    step = 70 / last
    thin = min(1.2, 0.3 * step)
    for k in range(last + 1):
        p.line([(x0 + step * k, y0), (x0 + step * k, y0 + step * last)], BLUE, thin)
        p.line([(x0, y0 + step * k), (x0 + step * last, y0 + step * k)], BLUE, thin)
    for courts, colour in ((plan.factories, INK), (plan.farms, GREEN)):
        for i, j in courts:
            p.box(x0 + step * i, y0 + step * (last - 1 - j), step, step, colour)
    for place, (i, j, *vertical), _ in plan.listing:
        if place == "police":
            i, j = (i, j + 0.5) if vertical[0] else (i + 0.5, j)
            p.disc(x0 + step * i, y0 + step * (last - j), 2.3, RED)
    for k in range(4):
        p.box(80, 46 - 9 * k, 5, 5, (RED, INK, GREEN, BLUE)[k])
        p.line([(88, 48.5 - 9 * k), (107 - 4 * (k % 2), 48.5 - 9 * k)], INK, 1.1)
    p.line([(80, 11), (107, 11)], INK, 0.8)
    p.line([(80, 7), (99, 7)], INK, 0.8)
    return p


def roster():
    """Flats down the side, weeks along the top, a tick for every time somebody did it. The last weeks are
    empty."""
    p = Sheet(2, 112, 84, t=80)
    p.box(0, 68, 112, 16, GREEN)
    p.text("ГРАФИК ДЕЖУРСТВ", 56, 71.5, 8.4, WHITE)
    rng, weeks = seeded("roster"), 11
    for y in range(8):
        p.line([(6, 5 + 8 * y), (106, 5 + 8 * y)], INK, 0.7)
    for x in range(weeks + 1):
        p.line([(24 + 82 / weeks * x, 5), (24 + 82 / weeks * x, 61)], INK, 0.7)
    p.line([(6, 5), (6, 61)], INK, 0.7)
    for k in range(7):
        y = 53 - 8 * k
        p.text(f"{2 * k + 1:02d}", 15, y + 1.7, 5, INK)
        for x in range(weeks - 3):
            if (x + k) % 7 in (0, 3) or rng.random() < 0.12:
                a, b = 24 + 82 / weeks * x + 1.4, y + 2.4 + rng.random()
                p.line([(a, b + 1.2), (a + 1.6, b - 0.8), (a + 4.6, b + 3.2)], BLUE, 1.1)
    return p


BOARDS = {"plan of the block": block_plan, "roster": roster}
SHEETS = {**POSTERS, **BOARDS}


def index():
    """{name: (first tile, squares)}, W and N for each square."""
    out, at = {}, 0
    for name in SHEETS:
        squares = 2 if name in BOARDS else 1
        out[name] = at, squares
        at += 2 * squares
    return out
