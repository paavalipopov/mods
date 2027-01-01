"""The water station: water in its basins, which is real water for the game, and the machines around it.

Floors go to khrusch_water_01. The pattern of the water repeats every four squares, so it has sixteen tiles for the
middle of a basin and nine for its north and west edges, where one sees the basin's wall above the water. index() says
which tile is which. Machines go to khrusch_water_02 (tile_pieces.py)."""
import math
import sys

import numpy as np

import tile_models as M
import tile_pieces
from tile_bakery import taper
from tile_base import mix, noise, seeded, smooth
from tile_power import RED, YELLOW, shade
from tile_props import TEXELS

FLOORS, SET = "khrusch_water_01", "khrusch_water_02"
N = 4                                   # squares after which the water repeats
DEEP = 14                               # px from the floor down to the water
# Clear for the reservoir, green for filters, murky for mud. Sand: a filter that has run dry
WATERS = {"clear": ((17, 37, 42), (50, 92, 98)), "green": ((32, 58, 50), (84, 124, 104)),
          "murky": ((44, 50, 34), (104, 108, 74)), "sand": ((138, 120, 86), (170, 152, 112))}
RIMS = "N", "S", "W", "E", "NW", "NE", "SW", "SE"       # the side on which the water is, or the corner
# What the game wants to know about water: one can fill bottles there, and not walk on it. Whatever a bottle gets from
# such a square is tainted, even without that property, and then the menu doesn't say so
WET = {"FloorMaterial": "Water", "attachedFloor": "", "fireRequirement": "800", "solidfloor": "", "solidtrans": "", "water": "",
       "taintedWater": "", "waterAmount": "9999"}


def index():
    """{(kind of water, which wall, x, y) or ("rim", side): tile}"""
    at = [(kind, edge, x, y) for kind in WATERS for edge in ("", "N", "W", "NW")
          for y in range(N if edge in ("", "W") else 1) for x in range(N if edge in ("", "N") else 1)]
    return {what: k for k, what in enumerate(at + [("rim", side) for side in RIMS])}


def _surface(kind):
    """N x N squares of it, seen from above"""
    low, high = (np.array(c, np.float32) for c in WATERS[kind])
    rng, size = seeded("water/" + kind), (N * TEXELS, N * TEXELS)
    if kind == "sand":
        a = mix(np.ones((*size, 3), np.float32) * low, high, smooth(noise(rng, 26, 26, size, True), -1, 1))
        a = mix(a, (92, 82, 62), smooth(noise(rng, 50, 34, size, True), 0.2, 1.4) * 0.6)       # still damp there
        y = np.arange(size[0])[:, None] / TEXELS
        rake = np.sin((y * 9 + 0.35 * noise(rng, 30, 30, size, True)) * 2 * math.pi)          # the lines of a rake
        return a * (1 + 0.05 * rake + 0.05 * noise(rng, 1, 1, size, True))[..., None]
    wide, fine = noise(rng, 34, 34, size, True), noise(rng, 7, 15, size, True)
    a = mix(np.ones((*size, 3), np.float32) * low, high, smooth(wide, -0.9, 1.6) * 0.34)
    line = np.exp(-(np.abs(wide + 0.55 * fine) / 0.07) ** 2)                                  # faint light on slow waves
    a = mix(a, high * 1.25, line * (0.30 if kind == "clear" else 0.22))
    if kind == "murky":                                                                        # foam and flakes
        a = mix(a, (132, 128, 96), smooth(noise(rng, 5, 5, size, True), 1.15, 1.5) * 0.5)
    return a


_surfaces = {}


def floor(what):
    """-> (TEXELS, TEXELS, 3 or 4), y down, x to the right"""
    yy, xx = (np.mgrid[0:TEXELS, 0:TEXELS].astype(np.float32) + 0.5) / TEXELS
    if what[0] == "rim":                    # a concrete kerb with a steel edge, along the water
        far = np.maximum.reduce([{"N": yy, "S": 1 - yy, "W": xx, "E": 1 - xx}[side] for side in what[1]])
        along = xx if what[1] in "NS" else yy
        rng = seeded("water/rim" + what[1])
        a = np.ones((TEXELS, TEXELS, 3), np.float32) * np.array((146, 144, 134), np.float32)
        a *= (1 + 0.06 * noise(rng, 5, 5, xx.shape, True))[..., None]
        a = mix(a, (96, 84, 62), smooth(noise(rng, 9, 9, xx.shape, True), 0.3, 1.4) * 0.5)
        a = np.where((far < 0.055)[..., None], np.array((88, 92, 90), np.float32), a)
        if len(what[1]) == 1:           # a joint
            a = np.where((np.abs(along - 0.5) < 0.008)[..., None], a * 0.72, a)
        a = np.where((np.abs(far - 0.24) < 0.012)[..., None], a * 0.62, a)
        return np.dstack([a, np.where(far < 0.25, 255, 0)])
    kind, edge, x, y = what
    if kind not in _surfaces:
        _surfaces[kind] = _surface(kind)
    a = _surfaces[kind][y * TEXELS:(y + 1) * TEXELS, x * TEXELS:(x + 1) * TEXELS].copy()
    t = DEEP / 64                           # a wall that deep covers so much of the floor behind it, both ways
    for side, off, along in (("N", yy, xx - yy), ("W", xx, yy - xx)):
        if side not in edge:
            continue
        wall = (off < t) & ((along >= 0) | (edge != "NW"))
        down = off / t
        rng = seeded("water/wall" + side)
        rough = noise(rng, 3, 9, xx.shape, True)
        face = np.ones((TEXELS, TEXELS, 3), np.float32) * np.array((120, 120, 112), np.float32) * (0.62 if side == "W" else 0.80)
        face *= (1 + 0.07 * rough)[..., None]
        face = mix(face, (40, 52, 40) if kind != "sand" else (84, 76, 58), smooth(down + 0.16 * rough, 0.35, 0.95) * 0.85)
        a = np.where(wall[..., None], face, a)
        shadow = np.clip(1 - (off - t) / 0.16, 0, 1) * (off >= t)                               # the wall's own on the water
        a *= (1 - 0.35 * shadow)[..., None]
    return np.clip(a, 0, 255)


def floors(sheets, outline, lay_flat):
    ts = sheets.tileset(FLOORS, 58, len(index()),
                        lambda i: ("floors_rugs_01" if i >= len(index()) - len(RIMS) else "preset_depthmaps_01", 0))
    for what, i in index().items():
        if what[0] == "rim":
            sheets.put(ts, i, lay_flat(floor(what)), {"CustomName": "Kerb", "attachedFloor": ""})
        elif what[0] == "sand":
            sheets.put(ts, i, lay_flat(floor(what), outline), {"CustomName": "Filter Sand", "attachedFloor": "", "diamondFloor": "",
                                                               "solidfloor": "", "MaterialType": "Dirt"})
        else:
            sheets.put(ts, i, lay_flat(floor(what), outline), dict(WET, CustomName="Water"))


# ---------------------------------------------------------------------------------------
# Machines
# ---------------------------------------------------------------------------------------
PUMP, PUMP_DARK, MOTOR, IRON, CONCRETE = (62, 92, 104), (46, 70, 80), (112, 122, 106), (74, 78, 80), (136, 134, 124)
MAIN, GREEN, BAND = (88, 112, 100), (70, 106, 76), (168, 148, 62)
STAIN = (70, 74, 60)


def pump(m):
    """A pump that two men with torches could hide behind, and its motor: 3 x 2."""
    y = 1.0
    m.shadow(.05, .2, 2.95, 1.9, .4)
    m.box(.1, .35, 0, 2.9, 1.7, 14, CONCRETE, (150, 148, 138))
    m.box(.16, .5, 14, 2.84, 1.55, 22, IRON)
    m.cyl((.2, y, 54), (1.14, y, 54), 31, MOTOR, 22)                    # the motor with its ribs
    for k in range(7):
        m.cyl((.3 + .11 * k, y, 54), (.33 + .11 * k, y, 54), 34, shade(MOTOR, .8), 22)
    m.cyl((.14, y, 54), (.2, y, 54), 25, shade(MOTOR, .7), 18)
    m.box(.5, y - .18, 84, .86, y + .18, 98, shade(MOTOR, .8))
    m.box(1.14, y - .2, 30, 1.44, y + .24, 70, YELLOW)                  # the coupling under its cover
    m.cyl((1.44, y, 54), (2.72, y, 54), 20, PUMP_DARK, 18)              # the pump, split along the middle
    for z0, z1, r0, r1 in ((20, 30, .42, .52), (30, 54, .52, .57), (54, 62, .62, .62), (62, 82, .56, .46), (82, 93, .46, .24)):
        taper(m, 2.05, y, z0, z1, r0, r1, shade(PUMP, .85) if r0 == .62 else PUMP)
    for z, r in ((62, 56), (93, 21)):
        m.disc((2.05, y, z), r, shade(PUMP, 1.05), "top", 0)
    for k in range(9):
        t = math.pi * (k / 8 * .9 - .2)
        m.cyl((2.05 + .6 * math.cos(t), y + .6 * math.sin(t), 60), (2.05 + .6 * math.cos(t), y + .6 * math.sin(t), 67), 3, STEEL_)
    m.pipe([(2.05, .28, 0), (2.05, .28, 52), (2.05, .7, 52)], 17, MAIN, n=14)       # in, behind it
    m.pipe([(2.05, 1.5, 48), (2.05, 1.72, 48), (2.05, 1.72, 0)], 15, MAIN, n=14)    # and out to the floor
    m.flange((2.05, 1.72, 26), "z", 21)
    m.wheel(2.05, 1.93, 36, 10)
    m.gauge(1.72, 1.63, 76, 7, turn=1.4)
    m.gauge(2.4, 1.63, 76, 7, turn=2.3)
    m.box(2.72, y - .16, 40, 2.82, y + .16, 68, IRON)


STEEL_ = (150, 156, 154)


def main(m, valve=False, ends=False, riser=False):
    """A thick pipe along a wall or through a hall, a square of it. ends: here it goes down through the floor."""
    y, z, r = .5, 44, 21
    m.shadow(0, .22, 1, .86, .38)
    last = .5 if ends else 1
    m.cyl((0, y, z), (last, y, z), r, MAIN, 20)
    if ends:
        m.ball((.5, y, z), r, MAIN)
        m.cyl((.5, y, 0), (.5, y, z), r, MAIN, 20)
        m.flange((.5, y, 8), "z", r + 5)
    else:
        m.box(.42, .28, 0, .58, .76, 24, CONCRETE)
    m.flange((.07, y, z), "x", r + 5)
    m.cyl((.2, y, z), (.25, y, z), r + .8, BAND, 20)
    if valve:
        m.cyl((.5, y, z + r - 3), (.5, y, 86), 10, GREEN, 14)
        m.box(.32, .4, 60, .68, .6, 68, GREEN)
        m.cyl((.5, y, 86), (.5, y, 100), 2.5, STEEL_, 8)
        m.lathe(.5, .5, [(97, .2), (101, .22), (104, .2)], RED, n=18, back=True)
    if riser:
        m.cyl((.62, y, z + 6), (.62, y, M.STOREY), 14, MAIN, 18)
        m.flange((.62, y, 74), "z", 19)
        m.cyl((.62, y, 120), (.62, y, 126), 14.8, BAND, 18)
        m.disc((.62, y, M.STOREY - .5), 14, M.CUT, "top", 4)


def console(m):
    """Where somebody stood to wash one filter: four valves and what they tell him."""
    m.shadow(.06, .1, .94, .9)
    m.box(.1, .1, 0, .9, .62, 58, (116, 132, 120), None)
    m.face([(.1, .1, 88), (.9, .1, 88), (.9, .66, 62), (.1, .66, 62)], (134, 150, 138))
    m.face([(.1, .1, 58), (.1, .62, 58), (.1, .66, 62), (.1, .1, 88)], (100, 114, 104))
    m.face([(.9, .1, 58), (.9, .62, 58), (.9, .66, 62), (.9, .1, 88)], (100, 114, 104))
    m.box(.1, .62, 58, .9, .66, 62, (116, 132, 120))
    for k in range(4):
        m.wheel(.2 + .2 * k, .625, 36, 8, colour=RED if k < 2 else (60, 84, 104))
    for k in range(3):                                                  # lying on the slope
        x, v = .26 + .24 * k, .45
        m.disc((x, .1 + .56 * v, 88 - 26 * v + 1), 8, DARK_, "top", 2)
        m.disc((x, .1 + .56 * v, 88 - 26 * v + 1.5), 6.3, (206, 204, 194), "top", 3)
    m.south(.3, .7, 10, 22, .625, (92, 106, 96))


DARK_ = (40, 42, 42)


def scraper(m, end=0):
    """A bridge on wheels that crept along a tank and pushed the sludge to its end. end: -1 its west one, 1 its east one"""
    for y in (.16, 1.72):                                               # beams
        m.box(0, y, 8, 1, y + .12, 26, (128, 122, 92))
        m.south(0, 1, 15, 19, y + .121, shade((128, 122, 92), .7))
    m.box(0, .28, 22, 1, 1.72, 26, IRON, (96, 100, 98))                 # the grating one walked on
    for k in range(6):
        m.face([(.08 + .17 * k, .3, 26.4), (.1 + .17 * k, .3, 26.4), (.1 + .17 * k, 1.7, 26.4), (.08 + .17 * k, 1.7, 26.4)],
               (62, 66, 66), 1.0, 2)
    for y in (.2, 1.8):                                                 # railings
        m.rod((.5, y, 26), (.5, y, 74), 1.8, YELLOW)
        for z in (50, 73):
            m.rod((0, y, z), (1, y, z), 1.6, YELLOW)
    if end:
        x = .1 if end < 0 else .62
        m.box(x, .5, 26, x + .3, 1.05, 54, MOTOR)
        m.cyl((x + .15, 1.05, 42), (x + .15, 1.4, 42), 12, shade(MOTOR, .85), 14)
        side = .02 if end < 0 else .98
        for y in (.34, 1.66):
            m.cyl((side - .05, y, 6), (side + .05, y, 6), 9, DARK_, 14)


def chlorine(m):
    """Four bottles of it, chained to a rack."""
    m.shadow(.05, .12, .95, .92)
    m.box(.05, .12, 0, .95, .9, 5, IRON)
    for x, y in ((.27, .34), (.7, .34), (.27, .7), (.7, .7)):
        m.lathe(x, y, [(5, .15), (8, .17), (82, .17), (92, .12), (98, .05), (108, .05), (108, 0)],
                lambda z, k: BAND if 66 < z < 80 else (64, 96, 70), n=16, back=True)
        m.box(x - .05, y - .05, 108, x + .05, y + .05, 113, STEEL_)
    for y in (.52, .89):
        m.rod((.05, y, 52), (.95, y, 52), 1.4, STEEL_)
    for x in (.05, .95):
        m.box(x - .02, .14, 5, x + .02, .2, 60, IRON)


def column(m, wet=True):
    """A pillar that carries the ceiling, standing in the water. It is darker where the water stands or stood."""
    if not wet:
        m.shadow(.08, .1, .96, .98)
    top = M.STOREY - 1
    for z0, z1, c in ((0, 26, STAIN), (26, 44, mixed(STAIN, CONCRETE)), (44, top, CONCRETE)) if wet else ((0, top, CONCRETE),):
        m.box(.2, .2, z0 - (DEEP if wet and z0 == 0 else 0), .8, .8, z1, c)
    m.box(.1, .1, top - 26, .9, .9, top, shade(CONCRETE, .95))
    for z in (70, 120):
        m.south(.2, .8, z, z + 1, .801, shade(CONCRETE, .7))
    m.cut(.1, .1, .9, .9)


def mixed(a, b):
    return tuple((p + q) // 2 for p, q in zip(a, b))


def mixer(m):
    """A vat where something was stirred into water, 2 x 2."""
    m.shadow(.1, .1, 1.9, 1.95, .4)
    for x in (.35, 1.55):
        for y in (.35, 1.55):
            m.box(x, y, 0, x + .1, y + .1, 26, IRON)
    m.lathe(1, 1, [(22, .5), (34, .84), (112, .84), (115, .88), (119, .88)], (154, 156, 146), n=56, back=True)
    m.lathe(1, 1, [(60, .85), (66, .85)], BAND, n=56)
    m.disc((1, 1, 104), 74, (172, 168, 150), "top", 1, 36)
    m.box(.14, .86, 119, 1.86, 1.14, 125, IRON)                         # a beam across, with the motor
    m.cyl((1, 1, 125), (1, 1, 158), 15, MOTOR, 18)
    m.cyl((1, 1, 104), (1, 1, 125), 4, STEEL_, 8)
    for x in (.72, .94):
        m.rod((x, 1.9, 0), (x, 1.9, 118), 1.3, IRON)
    for z in range(8, 118, 11):
        m.rod((.72, 1.9, z), (.94, 1.9, z), 1, IRON)
    m.pipe([(1.5, 1.72, 30), (1.5, 1.84, 30), (1.5, 1.84, 0)], 8, MAIN)
    m.wheel(1.5, 1.93, 30, 8)


def trough(m):
    """At the end of a tank the clean top of the water runs over a toothed edge into this."""
    m.box(0, .2, -4, 1, .27, 10, STEEL_)
    m.box(0, .73, -4, 1, .8, 10, STEEL_)
    m.face([(0, .27, 1), (1, .27, 1), (1, .73, 1), (0, .73, 1)], (38, 56, 52))
    for y in (.2, .8):
        for k in range(8):
            x = k / 8
            m.face([(x, y, 10), (x + .0625, y, 16), (x + .125, y, 10)], STEEL_)


PIECES = [("Big pump", pump, 3, 2, "N", 1), ("Water main", main, 1, 1, "NW", 1),
          ("Water main, valve", lambda m: main(m, valve=True), 1, 1, "NW", 1),
          ("Water main, end", lambda m: main(m, ends=True), 1, 1, "NSWE", 1),
          ("Water main, riser", lambda m: main(m, riser=True), 1, 1, "NW", 1),
          ("Filter console", console, 1, 1, "NSWE", 1), ("Scraper", scraper, 1, 2, "N", 1),
          ("Scraper, west end", lambda m: scraper(m, -1), 1, 2, "N", 1), ("Scraper, east end", lambda m: scraper(m, 1), 1, 2, "N", 1),
          ("Chlorine", chlorine, 1, 1, "N", 1), ("Column in water", column, 1, 1, "N", 1),
          ("Concrete column", lambda m: column(m, False), 1, 1, "N", 1), ("Mixing vat", mixer, 2, 2, "N", 1),
          ("Overflow", trough, 1, 1, "N", 1)]


def build(sheets, outline, lay_flat):
    floors(sheets, outline, lay_flat)
    tile_pieces.build(sheets, sys.modules[__name__], 59)


if __name__ == "__main__":
    from PIL import Image
    from tile_props import lay_flat
    tile_pieces.sheet(sys.modules[__name__], sys.argv[1])
    at = index()
    out = Image.new("RGB", (len(WATERS) * 660, 420), (60, 60, 56))
    for k, kind in enumerate(WATERS):                                   # a basin of 8 x 4 with its rim
        shot = Image.new("RGBA", (660, 420), (92, 92, 84, 255))
        for y_ in range(-1, 5):
            for x_ in range(-1, 7):
                inside = 0 <= x_ < 6 and 0 <= y_ < 4
                edge_ = ("N" if y_ == 0 else "") + ("W" if x_ == 0 else "")
                what_ = [(kind, edge_, x_ % N if edge_ in ("", "N") else 0, y_ % N if edge_ in ("", "W") else 0)] if inside else [
                    ("rim", s) for s, near in (("N", y_ == 4 and 0 <= x_ < 6), ("S", y_ == -1 and 0 <= x_ < 6),
                                               ("W", x_ == 6 and 0 <= y_ < 4), ("E", x_ == -1 and 0 <= y_ < 4)) if near]
                for w_ in what_:
                    shot.alpha_composite(lay_flat(floor(w_)) if w_[0] == "rim" else lay_flat(np.dstack(
                        [floor(w_), np.full((TEXELS, TEXELS), 255.0)])), (330 - 64 + 64 * (x_ - y_) - 60, 32 * (x_ + y_) - 110))
        out.paste(shot.convert("RGB"), (660 * k, 0))
    out.save(sys.argv[2])
