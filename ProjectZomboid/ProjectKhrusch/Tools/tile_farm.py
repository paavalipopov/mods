"""What stands on farms and vanilla doesn't have: a bin for grain, milk cans, a stall for milking, eggs, pots with
seedlings, a hopper for feed, a rack with hay."""
import math

import tile_models as M
from tile_bakery import CREAM, DARK, DOUGH, IRON, PAINT, RIM, RUST, STEEL, taper
from tile_base import seeded
from tile_power import Big

SET = "khrusch_farm_01"
ZINC, ZINC_DARK, HAY = (158, 164, 163), (118, 125, 126), (176, 150, 78)
GREEN, CLAY, SOIL, WOOD = (82, 118, 58), (150, 88, 60), (72, 52, 36), (128, 98, 64)


def bin_(m):
    """Three by three squares, and not quite as high as a floor."""
    m.shadow(.15, .15, 2.85, 2.85, .4)
    m.lathe(1.5, 1.5, [(0, 1.36), (9, 1.36)], (128, 125, 116))
    wall = [(9, 1.3)]
    for k in range(12):                             # rings of corrugated sheet
        z = 9 + 9 * k
        wall += [(z + 2, 1.3), (z + 5, 1.325), (z + 9, 1.3)]
    m.lathe(1.5, 1.5, wall, lambda z, k: ZINC_DARK if k % 16 == 0 else ZINC if int(z) % 9 > 3 else M.GREY, n=64)
    taper(m, 1.5, 1.5, 117, 121, 1.36, 1.36, ZINC_DARK)
    taper(m, 1.5, 1.5, 121, 166, 1.36, .24, ZINC)
    for k in range(20):                             # seams of the roof
        c, s = math.cos(k * math.pi / 10), math.sin(k * math.pi / 10)
        m.rod((1.5 + 1.35 * c, 1.5 + 1.35 * s, 122), (1.5 + .24 * c, 1.5 + .24 * s, 167), 1.2, ZINC_DARK, n=4)
    taper(m, 1.5, 1.5, 166, 173, .24, .24, ZINC_DARK)
    taper(m, 1.5, 1.5, 173, 181, .3, .02, ZINC)
    for x in (1.38, 1.62):                          # a ladder
        m.rod((x, 2.86, 2), (x, 2.86, 122), 1.3, IRON)
    for z in range(8, 120, 10):
        m.rod((1.38, 2.86, z), (1.62, 2.86, z), 1, IRON)
    m.box(2.05, 2.5, 20, 2.45, 2.72, 62, RUST)      # the hatch at the bottom
    m.pipe([(2.62, 1.5, 22), (2.9, 1.5, 10)], 7, IRON)


def can(m, x, y, lid=True):
    m.lathe(x, y, [(0, .15), (3, .16), (34, .16), (44, .1), (51, .1), (53, .12), (55, .12), (55, 0)],
            lambda z, k: RIM if 34 < z < 44 or z > 51 else STEEL, n=14, back=True)
    for s in (-1, 1):
        m.rod((x + s * .14, y, 36), (x + s * .17, y, 42), 1.5, IRON)


def cans(m):
    m.shadow(.05, .08, .95, .95)
    for x, y in ((.24, .24), (.62, .2), (.42, .52), (.8, .55), (.24, .8), (.66, .84)):
        can(m, x, y)


def stall(m):
    """Two cows stand here side by side with their heads to the wall. Tubes, buckets and the line for the milk."""
    for x in (.04, 1, 1.96):
        for y in (.08, .9):
            m.rod((x, y, 0), (x, y, 66), 2.4, ZINC)
        for z in (34, 64):
            m.rod((x, .08, z), (x, .9, z), 2, ZINC)
    m.rod((.04, .08, 64), (1.96, .08, 64), 2, ZINC)
    m.pipe([(0, .06, 108), (2, .06, 108)], 4, RIM)
    for x in (.5, 1.5):
        m.pipe([(x, .06, 108), (x, .1, 84)], 2, DARK)
        m.cyl((x, .12, 74), (x, .12, 84), 7, STEEL, ends=RIM)
        for s in (-.06, 0, .06):
            m.rod((x + s, .14, 74), (x + s * 2, .2, 52), 1, DARK)
        m.lathe(x + .22, .3, [(0, .1), (20, .14), (20, .12), (4, .09), (4, 0)], ZINC, n=12, back=True)
    m.box(.1, .1, 0, 1.9, .34, 13, (120, 116, 108))


def eggs(m):
    m.shadow(.04, .1, .96, .9)
    for x in (.08, .88):
        for y in (.15, .8):
            m.box(x, y, 0, x + .05, y + .05, 57, WOOD)
    m.box(.02, .08, 57, .98, .92, 62, WOOD, (146, 114, 76))
    rng = seeded("eggs")
    for x, y, high in ((.07, .13, 5), (.53, .12, 3), (.08, .54, 2), (.53, .53, 4)):
        for k in range(high):
            m.box(x, y, 62 + 5 * k, x + .4, y + .36, 66 + 5 * k, (150, 146, 138), (168, 162, 150))
        z = 62 + 5 * high
        for a in range(5):
            for b in range(4):
                if rng.random() < .86:
                    m.disc((x + .05 + .075 * a, y + .05 + .085 * b, z + 2), 2.9,
                           (226, 206, 178) if rng.random() < .7 else (236, 230, 216), "top")


def pots(m):
    """A bench with seedlings, two squares long."""
    m.shadow(.04, .1, 1.96, .92)
    for x in (.06, .97, 1.88):
        for y in (.14, .8):
            m.box(x, y, 0, x + .06, y + .06, 50, WOOD)
    m.box(.02, .06, 50, 1.98, .94, 55, WOOD, (142, 112, 76))
    m.box(.06, .2, 16, 1.94, .8, 19, WOOD)
    rng = seeded("pots")
    for a in range(9):
        for b in range(4):
            x, y = .13 + .215 * a, .18 + .2 * b
            if rng.random() < .12:
                continue
            taper(m, x, y, 55, 65, .055, .08, CLAY)
            m.disc((x, y, 64), 6, SOIL, "top")
            high = rng.uniform(4, 15)
            for t in range(3):
                turn = rng.uniform(0, 6.3)
                dx, dy = .07 * math.cos(turn), .07 * math.sin(turn)
                m.face([(x, y, 64), (x + dx, y + dy, 64 + high * .7), (x + dx * 1.5, y + dy * 1.5, 64 + high),
                        (x + dx * .5, y + dy * .9, 64 + high * .9)], GREEN if t else (104, 140, 66))
    for x in (.3, .7, 1.4):
        taper(m, x, .5, 19, 30, .1, .14, CLAY)


def feeder(m):
    m.shadow(.1, .12, .9, .92)
    for x in (.16, .78):
        for y in (.2, .72):
            m.box(x, y, 0, x + .06, y + .06, 30, IRON)
    m.face([(.14, .62, 46), (.86, .62, 46), (.96, .92, 18), (.04, .92, 18)], ZINC_DARK)
    m.box(.04, .6, 12, .96, .94, 19, ZINC)
    m.face([(.08, .64, 19.5), (.92, .64, 19.5), (.92, .9, 19.5), (.08, .9, 19.5)], HAY)
    m.box(.12, .16, 30, .88, .64, 88, ZINC)
    m.box(.09, .13, 88, .91, .67, 92, PAINT)
    m.south(.3, .7, 50, 72, .645, CREAM)


def hayrack(m):
    m.shadow(.05, .12, 1.95, .9)
    for x in (.08, 1.86):
        for y in (.18, .76):
            m.rod((x + .03, y, 0), (x + .03, y, 74), 2.6, WOOD)
    m.box(.06, .14, 20, 1.94, .82, 25, WOOD)
    rng = seeded("hayrack")
    m.face([(.1, .47, 28), (1.9, .47, 28), (1.9, .12, 72), (.1, .12, 72)], WOOD)
    m.face([(.12, .47, 30), (1.88, .47, 30), (1.88, .78, 68), (.12, .78, 68)], (138, 114, 58))
    m.face([(.12, .16, 70), (1.88, .16, 70), (1.88, .78, 68), (.12, .78, 68)], HAY)
    for k in range(13):                             # bars that hold it
        x = .12 + .147 * k
        m.rod((x, .47, 28), (x, .84, 74), 1.3, IRON)
    for _ in range(330):
        x, t = rng.uniform(.12, 1.85), rng.uniform(.05, 1) ** .6
        y, z = rng.uniform(.46 - .3 * t, .5 + .32 * t), 30 + 44 * t
        a = rng.uniform(-.09, .09)
        m.rod((x, y, z), (x + a, y + rng.uniform(-.05, .09), z + rng.uniform(-9, 9)), 1.1,
              (HAY, (194, 168, 96), (150, 126, 64))[rng.integers(3)], n=3)


# (name, what draws it, width, depth, the walls it can stand with its back to: round things look the same from all sides)
PIECES = [("Grain bin", bin_, 3, 3, "N"), ("Milk cans", cans, 1, 1, "N"), ("Milking stall", stall, 2, 1, "NS"),
          ("Egg trays", eggs, 1, 1, "N"), ("Potting bench", pots, 2, 1, "N"), ("Feed hopper", feeder, 1, 1, "NS"),
          ("Hay rack", hayrack, 2, 1, "NS")]


def pieces():
    """(first tile, name, what draws it, width, depth, side)"""
    first = 0
    for name, make, w, h, sides in PIECES:
        for side in sides:
            yield first, name, make, w, h, side
            first += w * h


def build(sheets):
    made, depths = list(pieces()), {}
    ts = sheets.tileset(SET, 57, sum(w * h for _, _, _, w, h, _ in made), lambda i: depths[i])
    for first, name, make, w, h, side in made:
        model = Big(name, w, h, stains=.07)
        make(model)
        tiles = M.paint(model, side)
        for y in range(h):
            for x in range(w):
                i = first + y * w + x
                image, depths[i] = tiles[x, y]
                sheets.put(ts, i, image, dict(M.SOLID, CustomName=name, Facing={"N": "S", "S": "N"}[side]))


if __name__ == "__main__":
    import sys
    from PIL import Image
    shots = []
    for _, name_, make_, w_, h_, side_ in pieces():
        model_ = Big(name_, w_, h_, stains=.07)
        make_(model_)
        picture = Image.new("RGBA", ((w_ + h_) * 64, (w_ + h_) * 32 + 192), (92, 92, 84, 255))
        for (x_, y_), (image_, _) in sorted(M.paint(model_, side_).items(), key=lambda it: sum(it[0])):
            picture.alpha_composite(image_, (h_ * 64 + 64 * (x_ - y_) - 64, 32 * (x_ + y_)))
        shots.append(picture)
    out = Image.new("RGB", (sum(s.width for s in shots), max(s.height for s in shots)), (60, 60, 56))
    at = 0
    for s in shots:
        out.paste(s.convert("RGB"), (at, out.height - s.height))
        at += s.width
    out.save(sys.argv[1])
