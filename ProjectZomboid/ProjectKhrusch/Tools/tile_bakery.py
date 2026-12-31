"""Bakery equipment. Dimensions are in squares horizontally and pixels vertically."""
import math

import numpy as np
from PIL import Image, ImageDraw

import tile_models as M

SET = "khrusch_bakery_01"
STEEL, RIM, IRON = (137, 150, 151), (204, 211, 207), (54, 64, 66)
PAINT, CREAM, DARK = (60, 111, 109), (207, 200, 169), (38, 37, 34)
DOUGH, CRUST, RUST = (223, 196, 140), (170, 97, 42), (152, 66, 46)


def taper(m, x, y, bottom, top, r0, r1, colour):
    def ring(z, r):
        return [(x + r * math.cos(i * math.pi / 10), y + r * math.sin(i * math.pi / 10), z)
                for i in range(20)]
    low, high = ring(bottom, r0), ring(top, r1)
    for i in range(20):
        m.face([low[i-1], low[i], high[i], high[i-1]], colour)


def trolley(m):
    m.shadow(.08, .09, .92, .91)
    for x in (.18, .82):
        for y in (.2, .8):
            m.rod((x, y, 4), (x, y, 10), 3, IRON)
            m.disc((x, y + .02, 4), 4, DARK)
    m.box(.1, .12, 9, .9, .88, 13, IRON)


def bowl(m, mixer=False, covered=False):
    trolley(m)
    taper(m, .5, .53, 13, 53, .27, .44, STEEL)
    taper(m, .5, .53, 51, 55, .45, .45, RIM)
    m.disc((.5, .53, 54), 38, IRON, plane="top")
    m.disc((.5, .53, 55), 33, DOUGH, plane="top")
    if covered:
        m.disc((.5, .53, 56), 40, CREAM, plane="top")
        m.box(.31, .88, 34, .68, .94, 56, CREAM)
        m.box(.31, .94, 38, .68, .95, 41, RUST)
    if mixer:
        m.box(.32, .02, 0, .68, .23, 102, PAINT)
        m.box(.28, .05, 87, .72, .69, 109, CREAM)
        m.box(.33, .09, 109, .67, .36, 118, PAINT)
        m.rod((.5, .54, 55), (.5, .54, 88), 4, IRON)
        m.rod((.5, .54, 66), (.68, .62, 56), 2, STEEL)
        m.disc((.58, .7, 98), 4, M.RED)


def hopper(m):
    m.shadow(.12, .12, 1.88, 1.88)
    for x in (.22, 1.72):
        for y in (.22, 1.72):
            m.box(x, y, 0, x + .07, y + .07, 126, PAINT)
    taper(m, 1, 1, 29, 91, .14, .88, STEEL)
    taper(m, 1, 1, 91, 161, .88, .88, CREAM)
    for z in (90, 146, 160):
        taper(m, 1, 1, z, z + 4, .9, .9, PAINT)
    m.disc((1, 1, 164), 81, RIM, plane="top")
    m.rod((1, 1, 164), (1, 1, 189), 15, IRON)
    m.rod((1, 1, 0), (1, 1, 30), 11, IRON)


def chute(m):
    m.shadow(.17, .2, .83, .8)
    m.rod((.43, .43, 0), (.43, .43, 191), 22, STEEL, n=16)
    m.rod((.79, .72, 0), (.79, .72, 191), 6, RUST)
    for z in (10, 92, 174):
        m.rod((.43, .43, z), (.43, .43, z + 5), 25, IRON, n=16)
    m.box(.31, .58, 44, .57, .77, 78, PAINT)
    m.disc((.44, .78, 62), 7, DARK)


def rack(m, closed=False, empty=False):
    trolley(m)
    for x in (.11, .84):
        for y in (.13, .82):
            m.box(x, y, 13, x + .05, y + .05, 131, STEEL)
    m.box(.1, .12, 129, .9, .88, 132, RIM)
    if closed:
        m.box(.12, .14, 14, .88, .85, 129, PAINT)
        m.box(.23, .85, 46, .75, .87, 117, IRON)
        m.box(.28, .87, 50, .7, .88, 112, (78, 94, 93))
        m.rod((.8, .9, 55), (.8, .9, 79), 2, RIM)
        return
    for z in range(18, 125, 18):
        m.box(.1, .12, z, .9, .88, z + 3, IRON, STEEL)
        if empty:
            continue
        for x in (.27, .5, .73):
            m.rod((x, .25, z + 7), (x, .74, z + 7), 7, CRUST, n=10)


def sacks(m):
    m.shadow(.03, .04, .97, .96)
    for x in (.08, .47, .83):
        m.box(x, .04, 0, x + .09, .96, 9, M.WOOD)
    for y in range(5):
        m.box(.02, .2*y, 9, .98, .2*y + .16, 12, M.PALE_WOOD)
    for z in (22, 40, 58):
        for x in (.27, .73):
            for a, b in ((.12, .88), (.31, .36)):
                colour = CREAM if a == .12 else RUST
                m.box(x - .15, a, z - 9, x + .15, b, z + (9 if a == .12 else 10), colour)
                for dx in (-.12, .12):
                    m.rod((x + dx, a, z), (x + dx, b, z), 9 if a == .12 else 10, colour, n=10)


def sieve(m):
    m.shadow(.1, .1, .9, .9)
    for x in (.18, .76):
        m.box(x, .2, 0, x + .06, .8, 60, PAINT)
    for z in (45, 60, 75):
        taper(m, .5, .5, z, z + 13, .43, .43, STEEL)
        taper(m, .5, .5, z + 13, z + 15, .45, .45, IRON)
    m.disc((.5, .5, 90), 38, CREAM, plane="top")
    for i in range(-3, 4):
        d = i * .1
        r = math.sqrt(.16 - d*d)
        m.rod((.5+d, .5-r, 91), (.5+d, .5+r, 91), .7, IRON)


def divider(m):
    m.shadow(.07, .12, .95, .91)
    m.box(.06, .12, 0, .94, .85, 68, PAINT)
    m.box(.08, .11, 68, .92, .87, 85, CREAM)
    m.box(.18, .86, 46, .82, .97, 60, IRON)
    taper(m, .5, .5, 85, 117, .16, .45, STEEL)
    m.disc((.5, .5, 117), 39, IRON, plane="top")
    m.disc((.23, .88, 77), 4, M.RED)


def oven(m, mouth=False):
    m.shadow(0, .05, 1, 1.95)
    m.box(0, .04, 0, 1, 1.96, 42, IRON)
    m.box(0, .06, 42, 1, 1.94, 51, STEEL)
    for y in (.06, 1.76):
        m.box(0, y, 51, 1, y + .18, 115, RUST)
    if not mouth:
        m.box(0, .2, 51, 1, 1.8, 115, DARK)
        m.box(.1, 1.94, 60, .9, 1.98, 98, IRON)
        m.box(.18, 1.98, 68, .82, 1.99, 89, (89, 55, 35))
    m.box(0, .02, 115, 1, 1.98, 132, STEEL, (130, 140, 140))
    m.box(.03, .02, 132, .08, 1.98, 135, IRON)
    if mouth:
        m.rod((.5, 1, 132), (.5, 1, 191), 16, IRON, n=12)


def bench(m, job):
    m.shadow(.07, .08, .93, .92)
    for x in (.08, .86):
        for y in (.1, .82):
            m.box(x, y, 0, x+.06, y+.06, 56, IRON)
    m.box(.02, .04, 54, .98, .96, 59, M.WOOD, M.PALE_WOOD)
    if job == "tea":
        m.rod((.4, .38, 59), (.4, .38, 78), 12, PAINT, n=12)
        m.disc((.4, .38, 79), 13, RIM, plane="top")
        m.rod((.4, .38, 79), (.4, .38, 83), 3, DARK)
        m.rod((.48, .38, 65), (.66, .38, 77), 3, PAINT)
        for x, y in ((.72, .73), (.23, .67), (.76, .21)):
            m.rod((x, y, 59), (x, y, 67), 5, CREAM, n=10)
            m.disc((x, y, 68), 4, M.WOOD, plane="top")
    elif job == "cut":
        for x in (.27, .51, .75):
            m.rod((x, .5, 64), (x, .77, 64), 7, DOUGH, n=10)
        m.rod((.26, .24, 65), (.74, .24, 65), 6, M.WOOD)
        m.rod((.13, .24, 65), (.87, .24, 65), 2, M.WOOD)
    else:
        m.box(.11, .16, 59, .82, .73, 60, M.PAPER)
        m.rod((.19, .48, 68), (.72, .48, 68), 9, CRUST, n=12)
        m.rod((.22, .84, 65), (.87, .84, 65), 6, CREAM)
        m.rod((.76, .22, 60), (.76, .22, 70), 6, M.RED)


def switch_plate(side):
    # Frame the vanilla switch on the wall paint layer, leaving the interactive tile intact.
    img = Image.new("RGBA", (128, 256))
    points = [(102, 82), (123, 93), (123, 131), (102, 120)]
    if side == "W":
        points = [(126-x, y) for x, y in points]
    ImageDraw.Draw(img).polygon(points, fill=(48, 76, 75, 245), outline=(33, 49, 45, 250))
    return img


# Save files refer to the tile numbers. Append new models at the end.
PIECES = [
    ("Flour pallet", sacks, 1, 1), ("Sieve", sieve, 1, 1), ("Flour hopper", hopper, 2, 2),
    ("Chute", chute, 1, 1), ("Dough mixer", lambda m: bowl(m, True), 1, 1),
    ("Dough bowl", bowl, 1, 1), ("Divider", divider, 1, 1),
    ("Proofing cabinet", lambda m: rack(m, True), 1, 1), ("Bread trolley", rack, 1, 1),
    ("Oven end", lambda m: oven(m, True), 1, 2), ("Oven", oven, 1, 2),
    ("Covered bowl", lambda m: bowl(m, covered=True), 1, 1),
    ("Empty trolley", lambda m: rack(m, empty=True), 1, 1),
    ("Tea table", lambda m: bench(m, "tea"), 1, 1),
    ("Dough table", lambda m: bench(m, "cut"), 1, 1),
    ("Wrapping table", lambda m: bench(m, "pack"), 1, 1),
]


DUST_START = sum(w*h for _, _, w, h in PIECES)


def pieces():
    first = 0
    for name, make, w, h in PIECES:
        yield first, name, make, w, h
        first += w * h


def flour(seed):
    """A thin spill on the ground, with clumps and wheel tracks."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[:256, :128]
    u, v = (x - 64) / 128 + (y - 224) / 64, (y - 224) / 64 - (x - 64) / 128
    dust = np.zeros_like(u)
    for _ in range(18):
        a, b = rng.uniform(-.27, .27, 2)
        dust += np.exp(-((u-a)**2 + (v-b)**2) / rng.uniform(.001, .022))
    alpha = np.minimum(175, dust * rng.uniform(8, 90, u.shape))
    alpha[np.abs(np.abs(v) - .18) < .025] *= .16
    alpha[np.maximum(abs(u), abs(v)) > .49] = 0
    image = np.full((*u.shape, 4), [233, 226, 204, 0], dtype=np.uint8)
    image[..., 3] = alpha
    return Image.fromarray(image)


def build(sheets):
    depths = {}
    count = DUST_START
    ts = sheets.tileset(SET, 41, count + 5, lambda i: depths[i])
    for first, name, make, w, h in pieces():
        model = M.Model(name, w, h, stains=.06)
        make(model)
        tiles = M.paint(model, "N")
        for y in range(h):
            for x in range(w):
                i = first + y*w + x
                image, depths[i] = tiles[x, y]
                sheets.put(ts, i, image, dict(M.SOLID, CustomName=name, Facing="S"))
    for seed in range(3):
        depths[count + seed] = ("preset_depthmaps_01", 0)
        sheets.put(ts, count + seed, flour(seed), {"CustomName": "Flour dust", "FloorOverlay": ""})
    for i, side in enumerate("NW", count + 3):
        depths[i] = ("lighting_indoor_01", i - count - 3)
        # Physical backing, like the emergency lamp. WallOverlay cannot share a depth sheet.
        sheets.put(ts, i, switch_plate(side), {"CustomName": "Switch plate", "Facing": side,
                                               "MoveType": "WallObject", "attached" + side: ""})
