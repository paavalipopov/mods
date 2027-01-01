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
    and some floors of a wing are poor. On a few floors all flats are the same, with the same number,
    but for one with nothing in it except a chair. Everything is seeded by name, so rebuilding gives the
    same block, whatever cells are built.
  - A courtyard can be a factory or a swimming pool instead, with its four wings (khrusch_factory.py,
    khrusch_sewing.py, khrusch_food.py, khrusch_pool.py), a power plant with the four wings that serve
    it (khrusch_power.py), or a farm (khrusch_farm.py).
  - Whole wings are clinics, schools and police stations; some floors of others are markets, kindergartens,
    canteens and so on (khrusch_places.py). Block.places says which.
  - In about every second wing one floor is strange or in ruins (khrusch_odd.py). Block.odd says which.
    Together with the places that makes one floor in six something else than flats.
  - Every wing has a name, painted in its corridors and on the way to them (Block.name).
"""
import random
from collections import Counter
from itertools import chain

import kit
import khrusch_factory as F
import khrusch_farm
import khrusch_food
import khrusch_odd as Odd
import khrusch_places as P
import khrusch_power as Power
import khrusch_pool
import khrusch_printing
import khrusch_radio
import khrusch_sewing
import khrusch_water
import khrusch_yard
import tile_signs
import khrusch_gen as G
from khrusch_gen import CROSS, WING_L, FLAT_D, FLATS_PER_SIDE, PASSAGE
from khrusch_lives import LIVES

CELL = 256
MODULE = CROSS + WING_L          # 64
SERVICES = ("laundry", "rubbish", "storage", "electrical")

P_POOR_WING = 0.15               # whole wing poor, all floors
P_POOR_FLOOR = 0.12              # one floor of a wing poor
MIX_NORMAL = {"normal": 78, "poor": 8, "empty": 7, "abandoned": 7}
MIX_POOR = {"poor": 80, "abandoned": 12, "empty": 8}
SIDE_ROOMS = {"mailroom": 30, "watch": 35, "prams": 35}     # what stands beside a passage
P_GUEST = 1 / 60                 # ordinary flats with a dummy in them (khrusch_odd.py)
P_LIVES = 0.25                   # and ordinary flats that show who lived there (khrusch_lives.py)
P_MARK = 1 / 80, 0.25, 0.4, 0    # ordinary corridors with something on the floor, by how strange the part is (Odd.mark)
HALL = 2, 4                      # a square of every flat's hall that has no furniture
P_POINTER, POINT_TO = 0.35, 5    # corridors that say where something is: one of the nearest so many places
COURTS = 33                     # courtyards from west to east and from north to south on the map
# How many of each place there are on 17 x 17 courtyards. Another block has its share of them, but at
# least one of each
FARMS = 14
PLACES = {"hospital": 5, "police": 5, "school": 8, "market": 16, "kindergarten": 16, "canteen": 14,
          "library": 8, "baths": 10, "housing": 14, "club": 8, "services": 12, "post": 10, "dormitory": 16,
          "rich": 12, "offices": 16, "bureau": 12}
# What builds each kind of building that takes a courtyard with its four wings
WORKS = {"factory": F.factory, "sewing": khrusch_sewing.factory, "pool": khrusch_pool.pool,
         "food": khrusch_food.factory, "water": khrusch_water.station, "radio": khrusch_radio.plant,
         "printing": khrusch_printing.house}
# How many of them the endless block has around home
BIG = {"factory": 3, "sewing": 3, "plant": 3, "pool": 3, "food": 3, "water": 2, "radio": 2, "printing": 2}
PLANT_COURTS = 24                # a block this wide has a power plant in each quarter, a smaller one has one
STRANGE, RUINED = 16, 34         # floors of each kind in khrusch_odd.py, one in a wing at the most
ALIKE = 16                       # floors where every flat is the same, but for one
STRANGE_PARTS = 45, 32, 18       # parts of the endless block with one strange floor, with some, with nothing else
# Places to start in, as the start screen lists them: (name, place, which of its floors). A whole wing on the
# ground floor, because from there the stairs lead up floor by floor. The prison stands on top of the police
STARTS = (("Clinic", "hospital", 0), ("School", "school", 0), ("Police station", "police", 0),
          ("Civil defense post", "police", P.DEFENSE), ("Prison", "police", 4), ("Market", "market", 0),
          ("Kindergarten", "kindergarten", 0), ("Canteen", "canteen", 0), ("Library", "library", 0),
          ("Bathhouse", "baths", 0), ("Housing office", "housing", 0), ("House of culture", "club", 0),
          ("Repair shops", "services", 0), ("Post office", "post", 0), ("Dormitory", "dormitory", 0),
          ("Better flats", "rich", 0), ("Administration", "offices", 0), ("Design bureau", "bureau", 0))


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


def wing_middle(w):
    """In courtyards, from the north-west crossing."""
    i, j, vertical = w
    return (i, j + 0.5) if vertical else (i + 0.5, j)


def court_wings(i, j):
    """The four wings around courtyard (i, j): north, south, west and east."""
    return [(i, j, False), (i, j + 1, False), (i, j, True), (i + 1, j, True)]


class Block:
    """The plan of the whole block: what every wing, floor and crossing is."""

    def __init__(self, courts=COURTS, floors=6, origin=(64, 64), seed="khrusch", factories=(), places=True,
                 endless=False, plants=None):
        """factories: {courtyard (i, j): kind of factory, from WORKS}, the one in the middle first. places: with farms,
        hospitals, shops... plants: courtyards with a power plant; None: chosen here.
        endless: this is the set of parts for the block that never ends (ProjectKhrusch_Plan.lua). A part is a
        crossing, the wings east and south of it and the courtyard between them. Those of the outermost crossings
        have doors to the outside, so they aren't used, and no place stands there."""
        self.courts, self.floors, self.origin, self.seed = courts, floors, origin, seed
        self.factories, self.endless = dict(factories), endless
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
        self.plants = list(plants or ())        # courtyards (i, j) with a power plant
        self.farms = {}                 # courtyard (i, j) -> khrusch_farm.Farm
        self.yards = {}                 # all other courtyards (i, j) -> khrusch_yard.Yard
        self.places = {}                # (wing, floor) -> (place, which of its floors)
        self.listing = []               # (place, wing or courtyard, lowest floor), in the order chosen
        if places:
            self._plan_places()
            for i in range(courts):
                for j in range(courts):
                    if (i, j) not in {*self.factories, *self.plants, *self.farms}:
                        self.yards[i, j] = khrusch_yard.Yard(*self.court_at(i, j), f"{seed}/yard{i}.{j}")
        # Each wing and each crossing keeps one corridor paint on every floor
        self.paints = {w: self.rng(f"{wing_name(w)}/paint").randrange(len(kit.CORRIDOR_PAINTS))
                       for w in self.wings}
        self.alike = {}                 # (wing, floor) -> the number on all of its doors
        self.strange = {}               # in the endless block: part -> how strange it is, 1 to 3
        if places and not endless:
            rng = self.rng("alike")
            free = [(w, lv) for w in self.wings for lv in range(1, floors) if (w, lv) not in self.places]
            for spot in rng.sample(free, self._share(ALIKE)):
                self.alike[spot] = rng.choice(tile_signs.FLATS)
        self.odd = {}                   # (wing, floor) -> kind of floor in khrusch_odd.py
        if places and endless:
            self._plan_strange()
        elif places:
            self._plan_odd()
        self.stories, self.themes = {}, {}
        for w in self.wings:
            self._plan_wing(w)
        rng = self.rng("guests")        # (wing, floor, side, number) of flats where a dummy stands
        self.guests = {(*at, *key) for at, flats in self.stories.items() if at[1] and at not in self.alike
                       for key, story in flats.items() if story == "normal" and rng.random() < P_GUEST}
        rng = self.rng("lives")         # the same for flats that show who lived there -> which kind. Their rooms are
        self.lives = {(*at, *key): rng.choices(list(LIVES), [often for often, _ in LIVES.values()])[0]  # the usual ones
                      for at, flats in self.stories.items() if at not in self.alike for key, story in flats.items()
                      if story == "normal" and (*at, *key) not in self.guests and rng.random() < P_LIVES}
        rng = self.rng("marks")         # (wing, floor) -> what is drawn on the floor of an ordinary corridor
        self.marks = {at: rng.choice(Odd.MARKS) for at in sorted(self.stories) if at[1] and at not in self.alike
                      and rng.random() < P_MARK[self.strange.get(at[0][:2], 0)]}
        # A crossing where two or more poor wings meet is run down too
        self.run_down = {(i, j) for i, j in self.crossings
                         if sum(self.themes.get((w, 0)) == "poor wing" for w in (
                             (i, j, False), (i - 1, j, False), (i, j, True), (i, j - 1, True))) > 1}

    def rng(self, name):
        return random.Random(f"{self.seed}/{name}")

    def used(self, i, j, size=1):
        """Is the part with this crossing used, and are those beside it that a place of size x size parts needs?"""
        return not self.endless or min(i, j) >= 1 and max(i, j) + size <= self.courts

    def _share(self, count):
        """How many of something this block has, if there are `count` on 17 x 17 courtyards."""
        return max(1, round(count * self.courts ** 2 / 17 ** 2))

    def _plan_wing(self, w):
        poor_wing = self.rng(f"{wing_name(w)}/theme").random() < P_POOR_WING
        for lv in range(self.floors):
            poor_floor = self.rng(f"{wing_name(w)}/{lv}/theme").random() < P_POOR_FLOOR
            theme = "poor wing" if poor_wing else "poor floor" if poor_floor else "mixed"
            mix = MIX_NORMAL if theme == "mixed" else MIX_POOR
            if (w, lv) in self.places or (w, lv) in self.odd:
                self.themes[w, lv] = "place" if (w, lv) in self.places else "odd"
                continue
            if (w, lv) in self.alike:               # one flat is not like the others
                self.themes[w, lv] = "mixed"
                rng = self.rng(f"{wing_name(w)}/{lv}/alike")
                self.stories[w, lv] = {(side, k): "normal" for side in "NS" for k in range(FLATS_PER_SIDE)}
                self.stories[w, lv][rng.choice("NS"), rng.randrange(1, FLATS_PER_SIDE - 1)] = "chair"
                continue
            self.themes[w, lv] = theme
            self.stories[w, lv] = {
                (side, k): self.rng(f"{wing_name(w)}/{lv}/{side}{k}/story").choices(
                    list(mix), list(mix.values()))[0]
                for side in "NS" for k in range(FLATS_PER_SIDE) if lv > 0 or k != PASSAGE}

    def _plan_places(self):
        """Spread farms and places over the block: each is the most remote of some random spots from the
        others of its kind, and keeps away from places of other kinds."""
        spots = []                                  # (x, y) of every place so far, in courtyards

        def choose(kind, count, options, where):
            rng, mine, out = self.rng(f"places/{kind}"), [], []
            for _ in range(self._share(count)):
                def remote(option):
                    x, y = where(option)
                    far = min((abs(x - a) + abs(y - b) for a, b in mine), default=self.courts)
                    near = min((abs(x - a) + abs(y - b) for a, b in spots), default=2)
                    return far + 1.5 * min(near, 2)
                left = [o for o in options if o not in out]
                if not left:
                    raise ValueError(f"no room for another {kind}")
                best = max(rng.sample(left, min(24, len(left))), key=remote)
                out.append(best)
                mine.append(where(best))
                spots.append(where(best))
            return out

        def clear(*taken):
            """Courtyards that don't touch any of these."""
            near = {(i + di, j + dj) for i, j in taken for di in (-1, 0, 1) for dj in (-1, 0, 1)}
            return [(i, j) for j in range(self.courts) for i in range(self.courts) if (i, j) not in near]
        used = set()
        n = 2 if self.courts >= PLANT_COURTS else 1     # quarters along a side of the block
        for k in range(0 if self.plants else n * n):
            x, y = ((v + 0.5) * self.courts / n + self.rng(f"plant{k}/{v}{c}").uniform(-2, 2)
                    for c, v in enumerate((k % n, k // n)))
            free = [c for c in clear(*self.factories, *self.plants) if self.used(*c, 2)]
            if not free:
                break
            self.plants.append(min(free, key=lambda c: (abs(c[0] + 0.5 - x) + abs(c[1] + 0.5 - y), c)))
        for i, j in self.plants:
            spots.append((i + 0.5, j + 0.5))
            self.listing.append(("plant", (i, j), 0))
            for side, w in zip(("north", "south", "west", "east"), court_wings(i, j)):
                used.add(w)
                for lv in range(self.floors):
                    self.places[w, lv] = f"plant {side}", lv
        courts = [c for c in clear(*self.factories, *self.plants) if self.used(*c)]
        chosen = choose("farm", FARMS, courts or [(0, 0)], lambda c: (c[0] + 0.5, c[1] + 0.5))
        for (i, j), kind in zip(chosen, khrusch_farm.deal(len(chosen), self.rng("farms"))):
            x, y = self.crossing_at(i, j)
            self.farms[i, j] = khrusch_farm.Farm(x + CROSS, y + CROSS, f"{self.seed}/farm{i}.{j}", kind)
            self.listing.append(("farm", (i, j), 0))
        by_farm = {w for ij in self.farms for w in court_wings(*ij)}
        for kind, count in PLACES.items():
            whole = kind in P.WINGS
            options = [w for w in self.wings if w not in used and not (w in by_farm and whole) and self.used(*w[:2])]
            for w in choose(kind, count, options, wing_middle):
                used.add(w)
                high = len(P.stories(kind, self.floors))
                rng = self.rng(f"{wing_name(w)}/{kind}")
                if whole:
                    first = 0
                elif high > 1:                      # a market: often on the ground floor
                    first = 0 if w not in by_farm and rng.random() < 0.4 else rng.randrange(1, self.floors - 1)
                else:                               # ground floors have the ways out
                    first = rng.randrange(1, self.floors)
                self.listing.append((kind, w, first))
                for part in range(high):
                    self.places[w, first + part] = kind, part

    def _plan_odd(self):
        """Spread the floors of khrusch_odd.py: each goes to the one of some random wings that is the most remote
        from the others of its kind."""
        rng = self.rng("odd")
        free = {w: [lv for lv in range(1, self.floors) if (w, lv) not in self.places and (w, lv) not in self.alike]
                for w in self.wings}
        wings = [w for w in self.wings if free[w]]
        kinds = [kind for kind in Odd.KINDS for _ in range(self._share(RUINED if kind in Odd.RUINED else STRANGE))]
        rng.shuffle(wings)
        rng.shuffle(kinds)
        mine = {kind: [] for kind in kinds}
        for kind in kinds[:len(wings)]:
            def remote(k):
                x, y = wing_middle(wings[k])
                return min((abs(x - a) + abs(y - b) for a, b in mine[kind]), default=0)
            k = max(range(min(24, len(wings))), key=remote)
            w, wings[k] = wings[k], wings[-1]
            wings.pop()
            mine[kind].append(wing_middle(w))
            self.odd[w, rng.choice(free[w])] = kind

    def _plan_strange(self):
        """The block that never ends gets stranger with time and with the distance from the middle. So it needs
        parts without any strange floor, and strange ones in three steps: with one such floor, with some, and with
        nothing else above the ground floor. The plan deals them out (ProjectKhrusch_Plan.lua). Floors in ruins are
        nothing strange: some ordinary parts have one."""
        rng, middle = self.rng("strange"), self.courts // 2
        near = {(i + a, j + b) for i, j in (*self.factories, *self.plants) for a in (0, 1) for b in (0, 1)}
        plain = [at for at, kinds in self.parts().items() if not kinds and at not in near]
        # Those far from the middle: at home an ordinary part has to stand in for most of them
        plain.sort(key=lambda at: max(abs(at[0] - middle), abs(at[1] - middle)) + rng.uniform(-3, 3), reverse=True)
        floors, strange = range(1, self.floors), [k for k in Odd.KINDS if k not in Odd.RUINED] + ["alike"]
        cards = []

        def spread(at, spots):
            for w, lv in spots:
                if not cards:
                    cards.extend(rng.sample(strange, len(strange)))
                kind = cards.pop()
                if kind == "alike":
                    self.alike[w, lv] = rng.choice(tile_signs.FLATS)
                else:
                    self.odd[w, lv] = kind
        for step, count in enumerate(STRANGE_PARTS, 1):
            for at in plain[:count]:
                spots = [((*at, vertical), lv) for vertical in (False, True) for lv in floors]
                spread(at, rng.sample(spots, (1, rng.randint(3, 5), len(spots))[step - 1]))
                self.strange[at] = step
            plain = plain[count:]
        ruins = sorted(Odd.RUINED)
        for k, at in enumerate(rng.sample(plain, len(plain) // 3)):
            self.odd[(*at, rng.random() < 0.5), rng.choice(floors)] = ruins[k % len(ruins)]

    def name(self, w):
        """The name of a wing: letters for how far south it is, a number for how far east, in half courtyards
        from the crossing at the north-west corner of the middle courtyard. In the block that never ends only
        crossings have names (hall), and a script paints them."""
        i, j, vertical = w
        if self.endless:
            return tile_signs.LATER[vertical]
        middle = self.courts // 2
        return (tile_signs.row_name(2 * (j - middle) + vertical),
                tile_signs.column_name(2 * (i - middle) + (not vertical)))

    def hall(self, i, j):
        """The name of a crossing in the block that never ends: one step per courtyard, and the same middle."""
        middle = self.courts // 2
        return tile_signs.row_name(j - middle), tile_signs.column_name(i - middle)

    def around(self, i, j):
        """{side: name} of the wings that meet at crossing (i, j)."""
        last = self.courts
        wings = {"N": (i, j - 1, True), "W": (i - 1, j, False), "E": (i, j, False), "S": (i, j, True)}
        there = {"N": j > 0, "W": i > 0, "E": i < last, "S": j < last}
        return {side: self.name(w) for side, w in wings.items() if there[side]}

    def crossing_at(self, i, j):
        ox, oy = self.origin
        return ox + MODULE * i, oy + MODULE * j

    def court_at(self, i, j):
        x, y = self.crossing_at(i, j)
        return x + CROSS, y + CROSS

    def wing_at(self, w):
        i, j, vertical = w
        x, y = self.crossing_at(i, j)
        return (x, y + CROSS) if vertical else (x + CROSS, y)

    def pointer(self, w, level):
        """What the wall of a corridor says about places nearby: (place, its wing's name, floor or None). To a
        farm, a plant or a factory it is the wing north of the courtyard."""
        rng = self.rng(f"{wing_name(w)}/{level}/pointer")
        if rng.random() > P_POINTER:
            return None
        if self.endless:                    # what is near this part, the script finds out
            return "hospital", tile_signs.LATER[False], 0
        i, j = w[0] + (0 if w[2] else 0.5), w[1] + (0.5 if w[2] else 0)
        places = [(kind, ij, 0) for ij, kind in self.factories.items()] + self.listing
        places += [("defense", at, P.DEFENSE) for place, at, _ in self.listing if place == "police"]
        places = [p for p in places if p[1] != w]
        near = sorted(places, key=lambda p: abs(p[1][0] - i) + abs(p[1][1] - j))[:POINT_TO]
        if not near:
            return None
        place, at, first = rng.choice(near)
        whole = place in P.WINGS or place in ("farm", "plant", *WORKS)
        return place, self.name(at if len(at) == 3 else (*at, False)), None if whole else first

    def soil(self):
        """Squares of the world that are bare earth."""
        return set().union(*(yard.soil() for yard in chain(self.farms.values(), self.yards.values())))

    def zones(self):
        """[(name, type, x, y, z, width, height)] for objects.lua: who the zombies of each place were, and
        the farms' animals."""
        out = []

        def whole(w, lv, crowd):
            size = (G.WING_D, WING_L) if w[2] else (WING_L, G.WING_D)
            out.append((crowd, "ZombiesType", *self.wing_at(w), lv, *size))
        for (w, lv), (place, part) in sorted(self.places.items()):
            whole(w, lv, P.crowd(place, part, self.floors))
        for (w, lv), kind in sorted(self.odd.items()):
            if Odd.KINDS[kind].crowd:
                whole(w, lv, Odd.KINDS[kind].crowd)
        for (i, j), kind in self.factories.items():
            x, y = self.crossing_at(i, j)
            crowd = {"factory": "Factory", "sewing": "KhruschSewing", "pool": "KhruschPool", "food": "KhruschFood",
                     "water": "KhruschWater", "radio": "KhruschRadio", "printing": "KhruschPrinting"}[kind]
            out += [(crowd, "ZombiesType", x, y, lv, MODULE + CROSS, MODULE + CROSS) for lv in range(self.floors)]
        for i, j in self.plants:
            x, y = self.court_at(i, j)
            out += [("KhruschPlant", "ZombiesType", x, y, lv, WING_L, WING_L) for lv in range(self.floors)]
        for farm in self.farms.values():
            out += [(name, kind, x, y, 0, w, h) for name, kind, x, y, w, h in farm.zones()]
        return out

    def under_roof(self, x, y):
        """Is this square of the world part of the building? (Everything but the courtyards. What stands in one
        doesn't reach the border of a cell, and only there one asks.)"""
        lx, ly = x - self.origin[0], y - self.origin[1]
        if not (0 <= lx < self.extent and 0 <= ly < self.extent):
            return False
        return (lx % MODULE < CROSS or ly % MODULE < CROSS or
                (lx // MODULE, ly // MODULE) in self.factories)

    def part(self, x, y):
        """Which building a square of the world is in, None in a courtyard: a crossing is one with the wings to
        its west and north, named (i, j), and a factory with its wings and what they run to, ("factory", (i, j)).
        A power plant is one without its wings, ("plant", (i, j)).
          - The game makes all rooms of a building once somebody comes near one of them. So the block can't be
            one building: it stuttered, and after a while memory ran out.
          - For each 8 x 8 chunk that it loads the game wants the buildings one square west and north of it too.
            If another thread is just making one of those, the world ends in the main menu. So two buildings
            may meet inside a chunk, but not where one begins, as at the west and north side of a crossing
            (parting() checks that)."""
        lx, ly = x - self.origin[0], y - self.origin[1]
        i, j, u, v = lx // MODULE, ly // MODULE, lx % MODULE, ly % MODULE
        if u >= CROSS and v >= CROSS:
            if (i, j) in self.plants and u < CROSS + Power.W and v < CROSS + Power.DEPTH:
                return "plant", (i, j)
            return ("factory", (i, j)) if (i, j) in self.factories else None
        at = i + (u >= CROSS), j + (v >= CROSS)
        for fi, fj in self.factories:
            if at in ((fi + 1, fj), (fi, fj + 1), (fi + 1, fj + 1)):
                return "factory", (fi, fj)
        return at

    def home(self, part):
        """The cell whose files list a building: that of its north-west corner, as in vanilla. It may run on over
        the cell's east and south border."""
        if part[0] == "plant":
            return tuple(v // CELL for v in self.court_at(*part[1]))
        i, j = part[1] if part[0] == "factory" else part
        return tuple((self.origin[k] + MODULE * n - (WING_L if n else 0)) // CELL for k, n in enumerate((i, j)))

    def parting(self):
        """Chunks of the world that begin where one building ends and another one that they have nothing of starts."""
        n, out = 8, []
        for cx in range(self.origin[0] // n, (self.origin[0] + self.extent) // n + 1):
            for cy in range(self.origin[1] // n, (self.origin[1] + self.extent) // n + 1):
                x, y = cx * n, cy * n
                rim = {self.part(x - 1, y + k) for k in range(-1, n)} | {self.part(x + k, y - 1) for k in range(n)}
                if rim - {None} - {self.part(x + a, y + b) for a in range(n) for b in range(n)}:
                    out.append((cx, cy))
        return out

    def cells(self):
        """The cells the block and its open ground cover."""
        ox, oy = self.origin
        return [(cx, cy) for cy in range((oy + self.extent) // CELL + 1)
                for cx in range((ox + self.extent) // CELL + 1)]

    def spawns(self, near=None):
        """[(x, y, level)] in the halls of normal flats, two per wing and floor. Not on the ground floor:
        the way there is something to find (ProjectKhrusch_Stairs.lua). near: only wings with an end
        within this many squares of the hall of the factory in the middle."""
        out = []
        for w in self.wings:
            if not self.used(*w[:2]) or near is not None and not self._near_factory(w, near):
                continue
            for lv in range(1, self.floors):
                normal = [k for k, st in sorted(self.stories.get((w, lv), {}).items())
                          if st == "normal" and (w, lv, *k) not in self.guests]
                rng = self.rng(f"{wing_name(w)}/{lv}/spawn")
                for side, k in rng.sample(normal, min(2, len(normal))):
                    out.append(self._hall(w, lv, side, k))
        return out

    def _hall(self, w, lv, side, k):
        """The free square in the hall of a flat, where characters start."""
        return (*G.flat_place(None, *self.wing_at(w), side, k, w[2], (w, lv) in self.alike).sq(*HALL), lv)

    def guest_rng(self, w, lv, side, k):
        """Decides which dummies stand in a flat that has some, and where."""
        return self.rng(f"{wing_name(w)}/{lv}/{side}{k}/guests")

    def starts(self):
        """{name: [(x, y, level)]}: other places to start in, with every one of each kind on the map. The
        spot is in the middle of a corridor or a courtyard, where nothing stands (check_map.py)."""
        def corridor(w, lv, at=WING_L // 2):
            x, y = self.wing_at(w)
            return (x + FLAT_D + 1, y + at, lv) if w[2] else (x + at, y + FLAT_D + 1, lv)

        def yard(i, j):
            x, y = self.crossing_at(i, j)
            return x + CROSS + WING_L // 2, y + CROSS + WING_L // 2, 0
        out = {**{name: [yard(*ij) for ij, kind in self.factories.items() if kind == what]
                  for name, what in (("Factory", "factory"), ("Sewing factory", "sewing"))},
               **{name: [(x + a, y + b, lv) for x, y in (self.court_at(*ij) for ij in courts)]
                  for name, courts, (a, b, lv) in (
                      ("Food plant", [ij for ij, kind in self.factories.items() if kind == "food"], khrusch_food.START),
                      ("Swimming pool", [ij for ij, kind in self.factories.items() if kind == "pool"], khrusch_pool.START),
                      ("Water station", [ij for ij, kind in self.factories.items() if kind == "water"], khrusch_water.START),
                      ("Radio plant", [ij for ij, kind in self.factories.items() if kind == "radio"], khrusch_radio.START),
                      ("Printing house", [ij for ij, kind in self.factories.items() if kind == "printing"],
                       khrusch_printing.START),
                      ("Power plant", self.plants, Power.START))}}
        for name, place, part in STARTS:
            out[name] = [corridor(w, lv) for (w, lv), what in sorted(self.places.items()) if what == (place, part)]
        for kind in khrusch_farm.KINDS:
            name = "Farm" if kind == "mixed" else f"{kind.capitalize()} farm"
            out[name] = [yard(*ij) for ij, farm in sorted(self.farms.items()) if farm.kind == kind]
        out["Run-down wing"] = [corridor(w, lv) for (w, lv), theme in sorted(self.themes.items())
                                if theme == "poor wing" and lv]
        courts = [(i, j) for j in range(self.courts) for i in range(self.courts)]
        out["Courtyard"] = [yard(*ij) for ij in courts if ij not in {*self.factories, *self.plants, *self.farms}]
        out["Roof"] = [(x + CROSS // 2, y + CROSS // 2 + 4, self.floors)     # before the door of a booth
                       for x, y in (self.crossing_at(i, j) for i, j in sorted(self.crossings))]
        odd = {spec.start: [corridor(*at, spec.at) for at, what in sorted(self.odd.items()) if what == kind]
               for kind, spec in Odd.KINDS.items()}
        odd["Strange: identical flats"] = [corridor(*at) for at in sorted(self.alike)]
        odd["Strange: a dummy in a flat"] = [self._hall(w, lv, side, k) for w, lv, side, k in sorted(self.guests)
                                             if HALL not in [at[:2] for at in Odd.poses(self.guest_rng(w, lv, side, k))]]
        for name in sorted(odd, key=lambda name: name.startswith("Ruined")):
            out[name] = odd[name]
        ox, oy = self.origin
        out = {name: [(x, y, lv) for x, y, lv in spots if self.used((x - ox) // MODULE, (y - oy) // MODULE)]
               for name, spots in out.items()}
        return {name: spots for name, spots in out.items() if spots}

    def parts(self):
        """For the block that never ends: {part: what is special in it}, a part as the crossing (i, j) it begins with"""
        out = {(i, j): set() for i in range(1, self.courts) for j in range(1, self.courts)}
        for (w, _), (place, _) in self.places.items():
            if w[:2] in out:
                out[w[:2]].add(place)
        for at in self.farms:
            out[at].add("farm")
        return out

    def _near_factory(self, w, near):
        i, j = next(iter(self.factories))
        x, y = self.crossing_at(i, j)
        x, y = x + CROSS, y + CROSS                      # the hall, 49 x 49
        wx, wy = self.wing_at(w)
        ex, ey = (wx, wy + WING_L) if w[2] else (wx + WING_L, wy)

        def gap(a, b, lo):
            return max(lo - max(a, b), min(a, b) - (lo + WING_L), 0)
        return max(gap(wx, ex, x), gap(wy, ey, y)) <= near


def big_places(courts, seed):
    """Buildings that fill a courtyard and its four wings, for the endless block: {courtyard: kind}. They stand on a
    loose grid with a factory in the middle, and two of a kind as far apart as can be."""
    left, middle = dict(BIG), courts // 2
    side = 1
    while side * side < sum(left.values()):
        side += 2                                       # odd, so that the middle is one of them
    step, rng, out = (courts - 3) / side, random.Random(f"{seed}/big"), {}
    grid = sorted(((a - side // 2, b - side // 2) for a in range(side) for b in range(side)),
                  key=lambda at: (max(map(abs, at)), rng.random()))
    for a, b in grid[:sum(left.values())]:
        def apart(kind):
            return min((abs(i - middle - a * step) + abs(j - middle - b * step)
                        for (i, j), other in out.items() if other == kind), default=99)
        kind = "factory" if not out else max((k for k in left if left[k]), key=lambda k: (round(apart(k)), left[k]))
        left[kind] -= 1
        x, y = (middle + v * step + (rng.uniform(-1.5, 1.5) if out else 0) for v in (a, b))
        # A factory is one building with its wings, so none of them may lie across a cell border
        free = [(i, j) for j in range(1, courts - 1) for i in range(1, courts - 1)
                if (kind == "plant" or i % 4 != 2 != j % 4)
                and all(max(abs(i - c), abs(j - d)) > 2 for c, d in out)]
        out[min(free, key=lambda at: (abs(at[0] - x) + abs(at[1] - y), at))] = kind
    return out


def standard(courts=COURTS, floors=6, seed="khrusch", factory=True, places=True, endless=False):
    """The block as the map has it, with a factory in the middle. A small one fits in one cell; a big one
    starts on a multiple of 64, so nothing lies across a cell border."""
    middle = courts // 2
    origin = (64, 64) if courts > 3 else (24, 24) if courts == 3 else (40, 40)
    works, plants = {(middle, middle): "factory"} if factory else {}, None
    if factory and endless and courts >= 11:
        big = big_places(courts, seed)
        works = {at: kind for at, kind in big.items() if kind != "plant"}
        plants = [at for at, kind in big.items() if kind == "plant"]
    return Block(courts, floors, origin, seed, works, places, endless, plants)


def build_cell(plan, cx, cy, size=CELL):
    """-> the building with everything of the block that stands in cell (cx, cy)."""
    dx, dy = cx * size, cy * size
    plants = [(i, j, x - dx, y - dy) for i, j in plan.plants for x, y in [plan.court_at(i, j)]
              if (x // size, y // size) == (cx, cy)]
    # After the floors comes the roof, with its booths, and only the chimney of a power plant goes higher
    b = G.new_building(size, size, max(plan.floors + 1, Power.LEVELS if plants else 0))
    shared = {dirty: kit.rooms(dirty) for dirty in (False, True)}

    def here(x, y, w=1, h=1):
        """World position -> position in this cell, or None if it is in another one."""
        x, y = x - dx, y - dy
        if not (0 <= x < size and 0 <= y < size):
            return None
        if x + w > size or y + h > size:
            raise ValueError("a wing or crossing lies across a cell border")
        return x, y

    for (i, j), kind in plan.factories.items():
        x, y = plan.crossing_at(i, j)
        at = here(x, y, MODULE + CROSS, MODULE + CROSS)
        if at:
            WORKS[kind](b, at[0] + CROSS, at[1] + CROSS, plan.floors, seed=f"{plan.seed}/factory{i}.{j}",
                        names={side: plan.name(w) for side, w in zip("NSWE", court_wings(i, j))})

    for (i, j), (kinds, paint) in plan.crossings.items():
        at = here(*plan.crossing_at(i, j), CROSS, CROSS)
        if not at:
            continue
        dirty = (i, j) in plan.run_down
        rooms = dict(shared[dirty], stairhall=kit.stairhall_room(paint, dirty))
        G.roof_booth(b.floors[plan.floors], plan.floors, *at, rooms, plan.around(i, j))
        for lv, f in enumerate(b.floors[:plan.floors]):
            G.crossing(f, lv, plan.floors, *at, rooms, corners=kinds, wings=plan.around(i, j),
                       rng=plan.rng(f"C{i}.{j}/{lv}/poster"))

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
                entrance(b, plan.floors, *at, d, inner, plan.around(i, j))

    for w in plan.wings:
        vertical = w[2]
        x0, y0 = plan.wing_at(w)
        at = here(x0, y0, *((G.WING_D, WING_L) if vertical else (WING_L, G.WING_D)))
        name = wing_name(w)
        paint = plan.paints[w]
        corridors = {dirty: kit.corridor_room(paint, dirty) for dirty in (False, True)}
        for lv, f in enumerate(b.floors[:plan.floors]):
            gates, door_tile = (True, True), kit.DOOR_SECTION
            if (w, lv) in plan.places:
                place, part = plan.places[w, lv]
                *gates, door_tile = P.gates(place, part, plan.floors)
                if at:
                    P.lay_out(f, lv, *at, vertical, place, part, f"{plan.seed}/{name}", name, plan.name(w),
                              plan.floors)
            elif at and (w, lv) in plan.odd:
                Odd.lay_out(plan.odd[w, lv], f, lv, *at, vertical, f"{plan.seed}/{name}/{lv}", f"{name} {lv}",
                            plan.name(w), paint)
            elif at:
                dirty = plan.themes[w, lv] != "mixed"
                stories = plan.stories[w, lv]
                rooms = {key: kit.flat_rooms(
                    f"{name} {lv}{key[0]}{key[1] + 1}", dirty=st in ("poor", "abandoned"),
                    rng=plan.rng(f"{name}/{lv}/{'alike' if (w, lv) in plan.alike else key[0] + str(key[1])}/walls"))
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
                       seed=f"{plan.seed}/{name}", vertical=vertical, bars=lv == 0,
                       stories={key: plan.lives.get((w, lv, *key), st) for key, st in stories.items()},
                       passages=passages, name=plan.name(w), pointer=plan.pointer(w, lv),
                       alike=plan.alike.get((w, lv)))
                if (w, lv) in plan.marks:
                    Odd.mark(f, *at, vertical, plan.marks[w, lv], plan.rng(f"{name}/{lv}/mark"))
                for side, k in stories:
                    if (w, lv, side, k) in plan.guests:
                        Odd.guests(G.flat_place(f, *at, side, k, vertical), plan.guest_rng(w, lv, side, k))
            # Doors between the corridor and the crossing arms at both ends
            ends = (((x0 + FLAT_D + 1, y0, "N"), (x0 + FLAT_D + 1, y0 + WING_L, "N")) if vertical else
                    ((x0, y0 + FLAT_D + 1, "W"), (x0 + WING_L, y0 + FLAT_D + 1, "W")))
            for (x, y, d), gate in zip(ends, gates):
                door = here(x, y)
                if door and gate:
                    f.door(*door, d, tile=door_tile, frame=kit.FRAME_DARK)

    for i, j, x, y in plants:                   # after its wings, whose windows and doors lead into it
        Power.plant(b, x, y, plan.floors, f"{plan.seed}/plant{i}.{j}", f"{i}.{j}", plan.plants.index((i, j)) + 1)
    for (i, j), farm in plan.farms.items():
        if here(farm.x0, farm.y0, WING_L, WING_L):
            farm.draw(b.floors[0], dx, dy, f"{i}.{j}")
            farm_signs(b.floors[0], farm.x0 - dx, farm.y0 - dy)
    for yard in plan.yards.values():
        if here(yard.x0, yard.y0, WING_L, WING_L):
            yard.draw(b.floors[0], dx, dy)
    return b


def farm_signs(f, x0, y0):
    """The farm's name on the two walls of its courtyard that we see, beside the ways in."""
    for d in "NW":
        at = next(k for k in range(PASSAGE * 7, PASSAGE * 7 + 3)
                  if ((x0 + k, y0, "N") if d == "N" else (x0, y0 + k, "W")) in f.openings) + 1
        f.furniture(kit.SIGNS["title farm"], d, *((x0 + at, y0) if d == "N" else (x0, y0 + at)))


def entrance(b, floors, x, y, d, inner, wings):
    """The way in at the end of an outer crossing's arm: a door with a grate before it, where the wall faces us
    the name of the wing to its right, or else to its left, and a window on every floor above. inner: where the
    square inside is, from the edge's own square. wings: the names of those around the crossing by side."""
    b.floors[0].door(x, y, d, tile=kit.DOOR_SECTION, frame=kit.FRAME_DARK)
    ix, iy = x + inner[0], y + inner[1]
    ox, oy = (x, y) if inner != (0, 0) else (x - (d == "W"), y - (d == "N"))
    side = d if inner == (0, 0) else {"W": "E", "N": "S"}[d]
    if 0 <= ox < b.w and 0 <= oy < b.h:
        b.floors[0].furniture(kit.FOOT_GRATE, side, ox, oy)
    if 0 <= ix < b.w and 0 <= iy < b.h:
        b.floors[0].furniture(kit.RAG_MAT, side, ix, iy)
    if inner != (0, 0) and tile_signs.BLANK not in next(iter(wings.values())):
        right, left = ("E", "W") if d == "N" else ("N", "S")
        side = "right" if right in wings else "left"
        at = 2 if (side == "right") == (d == "N") else -3    # clear of the door
        G.way_sign(lambda item, sq: b.floors[0].furniture(item, d, *sq),
                   (x + at, y) if d == "N" else (x, y + at), wings[right if side == "right" else left], side)
    for f in b.floors[1:floors]:
        f.window(x, y, d, curtains=None)


def flat_stories(plan):
    return Counter(st for stories in plan.stories.values() for st in stories.values())
