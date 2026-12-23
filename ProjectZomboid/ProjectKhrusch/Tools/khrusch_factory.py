"""The factory module (draft: build_map.py --factory puts one in the middle of the test block).
One courtyard becomes a hall that is open up to the roof, and its four wings belong to the
factory on every floor.

Plan of the module, 49 x 49 hall with 49 x 15 wings around it:

  - Hall: concrete floor on the ground, open space above, bridges across it on two floors.
  - Wings, in wing coordinates (y 0 = neighbouring courtyard, y 14 = the hall):
      y 0-5    rooms (changing rooms, stores, workshops, offices)
      y 6-8    corridor, in line with the crossing arms
      y 9-14   part of the hall on the ground floor, offices over the hall on the office
               floors; on the other floors y 6-14 is one open gallery with a railing
  - Entrances from the crossings only on ENTRANCE_FLOORS; elsewhere the wing ends are walls.
  - Two stair cores, at the north wing's west end and the south wing's east end.
  - A small platform in each corner of the hall joins the galleries into a ring.
"""
import random

import kit
import khrusch_gen as G
import switches
from khrusch_gen import Place, CROSS, WING_L, WING_D, CORRIDOR, FLAT_D

HALL = WING_L                    # 49
ENTRANCE_FLOORS = (0, 3)         # floors with doors from the crossings
OFFICE_FLOORS = (3,)
BRIDGES = {2: "NS", 4: "WE"}     # floor -> direction of the bridge across the hall
CORNER = 3                       # corner platforms of the hall, in squares
AISLE = (23, 24, 25)             # the hall's two main aisles, under the bridges
INNER = FLAT_D + CORRIDOR        # 9: first row of the strip beside the hall
RAIL = kit.RAILING_STEEL

# Rooms on the outer side of each wing: (kind, width); widths add up to 49
GROUND = {
    "N": [("changing", 14), ("showers", 7), ("canteen", 21), ("kitchen", 7)],
    "S": [("store", 14), ("loading", 14), ("tools", 7), ("control", 7), ("firstaid", 7)],
    "W": [("plant", 14), ("control", 7), ("welding", 14), ("store", 14)],
    "E": [("office", 7), ("tools", 7), ("workshop", 14), ("lab", 14), ("break", 7)],
}
UPPER = [["store", "workshop", "break", "tools"], ["workshop", "store", "changing", "control"],
         ["welding", "tools", "store", "break"], ["lab", "workshop", "store", "archive"]]
OFFICES = [["office", "drawing", "archive", "office", "break"],
           ["office", "office", "lab", "drawing", "archive"]]


# ---------------------------------------------------------------------------------------
# Rooms. Every room is w x 6 with its door in the middle of the local south side
# ---------------------------------------------------------------------------------------
def sub(p, lx, ly, w, h, flip_y=False):
    """A Place inside another one, optionally turned to face the other way."""
    x, y, _, _ = p.rect(lx, ly, w, h)
    return Place(p.f, x, y, w, h, flip_x=p.fx, flip_y=p.fy != flip_y, swap=p.sw)


def _row(p, item, against, xs, y):
    for x in xs:
        p.furniture(item, against, x, y)


def furnish(p, kind, w, rng):
    """Fill one room; the squares in front of the door and row 4 stay free."""
    d = w // 2                                   # the door's column
    f = p.furniture
    if kind == "changing":
        _row(p, kit.TALL_LOCKER, "N", range(1, w - 1), 0)
        for x in range(2, w - 3, 4):
            f(kit.BENCH_SEAT, "N", x, 2)
        _row(p, kit.TALL_LOCKER, "W", [0], 2)
    elif kind == "showers":
        _row(p, kit.SHOWER, "N", range(1, w - 1), 0)
        f(kit.BATH_SINK, "W", 0, 2)
        f(kit.TOILET, "E", w - 1, 2)
    elif kind in ("canteen", "break"):
        for x in range(1, w - 2, 4):
            f(kit.LONG_TABLE, "N", x + 1, 1)
            f(kit.FOLDING_CHAIR, "W", x, 1)
            f(kit.FOLDING_CHAIR, "E", x + 2, 1)
            if w > 7:
                f(kit.LONG_TABLE, "N", x + 1, 3)
                f(kit.FOLDING_CHAIR, "W", x, 3)
                f(kit.FOLDING_CHAIR, "E", x + 2, 3)
        if w == 7:
            f(kit.FRIDGE, "E", w - 1, 3)
    elif kind == "kitchen":
        _row(p, kit.STOVE, "N", (0, 1), 0)
        f(kit.SINK_BIG, "N", 3, 0)
        _row(p, kit.FRIDGE, "N", (5, 6), 0)
        _row(p, kit.STEEL_BENCH, "N", (1, 3), 2)
    elif kind == "firstaid":
        f(kit.SICK_BED, "N", 1, 0)
        f(kit.SICK_BED, "N", 5, 0)
        f(kit.TALL_LOCKER, "N", 3, 0)
        f(kit.DESK, "W", 0, 3)
    elif kind in ("store", "archive", "tools"):
        _row(p, kit.METAL_SHELF, "N", range(0, w - 1, 2), 0)
        for x in range(1, w - 2, 4):
            f(kit.METAL_SHELF, "N", x, 2)
        if kind == "tools":
            f(kit.TOOL_CABINET, "W", 0, 3)
            f(kit.TOOL_CABINET, "E", w - 1, 3)
        elif w > 7:
            f(rng.choice([kit.CRATE, kit.BARREL]), "W", 0, 4)
            f(kit.CRATE, "E", w - 1, 4)
    elif kind == "loading":
        for x in range(1, w - 1, 3):
            if x not in (d - 1, d, d + 1):       # keep the way to the gate free
                f(rng.choice([kit.PALLET, kit.PALLET_FULL, kit.CRATE]), "N", x, 1)
                f(rng.choice([kit.PALLET_FULL, kit.CRATE, kit.BARREL]), "N", x, 3)
    elif kind == "welding":
        for x in range(0, w - 1, 3):
            f(kit.OLD_BENCH, "N", x, 0)
        _row(p, kit.BARREL, "E", [w - 1], 2)
        f(kit.TOOL_CABINET, "W", 0, 2)
        for x in range(2, w - 3, 5):
            f(kit.STEEL_BENCH, "N", x, 2)
    elif kind == "workshop":
        for x in range(0, w - 1, 3):
            f(kit.WORKBENCH, "N", x, 0)
        for x in range(1, w - 3, 5):
            f(rng.choice([kit.LATHE, kit.LATHE_BLUE]), "N", x, 2)
        f(kit.TOOL_CABINET, "E", w - 1, 3)
    elif kind == "plant":
        f(kit.TANK, "N", 1, 0)
        f(kit.TANK, "N", 8, 0)
        _row(p, kit.BARREL, "W", [0], 2)
        _row(p, kit.TUMBLER, "N", (3, 10), 2)
    elif kind == "control":
        f(kit.SWITCHGEAR, "N", 0, 0)
        f(kit.SWITCHGEAR, "N", 3, 0)
        f(kit.DESK, "W", 0, 2)
    elif kind == "lab":
        _row(p, kit.STEEL_BENCH, "N", range(1, w - 2, 3), 0)
        for x in range(2, w - 3, 4):
            f(kit.STEEL_BENCH, "N", x, 2)
        f(kit.TALL_LOCKER, "E", w - 1, 3)
    elif kind == "office":
        for x in range(1, w - 2, 7):
            f(kit.DESK, "N", x + 2, 1)
            f(kit.FOLDING_CHAIR, "N", x + 2, 0)
            f(kit.BOOKCASE, "W" if x == 1 else "N", x - 1, 0)
        f(kit.TALL_LOCKER, "E", w - 1, 2)
    elif kind == "drawing":
        for x in range(1, w - 2, 4):
            for y in (0, 2):
                f(kit.DESK, "N", x, y)
        f(kit.CHALKBOARD, "W", 0, 1)
    else:
        raise ValueError(f"unknown factory room {kind}")


def room(p, kind, w, rng, tag, gate=False):
    """One room with its door, light switch and steel windows (gate: also doors outside)."""
    p.fill(kit.factory_room(kind, tag), 0, 0, w, 6)
    d = w // 2
    p.door(d, 5, "S", tile=kit.DOOR_SERVICE, frame=kit.FRAME_DARK)
    for x in range(1, w - 1):
        if gate and x in (d - 1, d):
            p.door(x, 0, "N", tile=kit.DOOR_SERVICE, frame=kit.FRAME_DARK)
        elif x % 7 in (1, 2, 4, 5) and not (gate and x in (d - 2, d + 1)):
            p.window(x, 0, "N", tile=kit.WINDOW_METAL, curtains=None)
    furnish(p, kind, w, rng)
    switches.place_in(p, 0, 0, w, 6, (d, 5))


# ---------------------------------------------------------------------------------------
# Wings
# ---------------------------------------------------------------------------------------
def wing_place(f, side, hx, hy):
    """The Place of a factory wing, with local y 14 beside the hall at (hx, hy)."""
    if side in "NS":
        y0 = hy - WING_D if side == "N" else hy + HALL
        return Place(f, hx, y0, WING_L, WING_D, flip_y=side == "S")
    x0 = hx - WING_D if side == "W" else hx + HALL
    return Place(f, x0, hy, WING_L, WING_D, flip_y=side == "E", swap=True)


def core_at(side, hx, hy):
    """North-west square of a wing's stair core (5 x 5), or None."""
    return {"N": (hx + 1, hy - 6), "S": (hx + HALL - 6, hy + HALL + 1)}.get(side)


def in_core(side, lx):
    """Local columns of a wing that belong to its stair core or the way around it."""
    return (side == "N" and lx < 7) or (side == "S" and lx >= WING_L - 7)


def split(rng, kinds, total):
    """Widths in sevens for the given room kinds, adding up to total."""
    n = total // 7
    widths = [1] * len(kinds)
    for _ in range(n - len(kinds)):
        widths[rng.choice([i for i in range(len(kinds)) if widths[i] == min(widths)])] += 1
    return [(k, 7 * w) for k, w in zip(kinds, widths)]


def factory_wing(f, level, side, hx, hy, R, seed, ends=None):
    """ends: the names of the crossings at the wing's west or north end and at the other end."""
    p = wing_place(f, side, hx, hy)
    rng = random.Random(f"{seed}/{side}/{level}")
    offices = level in OFFICE_FLOORS
    if level == 0:
        outer = GROUND[side]
    else:
        kinds = list(rng.choice(OFFICES if offices else UPPER))
        rng.shuffle(kinds)
        outer = split(rng, kinds, WING_L)
    x = 0
    for i, (kind, w) in enumerate(outer):
        room(sub(p, x, 0, w, 6), kind, w, rng, f"{side}{level}{i + 1}",
             gate=kind == "loading")
        x += w

    if level == 0:
        p.fill(R["corridor"], 0, FLAT_D, WING_L, CORRIDOR)
        p.fill(R["hall"], 0, INNER, WING_L, 6)
        for x in (10, 24, 38):                   # three ways into the hall
            p.door(x, INNER, "N", tile=kit.DOOR_SECTION, frame=kit.FRAME_DARK)
        for x in range(12, 37):
            if x % 7 in (0, 1, 5, 6) and x != 24:
                p.window(x, INNER, "N", tile=kit.WINDOW_METAL, curtains=None)
    elif offices:
        p.fill(R["corridor"], 0, FLAT_D, WING_L, CORRIDOR)
        for i in range(7):
            q = sub(p, 7 * i, INNER, 7, 6, flip_y=True)
            if in_core(side, 7 * i):
                p.fill(R["deck"], 7 * i, INNER, 7, 6)
                p.door(7 * i + 3, INNER, "N", tile=kit.DOOR_SECTION, frame=kit.FRAME_DARK)
            else:
                kind = "office" if i % 3 else rng.choice(["archive", "control", "break"])
                room(q, kind, 7, rng, f"{side}{level}i{i + 1}")
    else:
        p.fill(R["deck"], 0, FLAT_D, WING_L, WING_D - FLAT_D)
        gallery(p, side, level, rng)

    # Red lamps along the corridor or the gallery: on the rooms' wall, and in between on the wall
    # across the corridor or, where it is open, on the columns at the edge of the hall
    walled = level == 0 or offices
    for x in range(0, WING_L, 7):
        p.furniture(kit.EMERGENCY_LAMP, "N", x, FLAT_D)
        if walled:
            p.furniture(kit.EMERGENCY_LAMP, "S", x + 4, FLAT_D + CORRIDOR - 1)
    if not offices:
        for x in range(3, WING_L, 7):
            if not in_core(side, x):
                p.furniture(kit.COLUMN_LAMP, "N", x, WING_D - 1)
    depth = CORRIDOR if walled else WING_D - FLAT_D
    for x in (4, 24, 44):
        wall_switch(p, FLAT_D, depth, x)
    if level == 0:
        for x in (15, 29):
            p.furniture(kit.TOOL_CABINET, "N", x, INNER)
            p.furniture(kit.WORKBENCH, "N", x + 1, INNER)
            p.furniture(kit.VICE_BENCH, "N", x + 4, INNER)
        wall_switch(p, INNER, WING_D - INNER, 11)

    # The wing ends: doors to the crossings, or nothing (the wall between the rooms stays)
    if level in ENTRANCE_FLOORS:
        for lx, s in ((0, "W"), (WING_L - 1, "E")):
            p.door(lx, FLAT_D + 1, s, tile=kit.DOOR_SECTION, frame=kit.FRAME_DARK)
        if ends:
            if p.side("N") in "NW":                 # the corridor wall that we see
                G.way_signs(p, FLAT_D, ends, inset=1)
            else:
                G.way_signs(p, FLAT_D + CORRIDOR - 1, ends, against="S", inset=1)


def wall_switch(p, y, depth, x):
    """A light switch near column x of the rows from y on: in sight if a wall there faces us."""
    try:
        switches.place_in(p, 0, y, WING_L, depth, (x, y))
    except ValueError:
        p.furniture(kit.LIGHT_SWITCH, "N", x + 1, y)


def gallery(p, side, level, rng):
    """Work places on an open gallery: rows 9-12, with a way along the rooms and the railing."""
    style = rng.choice(["benches", "lathes", "presses", "assembly"])
    x = 1
    while x + 6 < WING_L:
        # Keep the stairs, the foot of the bridges and the ends of the ring free
        if in_core(side, x) or in_core(side, x + 5) or x < 4 or x + 5 > WING_L - 4 or \
                (x <= max(AISLE) + 1 and x + 5 >= min(AISLE) - 1):
            x += 1
            continue
        if style == "benches":
            p.furniture(kit.VICE_BENCH, "N", x, 10)
            p.furniture(kit.VICE_BENCH, "S", x + 3, 10)
            p.furniture(kit.WORKBENCH, "N", x, 12)
            p.furniture(kit.TOOL_CABINET, "N", x + 3, 12)
        elif style == "lathes":
            p.furniture(rng.choice([kit.LATHE, kit.LATHE_BLUE]), "N", x, 10)
            p.furniture(rng.choice([kit.LATHE, kit.LATHE_BLUE]), "N", x, 12)
            p.furniture(kit.TOOL_CABINET, "N", x + 4, 10)
        elif style == "presses":
            for dx in (0, 2, 4):
                p.furniture(rng.choice([kit.PRESS, kit.PRESS_BLUE]), "N", x + dx, 10)
                p.furniture(rng.choice([kit.DRILL, kit.BANDSAW]), "N", x + dx, 12)
        else:
            for dx in range(5):
                p.furniture(kit.BELT, "N", x + dx, 11)
            p.furniture(kit.FOLDING_CHAIR, "S", x + 1, 12)
            p.furniture(kit.FOLDING_CHAIR, "S", x + 3, 12)
            p.furniture(kit.CRATE, "N", x, 9)
        x += 7


# ---------------------------------------------------------------------------------------
# The hall
# ---------------------------------------------------------------------------------------
def hall_machines(f, hx, hy, rng):
    """Four departments, one in each quarter; both main aisles stay free."""
    p = Place(f, hx, hy, HALL, HALL)
    # North-west: the lathe shop, in rows
    for y in range(3, 21, 3):
        for x in (2, 7, 12, 17):
            p.furniture(kit.LATHE if y % 2 else kit.LATHE_BLUE, "N", x, y)
        p.furniture(kit.TOOL_CABINET, "N", 21, y)
    # North-east: two belt lines through presses and a curing oven, with robots beside them
    for y in (4, 12):
        for x in range(28, 46):
            if x == 36:
                p.furniture(kit.OVEN, "N", x, y)
            elif x == 37:
                continue
            else:
                p.furniture(kit.BELT_PRESS if x in (31, 41) else kit.BELT, "N", x, y)
        for x in (29, 33, 39, 43):
            p.furniture(kit.ROBOT, "N", x, y - 2)
        for x in (30, 34, 39, 44):
            p.furniture(kit.FOLDING_CHAIR, "S", x, y + 1)
            p.furniture(kit.CRATE, "N", x + 1, y + 2)
    for x in range(28, 46, 3):
        p.furniture(rng.choice([kit.PALLET, kit.PALLET_FULL, kit.CRATE]), "N", x, 18)
        p.furniture(rng.choice([kit.PALLET, kit.PALLET_FULL, kit.CRATE]), "N", x + 1, 20)
    # South-west: presses, drills and saws, with their switch cabinets
    for y in range(28, 44, 4):
        for x in range(2, 21, 3):
            p.furniture(rng.choice([kit.PRESS, kit.PRESS_BLUE]) if y % 8 else
                        rng.choice([kit.DRILL, kit.BANDSAW]), "N", x, y)
            p.furniture(kit.CRATE if x % 2 else kit.BARREL, "N", x + 1, y)
    for x in (2, 5, 8):
        p.furniture(kit.SWITCHGEAR, "N", x, 45)
    # South-east: tanks, mixing drums and barrels
    for y in (28, 32, 36):
        p.furniture(kit.TANK, "N", 29, y)
        p.furniture(kit.TANK, "N", 36, y)
        _row(p, kit.TUMBLER, "N", (42, 44), y)
    for y in (40, 42):
        for x in range(29, 46, 2):
            p.furniture(rng.choice([kit.BARREL, kit.BARREL, kit.PALLET]), "N", x, y)


# Columns that carry the bridges, along both sides of the main aisles: hall squares by bridge
COLUMNS = {"NS": [(AISLE[0] - 1 if k % 2 == 0 else AISLE[-1] + 1, y)
                  for k, y in enumerate((4, 11, 18, 22, 26, 30, 37, 44))],
           "WE": [(x, AISLE[0] - 1 if k % 2 else AISLE[-1] + 1)
                  for k, x in enumerate((4, 11, 18, 22, 26, 30, 37, 44))]}


def bridge_columns(f, level, hx, hy):
    """The columns on this floor. Those on the ground carry red lamps, which light the aisles."""
    for under, run in BRIDGES.items():
        if level < under:
            for x, y in COLUMNS[run]:
                f.furniture(kit.COLUMN if level else kit.COLUMN_LAMP, "N" if run == "NS" else "W",
                            hx + x, hy + y)


def in_void(level, x, y):
    """Is hall square (x, y) open space on this floor? (Not the bridge or a corner platform.)"""
    if level in BRIDGES and (x if BRIDGES[level] == "NS" else y) in AISLE:
        return False
    if level not in OFFICE_FLOORS and min(x, HALL - 1 - x) < CORNER and \
            min(y, HALL - 1 - y) < CORNER:
        return False
    return True


def hall(f, level, hx, hy, R, seed):
    bridge_columns(f, level, hx, hy)
    if level == 0:
        f.fill(R["hall"], hx, hy, HALL, HALL)
        hall_machines(f, hx, hy, random.Random(f"{seed}/hall"))
        return
    bridge = BRIDGES.get(level)
    for y in range(HALL):
        for x in range(HALL):
            if in_void(level, x, y):
                f.fill(R["void"], hx + x, hy + y, 1, 1)
            else:
                on_bridge = bridge and (x if bridge == "NS" else y) in AISLE
                f.fill(R["bridge" if on_bridge else "deck"], hx + x, hy + y, 1, 1)
    fence(f, level, hx, hy, R)


def fence(f, level, hx, hy, R):
    """Railings wherever a floor meets the open space; office floors get walls and windows."""
    offices = level in OFFICE_FLOORS
    walkable = (R["deck"], R["bridge"])

    def side(x, y):
        """What stands on a square beside the hall's edge: "void", "floor" or "office"."""
        r = f.room_at(x, y)
        return "void" if r is R["void"] else "floor" if r in walkable else "office"

    for a in range(HALL):
        for b in range(HALL + 1):
            for d in "NW":
                x, y = (hx + a, hy + b) if d == "N" else (hx + b, hy + a)
                pair = {side(x, y), side(*((x, y - 1) if d == "N" else (x - 1, y)))}
                run = "W" if d == "N" else "N"              # direction of a wall on that edge
                if pair == {"void", "floor"}:
                    f.wall(x, y, run, 1, **RAIL.walls)
                elif pair == {"void", "office"}:
                    f.wall(x, y, run, 1, exterior=kit.EXT_WALL, interior=kit.W_FACTORY)
                elif pair == {"floor"} and f.room_at(x, y) is not f.room_at(
                        *((x, y - 1) if d == "N" else (x - 1, y))):
                    f.wall(x, y, run, 1, exterior=None, interior=None)   # gallery to bridge
    assert offices or all(side(hx + x, hy - 1) != "office" for x in range(HALL))


def factory(b, hx, hy, floors, seed="factory", names=None):
    """Fill the module whose hall has its north-west square at (hx, hy), on `floors` floors.
    names: of its crossings, north-west, north-east, south-west and south-east."""
    nw, ne, sw, se = names or [None] * 4
    ends = dict(N=(nw, ne), S=(sw, se), W=(nw, sw), E=(ne, se))
    R = kit.factory_rooms()
    top = floors - 1
    well = kit.rooms()["well"]
    for level, f in enumerate(b.floors[:floors]):
        for side in "NSWE":
            factory_wing(f, level, side, hx, hy, R, seed, ends[side] if names else None)
        hall(f, level, hx, hy, R, seed)
        for side in "NS":
            G.stair_core(f, level, top, *core_at(side, hx, hy), {"well": well}, rail=RAIL)
    return R


def build_factory(floors=6, seed="factory"):
    """A preview building: the module with its four crossings."""
    b = G.new_building(HALL + 2 * CROSS, HALL + 2 * CROSS, floors)
    R = kit.rooms()
    for level, f in enumerate(b.floors):
        for x0 in (0, CROSS + HALL):
            for y0 in (0, CROSS + HALL):
                G.crossing(f, level, floors - 1, x0, y0, R)
    factory(b, CROSS, CROSS, floors, seed)
    return b


def main():
    """Check the module and draw it: python khrusch_factory.py [--no-previews]"""
    import os
    import sys
    from check import check
    b = build_factory()
    problems, reached = check(b)
    print(f"factory: {len(b.floors)} floors, {reached} squares reached, {len(problems)} problems")
    for p in problems:
        print("  ", p)
    if "--no-previews" not in sys.argv:
        import render
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Previews")
        render.plan(b, 0, os.path.join(out, "factory_plan_ground.png"), px=12, legend=False)
        render.plan(b, 2, os.path.join(out, "factory_plan_gallery.png"), px=12, legend=False)
        render.plan(b, 3, os.path.join(out, "factory_plan_offices.png"), px=12, legend=False)
        render.iso(b, [0], os.path.join(out, "factory_iso_ground.png"), scale=0.18)
        render.iso(b, [0, 1, 2], os.path.join(out, "factory_iso_3_floors.png"), scale=0.18)
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
