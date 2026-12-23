"""Khrusch generator: places the repeatable pieces of the megastructure into BuildingEd
buildings (.tbx).

Grid (agreed layout):
  - Flats are 7 wide x 6 deep, 7 per side of a 3-wide corridor, so a wing is 49 x 15.
  - Wings meet at 15 x 15 crossings: a 3 x 3 grid of 5 x 5 squares with four corner
    service rooms, four corridor arms and the stair core in the middle.
  - The module is 64 tiles (wing + crossing), and courtyards are 49 x 49.

Templates draw in their own local grid through Place, which moves, mirrors and turns
them together with their doors, windows and furniture.
"""
import random

import kit
from tbx import Building

FLAT_W, FLAT_D = 7, 6
CORRIDOR = 3
FLATS_PER_SIDE = 7
WING_L = FLAT_W * FLATS_PER_SIDE         # 49
WING_D = 2 * FLAT_D + CORRIDOR           # 15
CROSS = WING_D                           # crossings are as wide as the wings
BLOCK = 5                                # crossing squares and corner rooms

OPPOSITE = {"N": "S", "S": "N", "W": "E", "E": "W"}


class Place:
    """Maps a template's local grid onto a building floor.

    - The local grid is w x h squares; (x0, y0) is where its north-west square lands.
    - flip_x and flip_y mirror the template, then swap transposes it (x <-> y).
    - Sides (N, S, E, W) given in local terms turn with the template.
    """

    def __init__(self, floor, x0, y0, w, h, flip_x=False, flip_y=False, swap=False):
        self.f, self.x0, self.y0, self.w, self.h = floor, x0, y0, w, h
        self.fx, self.fy, self.sw = flip_x, flip_y, swap

    def sq(self, lx, ly):
        if not (0 <= lx < self.w and 0 <= ly < self.h):
            raise ValueError(f"local square {lx},{ly} outside {self.w}x{self.h}")
        a = self.w - 1 - lx if self.fx else lx
        b = self.h - 1 - ly if self.fy else ly
        if self.sw:
            a, b = b, a
        return self.x0 + a, self.y0 + b

    def side(self, s):
        if self.fx and s in "WE":
            s = OPPOSITE[s]
        if self.fy and s in "NS":
            s = OPPOSITE[s]
        if self.sw:
            s = {"N": "W", "W": "N", "S": "E", "E": "S"}[s]
        return s

    def edge(self, lx, ly, s):
        """Return BuildingEd's (x, y, dir) for side s of local square (lx, ly)."""
        x, y = self.sq(lx, ly)
        return {"N": (x, y, "N"), "S": (x, y + 1, "N"),
                "W": (x, y, "W"), "E": (x + 1, y, "W")}[self.side(s)]

    def rect(self, lx, ly, lw, lh):
        (ax, ay), (bx, by) = self.sq(lx, ly), self.sq(lx + lw - 1, ly + lh - 1)
        return min(ax, bx), min(ay, by), abs(bx - ax) + 1, abs(by - ay) + 1

    def fill(self, room, lx, ly, lw, lh):
        self.f.fill(room, *self.rect(lx, ly, lw, lh))

    def door(self, lx, ly, s, tile=None, frame=None):
        x, y, d = self.edge(lx, ly, s)
        return self.f.door(x, y, d, tile=tile, frame=frame)

    def window(self, lx, ly, s, **kw):
        x, y, d = self.edge(lx, ly, s)
        return self.f.window(x, y, d, **kw)

    def furniture(self, item, against, lx, ly):
        """Place item with its back to local wall `against`.

        - (lx, ly) is the local north-west square of its footprint.
        - The footprint turns with the template; E/S pieces have the W/N footprint.
        """
        g = self.side(against)
        if g not in item.entries:
            raise ValueError(f"{item.label}: no tiles for orientation {g}")
        fw, fh = item.size({"E": "W", "S": "N"}.get(against, against))
        x, y, w, h = self.rect(lx, ly, fw, fh)
        if (w, h) != item.size(g):
            raise ValueError(f"{item.label}: footprint {w}x{h} does not match {g}")
        return self.f.furniture(item, g, x, y)


# ---------------------------------------------------------------------------------------
# Flat 7 x 6: courtyard (windows) on the local north side, corridor on the south side.
#
#   x: 0 1 2 3 4 5 6
#   0  L L L L K K K      L living room 4x4, K kitchen 3x4
#   1  L L L L K K K
#   2  L L L L K K K
#   3  L L L L K K K
#   4  H H H H H B B      H hall 5x2, B bathroom 2x2
#   5  H H H H H B B
#          ^ entrance on the south edge of (2, 5)
# ---------------------------------------------------------------------------------------
STORIES = ("normal", "poor", "empty", "abandoned")


def flat(p, R, rng, story="normal"):
    """Draw one flat; rng picks the furniture variant.

    - story: "normal", "poor" (mattresses, boxes, little else), "empty" (only the
      bathroom and kitchen fittings) or "abandoned" (what was left behind, plus junk).
    """
    p.fill(R["living"], 0, 0, 4, 4)
    p.fill(R["kitchen"], 4, 0, 3, 4)
    p.fill(R["flat_hall"], 0, 4, 5, 2)
    p.fill(R["bath"], 5, 4, 2, 2)

    entrance = kit.DOOR_FLAT if rng.random() < 0.7 else kit.DOOR_FLAT_WOOD
    p.door(2, 5, "S", tile=entrance, frame=kit.FRAME_DARK)        # entrance
    p.door(1, 4, "N")                                              # hall -> living room
    p.door(4, 4, "N")                                              # hall -> kitchen
    p.door(5, 4, "W")                                              # hall -> bathroom
    windows = wide_window(p, 1, 0, "N") + [p.window(5, 0, "N")]

    # A light switch in every room, on the wall beside its door
    for x, y in ((0, 3), (4, 3), (0, 5), (5, 5)):
        p.furniture(kit.LIGHT_SWITCH, "W", x, y)

    # Bathroom and kitchen fittings stay in every flat
    p.furniture(kit.BATH_SINK, "N", 5, 4)
    p.furniture(kit.TOILET, "N", 6, 4)
    p.furniture(kit.BATHTUB, "W", 5, 5)
    p.furniture(kit.COUNTER, "E", 6, 2)
    p.furniture(kit.KITCHEN_SINK, "E", 6, 2)
    p.furniture(kit.STOVE, "E", 6, 3)

    if story == "normal":
        living_room(p, rng)
        kitchen(p, rng)
        hall(p, rng)
    elif story == "poor":
        poor_flat(p, rng)
    elif story == "abandoned":
        abandoned_flat(p, rng)
    elif story != "empty":
        raise ValueError(f"unknown flat story {story}")
    hang_curtains(windows, rng, story)


def wide_window(p, lx, ly, side):
    """The window two squares wide, in local squares (lx, ly) and (lx + 1, ly)."""
    edges = [p.edge(lx, ly, side), p.edge(lx + 1, ly, side)]
    edges.sort(key=lambda e: e[0] if e[2] == "N" else -e[1])      # half A comes first
    return [p.f.window(x, y, d, tile=kit.WINDOW_WIDE[h]) for h, (x, y, d) in zip("AB", edges)]


def hang_curtains(windows, rng, story):
    """Closed, drawn back or none: the same for both halves of the wide window."""
    odds = {"normal": (35, 50, 15), "poor": (25, 25, 50)}.get(story, (5, 15, 80))
    living, kitchen = (rng.choices(["closed", "open", None], odds)[0] for _ in range(2))
    for h, w in zip("AB", windows):
        w.curtains = kit.CURTAINS_WIDE.get((h, living))
    windows[-1].curtains = {"closed": kit.CURTAINS, "open": kit.CURTAINS_OPEN}.get(kitchen)


def hall(p, rng):
    """Furnish the 5 x 2 hall (entrance on the south side of (2, 5))."""
    if rng.random() < 0.7:
        p.furniture(kit.WARDROBE, "W", 0, 4)
    else:
        p.furniture(kit.BOOKCASE, "W", 0, 4)
    extra = rng.choices([kit.DRESSER, kit.SHELF_LOW, None], [5, 2, 3])[0]
    if extra:
        p.furniture(extra, "S", 3, 5)


def poor_flat(p, rng):
    """Mattresses on the floor, boxes for wardrobes, an old chair, maybe an old TV."""
    p.furniture(kit.MATTRESS, "N", 2, 0)
    p.furniture(kit.MATTRESS, "N", 3, 0)
    p.furniture(kit.BOXES, "W", 0, 0)
    if rng.random() < 0.6:
        p.furniture(kit.OLD_CHAIR, "W", 0, 2)
    if rng.random() < 0.4:
        p.furniture(kit.TV, "E", 3, 2)
    if rng.random() < 0.5:
        p.furniture(kit.LITTER, "N", 1, 1)
    p.furniture(kit.CHAIR, "W", 4, 0)
    p.furniture(kit.KITCHEN_TABLE, "N", 5, 0)
    if rng.random() < 0.5:
        p.furniture(kit.FRIDGE, "W", 4, 2)
    p.furniture(kit.BOXES, "W", 0, 4)
    if rng.random() < 0.5:
        p.furniture(kit.BAGS, "S", 3, 5)


def abandoned_flat(p, rng):
    """Heavy pieces left behind, the rest gone; litter, bags and boxes everywhere."""
    if rng.random() < 0.6:
        p.furniture(kit.WARDROBE, "W", 0, 0)
    if rng.random() < 0.5:
        p.furniture(kit.SOFA, "W", 0, 2)
    p.furniture(kit.BED_DOUBLE if rng.random() < 0.4 else kit.MATTRESS, "N", 2, 0)
    # Litter and bin bags can be walked over; boxes only go against the east wall
    for x, y in ((1, 1), (2, 2), (1, 3), (2, 3)):
        if rng.random() < 0.6:
            p.furniture(rng.choice([kit.LITTER, kit.BAGS, kit.BAGS2]), "N", x, y)
    if rng.random() < 0.6:
        p.furniture(kit.BOXES, "E", 3, 3)
    if rng.random() < 0.5:
        p.furniture(kit.KITCHEN_TABLE, "N", 5, 0)
    p.furniture(kit.LITTER, "N", 5, 2)
    if rng.random() < 0.5:
        p.furniture(kit.BOXES, "W", 0, 4)
    p.furniture(kit.LITTER, "N", 3, 4)


def living_room(p, rng):
    """Furnish the 4 x 4 living room (door on the south side of (1, 3)).

    - West wall: a wardrobe, sideboard or two bookcases, then the sofa.
    - North-east corner: a double bed, or a single bed with a bookcase.
    - East wall and the middle: TV, bookcases, plants, lamps, a rug, a coffee table.
    """
    corner = rng.choice([kit.WARDROBE, kit.SIDEBOARD, "bookcases"])
    if corner == "bookcases":
        p.furniture(kit.BOOKCASE, "W", 0, 0)
        p.furniture(kit.BOOKCASE, "W", 0, 1)
    else:
        p.furniture(corner, "W", 0, 0)
    p.furniture(kit.SOFA, "W", 0, 2)

    if rng.random() < 0.6:
        p.furniture(kit.BED_DOUBLE, "N", 2, 0)
    else:
        p.furniture(kit.BED_SINGLE, "E", 2, 0)
        p.furniture(kit.BOOKCASE, "E", 3, 1)

    facing_sofa = rng.choices([kit.TV, kit.BOOKCASE, kit.PLANT, None], [5, 3, 1, 1])[0]
    by_door = rng.choices([kit.DRESSER, kit.BOOKCASE, kit.LAMP, None], [4, 2, 2, 2])[0]
    for y, item in ((2, facing_sofa), (3, by_door)):
        if item:
            p.furniture(item, "E", 3, y)
    if facing_sofa in (kit.TV, kit.BOOKCASE) and rng.random() < 0.3:   # else (3, 2) is boxed in
        p.furniture(kit.COFFEE_TABLE, "W", 2, 2)
    if rng.random() < 0.4:
        p.furniture(rng.choice([kit.RUG_RED, kit.RUG_GREEN]), "N", 1, 2)


def kitchen(p, rng):
    """Furnish the 3 x 4 kitchen (door on the south side of (4, 3)).

    - A table under the window with a chair either side, all in one line.
    - Row 1 stays free so both chairs can be reached.
    - The fridge stands on the west wall by the door; the sink and stove on the east
      wall are fittings that flat() adds to every flat.
    """
    p.furniture(kit.CHAIR, "W", 4, 0)
    p.furniture(kit.KITCHEN_TABLE, "N", 5, 0)
    p.furniture(kit.CHAIR, "E", 6, 0)
    p.furniture(kit.FRIDGE, "W", 4, 2)


# ---------------------------------------------------------------------------------------
# Crossing 15 x 15:
#
#   [corner NW][arm N][corner NE]
#   [arm W    ][ hub ][arm E    ]
#   [corner SW][arm S][corner SE]
#
# Stair core (the 5 x 5 hub, local coordinates):
#   - Columns 0 and 4 are walkways, rows 0 and 4 are landings.
#   - Flights climb north, in column 1 on even floors and column 3 on odd floors.
#   - Column 2, rows 1-3, is the open well.
#   - Above floor 0, the well and the opening over the flight below form a 2 x 3 hole
#     (room "well": no floor, no walls). Railings fence it, except where you step off.
# ---------------------------------------------------------------------------------------
HUB = (5, 5)
RAIL = dict(exterior=kit.RAILING_EXT, interior=kit.RAILING_INT)


def flight_col(level):
    return 1 if level % 2 == 0 else 3


def stair_core(f, level, top_level, x0, y0, R, rail=None):
    """Add the stairs, hole and railings of the hub whose north-west square is (x0, y0)."""
    rail = rail or RAIL
    if level < top_level:
        f.stairs(x0 + flight_col(level), y0, "N")
    if level == 0:
        f.wall(x0 + 2, y0 + 1, "N", 3, **rail)               # fence the first flight
        return

    # Cut the hole: the well plus the opening over the flight below
    arrive = flight_col(level - 1)
    left, right = min(2, arrive), max(2, arrive)
    f.fill(R["well"], x0 + left, y0 + 1, right - left + 1, 3)

    # Fence it on every side but the step-off edge
    f.wall(x0 + left, y0 + 1, "N", 3, **rail)                # west side
    f.wall(x0 + right + 1, y0 + 1, "N", 3, **rail)           # east side
    f.wall(x0 + left, y0 + 4, "W", right - left + 1, **rail)  # south side
    f.wall(x0 + 2, y0 + 1, "W", 1, **rail)                   # north side, well only


def roof_booth(f, level, x0, y0, R):
    """The booth over a crossing's stairs, on the roof: the hub alone, with a metal door south."""
    hx, hy = x0 + HUB[0], y0 + HUB[1]
    f.fill(R["booth"], hx, hy, 5, 5)
    stair_core(f, level, level, hx, hy, R)
    f.door(hx + 2, hy + 5, "N", tile=kit.DOOR_SERVICE, frame=kit.FRAME_DARK)
    f.furniture(kit.LIGHT_SWITCH, "N", hx + 1, hy)
    f.furniture(kit.EMERGENCY_LAMP, "W", hx, hy + 3)


def crossing_hall(f, x0, y0, R):
    """Fill the arms and the hub as one plus-shaped stair hall."""
    f.fill(R["stairhall"], x0 + 5, y0, 5, CROSS)
    f.fill(R["stairhall"], x0, y0 + 5, CROSS, 5)


# ---------------------------------------------------------------------------------------
# Corner service rooms, 5 x 5. The local door is on the east side of (4, 2).
# ---------------------------------------------------------------------------------------
def laundry(p, R, level=1):
    """Fit 6 washers, 4 dryers and 2 folding tables."""
    p.fill(R["laundry"], 0, 0, 5, 5)
    p.door(4, 2, "E", tile=kit.DOOR_SERVICE, frame=kit.FRAME_DARK)
    p.furniture(kit.LIGHT_SWITCH, "E", 4, 1)
    for x in range(5):
        p.furniture(kit.WASHER, "N", x, 0)
    for y in range(1, 5):
        p.furniture(kit.DRYER, "W", 0, y)
    p.furniture(kit.WASHER, "S", 1, 4)
    p.furniture(kit.FOLDING_TABLE, "N", 2, 2)
    p.furniture(kit.FOLDING_TABLE, "S", 3, 4)


def rubbish(p, R, level=1):
    """Fit the chute hatch, bins, bags and a junk pile to break down for wood.

    - On the ground floor the chute empties into dumpsters instead of bins.
    """
    p.fill(R["rubbish"], 0, 0, 5, 5)
    p.door(4, 2, "E", tile=kit.DOOR_SERVICE, frame=kit.FRAME_DARK)
    p.furniture(kit.LIGHT_SWITCH, "E", 4, 1)
    p.furniture(kit.CHUTE, "N", 0, 0)
    if level == 0:
        p.furniture(kit.DUMPSTER, "N", 1, 0)
        p.furniture(kit.DUMPSTER, "N", 3, 0)
    else:
        for x in (1, 2, 3):
            p.furniture(kit.WHEELIE_BIN, "N", x, 0)
    p.furniture(kit.BAGS, "W", 0, 1)
    p.furniture(kit.BAGS2, "W", 0, 2)
    p.furniture(kit.LITTER, "N", 2, 1)

    # Pile thrown-out furniture in the south-west corner
    p.furniture(kit.OLD_CHAIR, "W", 0, 3)
    p.furniture(kit.BOXES, "W", 1, 3)
    p.furniture(kit.MATTRESS, "S", 0, 4)
    p.furniture(kit.MATTRESS, "S", 1, 4)
    p.furniture(kit.DRESSER, "S", 2, 4)
    p.furniture(kit.BOXES, "S", 3, 4)


def storage(p, R, level=1):
    """Placeholder storage cages: shelves, a locker and boxes."""
    p.fill(R["storage"], 0, 0, 5, 5)
    p.door(4, 2, "E", tile=kit.DOOR_SERVICE, frame=kit.FRAME_DARK)
    p.furniture(kit.LIGHT_SWITCH, "E", 4, 1)
    p.furniture(kit.METAL_SHELF, "N", 0, 0)
    p.furniture(kit.METAL_SHELF, "N", 2, 0)
    p.furniture(kit.LOCKER, "N", 4, 0)
    p.furniture(kit.METAL_SHELF, "W", 0, 2)
    p.furniture(kit.BOXES, "S", 0, 4)
    p.furniture(kit.BOXES, "S", 2, 4)


def electrical(p, R, level=1):
    """Placeholder electrical room: lockers standing in for switch cabinets."""
    p.fill(R["electrical"], 0, 0, 5, 5)
    p.door(4, 2, "E", tile=kit.DOOR_SERVICE, frame=kit.FRAME_DARK)
    p.furniture(kit.LIGHT_SWITCH, "E", 4, 1)
    for x in range(4):
        p.furniture(kit.LOCKER, "N", x, 0)
    p.furniture(kit.METAL_SHELF, "W", 0, 2)


SERVICES = {"laundry": laundry, "rubbish": rubbish, "storage": storage,
            "electrical": electrical}


def crossing(f, level, top_level, x0, y0, R,
             corners=("laundry", "rubbish", "electrical", "storage")):
    """Add a full crossing: stair hall, stair core and corner rooms (NW, NE, SW, SE).

    - Corner doors open onto the north and south arms.
    """
    crossing_hall(f, x0, y0, R)
    stair_core(f, level, top_level, x0 + HUB[0], y0 + HUB[1], R)
    f.furniture(kit.LIGHT_SWITCH, "W", x0 + 5, y0 + 1)
    # Emergency lamps on each arm, clear of the corner rooms' doors
    for lx, ly, d in ((5, 4, "W"), (2, 5, "N"), (12, 5, "N"), (5, 10, "W")):
        f.furniture(kit.EMERGENCY_LAMP, d, x0 + lx, y0 + ly)
    spots = [(0, 0, False, False), (10, 0, True, False),
             (0, 10, False, True), (10, 10, True, True)]
    for kind, (cx, cy, fx, fy) in zip(corners, spots):
        p = Place(f, x0 + cx, y0 + cy, BLOCK, BLOCK, flip_x=fx, flip_y=fy)
        SERVICES[kind](p, R, level)


# ---------------------------------------------------------------------------------------
# Wing 49 x 15: two rows of seven flats along a corridor (local: runs along x)
# ---------------------------------------------------------------------------------------
def flat_place(f, x0, y0, side, i, vertical=False):
    """The Place of flat i on side "N" or "S" of the wing whose north-west square is (x0, y0)."""
    w = Place(f, x0, y0, WING_L, WING_D, swap=vertical)
    gx, gy = w.sq(i * FLAT_W, 0 if side == "N" else FLAT_D + CORRIDOR)
    mirror = i % 2 == 1              # mirror neighbours so bathrooms share risers
    return Place(f, gx, gy, FLAT_W, FLAT_D, flip_x=mirror, flip_y=side == "S", swap=vertical)


def wing(f, level, x0, y0, R, flat_rooms, seed="wing", vertical=False, stories=None):
    """Add a wing. flat_rooms maps ("N" | "S", i) to that flat's rooms.

    - Local x runs along the wing; vertical wings run south, with the local north row of
      flats on the west side.
    - stories maps ("N" | "S", i) to a flat story (default: all normal).
    """
    w = Place(f, x0, y0, WING_L, WING_D, swap=vertical)
    w.fill(R["corridor"], 0, FLAT_D, WING_L, CORRIDOR)
    w.furniture(kit.LIGHT_SWITCH, "N", 1, FLAT_D)
    # An emergency lamp beside each north flat's door (doors are at 7k + 2 or 7k + 4)
    for k in range(FLATS_PER_SIDE):
        w.furniture(kit.EMERGENCY_LAMP, "N", 7 * k + 3, FLAT_D)
    for i in range(FLATS_PER_SIDE):
        for side in "NS":
            p = flat_place(f, x0, y0, side, i, vertical)
            story = (stories or {}).get((side, i), "normal")
            flat(p, flat_rooms[side, i], random.Random(f"{seed}/{level}/{side}{i}"), story)


def section_door(f, x, y, d):
    """Add the door between a wing corridor and a crossing arm."""
    return f.door(x, y, d, tile=kit.DOOR_SECTION, frame=kit.FRAME_DARK)


# ---------------------------------------------------------------------------------------
# Buildings
# ---------------------------------------------------------------------------------------
def new_building(w, h, floors):
    b = Building(w, h, kit.BUILDING_TILES)
    for _ in range(floors):
        b.add_floor()
    return b


def build_flat(seed="flat"):
    b = new_building(FLAT_W, FLAT_D, 1)
    flat(Place(b.floors[0], 0, 0, FLAT_W, FLAT_D), kit.flat_rooms(), random.Random(seed))
    return b


def build_stair_core(floors=3):
    """Build the crossing's stair hall alone (arms and hub, corners left empty)."""
    b = new_building(CROSS, CROSS, floors)
    R = kit.rooms()
    for lv, f in enumerate(b.floors):
        crossing_hall(f, 0, 0, R)
        stair_core(f, lv, floors - 1, HUB[0], HUB[1], R)
    return b


def build_service(kind, level=1):
    b = new_building(BLOCK, BLOCK, 1)
    SERVICES[kind](Place(b.floors[0], 0, 0, BLOCK, BLOCK), kit.rooms(), level)
    return b


def build_crossing_and_wing(floors=3):
    """Build a preview: one crossing (x 0-14) and the wing running east of it (x 15-63).

    - Every flat gets its own rooms: BuildingEd only puts walls between different rooms.
    - The same flat rooms repeat on every floor.
    """
    b = new_building(CROSS + WING_L, WING_D, floors)
    R = kit.rooms()
    flats = {(side, i): kit.flat_rooms(f"{side}{i + 1}")
             for side in "NS" for i in range(FLATS_PER_SIDE)}
    for lv, f in enumerate(b.floors):
        crossing(f, lv, floors - 1, 0, 0, R)
        wing(f, lv, CROSS, 0, R, flats)
        section_door(f, CROSS, FLAT_D + 1, "W")
    return b
