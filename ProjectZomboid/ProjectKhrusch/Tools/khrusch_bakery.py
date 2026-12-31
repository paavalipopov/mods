"""A six-storey bread factory. Flour goes in at the top, loaves leave at ground level."""
import random

import khrusch_factory as F
import khrusch_gen as G
import khrusch_rooms as R
import kit
import kit_places as K
import switches
import tile_bakery as tiles
from khrusch_gen import CROSS, WING_L, Place


EQUIPMENT = {
    name: kit._f(name, N=[(x, y, f"{tiles.SET}_{first + y*w + x:03d}")
                          for y in range(h) for x in range(w)])
    for first, name, _, w, h in tiles.pieces()
}
DUST = [kit._f("flour dust", layer="FloorFurniture", N=[(0, 0, f"{tiles.SET}_{i:03d}")])
        for i in range(tiles.DUST_START, tiles.DUST_START + 3)]


PLATE = kit._f("switch plate", layer=kit.WALL_PAINT,
               N=[(0, 0, f"{tiles.SET}_{tiles.DUST_START+3:03d}")],
               W=[(0, 0, f"{tiles.SET}_{tiles.DUST_START+4:03d}")])


def light(p, positions, door):
    switch = switches.place(p.f, [p.sq(x, y) for x, y in positions], p.sq(*door))
    p.f.furniture(PLATE, switch.orient, switch.x, switch.y)


def washing(r):
    r.line(kit.SINK_BIG, "N", n=2)
    r.line(K.STEEL_COUNTER, "N", n=2)
    r.line(kit.METAL_SHELF, "E", n=1)
    r.line(kit.BENCH_SEAT, "W", start=2, n=1)
    r.hang(K.SOAP, "W")
    r.hang(K.COAT_HOOKS, "W", start=2)


def ingredients(r, kind):
    # Keep refrigerated yeast separate from dry ingredients and leave a weighing bench.
    if kind == "yeast":
        r.line(K.FRIDGE_STEEL, "W", n=2, cover=True)
    else:
        r.line(kit.METAL_SHELF, "W", n=2, cover=True)
    r.line(K.STEEL_COUNTER, "N", start=1, n=3)
    r.line(K.SCALE, "E", start=2, n=1)
    r.line(kit.METAL_SHELF, "N", at=2, start=2, gap=1)
    r.line(kit.CRATE, "E", n=2)
    r.line(kit.PALLET_FULL, "S", start=2, n=1)
    if kind != "yeast":
        r.line(EQUIPMENT["Flour pallet"], "N" if r.seen("N") else "S", start=4, n=2)


def quality_control(r):
    # Two sample stations share a sink, scales and a desk for the batch records.
    side = "N" if r.seen("N") else "S"
    for x in (2, 6):
        if r.put(kit.STEEL_BENCH, side, x, 2):
            r.on(K.MICROSCOPE, side, x, 2)
            r.put(K.BAR_STOOL, side, x+1, 3)
    r.line(kit.BATH_SINK, side, start=1, n=1)
    r.line(K.INSTRUMENTS, "W", start=1, n=1, cover=True)
    r.line(K.FRIDGE_STEEL, "E", start=1, n=1, cover=True)
    r.line(K.STEEL_COUNTER, side, start=4, n=3)
    r.put(K.SCALE, "W", 1, 3)
    if r.put(K.OFFICE_DESK, side, 10, 2):
        r.sit(side, 10, 2, before=K.TYPEWRITER)
    r.hang(K.CLOCK, "W")


def loading(r):
    for x in (1, r.w - 3):
        r.put(K.BREAD_CASE, "S", x, 4)
        r.put(kit.STEEL_BENCH, "N", x, 2)
        r.put(kit.CRATE, "N", x + 1, 1)
        r.put(kit.PALLET_FULL, "N", x, 1)
    r.put(kit.PALLET, "N", 4, 1)
    r.put(K.SCALE, "W", 9, 2)
    r.hang(K.CLOCK, "W")


# Widths are in bays of seven squares. The first two strips have the staff entrance and the yard.
NORTH = [("changing", 2), ("showers", 1), ("wc", 1), ("dining", 2), ("kitchen", 1)]
SOUTH = [
    [("office", 1), ("dispatch", 2), ("dispatch", 2), ("wash", 1), ("staff", 1)],
    [("workshop", 2), ("cleaner", 1), ("staff", 1), ("treatment", 1), ("changing", 2)],
    [("wash", 1), ("office", 1), ("changing", 2), ("staff", 2), ("cleaner", 1)],
    [("changing", 2), ("laboratory", 2), ("office", 1), ("staff", 1), ("wash", 1)],
    [("salt", 1), ("sugar", 2), ("yeast", 1), ("wash", 1), ("laboratory", 2)],
    [("office", 1), ("laboratory", 2), ("salt", 2), ("sugar", 2)],
]
EAST = [("office", 1), ("laboratory", 2), ("wash", 1), ("staff", 1), ("treatment", 1), ("wc", 1)]
WEST = [("workshop", 2), ("cleaner", 1), ("changing", 1), ("showers", 1), ("office", 1), ("wash", 1)]


# Dispatch paperwork below, maintenance near the ovens, batch testing near the mixers.
SPECIAL = {
    (0, "E"): [("accounts", 2), ("personnel", 1), ("secretary", 1), ("director", 1), ("treatment", 1), ("wc", 1)],
    (0, "W"): [("laundry", 2), ("cleaner", 1), ("changing", 2), ("showers", 1), ("wc", 1)],
    (1, "N"): [("engineer", 1), ("workshop", 2), ("wc", 1), ("staff", 2), ("wash", 1)],
    (1, "W"): [("tools", 2), ("cleaner", 1), ("changing", 2), ("showers", 1), ("wc", 1)],
    (2, "E"): [("changing", 2), ("showers", 1), ("wc", 1), ("wash", 1), ("staff", 2)],
    (3, "N"): [("meetings", 2), ("archive", 1), ("wc", 1), ("typists", 2), ("office", 1)],
    (3, "E"): [("laundry", 2), ("cleaner", 1), ("changing", 2), ("showers", 1), ("wc", 1)],
    (4, "N"): [("changing", 2), ("showers", 1), ("wc", 1), ("yeast", 1), ("coldstore", 2)],
    (4, "E"): [("salt", 1), ("sugar", 2), ("wash", 1), ("staff", 2), ("wc", 1)],
    (5, "N"): [("changing", 2), ("showers", 1), ("wc", 1), ("staff", 2), ("wash", 1)],
    (5, "E"): [("office", 1), ("archive", 1), ("cleaner", 1), ("wash", 1), ("staff", 2), ("wc", 1)],
}


def room(p, kind, w, rng, tag):
    gate = kind == "dispatch"
    if kind in ("yeast", "salt", "sugar", "wash", "dispatch"):
        room_type = kit.Room(f"{kind.title()} {tag}", "bakery" if gate else "bakerykitchen",
                             (192, 179, 140), kit.W_LAUNDRY, kit.F_FACTORY)
    else:
        room_type = R.make(kind, tag, kit.W_LAUNDRY)
    p.fill(room_type, 0, 0, w, 6)

    # If the entrance wall faces away, put the door beside the visible return wall.
    d = w // 2 if p.side("S") in "NW" else 1
    doors = [(d, 5, "S")]
    if gate:
        doors.extend([(w//2 - 1, 0, "N"), (w//2, 0, "N")])
    for x, y, side in doors:
        p.door(x, y, side, tile=kit.DOOR_SERVICE, frame=kit.FRAME_DARK)
    for x in range(1, w-1):
        if x % 7 in (1, 2, 4, 5) and kind not in ("wc", "showers"):
            p.window(x, 0, "N", tile=kit.WINDOW_METAL, curtains=None)

    fit = R.Fit(p, w, 6, doors, rng)
    fit.keep.update([(d-1, 5), (d, 4), (d+1, 5)])
    fit.hung.add(((d-1, 5), "W" if d == 1 else "S"))
    if gate:
        loading(fit)
    elif kind == "laboratory":
        quality_control(fit)
    elif kind == "wash":
        washing(fit)
    elif kind in ("yeast", "salt", "sugar"):
        ingredients(fit, kind)
    else:
        R.KINDS[kind][5](fit)
        if kind in ("staff", "dining"):
            fit.line(EQUIPMENT["Tea table"], "N", start=3, n=1)
            fit.line(K.WATER_COOLER, "E", start=1, n=1)
        elif kind == "changing":
            fit.hang(K.WALL_MIRROR, "W", start=2)
        elif kind == "office":
            fit.hang(K.PINBOARD, "W", start=2)

    # Only consider positions where the player can stand on the switch square.
    light(p, sorted(fit.keep - fit.taken), (d, 5))


def wing(f, side, hx, hy, level, rooms, seed, name):
    p = F.wing_place(f, side, hx, hy)
    p.fill(rooms["corridor"], 0, 6, WING_L, 3)
    p.fill(rooms["hall"], 0, 9, WING_L, 6)
    plan = SPECIAL.get((level, side), {"N": NORTH, "S": SOUTH[level], "E": EAST, "W": WEST}[side])
    corridor_doors = []
    x = 0
    for i, (kind, bays) in enumerate(plan):
        rng = random.Random(f"{seed}/bakery/{side}/{level}/{i}")
        w = 7 * bays
        room(F.sub(p, x, 0, w, 6), kind, w, rng, f"{side}{level}-{i}")
        corridor_doors.append(x+1)
        x += w
    assert x == WING_L

    for x, end in ((0, "W"), (48, "E")):
        p.door(x, 7, end, tile=kit.DOOR_SECTION, frame=kit.FRAME_DARK)
    north = p.side("N") in "NW"
    if name:
        G.corridor_names(p, 6 if north else 8, name, level, against="N" if north else "S", inset=1)
    for x in (10, 24, 38):
        p.door(x, 9, "N", tile=kit.DOOR_SECTION, frame=kit.FRAME_DARK)
        if north:
            light(p, [(x-1, 9), (x+1, 9)], (x, 9))
        else:
            light(p, [(x-1, 8), (x+1, 8)], (x, 8))
    for x in range(0, 49, 7):
        p.furniture(kit.EMERGENCY_LAMP, "N", x, 6)
        if F.in_core(side, x):
            continue
        p.furniture(kit.COLUMN_LAMP if x % 14 == 0 else kit.COLUMN, "N", x+3, 14)
        if x % 14:
            p.furniture(kit.SINK_BIG, "N", x+1, 10)
            p.furniture(K.STEEL_COUNTER, "N", x+2, 10)
            p.furniture(kit.BENCH_SEAT, "N", x+4, 12)
        else:
            p.furniture(kit.METAL_SHELF, "N", x+1, 10)
            p.furniture(kit.STEEL_BENCH, "N", x+4, 10)
            p.furniture(kit.CRATE, "N", x+5, 12)

    # Shift desk near the entrance.
    if side == "N":
        p.furniture(K.OFFICE_DESK, "N", 16, 12)
        p.furniture(K.PHONE_BLACK, "N", 16, 12)
        p.furniture(K.OFFICE_CHAIR, "S", 17, 13)
        p.furniture(K.CLOCK, "N", 27, 9)

    if north:
        for x in (corridor_doors[1], corridor_doors[2], corridor_doors[-1]):
            light(p, [(x+1, 6)], (x, 6))


def packing(p, x, y, rng):
    for dy in (1, 7, 13):
        for dx in (0, 2, 4, 6):
            if dx == 6 and dy == 7:
                continue
            p.furniture(EQUIPMENT[rng.choice(["Bread trolley", "Bread trolley", "Empty trolley"])],
                        "N", x+dx, y+dy)
        for dx in (0, 2, 4):
            if dx == 2:
                p.furniture(EQUIPMENT["Wrapping table"], "N", x+dx, y+dy+2)
                p.furniture(K.STEEL_COUNTER, "N", x+dx+1, y+dy+2)
            else:
                p.furniture(kit.STEEL_BENCH, "N", x+dx, y+dy+2)
                p.furniture(K.CHAIR_PLAIN, "S", x+dx, y+dy+3)
        p.furniture(kit.CRATE, "N", x+6, y+dy+2)


def ovens(p):
    # A pair of belts enters each mouth. Keep the centre clear for the well and its bypass.
    for y in (5, 15, 31, 41):
        for x in range(3, 46):
            if 9 <= x <= 39:
                p.furniture(EQUIPMENT["Oven end" if x in (9, 39) else "Oven"], "N", x, y)
            else:
                for row in (y, y+1):
                    p.furniture(kit.BELT, "N", x, row)
        for x in (8, 39):
            p.furniture(kit.SWITCHGEAR, "N", x, y+3)
            p.furniture(K.FIRE_CART, "N", x+3, y+3)
        for x in (3, 5, 43, 45):
            p.furniture(EQUIPMENT["Empty trolley" if x < 9 else "Bread trolley"], "N", x, y-2)


def shaping(p, x, y, rng):
    for dy in (1, 7, 13):
        p.furniture(EQUIPMENT["Divider"], "N", x, y+dy)
        for dx in range(1, 6):
            p.furniture(kit.BELT, "N", x+dx, y+dy)
        p.furniture(K.WHITE_TABLE, "N", x+1, y+dy+2)
        p.furniture(EQUIPMENT["Dough table"], "N", x+4, y+dy+2)
        p.furniture(EQUIPMENT["Proofing cabinet"], "N", x+6, y+dy+2)
        p.furniture(rng.choice(DUST), "N", x+2, y+dy+1)


def resting(p, x, y, rng):
    # Leave a gap where a worker has taken a bowl to the chute.
    for dy in (0, 3, 6, 9, 12, 15):
        for dx in range(0, 7, 2):
            if rng.randrange(10):
                p.furniture(EQUIPMENT["Covered bowl" if dy % 2 else "Dough bowl"], "N", x+dx, y+dy)
    p.furniture(K.STEEL_COUNTER, "N", x+1, y+17)
    p.furniture(K.STEEL_COUNTER, "N", x+2, y+17)
    p.furniture(kit.BARREL, "N", x+5, y+17)


def mixing(p, x, y, rng):
    for dy in range(0, 16, 4):
        for dx in (0, 3, 6):
            p.furniture(EQUIPMENT["Dough mixer"], "N", x+dx, y+dy)
            p.furniture(EQUIPMENT["Dough bowl"], "N", x+dx, y+dy+2)
        p.furniture(rng.choice(DUST), "N", x+1, y+dy)
    p.furniture(kit.SINK_BIG, "N", x, y+16)
    p.furniture(K.STEEL_COUNTER, "N", x+1, y+16)
    p.furniture(EQUIPMENT["Flour pallet"], "N", x+5, y+16)


def flour(p, x, y, rng):
    for dy in (0, 9):
        for dx in (0, 4):
            p.furniture(EQUIPMENT["Flour hopper"], "N", x+dx, y+dy)
            p.furniture(EQUIPMENT["Sieve"], "N", x+dx, y+dy+3)
            p.furniture(rng.choice(DUST), "N", x+dx+1, y+dy+3)
        for dx in (0, 1, 3, 4, 6):
            p.furniture(kit.PALLET if rng.randrange(8) == 0 else EQUIPMENT["Flour pallet"],
                        "N", x+dx, y+dy+6)


def hall(p, level, seed):
    # The four transfer pipes flank the opening on all levels.
    for x in (19, 29):
        for y in (20, 28):
            p.furniture(EQUIPMENT["Chute"], "N", x, y)
    for x in (1, 12, 23, 36, 47):
        for y in (1, 12, 22, 36, 47):
            if x != 23 or y != 22:
                p.furniture(kit.COLUMN_LAMP, "N", x, y)
    for x in (21, 27):
        for y in (21, 27):
            p.furniture(kit.COLUMN_LAMP, "N", x, y)

    if level == 1:
        ovens(p)
    else:
        furnish = [packing, None, shaping, resting, mixing, flour][level]
        for x in (3, 13, 28, 38):
            for y in (2, 29):
                rng = random.Random(f"{seed}/hall/{level}/{x}/{y}")
                furnish(p, x, y, rng)


def factory(b, hx, hy, floors, seed="bakery", names=None):
    if not 1 <= floors <= 6:
        raise ValueError("The bakery needs one to six floors.")
    rooms = kit.factory_rooms()
    rooms["hall"] = kit.Room("Bakehouse", "bakerykitchen", (186, 172, 145), kit.W_LAUNDRY, kit.F_FACTORY)
    rooms["corridor"] = kit.Room("Bakery corridor", "hall", (140, 170, 160), kit.W_LAUNDRY, kit.F_FACTORY)
    well = kit.rooms()["well"]
    for level, f in enumerate(b.floors[:floors]):
        p = Place(f, hx, hy, WING_L, WING_L)
        p.fill(rooms["hall"], 0, 0, WING_L, WING_L)
        for side in "NSWE":
            wing(f, side, hx, hy, level, rooms, seed, names and names[side])
        hall(p, level, seed)
        if level:
            p.fill(rooms["void"], 23, 23, 3, 3)
            for edge in (23, 26):
                f.wall(hx+edge, hy+23, "N", 3, **F.RAIL.walls)
                f.wall(hx+23, hy+edge, "W", 3, **F.RAIL.walls)
        for side in "NS":
            G.stair_core(f, level, floors-1, *F.core_at(side, hx, hy), {"well": well}, rail=F.RAIL)
    return rooms


def build_factory(floors=6, seed="bakery"):
    b = G.new_building(WING_L + 2*CROSS, WING_L + 2*CROSS, floors)
    shared = kit.rooms()
    for level, f in enumerate(b.floors):
        for x in (0, CROSS + WING_L):
            for y in (0, CROSS + WING_L):
                G.crossing(f, level, floors-1, x, y, shared)
    factory(b, CROSS, CROSS, floors, seed)
    return b
