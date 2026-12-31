"""Six stacked sewing halls. Unlike in the other factory, there are doors to the crossings on every floor."""
import random

import khrusch_factory as F
import khrusch_gen as G
import kit
import kit_places
import switches
from khrusch_gen import CROSS, WING_L, Place

MACHINE = kit._f("sewing machine", N=[(0, 0, "khrusch_sewing_01_000")])
IRON = kit._f("ironing board", N=[(0, 0, "khrusch_sewing_01_001")])
RACK = kit._machine("clothes rack", "location_shop_generic_01", (37, 36), (38, 39), (37, 36), (38, 39))

# Four outer strips, each seven bays wide. The canteen serves both shifts. In the north and in the west we see the wall
# with the doors, so what has a name is there.
GROUND = {
    "N": [("fabric", 14), ("dispatch", 14), ("goods", 14), ("office", 7)],
    "S": [("changing", 14), ("showers", 7), ("canteen", 21), ("kitchen", 7)],
    "W": [("fabric", 21), ("patterns", 14), ("changing", 14)],
    "E": [("showroom", 14), ("office", 7), ("goods", 14), ("firstaid", 7), ("break", 7)],
}
PRODUCTION = {
    "N": [("changing", 14), ("showers", 7), ("break", 14), ("firstaid", 7), ("office", 7)],
    "S": [("goods", 21), ("changing", 14), ("break", 14)],
    "W": [("fabric", 21), ("patterns", 14), ("fabric", 14)],
    "E": [("goods", 14), ("patterns", 14), ("fabric", 21)],
}
ADMIN = {
    **PRODUCTION,
    "N": GROUND["S"],
    "E": [("office", 14), ("archive", 7), ("office", 14), ("firstaid", 7), ("break", 7)],
    "W": [("patterns", 21), ("office", 7), ("archive", 7), ("showroom", 14)],
}
STORES = {
    "patterns": ("Pattern room", "office"),
    "fabric": ("Fabric store", "tailoringstore"),
    "goods": ("Finished goods", "clothingstore"),
    "showroom": ("Sample room", "tailoringstore"),
    "dispatch": ("Dispatch", "clothingstore"),
}


# What is painted beside a room's door, each once in a corridor
PLATES = {"fabric": "store", "patterns": "patterns", "goods": "goods", "dispatch": "dispatch", "showroom": "showroom",
          "changing": "changing", "canteen": "dining", "firstaid": "medpost"}
# And on the walls of the hall: wing -> (column, words, on which floors: 0 even, 1 odd ones)
WORDS = {"N": ((12, "cutting", (0, 1)), (40, "keep clear", (1,))),
         "W": ((26, "sewinghall", (0, 1)), (19, "ironing", (1,)), (45, "iron off", (0,)))}


def paint(p, name, x, y):
    """Two squares of wall with words on them, if nothing hangs there."""
    side = p.side("N")
    for k in (0, 1):
        at = p.sq(x + k, y)
        if (*at, side) in p.f.openings or any(o.ftiles.layer == "WallFurniture" and o.orient == side
                                              for o, _ in p.f.pieces.get(at, ())):
            return
    p.furniture(kit.SIGNS[name], "N", x, y)


def room(p, kind, width, rng, tag):
    if kind not in STORES:
        F.room(p, kind, width, rng, tag)
        return

    label, internal = STORES[kind]
    p.fill(kit.Room(f"{label} {tag}", internal, (180, 166, 128), kit.W_FACTORY,
                    kit.F_FACTORY, **kit.GRIMY), 0, 0, width, 6)
    door = width // 2
    p.door(door, 5, "S", tile=kit.DOOR_SERVICE, frame=kit.FRAME_DARK)
    for x in range(1, width - 1):
        if kind == "dispatch" and x in (door - 1, door):
            p.door(x, 0, "N", tile=kit.DOOR_SERVICE, frame=kit.FRAME_DARK)
        elif x % 7 in (1, 2, 4, 5):
            p.window(x, 0, "N", tile=kit.WINDOW_METAL, curtains=None)

    if kind == "patterns":
        p.furniture(kit.BOOKCASE, "W", 0, 2)
        for x in range(2, width - 2, 3):
            p.furniture(kit_places.DRAWING_BOARD, "N", x, 0)
            p.furniture(kit_places.BAR_STOOL, "S", x, 1)
            p.furniture(kit.STEEL_BENCH, "N", x, 3)
    elif kind == "dispatch":
        F.furnish(p, "loading", width, rng)
        for x in (1, width - 3):
            p.furniture(RACK, "N", x, 0)
    elif kind == "showroom":
        for x in (1, 4, 8, 11):
            p.furniture(RACK, "N", x, 0)
        for x in rng.sample((5, 6, 9, 12), 3):          # mannequins with samples
            p.furniture(rng.choice(kit_places.DUMMIES), "S", x, 2)
        p.furniture(kit.DESK, "N", 2, 3)
        p.furniture(kit.FOLDING_CHAIR, "N", 2, 2)
        p.furniture(kit.BENCH_SEAT, "N", 10, 3)
    else:
        item = kit.METAL_SHELF if kind == "fabric" else RACK
        for x in range(0, width - 1, 3):
            p.furniture(item, "N", x, 0)
            p.furniture(item, "N", x, 2)
        p.furniture(kit.CRATE, "N", rng.choice([0, width - 1]), 4)
    switches.place_in(p, 0, 0, width, 6, (door, 5))


def wing(f, side, hx, hy, level, rooms, seed, name):
    p = F.wing_place(f, side, hx, hy)
    plan = GROUND if level == 0 else ADMIN if level == 3 else PRODUCTION
    p.fill(rooms["corridor"], 0, 6, WING_L, 3)
    p.fill(rooms["hall"], 0, 9, WING_L, 6)
    x, plates = 0, {}
    for i, (kind, width) in enumerate(plan[side]):
        rng = random.Random(f"{seed}/sewing/{side}/{level}/{i}")
        room(F.sub(p, x, 0, width, 6), kind, width, rng, f"{side}{level}-{i}")
        plate = "management" if kind == "office" and level == 3 else PLATES.get(kind)
        plates.setdefault(plate, x + width // 2 + 1)
        x += width
    assert x == WING_L

    for x, end in ((0, "W"), (WING_L - 1, "E")):
        p.door(x, 7, end, tile=kit.DOOR_SECTION, frame=kit.FRAME_DARK)
    if name:
        north = p.side("N") in "NW"
        G.corridor_names(p, 6 if north else 8, name, level, against="N" if north else "S", inset=1)

    for x in (10, 24, 38):
        p.door(x, 9, "N", tile=kit.DOOR_SECTION, frame=kit.FRAME_DARK)
    for x in range(0, WING_L, 7):
        p.furniture(kit.EMERGENCY_LAMP, "N", x, 6)
        if not F.in_core(side, x):
            p.furniture(kit.COLUMN if x % 14 else kit.COLUMN_LAMP, "N", x + 3, 14)
            for y in (10, 12):
                p.furniture(kit.METAL_SHELF if side in "NW" else RACK, "N", x + 1, y)
                p.furniture(kit.STEEL_BENCH, "N", x + 4, y)
    for x in (10, 24, 38):
        F.wall_switch(p, 6, 3, x)
    if p.side("N") in "NW":
        switches.place_in(p, 0, 9, WING_L, 5, (24, 9))
        for plate, x in plates.items():
            if plate:
                paint(p, plate, x, 6)
        for x, words, on in WORDS[side]:
            if level % 2 in on:
                paint(p, words, x, 9)


def hall(p):
    # Leave the cross aisles clear. Each quarter has cutting benches at the
    # head of the lines and pressing stations at the other end.
    for left in (2, 27):
        for top in (1, 26):
            for x in (left, left + 11):
                for dx in range(0, 8, 2):
                    p.furniture(kit.STEEL_BENCH, "N", x + dx, top)
                for y in range(top + 2, top + 19, 3):
                    for dx in range(0, 8, 2):
                        p.furniture(MACHINE, "N", x + dx, y)
                        p.furniture(kit_places.CHAIR_PLAIN, "S", x + dx, y + 1)
                for dx in (0, 3, 6):
                    p.furniture(IRON, "N", x + dx, top + 20)
            # These locker sprites select TailoringTools in tailoringworkshop.
            for dy in (5, 14):
                p.furniture(kit.TALL_LOCKER, "N", left + 9, top + dy)
            for dy in (2, 10, 18):
                p.furniture(kit.COLUMN if dy == 10 else kit.COLUMN_LAMP, "N", left + 9, top + dy)
    # Red lamps along the aisles and around the place where they cross
    for x, y in ((22, 11), (22, 22), (26, 22), (22, 25), (26, 25), (26, 37), (11, 23), (37, 23)):
        p.furniture(kit.COLUMN_LAMP, "N", x, y)


def factory(b, hx, hy, floors, seed="sewing", names=None):
    rooms = kit.factory_rooms()
    rooms["hall"] = kit.Room("Sewing hall", "tailoringworkshop", (155, 172, 160),
                             kit.W_FACTORY, kit.F_FACTORY, grime_floor=kit.GRIME_FLOOR_DARK)
    well = kit.rooms()["well"]
    for level, f in enumerate(b.floors[:floors]):
        p = Place(f, hx, hy, WING_L, WING_L)
        p.fill(rooms["hall"], 0, 0, WING_L, WING_L)
        for side in "NSWE":
            wing(f, side, hx, hy, level, rooms, seed, names and names[side])
        hall(p)
        for side in "NS":
            G.stair_core(f, level, floors - 1, *F.core_at(side, hx, hy), {"well": well}, rail=F.RAIL)
    return rooms


def build_factory(floors=6, seed="sewing"):
    b = G.new_building(WING_L + 2 * CROSS, WING_L + 2 * CROSS, floors)
    shared = kit.rooms()
    for level, f in enumerate(b.floors):
        for x in (0, CROSS + WING_L):
            for y in (0, CROSS + WING_L):
                G.crossing(f, level, floors - 1, x, y, shared)
    factory(b, CROSS, CROSS, floors, seed)
    return b
