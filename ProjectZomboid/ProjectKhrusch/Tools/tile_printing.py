"""Static workshop models. Heights are pixels above the floor."""
import sys

import tile_pieces

STEEL, DARK, RIM = (121, 136, 139), (39, 46, 48), (193, 201, 189)
GREEN, RED, IVORY = (66, 113, 102), (165, 59, 40), (216, 204, 169)
WOOD, OAK = (112, 65, 40), (174, 127, 77)


def bench(m):
    m.shadow(.03, .07, .97, .92)
    for x in (.08, .92):
        for y in (.14, .86):
            m.box(x-.035, y-.035, 0, x+.035, y+.035, 58, DARK)
    m.box(.06, .12, 16, .94, .88, 19, GREEN)
    m.box(.01, .04, 57, .99, .96, 62, WOOD, OAK)


SET = "khrusch_printing_01"
PAPER = (227, 220, 190)


def reel(m):
    m.shadow(.05, .05, .95, .95)
    m.cyl((.5, .5, 0), (.5, .5, 83), 40, IVORY, ends=PAPER)
    for r, colour in ((12, WOOD), (8, DARK)):
        m.disc((.5, .5, 84), r, colour, "top", 14-r)


def press(m):
    """A web of paper runs from the low reel up to the last pair of rollers."""
    m.shadow(.04, .04, 3.96, 2.96)
    m.box(.06, .1, 0, 3.94, 2.88, 23, DARK, STEEL)
    for x in (.16, 3.46):
        m.box(x, .23, 23, x+.38, 1.95, 315, GREEN, RIM)
        m.box(x, 1.95, 23, x+.38, 2.81, 111, GREEN, STEEL)
        for z in (139, 230, 287):
            m.disc((x+.19, 1.97, z), 12, DARK)
            m.disc((x+.19, 1.99, z), 6, STEEL, layer=2)
    for y, z, r, colour in ((2.4, 73, 42, PAPER), (1.5, 137, 29, DARK),
                            (1.2, 204, 28, STEEL), (1.58, 267, 27, DARK),
                            (.6, 267, 24, RED)):
        m.cyl((.36, y, z), (3.64, y, z), r, colour, n=32)
    for y, z, yy, zz in ((2.85, 73, 1.83, 137), (1.83, 137, 1.53, 204),
                         (1.53, 204, 1.89, 267), (1.89, 267, 1.58, 295),
                         (1.58, 295, .6, 292)):
        m.face([(.85, y, z), (3.15, y, z), (3.15, yy, zz), (.85, yy, zz)], PAPER)
    for z in (161, 246):
        m.box(.04, .15, z, 3.96, .41, z+13, GREEN)
    m.box(.04, .16, 307, 3.96, 1.96, 326, GREEN, STEEL)
    m.box(3.4, 2.78, 52, 3.91, 2.92, 105, RIM)
    m.gauge(3.65, 2.93, 88, 12)
    m.wheel(.35, 2.86, 75, 16)
    for x in (3.54, 3.76):
        m.disc((x, 2.94, 65), 6, RED if x < 3.6 else DARK)


def type_case(m):
    bench(m)
    m.box(.04, .1, 62, .96, .87, 68, WOOD)
    for i in range(7):
        for j in range(4):
            x, y = .075+i*.125, .14+j*.18
            m.box(x, y, 68, x+.1, y+.15, 70, DARK, STEEL if (i+j)%3 else DARK)
    for z in range(22, 56, 8):
        m.box(.08, .12, z, .92, .82, z+7, WOOD, OAK)
        m.box(.4, .82, z+2, .6, .86, z+5, RIM)


def bindery(m):
    bench(m)
    for x in (.12, .88):
        m.box(x-.04, .38, 62, x+.04, .49, 118, DARK)
    m.box(.04, .34, 114, .96, .52, 123, GREEN)
    m.cyl((.5, .43, 82), (.5, .43, 140), 5, STEEL)
    m.cyl((.13, .43, 135), (.87, .43, 135), 3, DARK)
    m.box(.22, .17, 62, .78, .8, 79, PAPER)
    m.box(.18, .14, 79, .82, .83, 86, GREEN)


def books(m):
    bench(m)
    for x, n in ((.1, 6), (.55, 3)):
        for i in range(n):
            z = 62 + 6*i
            m.box(x, .23, z, x+.33, .74, z+5, PAPER)
            m.box(x, .21, z+5, x+.35, .76, z+6, (RED, DARK, GREEN)[i%3])


def joinery(m):
    bench(m)
    for i in range(4):
        y = .13 + i*.18
        m.box(.01, y, 62, .99, y+.15, 69, OAK, IVORY)
    m.box(.13, .82, 52, .4, .98, 75, GREEN)
    m.wheel(.27, .99, 62, 8)


def toys(m):
    bench(m)
    for x, y, c in ((.24, .32, GREEN), (.7, .67, RED)):
        m.box(x-.2, y-.11, 66, x+.2, y+.11, 76, c)
        m.box(x-.05, y-.1, 76, x+.15, y+.1, 87, c)
        for d in (-.13, .13):
            m.disc((x+d, y+.12, 67), 5, DARK)


PIECES = [
    ("Rotary press", press, 4, 3, "N", 2),
    ("Paper roll", reel, 1, 1, "N", 1),
    ("Type case", type_case, 1, 1, "N", 1),
    ("Binding press", bindery, 1, 1, "N", 1),
    ("Book stacks", books, 1, 1, "N", 1),
    ("Joinery bench", joinery, 1, 1, "N", 1),
    ("Toy cars", toys, 1, 1, "N", 1),
]


def build(sheets):
    tile_pieces.build(sheets, sys.modules[__name__], 61)
