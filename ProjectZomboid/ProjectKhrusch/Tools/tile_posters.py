"""Civil defense posters, a plan of the block and the board with the day's open staircases.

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


def alarm():
    p = Sheet(1, 46, 64, paper=OCHRE)
    p.poly([(9, 24), (19, 29), (19, 41), (9, 46)], INK)             # a loudspeaker
    p.poly([(19, 31), (25, 31), (25, 39), (19, 39)], INK)
    p.poly([(9, 24), (9, 46), (6.5, 46), (6.5, 24)], RED)
    for r in (9, 14, 19):
        p.arc(24, 35, r, -42, 42, RED, 2.1)
    p.box(0, 53, 46, 11, INK)
    p.text("ТРЕВОГА", 23, 55.4, 6.6, WHITE)
    p.text("ОСТАНЬТЕСЬ", 23, 10.5, 5.2)
    p.text("В КВАРТИРЕ", 23, 3.4, 5.2)
    return p


def shelter():
    p = Sheet(1, 46, 64, paper=BLUE)
    p.text("УБЕЖИЩЕ", 23, 54, 6.8, WHITE)
    for k in range(5):                                              # steps down to a door
        p.box(6 + 5.4 * k, 14, 5.5, 26 - 4.6 * k, WHITE)
    p.box(33, 14, 9, 17, (24, 42, 62))
    p.line([(33, 14), (33, 31), (42, 31), (42, 14)], WHITE, 1.4)
    for x, y in ((9, 41), (20, 32)):                                # people on them
        p.disc(x, y + 9.6, 2.2, OCHRE)
        p.line([(x, y + 7), (x + 0.6, y + 3)], OCHRE, 2.8)
        p.line([(x + 0.6, y + 3), (x - 1.6, y)], OCHRE, 1.5)
        p.line([(x + 0.6, y + 3), (x + 2.8, y - 1)], OCHRE, 1.5)
    p.text("ШТАБ ГО", 23, 4, 5.4, WHITE)
    return p


def shut_door():
    p = Sheet(1, 46, 64, paper=RED)
    p.box(13, 17, 20, 34, INK)
    p.box(15, 17, 16, 32, (120, 116, 104))
    for y in (24, 41):
        p.box(15, y, 16, 2, (92, 88, 78))
    p.arc(23, 34, 4.4, 0, 360, INK, 1.5)
    p.line([(18.6, 34), (27.4, 34)], INK, 1.2)
    p.line([(23, 29.6), (23, 38.4)], INK, 1.2)
    p.text("ЗАКРОЙ", 23, 55, 6.4, WHITE)
    p.text("ДВЕРЬ", 23, 5, 8, WHITE)
    return p


def check_floor():
    """The letter on the wall is the only thing one can go by on the stairs."""
    p = Sheet(1, 46, 64)
    for k in range(6):
        p.box(4 + 4.6 * k, 15, 4.7, 5 + 4.3 * k, BLUE)
    p.box(27, 31, 14, 17, BLUE)
    p.text("Б", 34, 34, 11, WHITE)
    p.arc(12, 40, 6.5, 35, 145, INK, 1.4)                           # an eye that looks at it
    p.arc(12, 47.6, 6.5, 215, 325, INK, 1.4)
    p.disc(13.4, 43.6, 2.2, INK)
    p.box(0, 53, 46, 11, BLUE)
    p.text("СВЕРЬ ЭТАЖ", 23, 55.6, 6.2, WHITE)
    p.text("ПО БУКВЕ НА СТЕНЕ", 23, 4, 4.6)
    return p


def silence():
    p = Sheet(1, 46, 64, paper=(188, 186, 170))
    p.disc(23, 35, 13, (206, 176, 146), 1.15)
    p.poly([(9, 44), (37, 44), (35, 51), (23, 53), (11, 51)], RED)  # a kerchief
    for x in (17.5, 28.5):
        p.disc(x, 38, 2.5, WHITE)
        p.disc(x + 0.4, 38, 1.3, INK)
        p.line([(x - 3, 41.6), (x + 3, 42.4)], INK, 1.1)
    p.line([(19, 28), (27, 28)], (128, 44, 40), 1.8)
    p.line([(23.4, 20), (23, 33)], (182, 146, 116), 3.6)            # a finger on the lips
    p.poly([(17, 12), (31, 12), (29, 21), (19, 21)], (182, 146, 116))
    p.text("НЕ ОТЗЫВАЙСЯ", 23, 56, 5.4, INK)
    p.text("ЭТО НЕ СОСЕДИ", 23, 4, 5, RED)
    return p


POSTERS = {"poster gas mask": gas_mask, "poster alarm": alarm, "poster shelter": shelter,
           "poster door": shut_door, "poster floor": check_floor, "poster silence": silence}


# ---------------------------------------------------------------------------------------
# Two squares wide: the plan of the block, and the board with the staircases that are open today
# ---------------------------------------------------------------------------------------
def block_plan():
    """The real one: where the headquarters are, the factory and the farms."""
    p = Sheet(2, 112, 84, t=80)
    p.line([(1, 1), (111, 1), (111, 83), (1, 83), (1, 1)], INK, 1)
    p.text("СХЕМА", 93, 71, 7, most=30)
    p.text("МАССИВА", 93, 61, 7, most=30)
    import khrusch_block                                            # it needs this module's tiles itself
    plan = khrusch_block.standard()
    x0, y0, last = 5, 7, plan.courts
    step = 70 / last
    for k in range(last + 1):
        p.line([(x0 + step * k, y0), (x0 + step * k, y0 + step * last)], BLUE, 1.2)
        p.line([(x0, y0 + step * k), (x0 + step * last, y0 + step * k)], BLUE, 1.2)
    for courts, colour in ((plan.factories, INK), (plan.farms, GREEN)):
        for i, j in courts:
            p.box(x0 + step * i, y0 + step * (last - 1 - j), step, step, colour)
    for place, (i, j, *vertical), _ in plan.listing:
        if place == "defense":                                      # the headquarters
            i, j = (i, j + 0.5) if vertical[0] else (i + 0.5, j)
            p.disc(x0 + step * i, y0 + step * (last - j), 3.4, RED)
            p.disc(x0 + step * i, y0 + step * (last - j), 1.5, WHITE)
    for k in range(4):
        p.box(80, 46 - 9 * k, 5, 5, (RED, INK, GREEN, BLUE)[k])
        p.line([(88, 48.5 - 9 * k), (107 - 4 * (k % 2), 48.5 - 9 * k)], INK, 1.1)
    p.line([(80, 11), (107, 11)], INK, 0.8)
    p.line([(80, 7), (99, 7)], INK, 0.8)
    return p


def exits():
    p = Sheet(2, 112, 84, t=80, paper=(48, 60, 56))
    p.line([(1.5, 1.5), (110.5, 1.5), (110.5, 82.5), (1.5, 82.5), (1.5, 1.5)], (122, 100, 70), 3)
    p.text("ГРАФИК ВЫХОДОВ", 56, 70, 8, WHITE)
    rng = seeded("exits")
    for j in range(5):
        y = 56 - 11 * j
        p.line([(6, y + 9), (106, y + 9)], (120, 132, 124), 0.6)
        for i in range(3):
            x = 9 + 33 * i
            p.disc(x + 1.5, y + 3.4, 2, (108, 178, 104) if rng.random() < 0.25 else (150, 60, 50))
            p.text("ХРУЦШЩ"[int(rng.integers(6))] + f"-{int(rng.integers(366, 384))}", x + 6, y, 5.6, WHITE,
                   align="left", most=22)
    p.line([(6, 12), (106, 12)], (120, 132, 124), 0.6)
    p.text("ЭТАЖ А", 9, 4, 5, WHITE, align="left")
    p.text("КРЫША", 103, 4, 5, WHITE, align="right")
    return p


BOARDS = {"plan of the block": block_plan, "exits": exits}
SHEETS = {**POSTERS, **BOARDS}


def index():
    """{name: (first tile, squares)}, W and N for each square."""
    out, at = {}, 0
    for name in SHEETS:
        squares = 2 if name in BOARDS else 1
        out[name] = at, squares
        at += 2 * squares
    return out
