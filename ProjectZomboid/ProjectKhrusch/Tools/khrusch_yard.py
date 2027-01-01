"""What stands in an ordinary courtyard: playgrounds, laundry, a table for dominoes, trees, vegetable beds, bins.

The two paved paths cross in the middle, and weeds grow on them: nobody takes them any more. The one that people take has
no slabs. They have trodden it into the grass along the walls, where the fog lets them go (trail). Nothing stands on
it. In each of the four quarters some of the groups below find a place at random. About one courtyard in six stays
nearly empty."""
import random

import khrusch_farm as Farm
import kit
import kit_places as K
from khrusch_gen import Place

YARD = 49                       # squares from wall to wall
P_EMPTY = 0.17
QUARTERS = [(x, y, w, h) for y, h in ((4, 17), (26, 19)) for x, w in ((4, 17), (26, 19))]
PAVED = 22, 23                  # rows and columns of the two paths of slabs
TRAIL = 2, 3                    # squares from the wall: the trail changes from one to the other now and then
SOIL = "blends_natural_01"      # vanilla's: whole squares of soil (build_map.py), halves and edges by the sides they touch
HALVES = {"NW": 65, "ES": 66, "SW": 67, "EN": 68}
EDGES = {"N": (72, 76), "W": (73, 77), "E": (74, 78), "S": (75, 79)}


def _round(rng):
    """The squares of the trail, one after the other around the yard. Two that follow can touch at a corner only."""
    first, last = 4, YARD - 5
    far = YARD - 1

    def side():                                 # how far from the wall, square by square
        d, out = rng.choice(TRAIL), []
        while len(out) <= last - first:
            out += [d] * rng.randint(4, 9)
            d = sum(TRAIL) - d
        return list(zip(range(first, last + 1), out))
    north, east, south, west = side(), side(), side(), side()
    runs = [[(k, d) for k, d in north], [(far - d, k) for k, d in east],
            [(k, far - d) for k, d in reversed(south)], [(d, k) for k, d in reversed(west)]]
    out = []
    for n, run in enumerate(runs):
        out += run
        (x, y), (a, b) = run[-1], runs[(n + 1) % 4][0]
        if max(abs(x - a), abs(y - b)) > 1:     # the corner
            out.append(((3, far - 3)[x > YARD // 2], (3, far - 3)[y > YARD // 2]))
    return out


def trail(rng):
    """{square: tiles}: None for bare soil, else what lies on the grass there."""
    way, out = _round(rng), {}
    soil = {at for at in way if at[0] not in PAVED and at[1] not in PAVED}
    for (x, y), (a, b) in zip(way, way[1:] + way[:1]):
        if x != a and y != b:                   # across a corner: half a square on either side
            for at, sides in (((a, y), ("W" if x < a else "E") + ("S" if y < b else "N")),
                              ((x, b), ("E" if x < a else "W") + ("N" if y < b else "S"))):
                if at[0] not in PAVED and at[1] not in PAVED and at not in soil:
                    out[at] = [f"{SOIL}_{HALVES[''.join(sorted(sides))]}"]
    for x, y in sorted(soil):
        for side, at in (("S", (x, y - 1)), ("N", (x, y + 1)), ("E", (x - 1, y)), ("W", (x + 1, y))):
            if at not in soil and at not in out and at[0] not in PAVED and at[1] not in PAVED:
                out.setdefault(at, []).append(f"{SOIL}_{rng.choice(EDGES[side])}")
    return out | {at: None for at in soil}


class Group:
    """Some things that belong together, on w x h squares. soil: rectangles of trodden earth or beds."""

    def __init__(self, w, h, things=(), soil=(), crops=()):
        self.w, self.h, self.things, self.soil, self.crops = w, h, list(things), list(soil), list(crops)


def tree(rng, x, y):
    return [(part, "N", x, y) for part in rng.choice(K.TREES)]


def swings(rng):
    return Group(9, 5, [(K.SWINGS, "N", 2, 1), (K.SWING_LEGS, "N", 5, 1), (K.PARK_BENCH, "S", 3, 4)], [(1, 0, 7, 4)])


def sandbox(rng):
    things = [(K.SANDBOX, "N", 1, 1), (K.SLIDE, "N", 5, 1), (K.ROUNDABOUT, "N", 7, 2), (K.PARK_BENCH, "S", 2, 5)]
    if rng.random() < 0.5:
        things.append((K.PARK_BENCH, "S", 6, 5))
    return Group(10, 6, things, [(0, 0, 10, 5)])


def laundry(rng):
    lines = [(K.LAUNDRY_LINE, "N", 1, 1), (K.LAUNDRY_LINE, "N", 1, 4)]
    if rng.random() < 0.6:
        lines.append((K.LAUNDRY_LINE, "N", 5, 1))
    return Group(9, 6, lines + [(K.CARPET_FRAME, "N", 6, 4)])


def table(rng):
    return Group(7, 6, [(K.PICNIC, "N", 2, 2), (K.PARK_BENCH, "N", 4, 1), (kit.LITTER, "N", 5, 4)] + tree(rng, 0, 1)
                 + tree(rng, 6, 5), [(1, 1, 4, 4)])


def flowers(rng):
    beds = [(rng.choice(K.FLOWERBED), "N", x, y) for x in range(1, 5) for y in (1, 2)]
    return Group(6, 5, beds + [(K.PARK_BENCH, "S", 2, 4)])


def grove(rng):
    spots = [(1, 1), (5, 0), (3, 3), (7, 3), (0, 5), (5, 6), (8, 7)]
    things = [t for at in rng.sample(spots, rng.randint(3, 6)) for t in tree(rng, *at)]
    return Group(9, 8, things)


def bushes(rng):
    spots = [(x, y) for x in range(6) for y in range(3)]
    return Group(6, 3, [(rng.choice(K.BUSHES), "N", *at) for at in rng.sample(spots, 6)])


def bins(rng):
    return Group(6, 3, [(kit.DUMPSTER, "N", 0, 0), (kit.DUMPSTER, "N", 2, 0), (kit.WHEELIE_BIN, "N", 4, 0),
                        (kit.BAGS, "N", 1, 1), (kit.BAGS2, "N", 4, 1), (kit.LITTER, "N", 3, 2), (kit.BOXES, "N", 5, 0)])


def beds(rng):
    """Somebody grows vegetables under the windows."""
    kinds = rng.sample(Farm.IN_FIELD, 3)
    return Group(9, 7, [(K.WATER_BARREL, "N", 0, 0), (Farm.COMPOST, "N", 0, 2)], [(1, 0, 8, 7)],
                 [(kinds[k], range(2, 8), 1 + 2 * k) for k in range(3)])


def junk(rng):
    """What didn't fit into the rubbish chute."""
    things = [(rng.choice([kit.SOFA, kit.ARMCHAIR]), "N", 1, 0), (kit.OLD_CHAIR, "W", 0, 2), (kit.MATTRESS, "W", 2, 2),
              (kit.BOXES, "N", 4, 0), (kit.LITTER, "N", 3, 1)]
    return Group(5, 3, things)


# How often a quarter gets each of them. At most one of a kind in a courtyard, except trees and bushes
KINDS = {swings: 5, sandbox: 5, laundry: 4, table: 4, flowers: 3, grove: 5, bushes: 4, bins: 3, beds: 2, junk: 2}
AGAIN = {grove, bushes}


class Yard:
    """The plan of one courtyard whose north-west square is (x0, y0) of the world."""

    def __init__(self, x0, y0, seed):
        self.x0, self.y0, self.seed = x0, y0, seed
        self.groups = []                                # (Group, x, y) in squares of the courtyard
        rng = random.Random(seed)
        self.empty = rng.random() < P_EMPTY
        used, taken = set(), set()
        for qx, qy, qw, qh in QUARTERS:
            for _ in range(rng.choice((0, 0, 1)) if self.empty else rng.choice((2, 2, 3, 3, 4))):
                kinds = [k for k in KINDS if k in AGAIN or not self.empty and k not in used]
                kind = rng.choices(kinds, [KINDS[k] for k in kinds])[0]
                group = kind(rng)
                for _ in range(12):
                    x, y = qx + rng.randint(0, qw - group.w), qy + rng.randint(0, qh - group.h)
                    here = {(a, b) for a in range(x - 1, x + group.w + 1) for b in range(y - 1, y + group.h + 1)}
                    if not here & taken:
                        self.groups.append((group, x, y))
                        used.add(kind)
                        taken |= {(a, b) for a in range(x, x + group.w) for b in range(y, y + group.h)}
                        break
        self.taken = taken
        self.trail = trail(random.Random(f"{seed}/trail"))

    def soil(self):
        """Squares of bare earth, in the world."""
        return {(self.x0 + x + a + i, self.y0 + y + b + j) for group, x, y in self.groups
                for a, b, w, h in group.soil for i in range(w) for j in range(h)} | {
                    (self.x0 + x, self.y0 + y) for (x, y), tiles in self.trail.items() if tiles is None}

    def verge(self):
        """{square of the world: [tile]}: soil that lies on the grass beside the trail."""
        return {(self.x0 + x, self.y0 + y): tiles for (x, y), tiles in self.trail.items() if tiles}

    def draw(self, f, dx, dy):
        """Draw it on the ground floor of the building whose origin is (dx, dy)."""
        p, rng = Place(f, self.x0 - dx, self.y0 - dy, YARD, YARD), random.Random(f"{self.seed}/draw")
        for group, x, y in self.groups:
            for item, side, a, b in group.things:
                p.furniture(item, side, x + a, y + b)
            for crop, xs, row in group.crops:
                Farm.crop_row(p, crop, [x + a for a in xs], y + row, rng)
        free = [(x, y) for qx, qy, qw, qh in QUARTERS for x in range(qx, qx + qw) for y in range(qy, qy + qh)
                if (x, y) not in self.taken]
        for x, y in rng.sample(free, 60 if self.empty else 36):     # weeds, here and there a bush
            p.furniture(rng.choice(K.BUSHES) if rng.random() < 0.15 else rng.choice(K.TUFTS[:6]), "N", x, y)
        slabs = [(x, y) for x in range(5, YARD - 5) for y in PAVED if x not in PAVED]
        for x, y in rng.sample(slabs + [(y, x) for x, y in slabs], 44):
            p.furniture(rng.choice(K.TUFTS[:6]), "N", x, y)
        for x, y in ((21, 21), (24, 21), (21, 25), (24, 25)):       # where the paths cross
            if rng.random() < (0.15 if self.empty else 0.5):
                p.furniture(K.STREET_LAMP if rng.random() < 0.6 else rng.choice(K.FLOWERBED), "N", x, y)
