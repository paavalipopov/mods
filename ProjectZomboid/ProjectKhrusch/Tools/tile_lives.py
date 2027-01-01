"""Small domestic scenes. All are static, with no inventory."""
import sys

import tile_pieces

SET = "khrusch_lives_01"
WOOD, GOLD, WHITE = (107, 61, 37), (218, 166, 78), (239, 231, 198)
RED, BLUE, GREEN = (173, 53, 43), (72, 153, 183), (85, 129, 69)
IRON = (104, 110, 112)


def luggage(m):
    m.shadow(.04, .1, .96, .94)
    for y, h, color in ((.15, 56, WOOD), (.58, 39, RED)):
        m.box(.06, y, 0, .94, y+.31, h, color)
        for x in (.2, .74):
            m.box(x, y-.01, 0, x+.06, y+.32, h+1, GOLD)
        for x in (.4, .58):
            m.box(x, y+.13, h, x+.03, y+.17, h+7, WOOD)
        m.box(.4, y+.13, h+6, .61, y+.17, h+9, WOOD)


def birthday(m):
    m.shadow(.05, .05, .95, .95)
    for x in (.12, .88):
        for y in (.12, .88):
            m.box(x-.03, y-.03, 0, x+.03, y+.03, 55, WOOD)
            m.cyl((x, y, 58), (x, y, 60), 9, WHITE)
    m.box(.01, .01, 40, .99, .99, 58, RED)
    m.cyl((.5, .5, 58), (.5, .5, 74), 22, GOLD, ends=WHITE)
    m.cyl((.5, .5, 65), (.5, .5, 68), 23, WHITE)
    for x, y in ((.4, .4), (.6, .4), (.4, .6), (.6, .6)):
        m.cyl((x, y, 74), (x, y, 89), 2, RED)


def painting(m):
    m.shadow(.06, .1, .94, .94)
    for x, y, c in ((.3, .3, BLUE), (.73, .33, WHITE), (.53, .71, BLUE)):
        m.cyl((x, y, 0), (x, y, 32), 16, IRON, ends=c)
        m.cyl((x, y, 7), (x, y, 25), 17, c)
    m.cyl((.15, .74, 2), (.55, .72, 102), 2, WOOD)
    m.cyl((.39, .72, 102), (.72, .72, 102), 6, BLUE)


def provisions(m):
    m.shadow(.04, .05, .95, .96)
    for i, x in enumerate((.18, .5, .82)):
        for y, n in ((.22, 4), (.53, 3), (.84, 1)):
            for j in range(n):
                z = j*16
                m.cyl((x, y, z), (x, y, z+16), 11, IRON)
                m.cyl((x, y, z+2), (x, y, z+14), 12, (RED, GREEN, GOLD)[i])


def drying(m):
    m.shadow(.01, .05, .99, .94)
    for x in (.05, .95):
        for y in (.15, .85):
            m.cyl((x, y, 0), (x, 1-y, 78), 2, IRON)
        m.cyl((x, .15, 78), (x, .85, 78), 2, IRON)
    for y, c in ((.15, BLUE), (.5, WHITE), (.85, RED)):
        m.cyl((.05, y, 78), (.95, y, 78), 2, IRON)
        m.box(.14, y-.02, 28, .62, y+.02, 81, c)
        m.box(.15, y-.03, 35, .61, y+.03, 38, GOLD)
        m.box(.7, y-.02, 49, .86, y+.02, 81, WHITE)


PIECES = [
    ("Cases", luggage, 1, 1, "N", 1),
    ("Cake", birthday, 1, 1, "N", 1),
    ("Paint", painting, 1, 1, "N", 1),
    ("Tins", provisions, 1, 1, "N", 1),
    ("Drying rack", drying, 1, 1, "N", 1),
]


def build(sheets):
    tile_pieces.build(sheets, sys.modules[__name__], 63)
