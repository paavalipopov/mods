"""A wing floor for people who matter, on the same 49 x 15 as a floor of flats.

Two flats side by side make one of theirs, 14 x 6: a salon, a bedroom, a study, a kitchen and a bathroom
around a hall. Seven flats on a side make three such pairs and leave one over, and that one is for the
whole floor: a laundry, a club, or the "red corner" with books and newspapers. The corridor has veneer
on the walls, parquet, a red runner, and a table by the gate where the attendant sat."""
import kit
import kit_places as K
import khrusch_gen as G
import khrusch_rooms as rooms
import switches
from khrusch_gen import CORRIDOR, FLAT_D, FLAT_W, OPPOSITE, Place, WING_D, WING_L
from tbx import Room

DOUBLE = 2 * FLAT_W
SHARED = ("laundry", "homeclub", "redcorner")
# Which flats begin a pair on each side, and the one left over
ROWS = {"N": ((0, 3, 5), 2), "S": ((0, 2, 5), 4)}
ENTRANCE = 6                                    # column of the front door in a pair, on the corridor's row

# Rooms of a pair: kind -> (x, y, w, h), and doors as (x, y, side, the room behind it), from the hall or
# the room named first. The windows are in row 0, the corridor is beyond row 5. The windows' places depend
# on whether the first flat of the pair is an even one: 1-2, 5, 8, 11-12, or 1, 4-5, 8-9, 12
PLANS = (
    (dict(salon=(0, 0, 6, 4), richkitchen=(6, 0, 3, 4), richbedroom=(9, 0, 5, 4), study=(0, 4, 3, 2),
          richhall=(3, 4, 7, 2), richbath=(10, 4, 2, 2), dressing=(12, 4, 2, 2)),
     [("richhall", 4, 4, "N", "salon"), ("richhall", 7, 4, "N", "richkitchen"),
      ("richhall", 9, 4, "N", "richbedroom"), ("richhall", 3, 5, "W", "study"),
      ("richhall", 9, 5, "E", "richbath"), ("richbedroom", 12, 3, "S", "dressing")]),
    (dict(richkitchen=(0, 0, 3, 4), salon=(3, 0, 7, 4), richbedroom=(10, 0, 4, 4), richbath=(0, 4, 2, 2),
          richhall=(2, 4, 9, 2), study=(11, 4, 3, 2)),
     [("richhall", 2, 4, "N", "richkitchen"), ("richhall", 6, 4, "N", "salon"),
      ("richhall", 10, 4, "N", "richbedroom"), ("richhall", 2, 5, "W", "richbath"),
      ("richhall", 10, 5, "E", "study")]),
)
STEP = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}


def pair(p, first, side, tag, rng):
    """Draw the flat made of flats `first` and `first + 1` on a side of the wing p."""
    layout, doors = PLANS[first % 2]
    south = side == "S"
    x0, y0 = FLAT_W * first, WING_D - FLAT_D if south else 0

    def turned(x, y, s):
        """The plan is drawn for the north side; the south one is its mirror image."""
        return (x, FLAT_D - 1 - y, OPPOSITE[s] if s in "NS" else s) if south else (x, y, s)

    ways = {kind: [] for kind in layout}        # each room's doors, the way in first
    x, y, s = turned(ENTRANCE, FLAT_D - 1, "S")
    ways["richhall"].append((x, y, s))
    p.door(x0 + x, y0 + y, s, tile=kit.DOOR_RICH, frame=kit.FRAME_DARK)
    for room, x, y, s, behind in doors:
        x, y, s = turned(x, y, s)
        p.door(x0 + x, y0 + y, s)
        dx, dy = STEP[s]
        ways[behind].insert(0, (x + dx, y + dy, OPPOSITE[s]))
        ways[room].append((x, y, s))

    row = 0 if side == "N" else WING_D - 1
    for m in (first, first + 1):                # as in a floor of ordinary flats
        wide, narrow = (1, 5) if m % 2 == 0 else (4, 1)
        drawn = rng.choice(["closed", "open", "open"])
        for half, w in zip("AB", G.wide_window(p, FLAT_W * m + wide, row, side)):
            w.curtains = kit.CURTAINS_OURS[half, drawn]
        G.narrow_window(p, FLAT_W * m + narrow, row, side).curtains = kit.CURTAINS_OURS["C", drawn]

    papers, done = rng.sample(kit.RICH_WALLPAPERS, 2), []
    for kind, (x, y, w, h) in layout.items():
        if south:
            y = FLAT_D - y - h
        q = _room(p, kind, f"{tag}: ", papers[kind != "salon"], x0 + x, y0 + y, w, h)
        inside = [(a - x, b - y, s) for a, b, s in ways[kind]]
        rooms.furnish(kind, q, w, h, inside, rng)
        done.append((q, w, h, inside[0][:2]))
    for q, w, h, door in done:                  # furniture of the next room can hide a switch too
        switches.place_in(q, 0, 0, w, h, door)


def _room(p, kind, tag, paint, x, y, w, h):
    """Fill squares of the wing with a room. -> the Place to furnish it in"""
    room = rooms.make(kind, "", paint)
    room.name = f"{tag}{room.name}"
    p.fill(room, x, y, w, h)
    return Place(p.f, *p.rect(x, y, w, h)[:2], w, h, swap=p.sw)


def shared_room(p, flat, side, kind, tag, rng):
    """The flat left over, for everybody."""
    x, y = FLAT_W * flat, 0 if side == "N" else WING_D - FLAT_D
    q = _room(p, kind, f"{tag}: ", kit.PAINTS[1], x, y, FLAT_W, FLAT_D)
    door = (2, FLAT_D - 1, "S") if side == "N" else (2, 0, "N")
    q.door(*door, tile=kit.DOOR_RICH, frame=kit.FRAME_DARK)
    wide, narrow = (1, 5) if flat % 2 == 0 else (4, 1)
    row = 0 if side == "N" else FLAT_D - 1
    for w in G.wide_window(q, wide, row, side):
        w.curtains = None
    G.narrow_window(q, narrow, row, side)
    rooms.furnish(kind, q, FLAT_W, FLAT_D, [door], rng)
    switches.place_in(q, 0, 0, FLAT_W, FLAT_D, door[:2])


def floor(s):
    """s: a khrusch_places.Story"""
    p, rng = s.p, s.rng
    p.fill(Room(f"Corridor {s.name}", "hall", (120, 190, 170), kit.W_VENEER, rooms.F_PARQUET), 0, FLAT_D,
           WING_L, CORRIDOR)
    kinds = dict(zip("NS", rng.sample(SHARED, 2)))
    for side, (pairs, left) in ROWS.items():
        for first in pairs:
            pair(p, first, side, f"Flat {s.name}{side}{first + 1}", rng)
        shared_room(p, left, side, kinds[side], f"Flat {s.name}{side}{left + 1}", rng)
    corridor(s, kinds["N"])


def corridor(s, shared):
    p, rng, y, low = s.p, s.rng, FLAT_D, FLAT_D + CORRIDOR - 1
    for x in range(WING_L):
        p.furniture(kit.RUNNER, "N", x, y + 1)
    # The wall we see. Doors at 6, 27 and 41, and at 16 for the shared room
    pairs, left = ROWS["N"]
    for first in pairs:
        at = FLAT_W * first + ENTRANCE + 1
        p.furniture(kit.SIGNS[f"flat {2 * first + 1}"], "N", at, y)
        p.furniture(kit.SIGNS[f"flat on {G.floor_letter(s.level)}"], "N", at, y)
    p.furniture(kit.SIGNS[shared], "N", FLAT_W * left + 3, y)
    p.furniture(kit.SIGNS["attendant"], "N", 2, y)
    for x, item in zip((21, 24, 38, 44), rng.sample(K.PICTURES, 4)):
        p.furniture(item, "N", x, y)
    for x in (4, 14, 20, 30, 39, 45):
        p.furniture(kit.EMERGENCY_LAMP, "N", x, y)
    for x in (1, 15, 32, 46):
        p.furniture(kit.LIGHT_SWITCH, "N", x, y)
    if s.code:
        G.corridor_names(p, y, s.code, s.level)
    # Across from it. Doors at 6, 20 and 41, and at 30 for the shared room
    p.furniture(kit.CHAIR, "W", 1, low)
    p.furniture(kit.KITCHEN_TABLE, "W", 2, low)
    p.furniture(K.PHONE_BLACK, "W", 2, low)
    for x in (12, 34):
        p.furniture(K.PUBLIC_BENCH, "S", x, low)
    for x in (4, 10, 16, 24, 37, 47):
        p.furniture(kit.PLANT, "S", x, low)
    for x in (8, 18, 27, 39, 45):
        p.furniture(kit.EMERGENCY_LAMP, "S", x, low)
