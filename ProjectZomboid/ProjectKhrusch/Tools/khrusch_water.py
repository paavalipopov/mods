"""The water station: a courtyard under one roof and its four wings, on six floors, where the block's water was made.

Two halls lie side by side with a dry spine between them. In squares of the whole, 49 x 49: the west hall has columns 0
to 19, the spine 20 to 28, the east hall 29 to 48. Water comes in at the top of the way down:

  - Г: eight long tanks, where mud sank to the bottom. They are as high as three floors, up to the roof. In the spine are
    vats, and a room with windows to both halls, from where it was all controlled.
  - Д and Е: bridges cross the halls high over the water, each at another place, and lead into the spine.
  - В: 24 filters, square pools with a bed of sand under the water, and a console for each. Some are dry.
  - Б: pumps, and the pipes that run through the whole hall.
  - А: the reservoir. Footways between four basins of still, clear water, and a forest of columns that stand in it.

The water is real for the game (tile_water.py): one can fill bottles there, and nobody can walk into it. Nobody who stands
in it can walk out either, so the railings of the bridges have a wire mesh that can't be climbed."""
import random

import khrusch_places as P
import kit
import kit_places as K
import switches
import tile_water
from khrusch_gen import Place
from khrusch_hall import HALL, alone, cores, fences, row, row_down, wing
from tbx import Room

MID = 22                                        # rows and columns 22 to 24 are the ways across: doors are in 23
WEST, SPINE, EAST = (0, 20), (20, 9), (29, 20)  # first column and width
ROOMS = (0, 15), (15, 17), (32, 17)             # the rooms of the spine from north to south: first row and depth
RESERVOIR, PUMPS, FILTERS, TANKS = range(4)     # floors
BRIDGES = {4: (8, 36), 5: (36, 8)}              # floor -> first row of the bridge in the west hall, and in the east one
START = 10, 23, TANKS                           # where a character starts who starts here
IN_SPINE = {FILTERS: ("washing", "pipes", "fitters"), TANKS: ("dosing", "control", "sludge"),
            4: ("samples", "rest", "gauges"), 5: ("air", "lookout", "papers")}
OWN = kit.WATERWORKS
_AT = tile_water.index()

FLOORS = [
    {"N": ([("lobby", 1), ("cloak", 1), ("workclothes", 2), ("showers", 1), ("medpost", 1), ("wc", 1)],
           [("stairs", 1), ("pumproom", 2), ("lobby", 1), ("switchroom", 2), ("cleaner", 1)]),
     "S": ([("lobby", 1), ("machineshop", 3), ("plumbers", 2), ("wc", 1)],
           [("chlorine", 3), ("lobby", 1), ("pumproom", 2), ("stairs", 1)]),
     "W": ([("cablestore", 3), ("electricians", 2), ("store", 1), ("wc", 1)],
           [("pumproom", 3), ("lobby", 1), ("chemfilters", 3)]),
     "E": ([("lobby", 1), ("reagents", 3), ("store", 2), ("wc", 1)],
           [("chemfilters", 3), ("lobby", 1), ("pumproom", 3)])},
    {"N": ([("workclothes", 3), ("showers", 2), ("staff", 1), ("wc", 1)],
           [("stairs", 1), ("switchroom", 2), ("lobby", 1), ("relayroom", 2), ("store", 1)]),
     "S": ([("dining", 3), ("kitchen", 2), ("drystore", 1), ("wc", 1)],
           [("compressors", 3), ("lobby", 1), ("compressors", 2), ("stairs", 1)]),
     "W": ([("machineshop", 3), ("weldshop", 2), ("store", 1), ("wc", 1)],
           [("switchroom", 3), ("lobby", 1), ("switchroom", 3)]),
     "E": ([("plumbers", 2), ("cablestore", 3), ("cleaner", 1), ("wc", 1)],
           [("heaters", 3), ("lobby", 1), ("pumproom", 3)])},
    {"N": ([("laboratory", 3), ("reagents", 2), ("office", 1), ("wc", 1)],
           [("stairs", 1), ("laboratory", 2), ("lobby", 1), ("reagents", 2), ("store", 1)]),
     "S": ([("instruments", 3), ("store", 2), ("staff", 1), ("wc", 1)],
           [("chemfilters", 3), ("lobby", 1), ("reagents", 2), ("stairs", 1)]),
     "W": ([("chlorine", 3), ("gasmasks", 2), ("staff", 1), ("wc", 1)],
           [("laboratory", 3), ("lobby", 1), ("office", 3)]),
     "E": ([("chemfilters", 3), ("pumproom", 3), ("wc", 1)], [("reagents", 3), ("lobby", 1), ("chemfilters", 3)])},
    {"N": ([("dispatcher", 2), ("engineer", 1), ("office", 2), ("archive", 1), ("wc", 1)],
           [("stairs", 1), ("dispatcher", 2), ("lobby", 1), ("instruments", 2), ("store", 1)]),
     "S": ([("changing", 3), ("showers", 2), ("staff", 1), ("wc", 1)],
           [("store", 3), ("lobby", 1), ("fanroom", 2), ("stairs", 1)]),
     "W": ([("drawingoffice", 4), ("engineer", 1), ("copying", 1), ("wc", 1)], [("staff", 3), ("lobby", 1), ("office", 3)]),
     "E": ([("machineshop", 3), ("store", 2), ("cleaner", 1), ("wc", 1)], [("pumproom", 3), ("lobby", 1), ("pumproom", 3)])},
    {"N": ([("class", 2), ("library", 2), ("cdclass", 2), ("wc", 1)],
           [("stairs", 1), ("office", 2), ("lobby", 1), ("meetings", 3)]),
     "S": ([("dining", 4), ("kitchen", 2), ("wc", 1)], [("billiards", 3), ("lobby", 1), ("chess", 2), ("stairs", 1)]),
     "W": ([("personnel", 2), ("accounts", 2), ("typists", 2), ("wc", 1)],
           [("office", 1), ("lobby", 1), ("office", 3), ("archive", 2)]),
     "E": ([("dorm", 1), ("dorm", 1), ("dorm", 1), ("dormkitchen", 1), ("dorm", 1), ("dorm", 1), ("wc", 1)],
           [("staff", 2), ("store", 3), ("lobby", 1), ("cleaner", 1)])},
    {"N": ([("director", 2), ("secretary", 1), ("accounts", 2), ("personnel", 1), ("wc", 1)],
           [("stairs", 1), ("meetings", 2), ("lobby", 1), ("archive", 2), ("store", 1)]),
     "S": ([("fanroom", 3), ("store", 2), ("staff", 1), ("wc", 1)],
           [("fanroom", 3), ("lobby", 1), ("store", 2), ("stairs", 1)]),
     "W": ([("fanroom", 3), ("electricians", 2), ("store", 1), ("wc", 1)],
           [("store", 2), ("fanroom", 3), ("lobby", 1), ("cleaner", 1)]),
     "E": ([("dorm", 1), ("dorm", 1), ("dormkitchen", 1), ("dorm", 1), ("dorm", 1), ("showers", 1), ("wc", 1)],
           [("dorm", 1), ("lobby", 1), ("dorm", 1), ("dorm", 1), ("staff", 1), ("dorm", 1), ("dorm", 1)])},
]


def hall_rooms():
    grime = dict(grime_floor=kit.GRIME_FLOOR_DARK)
    return {
        "water": Room("Water", "khruschbasin", (70, 120, 140), kit.W_UTILITY, kit.F_UTILITY),
        "reservoir": Room("Reservoir", "khruschwater", (140, 150, 150), kit.W_UTILITY, kit.F_DIRTY, **grime),
        "pumps": Room("Pump hall", "metalfabrication", (120, 130, 135), kit.W_FACTORY, kit.F_FACTORY, **grime),
        "filters": Room("Filter hall", "khruschwater", (160, 190, 185), kit.W_LAUNDRY, kit.F_UTILITY),
        "tanks": Room("Settling tanks", "khruschwater", (150, 160, 140), kit.W_UTILITY, kit.F_DIRTY),
        "bridge": Room("Bridge", "khruschwater", (170, 120, 90), kit.W_UTILITY, kit.F_BRIDGE),
        "stairs": Room("Station stairs", "hallway", (120, 190, 170), kit.W_UTILITY, kit.F_UTILITY),
        "void": P.open_space(kit.W_UTILITY),
        "well": kit.rooms()["well"],
    }


def _floor_piece(what):
    return kit._f(f"kerb {what[1]}", layer="FloorFurniture", N=[(0, 0, f"{tile_water.FLOORS}_{_AT[what]:03d}")])


KERBS = {side: _floor_piece(("rim", side)) for side in tile_water.RIMS}


def basin(p, room, x0, y0, w, h, kind):
    """A basin that is full to a hand below its edge. room: None for a dry one, where one can walk"""
    if room:
        p.fill(room, x0, y0, w, h)
    for j in range(h):
        for i in range(w):
            edge = ("N" if j == 0 else "") + ("W" if i == 0 else "")
            n = tile_water.N
            what = kind, edge, i % n if edge in ("", "N") else 0, j % n if edge in ("", "W") else 0
            p.f.paving[p.sq(x0 + i, y0 + j)] = f"{tile_water.FLOORS}_{_AT[what]:03d}"
    for x in range(x0, x0 + w):
        p.furniture(KERBS["S"], "N", x, y0 - 1)
        p.furniture(KERBS["N"], "N", x, y0 + h)
    for y in range(y0, y0 + h):
        p.furniture(KERBS["E"], "N", x0 - 1, y)
        p.furniture(KERBS["W"], "N", x0 + w, y)
    for side, x, y in (("SE", x0 - 1, y0 - 1), ("SW", x0 + w, y0 - 1), ("NE", x0 - 1, y0 + h), ("NW", x0 + w, y0 + h)):
        p.furniture(KERBS[side], "N", x, y)


def on_walls(p, lamps, belts=()):
    """On the two walls of the hall that we see, between the windows of the rooms behind them."""
    for k in lamps:
        p.furniture(kit.EMERGENCY_LAMP, "N", k, 0)
        p.furniture(kit.EMERGENCY_LAMP, "W", 0, k)
    for k in belts:
        p.furniture(kit.STEELWORK["lifebelt"], "N", k, 0)
        p.furniture(kit.STEELWORK["lifebelt"], "W", 0, k)


def pipeline(p, x, y0, y1, rng):
    """A thick pipe from north to south, which comes out of the floor and goes back into it."""
    p.furniture(OWN["Water main, end"], "W", x, y0)
    p.furniture(OWN["Water main, end"], "E", x, y1)
    valve, riser = rng.sample(range(y0 + 1, y1), 2)
    for y in range(y0 + 1, y1):
        p.furniture(OWN["Water main" + (", valve" if y == valve else ", riser" if y == riser else "")], "W", x, y)


# ---------------------------------------------------------------------------------------
# The halls
# ---------------------------------------------------------------------------------------
def reservoir(p, R, rng):
    p.fill(R["reservoir"], 0, 0, HALL, HALL)
    for x, w in ((3, 19), (25, 21)):
        for y, h in ((3, 19), (25, 21)):
            basin(p, R["water"], x, y, w, h, "clear")
    for x in (5, 10, 15, 20, 27, 32, 37, 42):
        row_down(p, OWN["Column in water"], "N", x, (5, 10, 15, 20, 27, 32, 37, 42))
    on_walls(p, (3, 10, 17, 31, 38, 45), (20, 34))
    for x, y in ((1, 1), (47, 1), (1, 47), (47, 47), (22, 12), (24, 34), (12, 24), (35, 22), (47, 24), (24, 47)):
        p.furniture(kit.COLUMN_LAMP, "N", x, y)
    switches.place_in(p, 0, 0, HALL, HALL, (MID + 1, 0))


def pumps(p, R, rng):
    """Big pumps in rows, two lines of pipes through the hall, blowers in the east, cabinets in the north."""
    p.fill(R["pumps"], 0, 0, HALL, HALL)
    for x in (3, 11, 41):
        row_down(p, OWN["Big pump"], "N", x, (5, 11, 17, 27, 33, 39))
    row_down(p, kit.power("compressor"), "N", 34, (5, 17, 27, 39))
    row_down(p, kit.power("water filter"), "N", 34, (11, 33))
    for x in (18, 30):
        for y0, y1 in ((3, 11), (14, 21), (25, 33), (36, 45)):
            pipeline(p, x, y0, y1, rng)
    for x, y in ((8, 9), (8, 21), (8, 31), (8, 43), (38, 9), (38, 21), (38, 31), (38, 43), (24, 9), (24, 39)):
        p.furniture(OWN["Concrete column"], "N", x, y)
    row(p, kit.SWITCHGEAR, (22, 25), 16)
    row(p, kit.SWITCHGEAR, (22, 25), 30)
    row(p, kit.COLUMN_LAMP, (16, 32), 2)
    row(p, kit.COLUMN_LAMP, (1, 16, 32, 47), 24)
    row(p, kit.COLUMN_LAMP, (8, 24, 38), 46)
    for x, y in ((1, 8), (1, 30), (47, 13), (47, 36), (21, 45), (27, 4)):
        p.furniture(rng.choice([kit.CRATE, kit.BARREL, kit.TOOL_CABINET]), "N", x, y)
    on_walls(p, (3, 10, 17, 31, 38, 45))
    switches.place_in(p, 0, 0, HALL, HALL, (MID + 1, 0))


def filters(p, R, rng):
    for (x0, w), name in ((WEST, "west"), (EAST, "east")):
        p.fill(R["filters"], x0, 0, w, HALL)
        dry = rng.sample(range(12), 2)
        for k, y in enumerate((2, 9, 16, 26, 33, 40)):
            for c, x in enumerate((x0 + 2, x0 + 12)):
                empty = 2 * k + c in dry
                basin(p, None if empty else R["water"], x, y, 6, 5, "sand" if empty else "green")
            p.furniture(OWN["Filter console"], "W", x0 + 8, y + 2)
            p.furniture(OWN["Filter console"], "E", x0 + 11, y + 2)
        for y in (7, 14, 31, 38, 46):
            p.furniture(kit.COLUMN_LAMP, "N", x0 + 9 + y % 2, y)
    on_walls(p, (3, 10, 17), (6,))
    row(p, kit.EMERGENCY_LAMP, (31, 38, 45), 0)
    row_down(p, kit.EMERGENCY_LAMP, "W", 0, (31, 38, 45))
    for x0, w in (WEST, EAST):
        switches.place_in(p, x0, 0, w, HALL, (x0 if x0 == 0 else x0 + w - 1, MID + 1))


def tanks(p, R, rng):
    for x0, w in (WEST, EAST):
        p.fill(R["tanks"], x0, 0, w, HALL)
        for x in (x0 + 2, x0 + 11):
            for y, h in ((3, 18), (26, 20)):
                basin(p, R["water"], x, y, 7, h, "murky")
                row(p, OWN["Overflow"], range(x, x + 7), y + h - 2)
                at = rng.randrange(y + 2, y + h - 5)
                for i in range(7):
                    p.furniture(OWN["Scraper" + {0: ", west end", 6: ", east end"}.get(i, "")], "N", x + i, at)
        for y in (2, 14, 21, 25, 35, 46):
            p.furniture(kit.COLUMN_LAMP, "N", x0 + 9 + (y > 20), y)
        for x, y in ((x0 + 5, 1), (x0 + 14, 47), (x0 + 3, 47)):
            p.furniture(K.PARK_BENCH, "N", x, y)
    on_walls(p, (3, 10, 17), (6, 13))
    row(p, kit.EMERGENCY_LAMP, (31, 38, 45), 0)
    row_down(p, kit.EMERGENCY_LAMP, "W", 0, (31, 38, 45))
    for x0, w in (WEST, EAST):
        switches.place_in(p, x0, 0, w, HALL, (x0 if x0 == 0 else x0 + w - 1, MID + 1))


def bridges(p, level, R):
    p.fill(R["void"], 0, 0, HALL, HALL)
    for (x0, w), y in zip((WEST, EAST), BRIDGES[level]):
        p.fill(R["bridge"], x0, y, w, 3)
        row(p, kit.COLUMN_LAMP, (x0 + 4, x0 + 14), y)
        switches.place_in(p, x0, y, w, 3, (x0 if x0 == 0 else x0 + w - 1, y + 1))


# ---------------------------------------------------------------------------------------
# The spine: three rooms, one behind the other
# ---------------------------------------------------------------------------------------
W_TILES, PAINTED = kit.W_LAUNDRY, kit.PLACE_PAINTS["mint"]
GREY, CHECKS, BROWN = (kit._e("floors", name, Floor=f"floors_interior_tilesandwood_01_{n:03d}")
                       for name, n in (("grey linoleum", 28), ("pale green tiles", 21), ("brown linoleum", 34)))


def washing(q, rng):
    """Pumps that sent water back through the sand."""
    for y in (2, 6, 10):
        q.furniture(OWN["Big pump"], "N", 1, y)
    row_down(q, kit.power("pump"), "N", 6, (2, 11))
    q.furniture(kit.TOOL_CABINET, "N", 7, 0)


def pipes(q, rng):
    pipeline(q, 1, 1, 6, rng)
    pipeline(q, 1, 10, 15, rng)
    pipeline(q, 7, 1, 6, rng)
    pipeline(q, 7, 10, 15, rng)
    for y in (3, 13):
        q.furniture(kit.COLUMN_LAMP, "N", 4, y)


def fitters(q, rng):
    for y in (2, 6, 10):
        q.furniture(kit.WORKBENCH, "N", 3, y)
    row_down(q, kit.METAL_SHELF, "W", 0, (1, 4, 11, 13))
    row(q, kit.TOOL_CABINET, (6,), 0)
    for x, y in ((7, 3), (7, 4), (7, 11), (6, 15), (7, 15)):
        q.furniture(rng.choice([kit.CRATE, kit.BOXES, kit.BARREL]), "N", x, y)


def dosing(q, rng):
    """What made the mud clot and sink: alum, stirred into vats."""
    for y in (2, 9):
        row(q, OWN["Mixing vat"], (1, 6), y)
    row(q, kit.PALLET_FULL, (1, 2, 7), 5)
    row(q, kit.BARREL, (1, 2, 6), 12)
    q.furniture(kit.COLUMN_LAMP, "N", 4, 5)


def control(q, rng):
    """Boards along the north, desks with telephones, and windows to both halls."""
    for x, name in ((0, "control board, network"), (5, "control board, boiler")):
        q.furniture(kit.power(name), "N", x, 0)
    for y in (4, 12):
        for x in (1, 5):
            q.furniture(K.OFFICE_DESK, "N", x, y)
            q.furniture(K.OFFICE_CHAIR, "S", x + 1, y + 1)
            q.furniture(K.PHONE_BLACK, "N", x, y)
    q.furniture(K.BIG_TABLE, "N", 3, 9)
    q.furniture(K.CHAIR_PLAIN, "S", 3, 10)
    q.furniture(K.CHAIR_PLAIN, "S", 4, 10)


def sludge(q, rng):
    for y in (2, 6, 12):
        q.furniture(OWN["Big pump"], "N", 1, y)
    row_down(q, kit.power("pump"), "N", 6, (3, 13))
    row(q, kit.BARREL, (7, 8), 15)


def samples(q, rng):
    """Bottles from every tank, every two hours."""
    for y in (3, 12):
        for x in (1, 5):
            q.furniture(kit.STEEL_BENCH, "N", x, y)
            q.furniture(K.MICROSCOPE, "N", x, y)
            q.furniture(K.BAR_STOOL, "S", x + 1, y + 1)
    q.furniture(K.INSTRUMENTS, "N", 5, 0)
    q.furniture(kit.SINK_BIG, "N", 1, 0)
    q.furniture(K.FRIDGE_STEEL, "N", 8, 0)


def rest(q, rng):
    """Where the shift slept, in turns."""
    for y in (2, 5, 11, 14):
        q.furniture(K.CAMP_BED, "W", 0, y)
        q.furniture(K.CAMP_BED, "E", 7, y)
    q.furniture(K.BIG_TABLE, "N", 3, 8)
    row(q, K.CHAIR_PLAIN, (3, 4), 9, "S")
    row(q, K.CLOTHES_LOCKER, (1, 2), 0)


def gauges(q, rng):
    for y in (2, 7, 12):
        q.furniture(kit.STEEL_BENCH, "N", 2, y)
        q.furniture(K.OFFICE_CHAIR, "S", 3, y + 1)
    row_down(q, kit.METAL_SHELF, "W", 0, (3, 6, 9, 12))
    for x, y in ((6, 2), (7, 2), (6, 10), (7, 14)):
        q.furniture(rng.choice([kit.CRATE, kit.BOXES]), "N", x, y)


def air(q, rng):
    for y in (2, 6, 11):
        row(q, K.FILTER_UNIT, (1, 3, 5), y)
    q.furniture(kit.power("compressor"), "N", 1, 8)
    row(q, K.DUCT, (1, 3, 6), 0)


def lookout(q, rng):
    """Chairs at the windows. People came here to look at the water."""
    for y in range(2, 15, 2):
        if y != 8:
            q.furniture(K.CHAIR_PLAIN, "E", 1, y)
            q.furniture(K.CHAIR_PLAIN, "W", 7, y)
    for y in (4, 12):
        q.furniture(K.ROUND_TABLE, "N", 4, y)
    row(q, kit.PLANT, (0, 8), 0)
    row(q, kit.PLANT, (0, 8), 16)


def papers(q, rng):
    for y in (2, 5, 10, 13):
        row(q, K.FILES, (1, 2, 3, 6, 7), y)
    q.furniture(K.OFFICE_DESK, "N", 6, 7)
    q.furniture(K.OFFICE_CHAIR, "S", 7, 8)


# What each room is called, its name for loot, walls, floor, and what furnishes it
SPINE_ROOMS = {
    "washing": ("Washing pumps", "metalfabrication", W_TILES, kit.F_UTILITY, washing),
    "pipes": ("Pipe gallery", "khruschwater", W_TILES, kit.F_BRIDGE, pipes),
    "fitters": ("Fitters", "metalfabrication", kit.W_UTILITY, kit.F_UTILITY, fitters),
    "dosing": ("Dosing", "khruschwater", W_TILES, kit.F_UTILITY, dosing),
    "control": ("Station control", "controlroom", PAINTED, CHECKS, control),
    "sludge": ("Sludge pumps", "khruschwater", kit.W_UTILITY, kit.F_DIRTY, sludge),
    "samples": ("Samples", "laboratory", W_TILES, CHECKS, samples),
    "rest": ("Shift room", "breakroom", PAINTED, BROWN, rest),
    "gauges": ("Gauges", "electronicsstorage", PAINTED, GREY, gauges),
    "air": ("Station air", "factorystorage", kit.W_UTILITY, kit.F_UTILITY, air),
    "lookout": ("Lookout", "breakroom", PAINTED, BROWN, lookout),
    "papers": ("Station papers", "officestorage", PAINTED, BROWN, papers),
}


def spine(p, level, seed):
    x0, w = SPINE
    doors = [[], [], []]                        # of each room: (x, y, side)
    doors[0].append((MID + 1, 0, None))         # from the north wing, whose lobby has the door
    doors[2].append((MID + 1, HALL - 1, None))
    for k in (1, 2):                            # from room to room
        doors[k].append((x0 + 4, ROOMS[k][0], "N"))
    if level in BRIDGES:
        west, east = BRIDGES[level]
        doors[0 if west < 20 else 2].append((x0, west + 1, "W"))
        doors[0 if east < 20 else 2].append((x0 + w - 1, east + 1, "E"))
    else:
        for k, y in enumerate((7, MID + 1, 41)):
            doors[k] += [(x0, y, "W"), (x0 + w - 1, y, "E")]
    for k, ((y0, h), kind) in enumerate(zip(ROOMS, IN_SPINE[level])):
        name, internal, walls, floor, furnish = SPINE_ROOMS[kind]
        p.fill(Room(f"{name} {level}", internal, (180, 190, 180), walls, floor), x0, y0, w, h)
        for x, y, side in doors[k]:
            if side:
                p.door(x, y, side, tile=kit.DOOR_SECTION, frame=kit.FRAME_DARK)
        used = {(y, side) for _, y, side in doors[k]}
        for y in range(y0 + 1, y0 + h - 1):
            if (y - y0) % 4 in (1, 2):          # pairs of steel windows to the halls
                for x, side in ((x0, "W"), (x0 + w - 1, "E")):
                    if (y, side) not in used:
                        p.window(x, y, side, tile=kit.WINDOW_METAL, curtains=None)
        q = Place(p.f, p.x0 + x0, p.y0 + y0, w, h)
        furnish(q, random.Random(f"{seed}/{level}/{kind}"))
        x, y, _ = doors[k][0]
        switches.place_in(q, 0, 0, w, h, (x - x0, y - y0))


def station(b, hx, hy, floors, seed="water", names=None):
    """Fill the courtyard whose north-west square is (hx, hy), and its wings. names: of these, by side."""
    R = hall_rooms()
    for level, f in enumerate(b.floors[:floors]):
        rng = random.Random(f"{seed}/{level}")
        for side in "NSWE":
            wing(f, level, side, hx, hy, FLOORS[level][side], "water", seed, names and names[side], R["stairs"])
        p = Place(f, hx, hy, HALL, HALL)
        if level in BRIDGES:
            bridges(p, level, R)
        else:
            (reservoir, pumps, filters, tanks)[level](p, R, rng)
        if level in IN_SPINE:
            spine(p, level, seed)
        fences(p, [R[k] for k in ("reservoir", "filters", "tanks", "bridge", "water")], R["void"], rail=kit.RAILING_MESH)
        cores(f, level, floors, hx, hy, R["well"])
    return R


def build_station(floors=6, seed="water"):
    return alone(station, floors, seed)
