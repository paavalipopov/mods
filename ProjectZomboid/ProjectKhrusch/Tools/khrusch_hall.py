"""What the buildings share that take a courtyard and its four wings (khrusch_pool.py, khrusch_water.py, ...): the wings
around the hall, railings, stairs, rows of things.

The hall is 49 x 49 squares. In each wing a corridor runs along it, with a row of rooms on its far side and one between
it and the hall. A row is written down as [(kind of room, width)] in modules of seven squares, seven of them altogether.
"stairs" is the way up, and a "lobby" in the near row leads into the hall: its door is in the third column. Rooms of the
near row have windows to the hall. Where there is no near row, the hall goes on as far as the corridor."""
import khrusch_factory as F
import khrusch_gen as G
import khrusch_places as P
import kit
from khrusch_gen import CORRIDOR, CROSS, FLAT_D, FLAT_W, WING_D, WING_L

HALL = WING_L
INNER = {"N": "S", "S": "N", "W": "S", "E": "N"}       # the side of a wing that is beside the hall, in its own squares
DOORS = (10, 24, 38)                            # columns of the doors from a corridor to where the hall goes on
RAIL = kit.RAILING_STEEL


def row(p, item, xs, y, against="N"):
    for x in xs:
        p.furniture(item, against, x, y)


def row_down(p, item, against, x, ys):
    for y in ys:
        p.furniture(item, against, x, y)


def wing(f, level, side, hx, hy, rows, place, seed, name, stairs, beyond=None):
    """One floor of a wing. rows: of its far side and its near one, None if the hall goes on there. place: whose paint and
    plates it has (khrusch_places.py). name: the wing's. stairs, beyond: the rooms for the stairs, and where the hall goes
    on."""
    x0, y0 = {"N": (hx, hy - WING_D), "S": (hx, hy + HALL), "W": (hx - WING_D, hy), "E": (hx + HALL, hy)}[side]
    s = P.Story(f, level, x0, y0, side in "WE", place, level, f"{seed}/{side}", f"{place} {side}", name, place)
    p, inner = s.p, INNER[side]
    p.fill(s.room("Corridor", P.STRAIGHT, (120, 190, 170), kit.F_PUBLIC), 0, FLAT_D, WING_L, CORRIDOR)
    far, near = rows
    beside = P.SOUTH if inner == "S" else FLAT_D - 1            # the row along the corridor, towards the hall
    spec = {G.OPPOSITE[inner]: far, inner: near or [("open", 7)]}
    for at, kinds in spec.items():
        x = 0
        for k, (kind, modules) in enumerate(kinds):
            w = FLAT_W * modules
            if kind in ("open", "stairs"):
                p.fill(stairs if kind == "stairs" else beyond, x, P.SOUTH if at == "S" else 0, w, FLAT_D)
                for d in DOORS if kind == "open" else (x + 3,):
                    p.door(d, beside, G.OPPOSITE[inner], tile=kit.DOOR_SECTION, frame=kit.FRAME_DARK)
            else:
                s.steel = at == inner                           # their windows look into the hall
                P.room(s, kind, x, w, at, f"{s.name}{at}{k + 1}")
            x += w
        assert x == WING_L, (level, side, at)
    s.steel = False
    P.corridor_things(s, spec, FLAT_D)
    for x in range(4, WING_L, FLAT_W):
        p.furniture(kit.EMERGENCY_LAMP, "S", x, P.SOUTH - 1)
    for x, end in ((0, "W"), (WING_L - 1, "E")):
        p.door(x, P.MIDDLE, end, tile=kit.DOOR_SECTION, frame=kit.FRAME_DARK)


def cores(f, level, floors, hx, hy, well, *more):
    """The stairs of the north wing and of the south one, and of more places."""
    for x, y in (F.core_at("N", hx, hy), F.core_at("S", hx, hy), *more):
        G.stair_core(f, level, floors - 1, x, y, {"well": well}, rail=RAIL)


def flight(p, x, y, steps=()):
    """Steps that climb north over (x, y + 1 .. y + 3) and end on (x, y) one floor up, with a railing on either side, but
    not between two flights. steps: the columns of all flights in this row."""
    for off in (0, 1):
        if x + 2 * off - 1 not in steps:
            p.furniture(RAIL.slope, "W", x + off, y + 1)
    p.f.stairs(*p.sq(x, y), "N")


def fences(p, walk, space, bare=(), free=(), rail=RAIL):
    """Railings in the hall wherever one could fall from a room of walk into one of space, and nothing between two rooms
    of walk. bare: rooms that have none. free: edges (x, y, "N" or "W") without one"""
    for y in range(HALL + 1):
        for x in range(HALL + 1):
            for side, q in (("N", (x, y - 1)), ("W", (x - 1, y))):
                if (x if side == "N" else y) == HALL:
                    continue
                gx, gy = p.x0 + x, p.y0 + y
                a, b = p.f.room_at(gx, gy), p.f.room_at(p.x0 + q[0], p.y0 + q[1])
                if a is b or not (a in walk and (b is space or b in walk) or b in walk and a is space):
                    continue
                none = a in walk and b in walk or a in bare or b in bare or (x, y, side) in free
                p.f.wall(gx, gy, "W" if side == "N" else "N", 1, **({} if none else rail.walls))


def alone(make, floors=6, seed="alone"):
    """Such a building between four stair halls, to check and to draw it."""
    b = G.new_building(HALL + 2 * CROSS, HALL + 2 * CROSS, floors)
    shared = kit.rooms()
    for level, f in enumerate(b.floors):
        for x in (0, CROSS + HALL):
            for y in (0, CROSS + HALL):
                G.crossing(f, level, floors - 1, x, y, shared)
    make(b, CROSS, CROSS, floors, seed)
    return b
