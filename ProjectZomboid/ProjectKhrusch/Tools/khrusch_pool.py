"""The swimming pool: a courtyard under one roof and its four wings, on six floors.

In squares of the hall, 49 x 49, where rows count southwards and columns eastwards:

  - The water has gone. The basin, 36 x 24 with eight lanes, is as deep as a floor: its bottom is on floor А, among the
    pumps and filters that belong to it, with windows for the coaches in its walls. One gets down by steps at its
    north edge, or over any other edge.
  - Floor Б is the deck, which goes on into the wings as far as their corridors. There are doors to it all along.
  - Above, the hall is open up to the roof. In the east stands a diving tower with stairs, and platforms on В, Г and Д
    that end over the basin. A bridge leads to each from the east wing. On Е a narrow bridge crosses the hall.
  - On В people sat and watched, in the north and in the south. All other rooms beside the hall have windows to it.

The wings have what belongs to such a place: changing rooms, showers, halls to train in, a bath, an athletes' hostel."""
import random

import khrusch_places as P
import kit
import kit_places as K
import switches
import tile_pool
from khrusch_gen import FLAT_D, Place
from khrusch_hall import HALL, alone, cores, fences, flight, row, row_down, wing
from tbx import Room

BASIN = 5, 12, 36, 24                           # x, y, width, depth
LANE = 3                                        # rows
STEPS = (8, 9, 37, 38)                          # columns of the flights down into it, which end on the row north of it
PADDLING = 6, 40, 12, 6                         # where children splashed, no deeper than a tile
TOWER = 42, 20                                  # the stairs of the diving tower, 5 x 5
PLATFORMS = {2: (36, 20, 6, 2), 3: (36, 23, 6, 2), 4: (35, 21, 7, 3)}      # floor -> x, y, width, depth
CATWALK = 0, 21, 42, 3                          # on the uppermost floor
BRIDGE = 47, 22, 2, 3                           # from the tower to the east wing, on all floors over the deck
DECK, STANDS = 1, 2                             # floors
START = 2, 23, DECK                             # where a character starts who starts here

_AT = tile_pool.index()
F_BOTTOM = kit._e("floors", "pool, bottom", Floor=f"{tile_pool.TILESET}_{_AT['bottom']:03d}")
F_DECK = kit._e("floors", "pool, deck", Floor=f"{tile_pool.TILESET}_{_AT['deck']:03d}")
W_POOL = kit.BATH_TILES[1]
LINES = {name: kit._f(name, layer="FloorFurniture", N=[(0, 0, f"{tile_pool.TILESET}_{n:03d}")]) for name, n in _AT.items()}
BLOCK, SPRINGBOARD, LADDER, GUARD, REEL = (kit.MODELS[name] for name in tile_pool.THINGS)

# What lies in the wings: floor -> side of the hall -> (rooms on the far side of the corridor, rooms between the corridor
# and the hall), in modules of seven squares. "stairs": the way up; None: the hall goes on there
OPEN = None
FLOORS = [
    {"N": ([("lobby", 1), ("cashdesk", 1), ("cloak", 2), ("cafe", 2), ("wc", 1)],
           [("stairs", 1), ("pumproom", 2), ("lobby", 1), ("heaters", 2), ("store", 1)]),
     "S": ([("lobby", 1), ("dining", 3), ("kitchen", 1), ("drystore", 1), ("wc", 1)],
           [("chemfilters", 2), ("lobby", 1), ("reagents", 1), ("compressors", 2), ("stairs", 1)]),
     "W": ([("machineshop", 2), ("store", 1), ("electricians", 2), ("switchroom", 1), ("cleaner", 1)],
           [("fanroom", 3), ("lobby", 1), ("cablestore", 3)]),
     "E": ([("lobby", 1), ("gymstore", 2), ("laundry", 2), ("store", 1), ("wc", 1)],
           [("chemfilters", 3), ("lobby", 1), ("heaters", 3)])},
    {"N": ([("changing", 3), ("showers", 2), ("medpost", 1), ("wc", 1)], OPEN),
     "S": ([("changing", 3), ("showers", 2), ("staff", 1), ("wc", 1)], OPEN),
     "W": ([("changing", 2), ("showers", 1), ("steam", 1), ("changing", 2), ("wc", 1)], OPEN),
     "E": ([("gymstore", 2), ("office", 1), ("staff", 1), ("treatment", 1), ("doctor", 1), ("wc", 1)], OPEN)},
    {"N": ([("cafe", 2), ("waiting", 2), ("cloak", 2), ("wc", 1)], OPEN),
     "S": ([("radioroom", 1), ("office", 2), ("meetings", 3), ("wc", 1)], OPEN),
     "W": ([("changing", 2), ("showers", 1), ("weights", 3), ("wc", 1)], [("weights", 4), ("mats", 3)]),
     "E": ([("class", 2), ("office", 1), ("library", 2), ("staff", 1), ("wc", 1)],
           [("mats", 3), ("lobby", 1), ("mats", 3)])},
    {"N": ([("dance", 3), ("changing", 2), ("showers", 1), ("wc", 1)],
           [("stairs", 1), ("dance", 3), ("musicroom", 2), ("gymstore", 1)]),
     "S": ([("weights", 3), ("changing", 2), ("showers", 1), ("wc", 1)],
           [("chess", 2), ("billiards", 2), ("dance", 2), ("stairs", 1)]),
     "W": ([("mats", 3), ("changing", 2), ("showers", 1), ("wc", 1)], [("mats", 3), ("gymstore", 1), ("weights", 3)]),
     "E": ([("class", 3), ("office", 2), ("staff", 1), ("wc", 1)],
           [("weights", 3), ("lobby", 1), ("dance", 3)])},
    {"N": ([("changing", 2), ("steam", 2), ("showers", 2), ("wc", 1)],
           [("stairs", 1), ("waiting", 2), ("cafe", 2), ("barber", 2)]),
     "S": ([("changing", 2), ("steam", 2), ("showers", 2), ("wc", 1)],
           [("cafe", 2), ("billiards", 2), ("waiting", 2), ("stairs", 1)]),
     "W": ([("doctor", 1), ("treatment", 2), ("xray", 2), ("medstore", 1), ("wc", 1)],
           [("treatment", 2), ("waiting", 2), ("doctor", 1), ("treatment", 2)]),
     "E": ([("dining", 3), ("kitchen", 2), ("coldstore", 1), ("wc", 1)],
           [("dining", 3), ("lobby", 1), ("waiting", 3)])},
    {"N": ([("dorm", 1), ("dorm", 1), ("dorm", 1), ("dormkitchen", 1), ("dorm", 1), ("dorm", 1), ("wc", 1)],
           [("stairs", 1), ("dorm", 1), ("dorm", 1), ("staff", 1), ("dorm", 1), ("dorm", 1), ("showers", 1)]),
     "S": ([("director", 2), ("secretary", 1), ("accounts", 2), ("personnel", 1), ("wc", 1)],
           [("meetings", 3), ("archive", 1), ("office", 2), ("stairs", 1)]),
     "W": ([("fanroom", 3), ("electricians", 2), ("store", 1), ("wc", 1)], [("fanroom", 3), ("lobby", 1), ("store", 3)]),
     "E": ([("dorm", 1), ("dorm", 1), ("dorm", 1), ("dormkitchen", 1), ("dorm", 1), ("dorm", 1), ("wc", 1)],
           [("store", 3), ("lobby", 1), ("redcorner", 3)])},
]


def hall_rooms():
    return {
        "basin": Room("Pool", "khruschpool", (150, 190, 200), W_POOL, F_BOTTOM),
        "pumps": Room("Under the pool", "metalfabrication", (120, 130, 135), kit.W_FACTORY, kit.F_DIRTY,
                      grime_floor=kit.GRIME_FLOOR_DARK),
        "deck": Room("Pool deck", "khruschpool", (200, 205, 195), W_POOL, F_DECK),
        "stands": Room("Stands", "khruschpool", (190, 180, 160), W_POOL, kit.F_UTILITY),
        "tower": Room("Diving tower", "khruschpool", (170, 170, 165), W_POOL, F_DECK),
        "catwalk": Room("Catwalk", "khruschpool", (170, 120, 90), W_POOL, kit.F_BRIDGE),
        "stairs": Room("Pool stairs", "hallway", (120, 190, 170), W_POOL, kit.F_UTILITY),
        "void": P.open_space(W_POOL),
        "well": kit.rooms()["well"],
    }


# ---------------------------------------------------------------------------------------
# The hall
# ---------------------------------------------------------------------------------------
def under(p, R, rng):
    """Floor А: the basin, and around it the pumps."""
    x0, y0, w, h = BASIN
    p.fill(R["pumps"], 0, 0, HALL, HALL)
    p.fill(R["basin"], x0, y0, w, h)
    for y in range(y0 + 1, y0 + h, LANE):
        for x in range(x0 + 1, x0 + w - 1):
            p.furniture(LINES["lane, west end" if x == x0 + 1 else "lane, east end" if x == x0 + w - 2 else "lane"], "N", x, y)
    for x in (x0 + 6, x0 + 18, x0 + 30):
        p.furniture(LINES["drain"], "N", x, y0 + h // 2)
    for x in STEPS:
        flight(p, x, y0 - 1, STEPS)
    for x in (16, 17, 22, 23, 24, 29, 30):                  # the coaches' windows
        p.window(x, y0, "N", tile=kit.WINDOW_METAL, curtains=None)
        p.window(x, y0 + h - 1, "S", tile=kit.WINDOW_METAL, curtains=None)
    for y in (21, 22, 25, 26):
        p.window(x0, y, "W", tile=kit.WINDOW_METAL, curtains=None)
        p.window(x0 + w - 1, y, "E", tile=kit.WINDOW_METAL, curtains=None)
    for side, y in (("N", y0), ("S", y0 + h - 1)):
        row(p, kit.EMERGENCY_LAMP, (13, 20, 26, 33), y, side)
    for side, x in (("W", x0), ("E", x0 + w - 1)):
        row_down(p, kit.EMERGENCY_LAMP, side, x, (17, 30))
    # Around it: filters in the north, pumps beside the windows, heaters, tanks and compressors in the south
    row(p, kit.power("water filter"), range(3, 44, 5), 2)
    row(p, kit.power("pump"), range(5, 40, 6), 6)
    row(p, kit.power("heater"), range(5, 45, 4), 40)
    row(p, kit.TANK, (3, 11, 19, 30, 38), 43)
    row(p, kit.power("compressor"), (4, 14, 32, 41), 46)
    for y in (15, 29):
        p.furniture(kit.power("fan"), "N", 0, y)
    row(p, kit.SWITCHGEAR, (44,), 34)
    for x, y in ((1, 8), (2, 8), (47, 10), (46, 42), (1, 38), (27, 46), (28, 46)):
        p.furniture(rng.choice([kit.BARREL, kit.CRATE]), "N", x, y)
    for y in (9, 37):
        row(p, kit.COLUMN_LAMP, (6, 17, 28, 39), y)
    row(p, kit.COLUMN, (11, 22, 33), 37)
    for x, y in ((2, 13), (2, 34), (44, 13), (44, 31), (24, 47)):
        p.furniture(kit.COLUMN_LAMP, "N", x, y)


def around(p, x0, y0, w, h):
    """A dark band on the deck, around the edge of some water."""
    for x in range(x0, x0 + w):
        p.furniture(LINES["edge S"], "N", x, y0 - 1)
        p.furniture(LINES["edge N"], "N", x, y0 + h)
    for y in range(y0, y0 + h):
        p.furniture(LINES["edge E"], "N", x0 - 1, y)
        p.furniture(LINES["edge W"], "N", x0 + w, y)


def deck(p, R, rng):
    """Floor Б: benches in the north, blocks and a table for the judges in the west, springboards and the tower in the
    east, a paddling pool in the south."""
    x0, y0, w, h = BASIN
    p.fill(R["deck"], 0, 0, HALL, HALL)
    p.fill(R["void"], x0, y0, w, h)
    around(p, x0, y0, w, h)
    row_down(p, BLOCK, "W", x0 - 1, range(y0 + 1, y0 + h, LANE))
    for x in (15, 32):
        p.furniture(LADDER, "N", x, y0 - 1)
        p.furniture(LADDER, "S", x, y0 + h)
    row_down(p, SPRINGBOARD, "E", x0 + w - 1, (16, 30))
    p.furniture(GUARD, "N", 23, y0 - 2)
    p.furniture(GUARD, "S", 23, y0 + h + 1)
    row_down(p, REEL, "W", 0, (13, 15, 31, 33))
    for k in range(2):
        p.furniture(K.BIG_TABLE, "W", 0, 21 + 3 * k)
        for i in range(K.BIG_TABLE.size("W")[1]):
            p.furniture(K.CHAIR_PLAIN, "E", K.BIG_TABLE.size("W")[0], 21 + 3 * k + i)
    for y in (0, 2, 4):
        for x in range(8 if y == 0 else 2, 46, 2):
            if x % 14 not in (10, 11):                      # aisles from the doors
                p.furniture(kit.BENCH_SEAT, "N", x, y)
    x1, y1, w1, h1 = PADDLING
    around(p, x1, y1, w1, h1)
    for x in range(x1, x1 + w1):
        for y in range(y1, y1 + h1):
            p.furniture(LINES["bottom"], "N", x, y)
    p.furniture(K.SLIDE, "N", x1 + 2, y1 - 1 - K.SLIDE.size("N")[1] + 1)
    for x in (24, 28, 34, 42):
        for y in (41, 44):
            p.furniture(kit.BENCH_SEAT, "N", x, y)
    for x in range(6, 46, 6):
        p.furniture(K.DRAIN, "N", x, y0 - 3)
        p.furniture(K.DRAIN, "N", x, y0 + h + 2)
    for x, y in ((44, 9), (44, 37)):
        p.furniture(K.SPEAKER, "E", x, y)
    for x, y in ((1, 9), (1, 38), (47, 9), (47, 38), (22, 39), (38, 47)):
        p.furniture(kit.PLANT, "N", x, y)
    row(p, kit.COLUMN_LAMP, (7, 20, 28, 41), 7)
    row(p, kit.COLUMN_LAMP, (20, 31, 41), 39)
    for x, y in ((2, 18), (2, 29)):
        p.furniture(kit.COLUMN_LAMP, "N", x, y)


def tower(p, level, R, rng):
    """What there is of the diving tower over the deck. -> edges without a railing"""
    p.fill(R["tower"], *TOWER, 5, 5)
    p.fill(R["tower"], *BRIDGE)
    if level in PLATFORMS:
        x, y, w, h = PLATFORMS[level]
        p.fill(R["tower"], x, y, w, h)
        p.furniture(kit.COLUMN_LAMP, "N", x + w - 1, y + (h - 1 if level == 3 else 0))
        return {(x, y + k, "W") for k in range(h)}
    p.fill(R["catwalk"], *CATWALK)
    row(p, kit.COLUMN_LAMP, (6, 20, 34), CATWALK[1])
    x, y = CATWALK[:2]
    switches.place_in(p, x, y, 1, CATWALK[3], (x, y + 1))
    return set()


def beside_hall(b, level, hx, hy, R, seed):
    """What stands where the hall goes on into the wings, on Б and В."""
    f = b.floors[level]
    north, south = Place(f, hx, hy - FLAT_D, HALL, FLAT_D), Place(f, hx, hy + HALL, HALL, FLAT_D)
    if level == DECK:
        west = Place(f, hx - FLAT_D, hy, HALL, FLAT_D, swap=True)
        for p, core in ((north, 0), (west, None)):              # on the walls that we see
            for x in (17, 30, 44):
                p.furniture(kit.STEELWORK["lifebelt"], "N", x, 0)
            p.furniture(K.CLOCK, "N", 21, 0)
            for x in (13, 27, 34, 41) if core is None else (13, 20, 34, 41):
                p.furniture(kit.EMERGENCY_LAMP, "N", x, 0)
            for x in (15, 18, 28, 32, 42):
                p.furniture(kit.BENCH_SEAT, "N", x, 1 if core is None else 0)
            switches.place_in(p, 0, 0, HALL, FLAT_D, (24, 0))
        for x in (5, 14, 28, 34):
            south.furniture(kit.BENCH_SEAT, "S", x, FLAT_D - 1)
        east = Place(f, hx + HALL, hy, FLAT_D, HALL)
        for y in (4, 14, 30, 42):
            east.furniture(kit.BENCH_SEAT, "E", FLAT_D - 1, y)
        for p in (north, south):
            row(p, kit.COLUMN_LAMP, (16, 32), 3)
    else:
        for p, back, rows_ in ((north, "N", (2, 4)), (south, "S", (1, 3))):
            for y in rows_:
                for x in range(9, HALL - 1) if back == "N" else range(1, HALL - 9):
                    if x % 14 not in (10, 11):                  # aisles from the doors
                        p.furniture(K.THEATRE_SEATS, back, x, y)
        row(north, kit.EMERGENCY_LAMP, (13, 20, 27, 34, 41), 0)
        switches.place_in(north, 0, 0, HALL, FLAT_D, (24, 0))


def pool(b, hx, hy, floors, seed="pool", names=None):
    """Fill the courtyard whose north-west square is (hx, hy), and its wings. names: of these, by side."""
    R = hall_rooms()
    for level, f in enumerate(b.floors[:floors]):
        rng = random.Random(f"{seed}/{level}")
        for side in "NSWE":
            wing(f, level, side, hx, hy, FLOORS[level][side], "pool", seed, names and names[side], R["stairs"],
                 R["stands" if level == STANDS else "deck"])
        p, free = Place(f, hx, hy, HALL, HALL), set()
        if level == 0:
            under(p, R, rng)
        elif level == DECK:
            deck(p, R, rng)
        else:
            p.fill(R["void"], 0, 0, HALL, HALL)
            free = tower(p, level, R, rng)
        if level in (DECK, STANDS):
            beside_hall(b, level, hx, hy, R, seed)
        if level:
            fences(p, [R[k] for k in ("deck", "stands", "tower", "catwalk")], R["void"], (R["deck"],), free)
        cores(f, level, floors, hx, hy, R["well"], (hx + TOWER[0], hy + TOWER[1]))
    return R


def build_pool(floors=6, seed="pool"):
    return alone(pool, floors, seed)
