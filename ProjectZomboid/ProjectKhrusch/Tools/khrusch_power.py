"""The combined heat and power plant. A courtyard holds the plant itself, and its four wings (khrusch_places.py,
"plant north" and so on) the workshops, water treatment and offices that belong to it.

In squares of the courtyard, 49 x 49, seen from the south-east:

  - Columns 0-34, against the north and the west wing, the plant:
      rows 0-19    boiler hall, open from the ground to the roof: three boilers five floors high, with
                   gratings around them on every floor and flights of steel stairs between the first two
      rows 20-25   between the halls: stairs in the west, then coal mills, switchgear, the control room,
                   tanks for boiler water, the coal belts, fans, one above the other
      rows 26-39   turbine hall: condensers on the ground floor, above them two turbines, a gallery and a
                   bridge crane. It is four floors high; its roof, with the name of the plant, can be walked on
  - Columns 35-48, the yard: a cooling tower, the chimney, coal with trolleys, and the belt that carries it
    up into the plant. Rows 40-48: transformers behind a fence, oil tanks.

It faces one way only, as most of its machines (tile_power.py) were drawn from one side. The wings lead in
through their "lobby" in the middle, on every floor in the north and in the west."""
import random

import kit
import kit_places as K
import khrusch_farm as Farm
import khrusch_gen as G
import khrusch_places as P
import khrusch_rooms as rooms
import switches
import tile_power
from khrusch_gen import Place, WING_L
from tbx import Room

W, BAY, SETS, DEPTH = 35, 20, 26, 40            # columns of the plant; rows where its parts begin and where it ends
TURBINE_FLOORS = 4                              # floors of the turbine hall
BOILERS, B_W, B_D = ((3, 4), (14, 4), (25, 4)), 7, 8
TURBINES = ((3, 31), (19, 31))
FLIGHTS, FLIGHT_Y = (11, 12), 5                 # columns of the flights from even and from odd floors; where they land
HALL_FLIGHT = 33, 28                            # the one from the condensers to the turbines
BRIDGE, BALCONY = (22, 23), (32, 33, 34)        # columns of the ways over to the rooms, on floor В the other one
TOWER, CHIMNEY, FLUE, CONVEYOR, HOPPER = (36, 1), (41, 15), (35, 16), (35, 22), (45, 24)
LEVELS = 9                                      # floors that the chimney needs
START = 17, 33, 1                               # where a character starts who starts here: beside the turbines
RAIL = P.RAIL

F_TILES = kit._e("floors", "brown and ochre tiles", Floor="floors_interior_tilesandwood_01_006")
GRAVEL = ["blends_street_01_48", "blends_street_01_53", "blends_street_01_54", "blends_street_01_55"]
COAL_DUST = ["blends_street_01_80", "blends_street_01_85"]


def plant_rooms(tag):
    def room(label, internal, colour, wall, floor, **kw):
        return Room(f"{label} {tag}", internal, colour, wall, floor, **kw)
    paint, dirt = kit.PLACE_PAINTS["mint"], dict(grime_floor=kit.GRIME_FLOOR_DARK)
    return {
        "boilers": room("Boiler hall", "metalfabrication", (190, 130, 110), kit.W_FACTORY, kit.F_FACTORY, **dirt),
        "deck": room("Boiler deck", "metalfabrication", (170, 120, 90), kit.W_FACTORY, kit.F_BRIDGE),
        "void": P.open_space(kit.W_FACTORY),
        "stairs": room("Plant stairs", "hallway", (120, 190, 170), kit.W_FACTORY, kit.F_UTILITY),
        "well": kit.rooms()["well"],
        "condensers": room("Condensers", "metalfabrication", (140, 170, 180), kit.W_FACTORY, kit.F_FACTORY, **dirt),
        "turbines": room("Turbine hall", "metalfabrication", (160, 190, 170), paint, F_TILES),
        "gallery": room("Turbine hall gallery", "metalfabrication", (170, 120, 90), paint, kit.F_BRIDGE),
        "open": P.open_space(paint),
        "mills": room("Coal mills", "metalfabrication", (120, 110, 105), kit.W_UTILITY, kit.F_DIRTY, **dirt),
        "switchgear": room("Switchgear", "electronicsstorage", (190, 180, 110), kit.W_UTILITY, rooms.F_DARK),
        "relays": room("Relays", "electronicsstorage", (190, 190, 130), paint, rooms.F_GREY),
        "control": room("Control room", "controlroom", (170, 200, 210), paint, rooms.F_CHECKS),
        "shift": room("Shift supervisor", "office", (200, 170, 140), paint, rooms.F_PARQUET),
        "deaerators": room("Boiler water", "metalfabrication", (150, 180, 200), kit.W_FACTORY, kit.F_FACTORY, **dirt),
        "coal": room("Coal belts", "metalfabrication", (110, 100, 95), kit.W_UTILITY, kit.F_DIRTY, **dirt),
        "fans": room("Fans", "metalfabrication", (140, 160, 175), kit.W_UTILITY, kit.F_FACTORY, **dirt),
    }


def machine(p, level, name, x, y):
    """A machine, or its part on this floor."""
    p.furniture(kit.power(name, level), "N", x, y)


def _row(p, item, xs, y, against="N"):
    for x in xs:
        p.furniture(item, against, x, y)


# ---------------------------------------------------------------------------------------
# Floors, railings, stairs
# ---------------------------------------------------------------------------------------
def railings(p, R, free):
    """Railings wherever a floor ends over the open space. free: edges (x, y, "N" or "W") without one."""
    space = R["void"], R["open"]
    walk = R["deck"], R["gallery"], R["turbines"]
    boiler = {(x + i, y + j) for x, y in BOILERS for i in range(B_W) for j in range(B_D)}

    def at(x, y):
        return p.f.room_at(p.x0 + x, p.y0 + y) if 0 <= x < W and 0 <= y < DEPTH else None
    for y in range(DEPTH):
        for x in range(W):
            for side, q in (("N", (x, y - 1)), ("W", (x - 1, y))):
                a, b = at(x, y), at(*q)
                if a is b or a not in space + walk or b not in space + walk:
                    continue
                hole = (x, y) if a in space else q
                bare = (a in walk and b in walk) or (a in space and b in space) or (x, y, side) in free
                P.edge_wall(p, x, y, side, {} if bare or hole in boiler else RAIL.walls)


def flight(p, x, y):
    """Steel stairs that climb north over (x, y + 1 .. y + 3) and land on (x, y) one floor up."""
    f, (x, y) = p.f, p.sq(x, y)
    f.stairs(x, y, "N")
    for off in (0, 1):
        f.furniture(RAIL.slope, "W", x + off, y + 1)


def hole(p, room, x, y):
    """The opening over a flight. -> edges that stay free: where one steps off."""
    p.fill(room, x, y + 1, 1, 3)
    return {(x, y + 1, "N")}


def glazing(p, level, floors):
    """Steel windows in the walls that face the yards."""
    def glass(x, y, side):
        if p.edge(x, y, side) not in p.f.openings:
            p.window(x, y, side, tile=kit.WINDOW_METAL, curtains=None)
    for y in range(1, BAY - 1):                 # boiler hall
        if y % 4 != 0 and (level or y < 10):
            glass(W - 1, y, "E")
    if level not in (0, 4):                     # the belt comes in on Д
        for y in range(BAY + 1, SETS - 1):
            glass(W - 1, y, "E")
    if level < TURBINE_FLOORS:
        for y in range(SETS + 1, DEPTH - 1):
            if y % 4 != 1:
                glass(W - 1, y, "E")
        for x in range(1, W - 1):
            if x % 4 != 3:
                glass(x, DEPTH - 1, "S")


# ---------------------------------------------------------------------------------------
# Boiler hall
# ---------------------------------------------------------------------------------------
def boiler_hall(p, level, floors, R, rng):
    """-> edges that need no railing."""
    top, free = floors - 1, set()
    if level == 0:
        p.fill(R["boilers"], 0, 0, W, BAY)
    else:
        p.fill(R["void"], 0, 0, W, BAY)
        for rect in ((0, 2, W, 2), (0, 12, W, 2), (0, 2, 3, BAY - 2), (10, 4, 4, 8), (21, 4, 4, 8), (32, 4, 3, 8),
                     (22, 0, 3, 2)):
            p.fill(R["deck"], *rect)
        if level == top:                        # above the boilers
            p.fill(R["deck"], 0, 2, W, 12)
        way = BALCONY if level == 2 else BRIDGE
        p.fill(R["deck"], way[0], 14, len(way), BAY - 14)
        x = FLIGHTS[(level - 1) % 2]
        free |= hole(p, R["void"], x, FLIGHT_Y)
        if level < top:                         # beside the next flight, which has its own railing
            free |= {(max(FLIGHTS), FLIGHT_Y + k, "W") for k in (1, 2, 3)}
    if level < top:
        flight(p, FLIGHTS[level % 2], FLIGHT_Y)
        for k, (x, y) in enumerate(BOILERS):
            machine(p, level, "boiler", x, y)
            if level == 0:
                p.furniture(kit.power(f"number {k + 1}"), "N", x + 2, y + B_D - 1)
    else:
        for x, y in BOILERS:
            machine(p, 0, "steam drum", x, y + 2)
    for x in (5, 16, 27, 34):                   # what carries the gratings in front of the boilers
        p.furniture(kit.COLUMN_LAMP, "N", x, 14)
    if level == 0:
        boiler_floor(p, rng)
    for x in (3, 10, 17, 31):                   # clear of the windows of the wing behind
        p.furniture(kit.EMERGENCY_LAMP, "N", x, 0)
    sign(p, "helmet", "N", 24, 0)
    switches.place_in(p, 0, 2, 1, 10, (0, 11))
    if 0 < level < top:                         # what the shift left on the gratings
        for item, side, x, y in ((kit.TOOL_CABINET, "W", 0, 4), (kit.TALL_LOCKER, "W", 0, 6), (kit.CRATE, "N", 34, 5),
                                 (kit.BARREL, "N", 34, 6), (kit.TOOL_CABINET, "E", 34, 9), (K.FIRE_CART, "N", 13, 4),
                                 (kit.BENCH_SEAT, "W", 0, 9), (kit.CRATE, "N", 21, 4), (kit.BARREL, "N", 32, 8)):
            if rng.random() < 0.55:
                p.furniture(item, side, x, y)
    return free


def sign(p, name, side, x, y):
    """One of the plates painted on the walls, two squares wide."""
    p.furniture(kit.SIGNS[name], side, x, y)


def boiler_floor(p, rng):
    """What stands about in front of the boilers and behind them."""
    for x in (5, 14, 27):
        machine(p, 0, "fan", x, 0)
    _row(p, kit.power("narrow track"), range(1, 31), 17)
    for x in (7, 18):
        p.furniture(kit.power("coal trolley"), "N", x, 17)
    for x in (10, 21, 30):
        machine(p, 0, "heap of coal, small", x, 14 if x != 21 else 15)
    _row(p, kit.TALL_LOCKER, (8, 9, 10, 11), 19, "S")
    p.furniture(kit.WORKBENCH, "S", 16, 19)
    p.furniture(kit.TOOL_CABINET, "S", 18, 19)
    p.furniture(K.FIRE_CART, "S", 20, 19)
    p.furniture(kit.BENCH_SEAT, "S", 27, 19)
    for x, y in ((29, 19), (30, 19), (33, 18)):
        p.furniture(rng.choice([kit.BARREL, kit.CRATE]), "N", x, y)
    _row(p, kit.power("pump"), (25, 28), 16)


# ---------------------------------------------------------------------------------------
# The rooms between the halls
# ---------------------------------------------------------------------------------------
def steel_door(p, x, y, side, tile=None):
    p.door(x, y, side, tile=tile or kit.DOOR_SECTION, frame=kit.FRAME_DARK)


def bay(p, level, floors, R, rng):
    p.fill(R["stairs"], 0, BAY, 7, 6)
    G.stair_core(p.f, level, floors - 1, *p.sq(1, BAY), {"well": R["well"]}, rail=RAIL)
    steel_door(p, 0, BAY, "N")                  # to the boilers
    if level in (0, 1, 3, 4):                   # to the turbines, the gallery, the roof
        steel_door(p, 0, SETS - 1, "S")
    steel_door(p, 6, 24, "E")
    sign(p, "boilers", "N", 1, BAY)
    sign(p, ("mills", "switchroom", "control", "deaerators", "coal", "filters")[level], "N", 4, BAY)
    p.furniture(kit.EMERGENCY_LAMP, "N", 3, BAY)
    p.furniture(kit.EMERGENCY_LAMP, "W", 0, 21)
    p.furniture(kit.LIGHT_SWITCH, "W", 0, 24)
    (mills, electrical, control_room, boiler_water, coal_belts, dust_fans)[level](p, level, R, rng)


def lamps(p, xs, y=BAY):
    for x in xs:
        p.furniture(kit.EMERGENCY_LAMP, "N", x, y)


def mills(p, level, R, rng):
    p.fill(R["mills"], 7, BAY, 28, 6)
    steel_door(p, 13, BAY, "N")
    steel_door(p, 27, BAY, "N")
    steel_door(p, 20, SETS - 1, "S")
    steel_door(p, W - 1, 24, "E")
    for x in (8, 16, 22):
        machine(p, 0, "coal mill", x, BAY + 1)
    for x, y in ((29, 21), (29, 23), (32, 21)):
        p.furniture(kit.power("pump"), "N", x, y)
    machine(p, 0, "heap of coal, small", 14, 23)
    lamps(p, (10, 18, 24, 31))
    sign(p, "boilers", "N", 14, BAY)
    sign(p, "boilers", "N", 28, BAY)
    switches.place_in(p, 7, BAY, 28, 6, (7, 24))


def electrical(p, level, R, rng):
    p.fill(R["switchgear"], 7, BAY, 14, 6)
    p.fill(R["relays"], 21, BAY, 14, 6)
    steel_door(p, 21, 23, "W")
    steel_door(p, BRIDGE[0], BAY, "N")
    steel_door(p, 15, SETS - 1, "S")
    steel_door(p, 29, SETS - 1, "S")
    _row(p, kit.SWITCHGEAR, (8, 11, 14, 17), BAY)
    _row(p, kit.SWITCHGEAR, (9, 12, 16), 22)
    p.furniture(K.FIRE_CART, "S", 18, 25)
    kinds = ("protection", "protection", "recorders", "generator")
    for y in (20, 22):                          # rows of boards, one can walk around them
        for x in range(25, 33):
            p.furniture(kit.power(f"control board, {rng.choice(kinds)}"), "N", x, y)
    p.furniture(K.OFFICE_DESK, "S", 31, 25)
    p.furniture(K.OFFICE_CHAIR, "N", 31, 24)
    lamps(p, (10, 19, 33))
    p.furniture(kit.EMERGENCY_LAMP, "W", 21, 21)
    sign(p, "danger", "W", 7, 21)
    switches.place_in(p, 7, BAY, 14, 6, (7, 24))
    switches.place_in(p, 21, BAY, 14, 6, (21, 23))


def control_room(p, level, R, rng):
    """The board along two walls, the desk before it, and glass towards the turbines."""
    p.fill(R["control"], 7, BAY, 21, 6)
    p.fill(R["shift"], 28, BAY, 7, 6)
    steel_door(p, 28, 24, "W", kit.DOOR_YARD)
    steel_door(p, BALCONY[1], BAY, "N")
    for x in [*range(8, 27), 29, 30, 32, 33]:
        p.window(x, SETS - 1, "S", tile=kit.WINDOW_METAL, curtains=None)
    for k, kind in enumerate(["protection"] + ["network"] * 4 + ["generator"] * 2 + ["turbine"] * 4 +
                             ["recorders"] + ["boiler"] * 6 + ["recorders", "protection"]):
        p.furniture(kit.power(f"control board, {kind}"), "N", 8 + k, BAY)
    for y, kind in ((BAY, "protection"), (21, "network"), (22, "generator")):
        p.furniture(kit.power(f"control board, {kind}"), "W", 7, y)
    desk = ["log", "keys", "gauges", "telephones", "keys", "gauges", "log", "keys", "gauges", "keys", "telephones",
            "gauges", "keys", "end"]
    for k, kind in enumerate(desk):
        p.furniture(kit.power(f"control desk, {kind}"), "N", 10 + k, 22)
    for x in (11, 14, 17, 21):
        p.furniture(K.OFFICE_CHAIR, "S", x, 23)
    p.furniture(kit.PLANT, "S", 26, 25)
    p.furniture(kit.PLANT, "S", 8, 25)
    p.furniture(kit.EMERGENCY_LAMP, "W", 7, 25)
    p.furniture(kit.LIGHT_SWITCH, "W", 7, 23)
    # The shift supervisor
    p.furniture(K.OFFICE_DESK, "N", 29, BAY)
    p.furniture(K.OFFICE_CHAIR, "S", 30, 21)
    _row(p, K.FILES, (28, 31), BAY)
    p.furniture(kit.SOFA, "E", 34, 22)
    p.furniture(kit.TALL_LOCKER, "E", 34, 21)
    p.furniture(K.CLOCK, "W", 28, 22)
    lamps(p, (34,))
    switches.place_in(p, 28, BAY, 7, 6, (28, 24))


def boiler_water(p, level, R, rng):
    p.fill(R["deaerators"], 7, BAY, 28, 6)
    steel_door(p, BRIDGE[0], BAY, "N")
    steel_door(p, 16, SETS - 1, "S")
    steel_door(p, 30, SETS - 1, "S")
    for x in (8, 17, 26):
        machine(p, 0, "deaerator", x, 22)
    for x in (9, 12, 24, 27):
        p.furniture(kit.power("pump"), "N", x, 24)
    lamps(p, (10, 18, 26, 33))
    sign(p, "boilers", "N", 23, BAY)
    switches.place_in(p, 7, BAY, 28, 6, (7, 24))


def coal_belts(p, level, R, rng):
    p.fill(R["coal"], 7, BAY, 28, 6)
    steel_door(p, BRIDGE[0], BAY, "N")
    steel_door(p, 30, SETS - 1, "S")
    _row(p, kit.BELT, range(10, W), 22)         # from where the gallery comes in
    for x in (11, 18, 25):                      # under these gratings are the bunkers of the boilers
        machine(p, 0, "hopper", x, 23)
    for x in (12, 33):
        machine(p, 0, "heap of coal, small", x, BAY)
    p.furniture(kit.TOOL_CABINET, "W", 7, 21)
    p.furniture(kit.TALL_LOCKER, "W", 7, 22)
    lamps(p, (10, 17, 25, 31))
    sign(p, "boilers", "N", 23, BAY)
    switches.place_in(p, 7, BAY, 28, 6, (7, 24))


def dust_fans(p, level, R, rng):
    p.fill(R["fans"], 7, BAY, 28, 6)
    steel_door(p, BRIDGE[0], BAY, "N")
    for x in (9, 16, 27):
        machine(p, 0, "fan", x, BAY + 1)
    p.furniture(kit.power("compressor"), "N", 23, 21)
    _row(p, kit.METAL_SHELF, (9, 12, 15, 18), 25, "S")
    for x in (21, 24, 32, 33):
        p.furniture(rng.choice([kit.CRATE, kit.BARREL]), "S", x, 25)
    lamps(p, (10, 18, 25, 32))
    sign(p, "boilers", "N", 23, BAY)
    switches.place_in(p, 7, BAY, 28, 6, (7, 24))


# ---------------------------------------------------------------------------------------
# Turbine hall
# ---------------------------------------------------------------------------------------
def turbine_hall(p, level, R, rng):
    """-> edges that need no railing."""
    free, h = set(), DEPTH - SETS
    if level == 0:
        p.fill(R["condensers"], 0, SETS, W, h)
        flight(p, *HALL_FLIGHT)
        for x, y in TURBINES:
            machine(p, 0, "condenser", x, y)
        steel_door(p, W - 1, 35, "E")
        for x in (17, 18):
            steel_door(p, x, DEPTH - 1, "S")
        _row(p, kit.power("pump"), (3, 7, 11, 15, 22, 26), 28)
        _row(p, kit.power("heater"), (4, 6, 8, 22, 24, 26), 37)
        for y in (28, 30):
            p.furniture(kit.TOOL_CABINET, "W", 0, y)
        for x, y in ((0, 37), (0, 38), (32, 38), (33, 38)):
            p.furniture(rng.choice([kit.BARREL, kit.CRATE]), "N", x, y)
        lamps(p, (4, 10, 17, 24, 30), SETS)
        sign(p, "turbines", "N", 1, SETS)
        sign(p, "mills", "N", 21, SETS)
        for y in (31, 35):                      # clear of the windows of the wing behind
            p.furniture(kit.EMERGENCY_LAMP, "W", 0, y)
        switches.place_in(p, 0, SETS, W, h, (0, SETS))
    elif level == 1:
        p.fill(R["turbines"], 0, SETS, W, h)
        free |= hole(p, R["open"], *HALL_FLIGHT)
        for x, y in TURBINES:
            machine(p, 0, "turbine", x, y)
        for k, kind in enumerate(("log", "gauges", "end")):          # the machinists' desk between the two
            p.furniture(kit.power(f"control desk, {kind}"), "N", 16 + k, 28)
        p.furniture(K.OFFICE_CHAIR, "S", 17, 29)
        for x in (4, 9, 24):
            p.furniture(K.PUBLIC_BENCH, "N", x, SETS)
        for x in (3, 13, 21, 32):
            p.furniture(kit.PLANT, "N", x, SETS)
        p.furniture(K.FIRE_CART, "S", 2, DEPTH - 1)
        p.furniture(kit.TOOL_CABINET, "S", 3, DEPTH - 1)
        p.furniture(kit.WORKBENCH, "S", 11, DEPTH - 1)
        p.furniture(K.CLOCK, "N", 19, SETS)
        sign(p, "turbines", "N", 1, SETS)
        sign(p, "switchroom", "N", 16, SETS)
        sign(p, "relayroom", "N", 30, SETS)
        lamps(p, (6, 12, 20, 27, 33), SETS)
        for y in (31, 38):
            p.furniture(kit.EMERGENCY_LAMP, "W", 0, y)
        switches.place_in(p, 0, SETS, W, h, (0, SETS))
    elif level < TURBINE_FLOORS:
        p.fill(R["open"], 0, SETS, W, h)
        if level == TURBINE_FLOORS - 1:
            p.fill(R["gallery"], 0, SETS, W, 2)
            for x in range(W):
                p.furniture(kit.power("crane rail"), "N", x, SETS)
                p.furniture(kit.power("crane rail"), "S", x, DEPTH - 1)
            machine(p, 0, "bridge crane", 12, SETS)
            lamps(p, (6, 12, 20, 27, 33), SETS)
            switches.place_in(p, 0, SETS, W, 2, (0, SETS))
    return free


# ---------------------------------------------------------------------------------------
# The roofs and the yard
# ---------------------------------------------------------------------------------------
def roofs(p, level, floors, name):
    """name: what is written over the turbine hall, for the yard to read."""
    if level == TURBINE_FLOORS:
        for x in range(4, 29):
            machine(p, 0, f"skylight, {'west' if x == 4 else 'east' if x == 28 else 'middle'}", x, 31)
        for k, ch in enumerate(name):
            machine(p, 0, f"letter {tile_power.LETTERS.index(ch)}", 13 + 2 * k + ch.isdigit(), 37)
    if level == floors:
        for x, y in BOILERS:
            for k in (1, 3, 5):
                machine(p, 0, "steam vent", x + k, y + 3)


FENCED = 1, 41, 26, 7                           # the transformers: x, y, width, depth


def yard(p, level):
    for name, at, floors in (("cooling tower", TOWER, 8), ("chimney", CHIMNEY, LEVELS), ("conveyor", CONVEYOR, 5)):
        if level < floors:
            machine(p, level, name, *at)
    if level:
        return
    sign(p, "title plant", "W", 0, 41)
    machine(p, 0, "flue", *FLUE)
    machine(p, 0, "hopper", *HOPPER)
    for y in range(26, 48):
        p.furniture(kit.power("narrow track"), "W", 46, y)
    for y in (27, 30, 41):
        p.furniture(kit.power("coal trolley"), "W", 46, y)
    for size, x, y in (("big", 37, 27), ("big", 39, 33), ("middle", 41, 39), ("small", 37, 39), ("small", 42, 25)):
        machine(p, 0, f"heap of coal, {size}", x, y)
    x0, y0, w, h = FENCED
    Farm.enclose(p, Farm.MESH, Farm.MESH_GATE, x0, y0, w, h, {(x0 + w - 1, 44, "E"), (13, y0, "N")})
    for x in (3, 11, 19):
        machine(p, 0, "transformer", x, 42)
        p.furniture(kit.power("breaker"), "N", x, 46)
    for y in (42, 44):
        p.furniture(kit.TANK, "N", 29, y)
    for x, y in ((29, 46), (30, 46), (32, 46), (38, 45), (39, 45), (38, 46)):
        p.furniture(kit.BARREL if x < 35 else kit.CRATE, "N", x, y)
    for x, y in ((35, 28), (35, 38), (28, 47), (48, 14), (48, 34)):
        p.furniture(K.STREET_LAMP, "N", x, y)


def ground(x, y):
    """What the ground of a square outside is made of: tiles to pick from."""
    x0, y0, w, h = FENCED
    if x0 <= x < x0 + w and y0 <= y < y0 + h:
        return GRAVEL
    return COAL_DUST if x >= W and 20 <= y < 44 else kit.GROUND_ASPHALT


def plant(b, x0, y0, floors, seed, tag="", number=1):
    """Build it in the courtyard whose north-west square is (x0, y0), on `floors` floors and, as far as the
    chimney goes, above. number: which one of the block's plants it is, written on its roof."""
    R = plant_rooms(tag)
    for level, f in enumerate(b.floors):
        p, rng = Place(f, x0, y0, WING_L, WING_L), random.Random(f"{seed}/{level}")
        yard(p, level)
        roofs(p, level, floors, f"ТЭЦ{number}")
        if level < floors:
            free = boiler_hall(p, level, floors, R, rng) | turbine_hall(p, level, R, rng)
            bay(p, level, floors, R, rng)
            if level == 0:
                for y in (12, 13):
                    steel_door(p, W - 1, y, "E")
            railings(p, R, free)
            glazing(p, level, floors)
    return R
