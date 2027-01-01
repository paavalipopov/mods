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
import switches
from tbx import Building
from tile_signs import BLANK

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

    def outside(self, lx, ly, s):
        """The square beyond side s of a local square, or None if it is off the floor."""
        x, y = self.sq(lx, ly)
        dx, dy = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}[self.side(s)]
        inside = 0 <= x + dx < self.f.w and 0 <= y + dy < self.f.h
        return (x + dx, y + dy) if inside else None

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
# "chair": nothing but a chair in the middle of the room (see wing's `alike`). The last three are for
# khrusch_odd.py
STORIES = ("normal", "poor", "empty", "abandoned", "chair", "bare", "shell", "burnt")
GONE = dict(tile=kit.NO_DOOR, frame=kit.NO_DOOR)
P_CHARRED = 0.75                 # how much of what can't burn away a fire leaves standing


class Ashes(Place):
    """A Place where furniture arrives as a fire has left it: charred, or not at all."""

    def __init__(self, p, rng):
        vars(self).update(vars(p), rng=rng)

    def furniture(self, item, side, x, y):
        left = kit.CHARRED.get(item.label)
        if left and self.rng.random() < P_CHARRED:
            super().furniture(left, side, x, y)


def flat(p, R, rng, story="normal", bars=False, entrance=True, ways=False):
    """Draw one flat; rng picks the furniture variant.

    - story: "normal", "poor" (mattresses, boxes, little else), "empty" (only the
      bathroom and kitchen fittings), "abandoned" (what was left behind, plus junk), "chair", "bare" (not
      even the fittings), "shell" (nor doors) or "burnt".
    - bars: grilles on the windows (ground floor).
    - entrance: False if no door leads to the corridor.
    - ways: nothing stands where people have knocked holes in the walls to the next flats.
    """
    p.fill(R["living"], 0, 0, 4, 4)
    p.fill(R["kitchen"], 4, 0, 3, 4)
    p.fill(R["flat_hall"], 0, 4, 5, 2)
    p.fill(R["bath"], 5, 4, 2, 2)

    odds = kit.DOOR_ODDS.get(story, kit.DOOR_ODDS[None])
    steel = kit.DOORS_FLAT[rng.choices(list(odds), list(odds.values()))[0]]
    inner = GONE if story in ("shell", "burnt") else {}
    if entrance:
        gone = story == "shell" or story == "burnt" and rng.random() < 0.6
        p.door(2, 5, "S", **(GONE if gone else dict(tile=steel, frame=kit.FRAME_DARK)))
    p.door(1, 4, "N", **inner)                                     # hall -> living room
    p.door(4, 4, "N", **inner)                                     # hall -> kitchen
    p.door(5, 4, "W", **inner)                                     # hall -> bathroom
    sun = rng.choice(["left", "right"]) if bars else None
    glass = story != "burnt"
    windows = wide_window(p, 1, 0, "N", sun, glass) + [narrow_window(p, 5, 0, "N", sun, glass)]

    if story == "burnt":
        p = Ashes(p, rng)
    # Bathroom and kitchen fittings stay in every flat
    row = kitchen_row(p)
    if story not in ("bare", "shell"):
        bathroom(p, rng)
        p.furniture(kit.STOVE, "E", 6, row[1])
        p.furniture(kit.COUNTER, "E", 6, row[2])
        p.furniture(kit.KITCHEN_SINK, "E", 6, row[2])
        p.furniture(kit.COUNTER, "E", 6, row[3])

    if story in ("normal", "burnt"):
        living_room(p, rng)
        kitchen(p, not ways)
        if not ways:
            hall(p, rng)
    elif story == "poor":
        poor_flat(p, rng)
    elif story == "abandoned":
        abandoned_flat(p, rng)
    elif story == "chair":
        p.furniture(kit.CHAIR, "N", 2, 1)
    elif story not in STORIES:
        from khrusch_lives import LIVES
        if story not in LIVES:
            raise ValueError(f"unknown flat story {story}")
        LIVES[story][1](p, rng)
        story = "normal"
    hang_curtains(windows, rng, story)

    # A light switch in every room, near its door and in sight (see switches.py)
    if story not in ("shell", "burnt"):
        switches.place_in(p, 0, 4, 5, 2, (2, 5))
        switches.place_in(p, 0, 0, 4, 4, (1, 3))
        switches.place_in(p, 4, 0, 3, 4, (4, 3))
        switches.place_in(p, 5, 4, 2, 2, (5, 4))


def _from_street(p, side):
    """Is a window on this local side seen from outside? (Its square is then the outer one.)"""
    return p.side(side) in "SE"


def wide_window(p, lx, ly, side, sun=None, glass=True):
    """The window two squares wide, in local squares (lx, ly) and (lx + 1, ly).
    sun: the corner where the rays of its grille start, "left" or "right"; None for no grille."""
    edges = [p.edge(lx, ly, side), p.edge(lx + 1, ly, side)]
    edges.sort(key=lambda e: e[0] if e[2] == "N" else -e[1])      # half A comes first
    tiles = [kit.WINDOW_BARRED[h, sun, _from_street(p, side)] if sun else
             (kit.WINDOW_WIDE if glass else kit.WINDOW_CHARRED)[h] for h in "AB"]
    return [p.f.window(x, y, d, tile=t) for t, (x, y, d) in zip(tiles, edges)]


def narrow_window(p, lx, ly, side, sun=None, glass=True):
    tile = (kit.WINDOW_BARRED["C", sun, _from_street(p, side)] if sun else
            kit.WINDOW if glass else kit.WINDOW_CHARRED["C"])
    return p.window(lx, ly, side, tile=tile, curtains=None)


def hang_curtains(windows, rng, story):
    """Closed, drawn back or none: the same for both halves of the wide window."""
    if story in ("bare", "shell", "burnt"):
        for w in windows:
            w.curtains = None
        return
    odds = {"normal": (35, 50, 15), "poor": (25, 25, 50)}.get(story, (5, 15, 80))
    living, kitchen = (rng.choices(["closed", "open", None], odds)[0] for _ in range(2))
    for h, w in zip("AB", windows):
        w.curtains = kit.CURTAINS_OURS.get((h, living))
    windows[-1].curtains = kit.CURTAINS_OURS.get(("C", kitchen))


def hall(p, rng):
    """Furnish the 5 x 2 hall (entrance on the south side of (2, 5))."""
    if rng.random() < 0.7:
        p.furniture(kit.WARDROBE, "W", 0, 4)
    else:
        p.furniture(kit.BOOKCASE, "W", 0, 4)
    extra = rng.choices([kit.DRESSER, kit.SHELF_LOW, None], [5, 2, 3])[0]
    if extra:
        p.furniture(extra, "S", 3, 5)


def bathroom(p, rng):
    """Fit the 2 x 2 bathroom: a bath and a toilet, or a shower, a basin and a toilet (Pavel, Dec 23).
    Its door is on the west side of (5, 4), which stays free to stand on. The toilet faces that way."""
    def wet(*sides):
        """The side to stand a bath or a shower against: vanilla's have water only by a west or
        north wall."""
        return next((s for s in sides if p.side(s) in "WN"), None)

    if rng.random() < 0.5:
        p.furniture(kit.TOILET, "E", 6, 4)
        p.furniture(kit.BATHTUB, wet("W", "E"), 5, 5)
        return
    corner = wet("E", "S")
    if corner:
        p.furniture(kit.TOILET, "E", 6, 4)
        p.furniture(kit.SHOWER_TRAY, corner, 6, 5)
    else:
        p.furniture(kit.SHOWER_TRAY, "N", 6, 4)
        p.furniture(kit.TOILET, "E", 6, 5)
    p.furniture(kit.BATH_SINK, "S", 5, 5)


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
    p.furniture(kit.CHAIR, "N", 4, 0)
    p.furniture(kit.KITCHEN_TABLE, "W", 4, 1)
    if rng.random() < 0.5:
        p.furniture(kit.FRIDGE, "E", 6, kitchen_row(p)[0])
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
        p.furniture(kit.KITCHEN_TABLE, "W", 4, 1)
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


def kitchen_row(p):
    """Rows for the fridge, stove, sink and worktop, in one line along the kitchen's long wall. The
    fridge goes to the end farther from the camera, where it hides nothing."""
    return (0, 1, 2, 3) if p.side("N") in "NW" else (3, 2, 1, 0)


def kitchen(p, fridge=True):
    """Furnish the 3 x 4 kitchen (door on the south side of (4, 3)), as Pavel laid it out (Dec 23).

    - One long wall: fridge, stove, sink and a worktop to cut on. flat() adds the last three to
      every flat.
    - The other: a chair, a table and a chair in one line, clear of the door."""
    if fridge:
        p.furniture(kit.FRIDGE, "E", 6, kitchen_row(p)[0])
    p.furniture(kit.CHAIR, "N", 4, 0)
    p.furniture(kit.KITCHEN_TABLE, "W", 4, 1)
    p.furniture(kit.CHAIR, "S", 4, 2)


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
#   - A sloping railing runs along both sides of every flight.
# ---------------------------------------------------------------------------------------
HUB = (5, 5)


def flight_col(level):
    return 1 if level % 2 == 0 else 3


def stair_core(f, level, top_level, x0, y0, R, rail=None):
    """Add the stairs, hole and railings of the hub whose north-west square is (x0, y0)."""
    rail = rail or R["rail"]
    up = flight_col(level) if level < top_level else None
    if up is not None:
        f.stairs(x0 + up, y0, "N")
        for side in (0, 1):
            f.furniture(rail.slope, "W", x0 + up + side, y0 + 1)
    if level == 0:
        return

    # Cut the hole: the well plus the opening over the flight below
    arrive = flight_col(level - 1)
    left, right = min(2, arrive), max(2, arrive)
    f.fill(R["well"], x0 + left, y0 + 1, right - left + 1, 3)

    # Fence it on every side but the step-off edge. Beside the next flight that flight's own railing
    # does it, and the edge stays open: no wall between the two rooms
    f.wall(x0 + left, y0 + 1, "N", 3, **(rail.walls if up != left - 1 else {}))         # west side
    f.wall(x0 + right + 1, y0 + 1, "N", 3, **(rail.walls if up != right + 1 else {}))   # east side
    f.wall(x0 + left, y0 + 4, "W", right - left + 1, **rail.walls)      # south side
    f.wall(x0 + 2, y0 + 1, "W", 1, **rail.walls)                        # north side, well only


def roof_booth(f, level, x0, y0, R, wings=None):
    """The booth over a crossing's stairs, on the roof: the hub alone, with a metal door south, and a word
    against going out there. wings: the names of the wings around it by side, painted outside with arrows, on
    the two walls that we see."""
    hx, hy = x0 + HUB[0], y0 + HUB[1]
    f.fill(R["booth"], hx, hy, 5, 5)
    stair_core(f, level, level, hx, hy, R)
    f.door(hx + 2, hy + 5, "N", tile=kit.DOOR_SERVICE, frame=kit.FRAME_DARK)
    f.furniture(kit.EMERGENCY_LAMP, "W", hx, hy + 1)
    f.furniture(kit.EMERGENCY_LAMP, "N", hx + 3, hy)
    f.furniture(kit.LIGHT_SWITCH, "W", hx, hy + 3)
    f.furniture(kit.FOOT_GRATE, "S", hx + 2, hy + 4)
    f.furniture(kit.SIGNS["no entry"], "N", hx + 1, hy)
    for way, side, wall, x, y in (("W", "left", "N", hx, hy + 5), ("E", "right", "N", hx + 3, hy + 5),
                                  ("S", "left", "W", hx + 5, hy + 3), ("N", "right", "W", hx + 5, hy)):
        if wings and wings.get(way) and BLANK not in wings[way]:
            way_sign(lambda item, sq: f.furniture(item, wall, *sq), (x, y), wings[way], side)
    if wings and any(BLANK in name for name in wings.values()):
        hall_name(f, "N", hx, hy + 5)
        hall_name(f, "W", hx + 5, hy + 3)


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
    p.furniture(kit.MATTRESS, "W", 0, 4)
    p.furniture(kit.DRESSER, "S", 2, 4)
    p.furniture(kit.BOXES, "S", 3, 4)


def storage(p, R, level=1):
    """Placeholder storage cages: shelves, a locker and boxes."""
    p.fill(R["storage"], 0, 0, 5, 5)
    p.door(4, 2, "E", tile=kit.DOOR_SERVICE, frame=kit.FRAME_DARK)
    p.furniture(kit.METAL_SHELF, "N", 0, 0)
    p.furniture(kit.METAL_SHELF, "N", 2, 0)      # (4, 0) stays free for the light switch
    p.furniture(kit.METAL_SHELF, "W", 0, 2)
    p.furniture(kit.LOCKER, "W", 0, 4)
    p.furniture(kit.BOXES, "S", 2, 4)
    p.furniture(kit.BOXES, "S", 3, 4)


def electrical(p, R, level=1):
    """Placeholder electrical room: lockers standing in for switch cabinets."""
    p.fill(R["electrical"], 0, 0, 5, 5)
    p.door(4, 2, "E", tile=kit.DOOR_SERVICE, frame=kit.FRAME_DARK)
    for x in range(4):
        p.furniture(kit.LOCKER, "N", x, 0)
    p.furniture(kit.METAL_SHELF, "W", 0, 2)


SERVICES = {"laundry": laundry, "rubbish": rubbish, "storage": storage,
            "electrical": electrical}


# On each arm of the stair hall, clear of the corner rooms' doors: emergency lamps on both walls,
# and a light switch on the wall we see
HALL_LAMPS = ((5, 4, "W"), (9, 0, "E"), (2, 5, "N"), (4, 9, "S"),
              (12, 5, "N"), (10, 9, "S"), (5, 10, "W"), (9, 13, "E"))
HALL_SWITCHES = ((6, 0, "N"), (1, 5, "N"), (13, 5, "N"), (5, 13, "W"))


# What is painted on those walls: in every arm the name of the wing behind its gate (the north-west one of its
# two squares, the end it stands at) with the floor beside it, except where a switch is, and what is behind
# the doors in the north and south arms
HALL_NAMES = {"N": (5, 0, "W", "left"), "W": (3, 5, "N", "left"), "E": (10, 5, "N", "left"),
              "S": (5, 13, "W", "right")}
# If the stair hall itself has a name (in the block that never ends), it is in these arms, and the floor's letter in
# this one
OWN_NAMES, FLOOR_AT = "NW", "E"
# And beside every gate it says what is behind it, over the light switches if there are any. Two squares, from
# the north-west one on. The map files have a blank sign there: only the game knows which wings meet at a stair hall
GATE_SIGNS = ((0, 5, "W"), (5, 0, "N"), (13, 5, "N"), (5, 13, "W"))
HALL_LABELS = ((0, 5, 3), (2, 5, 10))            # corner (0 NW, 2 SW) and the square of its label


def crossing(f, level, top_level, x0, y0, R,
             corners=("laundry", "rubbish", "electrical", "storage"), wings=None, rng=None):
    """Add a full crossing: stair hall, stair core and corner rooms (NW, NE, SW, SE).

    - Corner doors open onto the north and south arms.
    - wings: the names (row, column) of the wings around it by side, painted on the walls with the floor's
      letter. None: nothing is painted.
    - rng: hangs up a poster now and then, and on floor Б somebody may have written there.
    """
    crossing_hall(f, x0, y0, R)
    stair_core(f, level, top_level, x0 + HUB[0], y0 + HUB[1], R)
    for lx, ly, d in HALL_LAMPS:
        f.furniture(kit.EMERGENCY_LAMP, d, x0 + lx, y0 + ly)
    for lx, ly, d in HALL_SWITCHES:
        f.furniture(kit.LIGHT_SWITCH, d, x0 + lx, y0 + ly)
    lamps = {(lx, ly) for lx, ly, d in HALL_LAMPS}
    for lx, ly, d in [(k, 5, "N") for k in (*range(5), *range(10, 15))] + [
            (5, k, "W") for k in (*range(5), *range(10, 15))]:
        f.furniture(kit.STEELWORK["conduit to a lamp" if (lx, ly) in lamps else "conduit"], d,
                    x0 + lx, y0 + ly)
    if rng and level == 1 and rng.random() < P_HALL_SCRAWL:         # beside the gate in the west
        f.furniture(kit.SIGNS["scrawl"], "W", x0, y0 + 8)
    elif rng and rng.random() < P_HALL_POSTER:
        f.furniture(kit.POSTERS["poster shelter"], "W", x0, y0 + 8)
    for corner, lx, ly in HALL_LABELS:
        if corners[corner] in kit.SIGNS:
            f.furniture(kit.SIGNS[corners[corner]], "W", x0 + lx, y0 + ly)
    if wings and any(BLANK in name for name in wings.values()):
        for lx, ly, d in GATE_SIGNS:
            f.furniture(kit.SIGNS[f"gate {BLANK}"], d, x0 + lx, y0 + ly)
        for way in OWN_NAMES + FLOOR_AT:
            lx, ly, d, _ = HALL_NAMES[way]
            if way in OWN_NAMES:
                hall_name(f, d, x0 + lx, y0 + ly)
            else:
                f.furniture(kit.SIGNS[f"wide floor {floor_letter(level)}"], d, x0 + lx, y0 + ly)
    elif wings is not None:
        for way, (lx, ly, d, side) in HALL_NAMES.items():
            if wings.get(way):
                wing_name(lambda item, sq: f.furniture(item, d, *sq), (x0 + lx, y0 + ly), wings[way], side)
            if side == "left":                       # the square on the right: east or north
                f.furniture(kit.SIGNS[f"floor {floor_letter(level)}"], d, x0 + lx + (d == "N"),
                            y0 + ly)
    spots = [(0, 0, False, False), (10, 0, True, False),
             (0, 10, False, True), (10, 10, True, True)]
    for kind, (cx, cy, fx, fy) in zip(corners, spots):
        p = Place(f, x0 + cx, y0 + cy, BLOCK, BLOCK, flip_x=fx, flip_y=fy)
        SERVICES[kind](p, R, level)
        switches.place_in(p, 0, 0, BLOCK, BLOCK, (4, 2))


# ---------------------------------------------------------------------------------------
# Wing 49 x 15: two rows of seven flats along a corridor (local: runs along x)
# ---------------------------------------------------------------------------------------
def flat_place(f, x0, y0, side, i, vertical=False, alike=False):
    """The Place of flat i on side "N" or "S" of the wing whose north-west square is (x0, y0)."""
    w = Place(f, x0, y0, WING_L, WING_D, swap=vertical)
    gx, gy = w.sq(i * FLAT_W, 0 if side == "N" else FLAT_D + CORRIDOR)
    mirror = i % 2 == 1 and not alike       # mirror neighbours so bathrooms share risers
    return Place(f, gx, gy, FLAT_W, FLAT_D, flip_x=mirror, flip_y=side == "S", swap=vertical)


def flat_door(i, alike=False):
    """Where flat i's entrance is along the corridor."""
    return FLAT_W * i + (2 if i % 2 == 0 or alike else FLAT_W - 3)


PASSAGE = 3                      # the flat on either side of a wing that is a passage downstairs
SWITCHES = (1, 15, 33, 46)       # light switches along a corridor, on the wall we see
# Room between the doors on that wall, by square along the corridor. Pipes and cabinets stand in the
# same place on every floor; notices, two squares wide, change from floor to floor
PIPES, CABINETS, VENTS = (5, 19, 34, 42), (13, 28, 40), (9, 21, 37)
NOTICES, POSTERS = (7, 26, 35), (6, 14, 20, 29, 41, 43)
SAYINGS, P_SAYING = ("doors", "quiet", "smoking", "litter"), 0.4       # one of them now and then
P_FEET = 0.25                    # how often the ground floor asks to wipe one's feet
# On floor Б, where the stairs no longer lead down, somebody has left a word here and there
P_SCRAWL, P_HALL_SCRAWL = 0.05, 0.12
P_POSTER, P_HALL_POSTER = 0.05, 0.1         # the poster about the shelter, in a corridor and in a stair hall


def wing(f, level, x0, y0, R, flat_rooms, seed="wing", vertical=False, stories=None, bars=False,
         passages=None, name=None, pointer=None, alike=None):
    """Add a wing. flat_rooms maps ("N" | "S", i) to that flat's rooms.

    - Local x runs along the wing; vertical wings run south, with the local north row of
      flats on the west side.
    - stories maps ("N" | "S", i) to a flat story (default: all normal).
    - bars: grilles on the flats' windows.
    - passages maps "N" | "S" to (passage room, side room, its kind), on the ground floor: the flat
      in the middle of that side is a way out to the courtyard.
    - name: its name (row, column), painted at both ends of the corridor.
    - pointer: (place, wing, floor or None), written on the wall: where something else is.
    - alike: the number on every door of a floor where all flats are the same, down to the chairs. They
      aren't mirrored then either.
    """
    w = Place(f, x0, y0, WING_L, WING_D, swap=vertical)
    w.fill(R["corridor"], 0, FLAT_D, WING_L, CORRIDOR)
    # Emergency lamps on both walls, in turns: beside each north flat's door, then half-way
    # between two south ones (doors are at 7k + 2 or 7k + 4)
    for k in range(FLATS_PER_SIDE):
        w.furniture(kit.EMERGENCY_LAMP, "N", 7 * k + 3, FLAT_D)
        w.furniture(kit.EMERGENCY_LAMP, "S", 7 * k + 6, FLAT_D + CORRIDOR - 1)
    for x in SWITCHES:
        w.furniture(kit.LIGHT_SWITCH, "N", x, FLAT_D)
    corridor_wall(w, level, seed, bool(passages), pointer, alike)
    if name:
        corridor_names(w, FLAT_D, name, level)
    for i in range(FLATS_PER_SIDE):
        for side in "NS":
            rng = random.Random(f"{seed}/{level}/{'alike' if alike else side + str(i)}")
            if passages and i == PASSAGE:
                gx, gy = w.sq(i * FLAT_W, 0 if side == "N" else FLAT_D + CORRIDOR)
                passage(Place(f, gx, gy, FLAT_W, FLAT_D, flip_y=side == "S", swap=vertical),
                        *passages[side], rng)
                continue
            story = (stories or {}).get((side, i), "normal")
            flat(flat_place(f, x0, y0, side, i, vertical, bool(alike)), flat_rooms[side, i], rng, story, bars)
            if alike or story not in ("empty", "bare", "burnt") and rng.random() < 0.3:
                w.furniture(kit.RAG_MAT, side, flat_door(i, bool(alike)),
                            FLAT_D if side == "N" else FLAT_D + CORRIDOR - 1)


def corridor_wall(w, level, seed, has_passage, pointer=None, alike=None):
    """What is on the corridor wall that we see: the line that feeds the lamps, pipes, cabinets,
    flat numbers, notices and where to find something else."""
    def put(item, x, squares=1):
        w.furniture(item, "N", x, FLAT_D)
        return set(range(x, x + squares))

    lamps = {7 * k + 3 for k in range(FLATS_PER_SIDE)}
    for x in range(WING_L):
        put(kit.STEELWORK["conduit to a lamp" if x in lamps else "conduit"], x)
    rng, taken = random.Random(f"{seed}/wall"), set()
    doors = {flat_door(k, bool(alike)) for k in range(FLATS_PER_SIDE)}
    for spots, name, count in ((PIPES, "pipes", 2), (CABINETS, "cabinet", 1), (VENTS, "vent", 2)):
        for x in rng.sample(spots, count):
            if x not in doors:
                taken |= put(kit.STEELWORK[name], x)
    letter = floor_letter(level)
    for k in range(FLATS_PER_SIDE):
        if not (has_passage and k == PASSAGE):
            put(kit.SIGNS[f"flat {alike or 2 * k + 1}"], 7 * k + 3)
            put(kit.SIGNS[f"flat on {letter}"], 7 * k + 3)
    rng = random.Random(f"{seed}/{level}/notices")
    free = [x for x in NOTICES if not taken & {x, x + 1}]
    if pointer and free:
        x = free.pop(rng.randrange(len(free)))
        place, (row, column), floor = pointer
        # Square 0 of a sign is the first one along the wall as we look at it (kit._on_wall)
        first, second = (x, x + 1) if w.side("N") == "N" else (x + 1, x)
        put(kit.SIGNS[f"to {place}"], x, 2)
        if row == BLANK:
            for k in range(4):
                put(kit.SIGNS[f"small letter {k} {BLANK}"], first)
            for sign in ("digit 0", "digit 1", "digit 2", "floor"):
                put(kit.SIGNS[f"small {sign} {BLANK}"], second)
        else:
            put(kit.SIGNS[f"to row {row}"], first)
            put(kit.SIGNS[f"to column {column}"], second)
            if floor is not None:
                put(kit.SIGNS[f"to floor {floor_letter(floor)}"], second)
    says = rng.sample(SAYINGS, int(rng.random() < P_SAYING))
    if level == 0 and rng.random() < P_FEET:
        says.insert(0, "feet")
    elif level == 1 and rng.random() < P_SCRAWL:
        says.insert(0, "scrawl")
    for x, saying in zip(rng.sample(free, len(free)), says):
        put(kit.SIGNS[saying], x, 2)
    if rng.random() < P_POSTER:
        put(kit.POSTERS["poster shelter"], rng.choice([x for x in POSTERS if x not in taken]))


def corridor_names(p, y, name, level, against="N", inset=0):
    """Paint a corridor's name at both ends of its wall, on local row y."""
    for x in (inset, p.w - 2 - inset):
        corridor_name(p, y, name, level, x, against)


def corridor_name(p, y, name, level, x, against="N"):
    """... at one of them, on the two squares from local (x, y) on. With the floor's letter, but not at the end
    that local x counts from: a light switch is there. Local x has to run east or south.
    In the block that never ends (tile_signs.LATER) the name of the stair hall at this end instead: only the part that
    changes along the corridor, with an arrow. The numbers of the flats have the floor's letter."""
    west, far = p.side(against) == "W", x > p.w / 2

    def put(item, at):
        p.furniture(item, against, at, y)
    if BLANK in name:
        # The left square of a west wall is the southern one, and north is to the right
        for q, at in enumerate((x + 1, x) if west else (x, x + 1)):
            for k in (2 * q, 2 * q + 1):
                put(kit.SIGNS[f"{'letter' if west else 'digit'} {k} {BLANK}"], at)
            put(kit.SIGNS[f"way {'right' if far != west else 'left'} {'low' if west else 'high'} {q}"], at)
        return
    # The left end of a north wall is in the west, and that of a west wall in the south
    wing_name(put, x, name, "right" if west and not far else "left")
    if far:
        put(kit.SIGNS[f"floor {floor_letter(level)}"], x if west else x + 1)


def floor_letter(level):
    return kit.FLOOR_LETTERS[level]


def wing_name(put, at, name, side="left"):
    """Paint a wing's name, letters over numbers, with put(item, at). It takes two squares, from the
    north-west one on, and stands at their left or right end."""
    row, column = name
    put(kit.SIGNS[f"row {row} {side}"], at)
    put(kit.SIGNS[f"column {column} {side}"], at)


def hall_name(f, wall, x, y):
    """Where the name of a stair hall goes in the block that never ends: on two squares of a north or west wall, from
    their north-west one on."""
    for q, at in enumerate(((x, y), (x + 1, y)) if wall == "N" else ((x, y + 1), (x, y))):
        for k in (2 * q, 2 * q + 1):
            for sign in ("letter", "digit"):
                f.furniture(kit.SIGNS[f"{sign} {k} {BLANK}"], wall, *at)


def way_sign(put, at, name, side):
    """A wing's name with an arrow: it is to the left or to the right of here."""
    wing_name(put, at, name, side)
    put(kit.SIGNS[f"arrow {side}"], at)


# ---------------------------------------------------------------------------------------
# Passage 7 x 6, in place of a ground-floor flat: a way from the corridor (local south) out to the
# courtyard (local north), with the wing's mailboxes on the wall we see, and a side room.
#
#   x: 0 1 2 | 3 4 5 6
#      passage | mailroom, caretaker's post or pram store
# ---------------------------------------------------------------------------------------
def passage(p, R, side, kind, rng):
    p.fill(R, 0, 0, 3, FLAT_D)
    p.fill(side, 3, 0, 4, FLAT_D)
    p.door(1, 0, "N", tile=kit.DOOR_YARD, frame=kit.FRAME_DARK)            # out
    p.door(1, 5, "S", tile=kit.DOOR_YARD, frame=kit.FRAME_DARK)            # to the corridor
    p.door(3, 4, "W", tile=kit.DOOR_SERVICE, frame=kit.FRAME_DARK)
    narrow_window(p, 5, 0, "N", rng.choice(["left", "right"]))
    boxes = rng.randrange(2)                                               # blue or green
    for y in range(4):
        p.furniture(kit.MAILBOXES[boxes + (2 if rng.random() < 0.3 else 0)], "W", 0, y)
    p.furniture(kit.EMERGENCY_LAMP, "W", 0, 4)
    p.furniture(kit.EMERGENCY_LAMP, "E", 2, 1)
    p.furniture(kit.SIGNS["mail"], "W", 0, 0)
    p.furniture(kit.RAG_MAT, "N", 1, 0)
    step = p.outside(1, 0, "N")
    if step:
        p.f.furniture(kit.FOOT_GRATE, p.side("N"), *step)
    SIDE_ROOMS[kind](p, rng)
    switches.place_in(p, 0, 0, 3, FLAT_D, (1, 5))
    switches.place_in(p, 3, 0, 4, FLAT_D, (3, 4))


def mailroom(p, rng):
    """Shelves of parcels, a sorting table, and a counter across the room."""
    p.furniture(kit.METAL_SHELF, "E", 6, 0)
    p.furniture(kit.METAL_SHELF, "E", 6, 2)
    p.furniture(kit.DESK, "N", 3, 0)
    p.furniture(kit.CHAIR, "S", 3, 1)
    p.furniture(kit.BOXES, "S", 5, 5)
    p.furniture(kit.BOXES, "S", 6, 5)
    p.furniture(kit.FOLDING_TABLE, "W", 4, 2)
    if rng.random() < 0.5:
        p.furniture(kit.LITTER, "N", 5, 3)


def watch(p, rng):
    """Where the caretaker sits: a desk by the door, a sofa, a stove and a TV."""
    p.furniture(kit.DESK, "N", 3, 0)
    p.furniture(kit.CHAIR, "S", 3, 1)
    p.furniture(kit.SOFA, "E", 6, 1)
    p.furniture(kit.TV, "S", 6, 5)
    p.furniture(kit.TALL_LOCKER, "E", 6, 4)
    if rng.random() < 0.5:
        p.furniture(kit.PLANT, "N", 6, 0)


def prams(p, rng):
    """The pram store, long since full of what nobody could carry upstairs."""
    p.furniture(kit.METAL_SHELF, "E", 6, 0)
    p.furniture(kit.BOXES, "N", 3, 0)
    if rng.random() < 0.5:
        p.furniture(kit.MATTRESS, "E", 5, 3)
    else:
        p.furniture(kit.BOXES, "E", 6, 3)
    p.furniture(kit.OLD_CHAIR, "S", 5, 5)
    p.furniture(rng.choice([kit.DRESSER, kit.BOXES]), "S", 6, 5)
    p.furniture(kit.LITTER, "N", 4, 2)


SIDE_ROOMS = {"mailroom": mailroom, "watch": watch, "prams": prams}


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
