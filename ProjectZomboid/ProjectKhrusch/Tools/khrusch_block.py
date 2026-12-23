"""The block for the game: courts x courts courtyards ringed by wings and crossings, with open ground
around it, planned as a whole and built one 256 x 256 cell at a time.

  - Crossings sit every 64 squares (MODULE); wings run east and south between them. A block that
    starts on a multiple of 64 never puts a wing or a crossing across a cell border.
  - The outer crossings get an entrance on the ground floor and a window above.
  - On the ground floor, the flat in the middle of each side of a wing is a passage out, with
    mailboxes and a side room (khrusch_gen.passage). Ground-floor windows have grilles.
  - Every stair core goes on up to the roof, into a small booth with a door.
  - Each crossing gets four corner services, shuffled per crossing, the same on every
    floor (so rubbish chutes stack).
  - Flats get stories (normal, poor, empty, abandoned); some wings are poor throughout
    and some floors of a wing are poor. Everything is seeded by name, so rebuilding gives the
    same block, whatever cells are built.
  - A courtyard can be a factory instead, with its four wings (khrusch_factory.py).
"""
import random
from collections import Counter

import kit
import khrusch_factory as F
import tile_signs
import khrusch_gen as G
from khrusch_gen import CROSS, WING_L, FLAT_D, FLATS_PER_SIDE, PASSAGE

CELL = 256
MODULE = CROSS + WING_L          # 64
SERVICES = ("laundry", "rubbish", "storage", "electrical")

P_POOR_WING = 0.15               # whole wing poor, all floors
P_POOR_FLOOR = 0.12              # one floor of a wing poor
MIX_NORMAL = {"normal": 78, "poor": 8, "empty": 7, "abandoned": 7}
MIX_POOR = {"poor": 80, "abandoned": 12, "empty": 8}
SIDE_ROOMS = {"mailroom": 30, "watch": 35, "prams": 35}     # what stands beside a passage


def block_size(courts):
    return courts * MODULE + CROSS


def wing_list(courts):
    """(i, j, vertical) for every wing: east of crossing (i, j), or south of it."""
    n = courts + 1
    return ([(i, j, False) for j in range(n) for i in range(courts)] +
            [(i, j, True) for j in range(courts) for i in range(n)])


def wing_name(w):
    i, j, vertical = w
    return f"{'V' if vertical else 'H'}{i}.{j}"


def court_wings(i, j):
    """The four wings around courtyard (i, j): north, south, west and east."""
    return [(i, j, False), (i, j + 1, False), (i, j, True), (i + 1, j, True)]


class Block:
    """The plan of the whole block: what every wing, floor and crossing is."""

    def __init__(self, courts=9, floors=6, origin=(64, 64), seed="khrusch", factories=()):
        """factories: courtyards (i, j) that become factories."""
        self.courts, self.floors, self.origin, self.seed = courts, floors, origin, seed
        self.factories = list(factories)
        self.extent = block_size(courts)
        n = courts + 1
        self.crossings = {}
        for j in range(n):
            for i in range(n):
                rng = self.rng(f"C{i}.{j}")
                kinds = list(SERVICES)
                rng.shuffle(kinds)
                self.crossings[i, j] = (tuple(kinds), rng.randrange(len(kit.CORRIDOR_PAINTS)))
        taken = {w for ij in self.factories for w in court_wings(*ij)}
        self.wings = [w for w in wing_list(courts) if w not in taken]
        # Each wing and each crossing keeps one corridor paint on every floor
        self.paints = {w: self.rng(f"{wing_name(w)}/paint").randrange(len(kit.CORRIDOR_PAINTS))
                       for w in self.wings}
        self.stories, self.themes = {}, {}
        for w in self.wings:
            self._plan_wing(w)
        # A crossing where two or more poor wings meet is run down too
        self.run_down = {(i, j) for i, j in self.crossings
                         if sum(self.themes.get((w, 0)) == "poor wing" for w in (
                             (i, j, False), (i - 1, j, False), (i, j, True), (i, j - 1, True))) > 1}

    def rng(self, name):
        return random.Random(f"{self.seed}/{name}")

    def _plan_wing(self, w):
        poor_wing = self.rng(f"{wing_name(w)}/theme").random() < P_POOR_WING
        for lv in range(self.floors):
            poor_floor = self.rng(f"{wing_name(w)}/{lv}/theme").random() < P_POOR_FLOOR
            theme = "poor wing" if poor_wing else "poor floor" if poor_floor else "mixed"
            mix = MIX_NORMAL if theme == "mixed" else MIX_POOR
            self.themes[w, lv] = theme
            self.stories[w, lv] = {
                (side, k): self.rng(f"{wing_name(w)}/{lv}/{side}{k}/story").choices(
                    list(mix), list(mix.values()))[0]
                for side in "NS" for k in range(FLATS_PER_SIDE) if lv > 0 or k != PASSAGE}

    def name(self, i, j):
        """The name of crossing (i, j): letters by row and numbers by column, ХРУШ-374 at the
        north-west corner of the middle courtyard."""
        middle = self.courts // 2
        return tile_signs.row_name(j - middle), tile_signs.column_name(i - middle)

    def crossing_at(self, i, j):
        ox, oy = self.origin
        return ox + MODULE * i, oy + MODULE * j

    def wing_at(self, w):
        i, j, vertical = w
        x, y = self.crossing_at(i, j)
        return (x, y + CROSS) if vertical else (x + CROSS, y)

    def under_roof(self, x, y):
        """Is this square of the world part of the building? (Everything but the courtyards.)"""
        lx, ly = x - self.origin[0], y - self.origin[1]
        if not (0 <= lx < self.extent and 0 <= ly < self.extent):
            return False
        return (lx % MODULE < CROSS or ly % MODULE < CROSS or
                (lx // MODULE, ly // MODULE) in self.factories)

    def cells(self):
        """The cells the block and its open ground cover."""
        ox, oy = self.origin
        return [(cx, cy) for cy in range((oy + self.extent) // CELL + 1)
                for cx in range((ox + self.extent) // CELL + 1)]

    def spawns(self, near=None):
        """[(x, y, level)] in the halls of normal flats, two per wing and floor. near: only wings
        with an end within this many squares of the first factory's hall."""
        out = []
        for w in self.wings:
            if near is not None and not self._near_factory(w, near):
                continue
            x0, y0 = self.wing_at(w)
            for lv in range(self.floors):
                normal = [k for k, st in sorted(self.stories[w, lv].items()) if st == "normal"]
                rng = self.rng(f"{wing_name(w)}/{lv}/spawn")
                for side, k in rng.sample(normal, min(2, len(normal))):
                    x, y = G.flat_place(None, x0, y0, side, k, w[2]).sq(2, 4)
                    out.append((x, y, lv))
        return out

    def _near_factory(self, w, near):
        i, j = self.factories[0]
        x, y = self.crossing_at(i, j)
        x, y = x + CROSS, y + CROSS                      # the hall, 49 x 49
        wx, wy = self.wing_at(w)
        ex, ey = (wx, wy + WING_L) if w[2] else (wx + WING_L, wy)

        def gap(a, b, lo):
            return max(lo - max(a, b), min(a, b) - (lo + WING_L), 0)
        return max(gap(wx, ex, x), gap(wy, ey, y)) <= near


def build_cell(plan, cx, cy, size=CELL):
    """-> the building with everything of the block that stands in cell (cx, cy)."""
    b = G.new_building(size, size, plan.floors + 1)     # the last one is the roof, with its booths
    shared = {dirty: kit.rooms(dirty) for dirty in (False, True)}
    dx, dy = cx * size, cy * size

    def here(x, y, w=1, h=1):
        """World position -> position in this cell, or None if it is in another one."""
        x, y = x - dx, y - dy
        if not (0 <= x < size and 0 <= y < size):
            return None
        if x + w > size or y + h > size:
            raise ValueError("a wing or crossing lies across a cell border")
        return x, y

    for i, j in plan.factories:
        x, y = plan.crossing_at(i, j)
        at = here(x, y, MODULE + CROSS, MODULE + CROSS)
        if at:
            F.factory(b, at[0] + CROSS, at[1] + CROSS, plan.floors, seed=f"{plan.seed}/factory{i}.{j}",
                      names=[plan.name(i + di, j + dj) for dj in (0, 1) for di in (0, 1)])

    for (i, j), (kinds, paint) in plan.crossings.items():
        at = here(*plan.crossing_at(i, j), CROSS, CROSS)
        if not at:
            continue
        dirty = (i, j) in plan.run_down
        rooms = dict(shared[dirty], stairhall=kit.stairhall_room(paint, dirty))
        G.roof_booth(b.floors[plan.floors], plan.floors, *at, rooms, name=plan.name(i, j))
        for lv, f in enumerate(b.floors[:plan.floors]):
            G.crossing(f, lv, plan.floors, *at, rooms, corners=kinds, name=plan.name(i, j))

    # Entrances where an arm of an outer crossing reaches the outside, windows above. An edge can
    # belong to the next square, and so to another cell
    last = plan.courts
    for i, j in plan.crossings:
        x, y = plan.crossing_at(i, j)
        for outer, ex, ey, d, inner in ((i == 0, x, y + 7, "W", (0, 0)),
                                        (i == last, x + CROSS, y + 7, "W", (-1, 0)),
                                        (j == 0, x + 7, y, "N", (0, 0)),
                                        (j == last, x + 7, y + CROSS, "N", (0, -1))):
            at = here(ex, ey) if outer else None
            if at:
                entrance(b, *at, d, inner, plan.name(i, j))

    for w in plan.wings:
        vertical = w[2]
        x0, y0 = plan.wing_at(w)
        at = here(x0, y0, *((G.WING_D, WING_L) if vertical else (WING_L, G.WING_D)))
        name = wing_name(w)
        paint = plan.paints[w]
        corridors = {dirty: kit.corridor_room(paint, dirty) for dirty in (False, True)}
        i, j = w[:2]
        names = plan.name(i, j), plan.name(i, j + 1) if vertical else plan.name(i + 1, j)
        for lv, f in enumerate(b.floors[:plan.floors]):
            if at:
                dirty = plan.themes[w, lv] != "mixed"
                stories = plan.stories[w, lv]
                rooms = {key: kit.flat_rooms(
                    f"{name} {lv}{key[0]}{key[1] + 1}", dirty=st in ("poor", "abandoned"),
                    rng=plan.rng(f"{name}/{lv}/{key[0]}{key[1]}/walls"))
                    for key, st in stories.items()}
                passages = None
                if lv == 0:
                    passages = {}
                    for side in "NS":
                        kind = plan.rng(f"{name}/{side}/passage").choices(
                            list(SIDE_ROOMS), list(SIDE_ROOMS.values()))[0]
                        tag = f"{name}{side}"
                        passages[side] = (kit.passage_room(tag, paint, dirty),
                                          kit.side_room(kind, tag, dirty), kind)
                G.wing(f, lv, *at, dict(shared[dirty], corridor=corridors[dirty]), rooms,
                       seed=f"{plan.seed}/{name}", vertical=vertical, stories=stories, bars=lv == 0,
                       passages=passages, ends=names)
            # Doors between the corridor and the crossing arms at both ends
            ends = (((x0 + FLAT_D + 1, y0, "N"), (x0 + FLAT_D + 1, y0 + WING_L, "N")) if vertical else
                    ((x0, y0 + FLAT_D + 1, "W"), (x0 + WING_L, y0 + FLAT_D + 1, "W")))
            for x, y, d in ends:
                door = here(x, y)
                if door:
                    G.section_door(f, *door, d)
    return b


def entrance(b, x, y, d, inner, name):
    """The way in at the end of an outer crossing's arm: a door with a grate before it, the crossing's
    name beside it where the wall faces us, and a window on every floor above. inner: where the
    square inside is, from the edge's own square."""
    b.floors[0].door(x, y, d, tile=kit.DOOR_SECTION, frame=kit.FRAME_DARK)
    ix, iy = x + inner[0], y + inner[1]
    ox, oy = (x, y) if inner != (0, 0) else (x - (d == "W"), y - (d == "N"))
    side = d if inner == (0, 0) else {"W": "E", "N": "S"}[d]
    if 0 <= ox < b.w and 0 <= oy < b.h:
        b.floors[0].furniture(kit.FOOT_GRATE, side, ox, oy)
    if 0 <= ix < b.w and 0 <= iy < b.h:
        b.floors[0].furniture(kit.RAG_MAT, side, ix, iy)
    if inner != (0, 0):
        beside = (x + 2, y) if d == "N" else (x, y - 3)      # clear of the door, to its right
        G.crossing_name(lambda item, sq: b.floors[0].furniture(item, d, *sq), beside, name)
    for f in b.floors[1:-1]:
        f.window(x, y, d, curtains=None)


def flat_stories(plan):
    return Counter(st for stories in plan.stories.values() for st in stories.values())
