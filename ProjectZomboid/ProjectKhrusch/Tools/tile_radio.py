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


SET = "khrusch_radio_01"
COPPER = (184, 90, 44)


def receiver(m):
    bench(m)
    m.box(.1, .2, 62, .9, .72, 99, WOOD, OAK)
    m.box(.15, .72, 66, .85, .74, 94, IVORY)
    for i in range(7):
        x = .18 + i*.05
        m.box(x, .74, 68, x+.024, .76, 92, WOOD)
    m.box(.54, .74, 81, .83, .76, 91, DARK)
    for x in (.6, .77):
        m.disc((x, .77, 73), 4, DARK)
    m.rod((.2, .3, 99), (.53, .3, 156), 1, RIM)


def television(m):
    bench(m)
    m.box(.05, .12, 62, .95, .83, 124, WOOD, OAK)
    m.box(.09, .83, 66, .91, .85, 120, DARK)
    m.box(.13, .85, 70, .72, .87, 116, (99, 122, 124))
    m.box(.17, .87, 109, .49, .88, 112, RIM)
    for z in (110, 96):
        m.disc((.81, .86, z), 5, IVORY)
    for z in range(72, 88, 4):
        m.box(.76, .85, z, .87, .86, z+1, RIM)


def winder(m):
    bench(m)
    for x in (.17, .83):
        m.box(x-.06, .25, 62, x+.06, .67, 103, GREEN)
    m.cyl((.05, .46, 92), (.95, .46, 92), 5, STEEL)
    for i in range(10):
        x = .25 + i*.05
        m.cyl((x, .46, 92), (x+.045, .46, 92), 20, COPPER)
    for x in (.24, .76):
        m.cyl((x-.02, .46, 92), (x+.02, .46, 92), 24, DARK)
    m.wheel(.95, .46, 92, 12, "east")


def circuit(m):
    bench(m)
    m.box(.14, .41, 62, .87, .86, 65, (39, 98, 68))
    for x in (.22, .42, .62):
        m.box(x, .51, 65, x+.12, .67, 69, DARK)
        m.cyl((x, .76, 65), (x, .76, 74), 3, RIM)
    m.box(.07, .08, 62, .46, .37, 87, STEEL)
    m.gauge(.24, .38, 76)
    m.pipe([(.84, .16, 62), (.84, .16, 112), (.6, .42, 119)], 2, DARK)
    m.cyl((.6, .42, 111), (.6, .42, 119), 10, IVORY)


def tube(m):
    bench(m)
    for x in (.2, .8):
        m.box(x-.04, .47, 62, x+.04, .76, 78, DARK)
    m.lathe(.5, .5, [(72, .38), (81, .38), (110, .1), (139, .1)],
            (90, 116, 121), back=True)
    m.cyl((.5, .5, 137), (.5, .5, 148), 10, DARK)
    m.cyl((.5, .5, 107), (.5, .5, 116), 13, COPPER)


def relay(m):
    m.shadow(.03, .05, .97, .9)
    m.box(.04, .1, 0, .96, .8, 168, GREEN, STEEL)
    for z in (35, 69, 103, 137):
        m.box(.11, .8, z-14, .89, .83, z+14, RIM)
        m.gauge(.3, .84, z)
        for x in (.55, .7):
            m.disc((x, .84, z), 4, RED if x < .6 else DARK)


def aerial(m):
    m.shadow(.05, .05, 1.95, 1.95)
    m.box(.32, .32, 0, 1.68, 1.68, 18, STEEL)
    for x in (.44, 1.56):
        for y in (.44, 1.56):
            m.rod((x, y, 18), (1, 1, 124), 4, DARK)
    m.cyl((1, 1, 18), (1, 1, 179), 6, STEEL)
    for z, r in ((114, .92), (137, .73), (160, .54)):
        m.cyl((1-r, 1, z), (1+r, 1, z), 3, RIM)
    m.ball((1, 1, 180), 6, RED)


PIECES = [
    ("Valve radio", receiver, 1, 1, "N", 1),
    ("Television test", television, 1, 1, "N", 1),
    ("Coil winder", winder, 1, 1, "N", 1),
    ("Soldering station", circuit, 1, 1, "N", 1),
    ("Picture tube", tube, 1, 1, "N", 1),
    ("Transmitter", relay, 1, 1, "N", 1),
    ("Aerial", aerial, 2, 2, "N", 1),
]


def build(sheets):
    tile_pieces.build(sheets, sys.modules[__name__], 60)
