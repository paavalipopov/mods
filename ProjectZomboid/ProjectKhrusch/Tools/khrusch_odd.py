"""Floors of a wing that aren't what they should be: a street with houses on the third floor, kitchens that
only lead into kitchens, curtains with nothing but a wall behind them. And floors that something ordinary has
happened to: a fire, plants, people who hid there, a building site that nobody finished.

Nobody in the block has an explanation, so no official sign mentions them; the gates to them look like all
others. Nor can the strange ones be told from outside: where a floor has no windows, they are painted on the
wall (blind_front). Each function here draws one kind of floor on
the 49 x 15 squares that a floor of flats takes, with the gates in row 7 at both ends.

A corridor is called "hall" where one can walk straight from gate to gate along row 7: hordes go there, and
the gates can be locked (see khrusch_places.py). Lists of loot of their own are in ProjectKhrusch_Loot.lua."""
import random
from collections import namedtuple

import kit
import kit_places as K
import khrusch_gen as G
import khrusch_places as P
import khrusch_rooms as rooms
import switches
from khrusch_gen import CORRIDOR, FLAT_D, FLAT_W, FLATS_PER_SIDE, Place, WING_D, WING_L
from tbx import Room

SOUTH, MIDDLE, LOW = P.SOUTH, P.MIDDLE, P.SOUTH - 1     # rows: the first of the southern flats, the one of
                                                        # the gates, the corridor's southern one
FLATS = [(side, i) for side in "NS" for i in range(FLATS_PER_SIDE)]
MIX = {"normal": 78, "poor": 8, "empty": 7, "abandoned": 7}         # as on ordinary floors


class Story:
    """One such floor being drawn. code: the name of its wing, painted on its walls; paint: that of the
    wing's corridors, by number."""

    def __init__(self, f, level, x0, y0, vertical, seed, tag, code, paint):
        self.f, self.level, self.at, self.vertical = f, level, (x0, y0), vertical
        self.p = Place(f, x0, y0, WING_L, WING_D, swap=vertical)
        self.seed, self.tag, self.code, self.paint = seed, tag, code, paint
        self.rng = random.Random(f"{seed}/odd")

    def fill(self, label, internal, wall, floor, x, y, w, h, colour=(150, 160, 150), **kw):
        room = Room(f"{label} {self.tag}", internal, colour, wall, floor, **kw)
        self.p.fill(room, x, y, w, h)
        return room

    def lay(self, ground, x, y, w=1, h=1):
        """Other ground on some squares of a room."""
        for a in range(x, x + w):
            for b in range(y, y + h):
                self.f.paving[self.p.sq(a, b)] = kit.GROUND[ground].tile("Floor")

    def flat(self, side, i):
        return G.flat_place(self.f, *self.at, side, i, self.vertical)

    def stories(self, mix=MIX):
        return dict(zip(FLATS, self.rng.choices(list(mix), list(mix.values()), k=len(FLATS))))

    def flat_rooms(self, stories):
        return {(side, i): kit.flat_rooms(f"{self.tag}{side}{i + 1}", dirty=story in ("poor", "abandoned"),
                                          rng=random.Random(f"{self.seed}/{side}{i}/walls"))
                for (side, i), story in stories.items()}

    def wing(self, stories, dirty=False, corridor=None, names=()):
        """An ordinary floor of flats to begin with. names: [(flat, which of its rooms, internal name)] for rooms
        that go by another name than in other flats."""
        corridor, flat_rooms = corridor or kit.corridor_room(self.paint, dirty), self.flat_rooms(stories)
        for flat, room, internal in names:
            flat_rooms[flat][room].internal = internal
        G.wing(self.f, self.level, *self.at, {"corridor": corridor}, flat_rooms, seed=self.seed,
               vertical=self.vertical, stories=stories, name=self.code)

    def free(self, x, y):
        """Does no furniture stand on this square?"""
        return not any(o.ftiles.layer == "Furniture" for o, _ in self.f.pieces.get(self.p.sq(x, y), ()))

    def wall(self, x, y, side="N"):
        """Is there a plain wall on this edge, without a door or a window?"""
        here, there = self.p.sq(x, y), self.p.outside(x, y, side)
        return (self.p.edge(x, y, side) not in self.f.openings
                and (there is None or self.f.room_at(*here) is not self.f.room_at(*there)))

    def names(self, y, first=0, last=WING_L - 2):
        """The wing's name near both ends of a wall on row y."""
        if self.code:
            for x in (first, last):
                G.corridor_name(self.p, y, self.code, self.level, x)


def windows(p, side, curtains=None, glass=True, modules=range(FLATS_PER_SIDE)):
    """The windows of a floor of flats on one side, from which side one looks. -> the windows"""
    y, out = 0 if side == "N" else WING_D - 1, []
    for m in modules:
        wide, narrow = (1, 5) if m % 2 == 0 else (4, 1)
        three = G.wide_window(p, FLAT_W * m + wide, y, side, None, glass)
        three.append(G.narrow_window(p, FLAT_W * m + narrow, y, side, None, glass))
        for half, w in zip("ABC", three):
            w.curtains = kit.CURTAINS_OURS.get((half, curtains))
        out += three
    return out


def blind_front(o):
    """Windows painted on the outer wall that one sees from the courtyard, where an ordinary floor has its own."""
    side = o.p.side("N")
    for m in range(FLATS_PER_SIDE):
        wide, narrow = (1, 5) if m % 2 == 0 else (4, 1)
        living, kitchen = (o.rng.choice(("closed", "closed", "open")) for _ in range(2))
        # Half A is the one on the left: the west square of a north wall, the south one of a west wall
        a, b = (wide, wide + 1) if side == "N" else (wide + 1, wide)
        for half, x, state in (("A", a, living), ("B", b, living), ("C", narrow, kitchen)):
            beyond = o.p.outside(FLAT_W * m + x, WING_D - 1, "S")
            if beyond:
                o.f.furniture(kit.BLIND[half, state], side, *beyond)


# On an outer wall with windows as above every seventh square is free, and so are two more near its ends
LAMPS, NAME_FIRST, NAME_LAST = range(6, WING_L, FLAT_W), 3, 45


def hall_wall(o):
    """Lamps and light switches on an outer wall that a whole floor looks at."""
    for x in LAMPS:
        o.p.furniture(kit.EMERGENCY_LAMP, "N", x, 0)
    for x in (0, 9, 23, 42):
        o.p.furniture(kit.LIGHT_SWITCH, "N", x, 0)


def tree(o, x, y, kind=None):
    trunk, leaves = K.TREES[o.rng.randrange(len(K.TREES)) if kind is None else kind]
    o.p.furniture(trunk, "N", x, y)
    o.p.furniture(leaves, "N", x, y)


# ---------------------------------------------------------------------------------------
# A street: seven houses in a row, pavement, a road, a strip of grass with trees. The houses are flats like
# all others, but for a window to the street
# ---------------------------------------------------------------------------------------
def street(o):
    p, rng, y = o.p, o.rng, FLAT_D
    o.fill("Street", "hall", kit.EXT_WALL, kit.GROUND["slabs"], 0, y, WING_L, WING_D - y)
    o.lay("asphalt", 0, 8, WING_L, 4)
    o.lay("grass", 0, 12, WING_L, 3)
    for x in range(WING_L):
        p.furniture(K.KERB, "S", x, 7)
        p.furniture(K.KERB, "N", x, 12)
    for x in (10, 33):
        p.furniture(K.MANHOLE, "N", x, 9 + (x > 20))
    for x in (5, 22, 40):
        p.furniture(K.DRAIN, "N", x, 8)
    stories = {key: story for key, story in o.stories().items() if key[0] == "N"}
    for (side, i), flat_rooms in o.flat_rooms(stories).items():
        G.flat(o.flat(side, i), flat_rooms, random.Random(f"{o.seed}/{side}{i}"), stories[side, i])
        x = FLAT_W * i
        G.narrow_window(p, x + (4 if i % 2 == 0 else 2), y, "N")            # from the hall of the flat
        p.furniture(kit.SIGNS[f"flat {2 * i + 1}"], "N", x + 3, y)
        p.furniture(kit.FOOT_GRATE, "N", G.flat_door(i), y)
    windows(p, "S")
    # Doors are at 7k + 2 or 7k + 4. Between two of them four squares of wall are free
    for x in (13, 34):
        p.furniture(kit.SIGNS["street"], "N", x, y)
    o.names(y)
    for x in (5, 15, 19, 29, 33, 43):
        p.furniture(kit.EMERGENCY_LAMP, "N", x, y)
    for x in (10, 24, 38):
        p.furniture(kit.EMERGENCY_LAMP, "S", x, WING_D - 1)
    for x in (8, 26, 46):
        p.furniture(kit.LIGHT_SWITCH, "N", x, y)
    for x, item in ((6, K.PARK_BENCH), (20, K.PARK_BENCH), (27, K.PHONES), (34, K.PARK_BENCH)):
        p.furniture(item, "N", x, y)
    for x in (12, 13, 22, 41, 42):
        p.furniture(K.FLOWERBED[x % 3], "N", x, y)
    for x in (15, 40):
        p.furniture(kit.WHEELIE_BIN, "N", x, y)
    for x in (4, 17, 30, 43):
        p.furniture(K.STREET_LAMP, "S", x, 12)
    P.kiosk(o, 22, o.tag, 13)
    for x in range(22, 25):
        for b in (13, 14):
            del o.f.paving[p.sq(x, b)]
    for x in (2, 9, 14, 28, 35, 41, 46):
        tree(o, x, 13)
    for x in (6, 11, 19, 33, 38):
        p.furniture(rng.choice(K.BUSHES), "N", x, 14)
    p.furniture(K.PARK_BENCH, "S", 36, 12)


# ---------------------------------------------------------------------------------------
# A courtyard: grass, a playground, laundry, a table for dominoes. There is a ceiling over it
# ---------------------------------------------------------------------------------------
def yard(o):
    p, rng = o.p, o.rng
    o.fill("Courtyard", "hall", kit.EXT_WALL, kit.GROUND["grass"], 0, 0, WING_L, WING_D)
    o.lay("slabs", 0, MIDDLE, WING_L)
    o.lay("slabs", 24, 2, 1, WING_D - 4)
    o.lay("soil", 14, 9, 16, 5)                             # trodden bare around the playground
    for side in "NS":
        windows(p, side, "closed" if side == "N" else None)
    hall_wall(o)
    o.names(0, NAME_FIRST, NAME_LAST)
    # North of the path: laundry, a carpet to beat, the table; a flowerbed where the paths cross
    p.furniture(K.LAUNDRY_LINE, "N", 5, 3)
    p.furniture(K.LAUNDRY_LINE, "N", 35, 4)
    p.furniture(K.CARPET_FRAME, "N", 11, 3)
    p.furniture(K.PICNIC, "N", 17, 3)
    for x in (22, 23, 25, 26):
        p.furniture(K.FLOWERBED[0 if x in (23, 25) else 1], "N", x, 4)
    for x, y in ((2, 3), (15, 2), (20, 1), (29, 3), (33, 2), (41, 2), (46, 4)):
        tree(o, x, y)
    # South of it: the playground, with benches for those who watch
    p.furniture(K.SANDBOX, "N", 15, 10)
    p.furniture(K.SLIDE, "N", 19, 10)
    p.furniture(K.SWINGS, "N", 26, 10)
    p.furniture(K.SWING_LEGS, "N", 29, 10)
    p.furniture(K.ROUNDABOUT, "N", 21, 11)
    for x in (12, 20, 31):
        p.furniture(K.PARK_BENCH, "N", x, 8)
    for x, y in ((3, 11), (8, 12), (12, 13), (33, 12), (38, 11), (44, 12)):
        tree(o, x, y)
    for x in (9, 22, 36):
        p.furniture(K.STREET_LAMP, "N", x, 6)
    for x in (7, 40):
        p.furniture(kit.WHEELIE_BIN, "N", x, 6)
    for x, y in ((0, 13), (5, 13), (10, 1), (24, 13), (36, 13), (41, 13), (47, 13), (48, 1), (30, 1)):
        if o.free(x, y):
            p.furniture(rng.choice(K.BUSHES), "N", x, y)
    scatter(o, 0.10, 0, 0, WING_L, WING_D, soft=6)


def scatter(o, share, x0, y0, w, h, soft=len(K.TUFTS)):
    """Weeds on a share of the free squares. soft: only the first so many kinds, which are grass."""
    for x in range(x0, x0 + w):
        for y in range(y0, y0 + h):
            if y != MIDDLE and o.rng.random() < share and o.free(x, y):
                o.p.furniture(o.rng.choice(K.TUFTS[:soft]), "N", x, y)


# ---------------------------------------------------------------------------------------
# Kitchens, and nothing else: three rows of seven, joined by doors, without a window. The gates lead into two of them
# ---------------------------------------------------------------------------------------
KITCHEN_H = WING_D // 3


def kitchens(o):
    p, rng = o.p, o.rng
    grid = [(k, r) for r in range(3) for k in range(FLATS_PER_SIDE)]
    for k, r in grid:
        o.fill(f"Kitchen {k + 1}.{r + 1}", "khruschkitchens", kit.W_KITCHEN, kit.F_KITCHEN, FLAT_W * k, KITCHEN_H * r,
               FLAT_W, KITCHEN_H, (240, 220, 120), grime_floor=kit.GRIME_FLOOR_LIGHT)
    blind_front(o)
    # Along the middle row one can walk straight through. The others hang on it by doors taken at random
    joined = {(k, 1): 0 for k in range(FLATS_PER_SIDE)}
    ways = [((k, 1), (k + 1, 1)) for k in range(FLATS_PER_SIDE - 1)]
    others = ([((k, r), (k + 1, r)) for r in (0, 2) for k in range(FLATS_PER_SIDE - 1)]
              + [((k, r), (k, r + 1)) for r in (0, 1) for k in range(FLATS_PER_SIDE)])
    while len(joined) < len(grid):
        a, b = rng.choice(others)
        if (a in joined) != (b in joined):
            joined.update({a: 0, b: 0})
            ways.append((a, b))
    ways += [w for w in others if w not in ways and rng.random() < 0.15]
    for (k, r), (k2, r2) in ways:
        if r == r2:
            p.door(FLAT_W * k2, KITCHEN_H * r + 2, "W")
        else:
            p.door(FLAT_W * k + 5, KITCHEN_H * r2, "N")
    for k, r in grid:
        x, y = FLAT_W * k, KITCHEN_H * r
        q = Place(p.f, *p.rect(x, y, FLAT_W, KITCHEN_H)[:2], FLAT_W, KITCHEN_H, swap=p.sw)
        q.furniture(kit.FRIDGE, "N", 0, 0)
        q.furniture(kit.STOVE, "N", 1, 0)
        for a in (2, 3):
            q.furniture(kit.COUNTER, "N", a, 0)
        q.furniture(kit.KITCHEN_SINK, "N", 2, 0)
        q.furniture(kit.CHAIR, "W", 1, 3)
        q.furniture(kit.KITCHEN_TABLE, "N", 2, 3)
        q.furniture(kit.CHAIR, "E", 3, 3)
        q.furniture(K.CLOCK, "N", 3, 0)
        if r == 1 and k % 2:
            q.furniture(kit.EMERGENCY_LAMP, "N", 6, 0)
        switches.place_in(q, 0, 0, FLAT_W, KITCHEN_H, (0, 2))


# ---------------------------------------------------------------------------------------
# Open doors: an ordinary floor, but every flat stands open, and in every hall a chair faces the corridor. In one of
# them somebody stands in its place
# ---------------------------------------------------------------------------------------
def open_doors(o):
    # The doors of flats whose hall goes by this name are open when somebody comes (ProjectKhrusch_Locks.lua)
    o.wing(dict.fromkeys(FLATS, "normal"), names=[(at, "flat_hall", "khruschroom") for at in FLATS])
    who = o.rng.choice(FLATS)
    for at in FLATS:
        q = o.flat(*at)
        for x in range(5):                          # there is nothing else in the hall
            for y in (4, 5):
                for piece, _ in list(o.f.pieces.get(q.sq(x, y), ())):
                    if piece.ftiles.layer == "Furniture":
                        o.f.take_away(piece)
        if at == who:
            q.furniture(o.rng.choice(K.DUMMIES), "S", 2, 4)
        else:
            q.furniture(kit.CHAIR, "N", 2, 4)


# ---------------------------------------------------------------------------------------
# Curtains: ordinary flats, but behind the curtains there is only a wall
# ---------------------------------------------------------------------------------------
P_SHUT = 0.85                                       # how many are closed, so that one has to draw them to see it


def curtains(o):
    f, first = o.f, len(o.f.objects)
    o.wing(o.stories())
    halves = {id(kit.WINDOW_WIDE["A"]): "A", id(kit.WINDOW_WIDE["B"]): "B", id(kit.WINDOW): "C"}
    gone = [w for w in f.objects[first:] if w.kind == "window"]
    inside, state = {o.p.sq(x, 0) for x in range(WING_L)}, None
    for w in gone:                                  # A, B and C of one flat after the other (khrusch_gen.flat)
        half = halves[id(w.tile)]
        if half != "B":
            state = "closed" if o.rng.random() < P_SHUT else "open"
        x, y = (w.x, w.y - 1) if w.dir == "N" else (w.x - 1, w.y)
        if (w.x, w.y) in inside:
            f.furniture(kit.BARE_CURTAINS[half, state], w.dir, w.x, w.y)
        else:                                       # a wall that one sees from the courtyard
            f.furniture(kit.BLIND[half, state], w.dir, w.x, w.y)
            f.furniture(kit.BARE_CURTAINS[half, state], "S" if w.dir == "N" else "E", x, y)
    f.objects = [w for w in f.objects if not any(w is it for it in gone)]
    f.openings -= {(w.x, w.y, w.dir) for w in gone}


# ---------------------------------------------------------------------------------------
# One room as big as the floor, without windows. In the middle a lamp burns beside a bed, or something else, and
# row upon row of empty chairs looks at it
# ---------------------------------------------------------------------------------------
IN_THE_MIDDLE = ((5, kit.BED_SINGLE), (2, kit.ARMCHAIR), (2, kit.TV), (1, K.KID_CHAIR), (2, None))
SEATS = (kit.CHAIR, K.CHAIR_PLAIN, K.FANCY_CHAIR, K.CAFE_CHAIR, K.METAL_CHAIR)
P_STANDING = 0.5                # rooms where a few dummies stand among the chairs


def one_room(o):
    p, rng, mid = o.p, o.rng, WING_L // 2
    o.fill("Room", "khruschlone", rng.choice(kit.WALLPAPERS), kit.F_LIVING, 0, 0, WING_L, WING_D, (230, 150, 110),
           grime_floor=kit.GRIME_FLOOR_LIGHT)
    odds, things = zip(*IN_THE_MIDDLE)
    thing = rng.choices(things, odds)[0] or rng.choice(K.DUMMIES)
    p.furniture(thing, "N", mid, MIDDLE)
    p.furniture(kit.LAMP_BURNING, "N", mid - 1, MIDDLE - 1)
    # Which side each chair has its back to: away from the middle
    chairs = {(mid + s * x, y): "E" if s > 0 else "W" for s in (-1, 1) for x in range(4, 23, 2)
              for y in (1, 3, 5, 9, 11, 13)}
    chairs.update({(mid + x, y): "N" if y < MIDDLE else "S" for x in (-2, 0, 2) for y in (1, 3, 11, 13)})
    seat, spots = rng.choice(SEATS), sorted(chairs)
    turned = rng.choice(spots)                      # one of them looks the other way
    standing = rng.sample(spots, 6) if rng.random() < P_STANDING else ()
    for at, back in chairs.items():
        if at in standing:
            p.furniture(rng.choice(K.DUMMIES), G.OPPOSITE[back], *at)
        else:
            p.furniture(seat, G.OPPOSITE[back] if at == turned else back, *at)
    for side, x in (("W", 0), ("E", WING_L - 1)):   # the gates can be found again
        p.furniture(kit.EMERGENCY_LAMP, side, x, MIDDLE + 2)
    for x in (9, 17, 31, 39):                       # without windows it would be too dark to walk
        p.furniture(kit.EMERGENCY_LAMP, "N", x, 0)
    blind_front(o)


# ---------------------------------------------------------------------------------------
# Rats: a hall tiled in white, with nothing in it but a dummy under some lamps. The game puts the rats there, real
# ones: they sit around it in rings and look at it, until somebody comes (ProjectKhrusch_Rats.lua)
# ---------------------------------------------------------------------------------------
RATS = "khruschrats"            # what the room is called


def rats(o):
    p, rng, mid = o.p, o.rng, WING_L // 2
    o.fill("Hall", RATS, kit.BATH_TILES[1], rooms.F_WHITE, 0, 0, WING_L, WING_D, (220, 225, 225),
           grime_floor=kit.GRIME_FLOOR_DARK)
    p.furniture(rng.choice(K.DUMMIES), rng.choice("EW"), mid, MIDDLE)
    for x, y in ((mid - 1, MIDDLE - 1), (mid - 9, 2), (mid + 9, 2), (mid - 9, WING_D - 3), (mid + 9, WING_D - 3)):
        p.furniture(kit.LAMP_BURNING, "N", x, y)
    for side, x in (("W", 0), ("E", WING_L - 1)):
        p.furniture(kit.EMERGENCY_LAMP, side, x, MIDDLE + 2)
    for x in (4, 44):
        p.furniture(kit.EMERGENCY_LAMP, "N", x, 0)
    for x in (1, WING_L - 3):                       # what they had to eat
        for y in (1, WING_D - 2):
            p.furniture(rng.choice((kit.LITTER, kit.BOXES)), "N", x, y)
    blind_front(o)


# ---------------------------------------------------------------------------------------
# A long table laid for forty, with candles that burn. Only one has eaten
# ---------------------------------------------------------------------------------------
SEATED = 20                             # on each side of it


def feast(o):
    p, rng, west = o.p, o.rng, (WING_L - SEATED) // 2
    o.fill("Banquet hall", "khruschfeast", rng.choice(kit.RICH_WALLPAPERS), rooms.F_PARQUET, 0, 0, WING_L, WING_D,
           (200, 120, 100), grime_floor=kit.GRIME_FLOOR_LIGHT)
    eaten = rng.randrange(3, SEATED - 3)
    p.furniture(K.LAID_TABLE["end"], "N", west - 1, MIDDLE)
    p.furniture(K.LAID_TABLE["end"], "S", west + SEATED, MIDDLE)
    for k in range(SEATED):
        x = west + k
        what = "eaten" if k == eaten else "candle" if k % 4 == 2 else rng.choice(("bowl", "bottle", "bowl"))
        p.furniture(K.LAID_TABLE[what], "N", x, MIDDLE)
        p.furniture(K.FANCY_CHAIR, "N", x, MIDDLE - 1)
        p.furniture(K.FANCY_CHAIR, "S", x, MIDDLE + 1 + (k == eaten))       # he pushed his chair back
    p.furniture(rng.choice(K.DUMMIES), "E", west - 3, MIDDLE)               # at the head of the table
    for x in (6, 13, 20, 27, 34, 41):
        p.furniture(kit.SIDEBOARD, "N", x, 0)
    for x in (10, 17, 24, 31, 38):
        p.furniture(rng.choice(K.PICTURES), "N", x, 0)
    for side, x in (("W", 0), ("E", WING_L - 1)):
        p.furniture(kit.EMERGENCY_LAMP, side, x, MIDDLE + 2)
        for y in (2, WING_D - 3):
            p.furniture(kit.PLANT, side, x, y)
    blind_front(o)


# ---------------------------------------------------------------------------------------
# Everything that was in the flats stands in the corridor, in order. The flats are bare
# ---------------------------------------------------------------------------------------
# What stands against each side of the corridor: (from, to) along it, and pieces that take turns. Doors are at
# 7k + 2 or 7k + 4
OUTSIDE = {
    "N": [(3, 11, [kit.WARDROBE]), (12, 16, [kit.FRIDGE]), (17, 25, [kit.SOFA]), (26, 30, [kit.TV]),
          (31, 39, [kit.SIDEBOARD]), (40, 44, [kit.STOVE]), (45, 47, [kit.WASHER])],
    "S": [(3, 11, [kit.CHAIR]), (12, 16, [kit.TOILET]), (17, 25, [kit.BOOKCASE]), (26, 30, [kit.BATH_SINK]),
          (31, 39, [kit.KITCHEN_TABLE]), (40, 44, [kit.ARMCHAIR]), (45, 49, [kit.LAMP, kit.PLANT])],
}


def moved(o):
    # Not a "hall": loot and hordes both go by that name, and hordes would only get stuck. And nobody locks an
    # empty flat, so its hall isn't a "khruschhall" (ProjectKhrusch_Locks.lua)
    corridor = kit.corridor_room(o.paint)
    corridor.internal = "hallway"
    o.wing(dict.fromkeys(FLATS, "bare"), corridor=corridor, names=[(at, "flat_hall", "khruschroom") for at in FLATS])
    for side, rows in OUTSIDE.items():
        y = FLAT_D if side == "N" else LOW
        for x, to, pieces in rows:
            k = 0
            while x < to:
                piece = pieces[k % len(pieces)]
                o.p.furniture(piece, side, x, y)
                x += piece.size(o.p.side(side))[1 if o.p.sw else 0]
                k += 1


# ---------------------------------------------------------------------------------------
# Bricked up: a corridor whose flats have no doors any more. Behind the bricks they are as people left them,
# and somebody has gone from one to the next through the walls
# ---------------------------------------------------------------------------------------
def bricked(o):
    p, rng = o.p, o.rng
    p.fill(kit.corridor_room(o.paint), 0, FLAT_D, WING_L, CORRIDOR)
    G.corridor_wall(p, o.level, o.seed, False)
    o.names(FLAT_D)
    for k in range(FLATS_PER_SIDE):
        p.furniture(kit.EMERGENCY_LAMP, "N", 7 * k + 3, FLAT_D)
        p.furniture(kit.EMERGENCY_LAMP, "S", 7 * k + 6, LOW)
    for x in G.SWITCHES:
        p.furniture(kit.LIGHT_SWITCH, "N", x, FLAT_D)
    stories = dict.fromkeys(FLATS, "normal")
    way_in = {side: rng.randrange(FLATS_PER_SIDE) for side in "NS"}
    for (side, i), flat_rooms in o.flat_rooms(stories).items():
        q = o.flat(side, i)
        G.flat(q, flat_rooms, random.Random(f"{o.seed}/{side}{i}"), "normal", entrance=False, ways=True)
        x, y = G.flat_door(i), FLAT_D if side == "N" else SOUTH     # the doorway, on a wall that we see
        if i == way_in[side]:
            hole(p, x, y, "N")
            p.furniture(RUBBLE, "N", x, FLAT_D if side == "N" else LOW)
        else:
            p.furniture(kit.RUINS["bricked up"], "N", x, y)
        if i:                                       # from the flat before it: through kitchens, or through halls
            row = G.kitchen_row(q)[0] if i % 2 else 4
            hole(p, FLAT_W * i, row if side == "N" else WING_D - 1 - row, "W")
    free = [x for x in (6, 20, 34) if o.wall(x, FLAT_D) and o.wall(x + 1, FLAT_D)]
    p.furniture(kit.SIGNS["scrawl bricks"], "N", rng.choice(free), FLAT_D)


RUBBLE = kit._f("rubble", **{side: [(0, 0, "floors_burnt_01_001")] for side in "WNES"})


def hole(p, x, y, side):
    """A hole that somebody has knocked through the north or west wall of a square."""
    p.door(x, y, side, **G.GONE)
    p.furniture(kit.RUINS["hole"], side, x, y)


# ---------------------------------------------------------------------------------------
# Dummies: ordinary flats, but the people in them come from a shop window
# ---------------------------------------------------------------------------------------
# Where they stand in a flat, and which way they look: (x, y, side). By the entrance, at the window, in front of
# the bookcase or the television, at the stove, before the bath. When nobody can see them, they turn to look at
# the player (ProjectKhrusch_Dummies.lua)
POSES = ((2, 4, "S"), (1, 1, "N"), (2, 3, "E"), (5, 1, "E"), (5, 2, "W"), (5, 4, "E"), (1, 3, "S"))
P_DUMMY = 0.38


def poses(rng):
    """Where the dummies of an ordinary flat stand: one, now and then two or three."""
    return rng.sample(POSES, rng.choices((1, 2, 3), (70, 20, 10))[0])


def guests(q, rng):
    """The dummies of an ordinary flat."""
    for x, y, look in poses(rng):
        q.furniture(rng.choice(K.DUMMIES), look, x, y)


def dummies(o):
    p, rng = o.p, o.rng
    o.wing(dict.fromkeys(FLATS, "normal"))
    for side, i in FLATS:
        q = o.flat(side, i)
        for x, y, look in [pose for pose in POSES if rng.random() < P_DUMMY] or [POSES[0]]:
            q.furniture(rng.choice(K.DUMMIES), look, x, y)
    for i in rng.sample(range(FLATS_PER_SIDE), 3):          # in the corridor, before somebody's door
        side = rng.choice("NS")
        p.furniture(rng.choice(K.DUMMIES), side, G.flat_door(i) + rng.choice((-1, 1)), FLAT_D if side == "N" else LOW)


# ---------------------------------------------------------------------------------------
# Plaster that grows, the stuff that dummies are made of. At the gates there is only a little of it at the foot of a wall.
# Towards one place on the floor it covers more and more, until the walls are gone under it, and hands, faces and whole
# figures come out
# ---------------------------------------------------------------------------------------
GROWS = 25                              # squares from its middle to where it ends
HALVES = {id(tile): f"window {half}" for half, tile in (("A", kit.WINDOW_WIDE["A"]), ("B", kit.WINDOW_WIDE["B"]),
                                                        ("C", kit.WINDOW))}


def plaster(o):
    p, f, rng = o.p, o.f, o.rng
    first = len(f.objects)
    o.wing(o.stories({"normal": 70, "abandoned": 30}))
    source = rng.randrange(16, WING_L - 16)
    openings = {(w.x, w.y, w.dir): "door" if w.kind == "door" else HALVES.get(id(w.tile)) for w in f.objects[first:]
                if w.kind in ("door", "window")}

    def much(x):                                # 1 in the middle, 0 at its edge
        return 1 - abs(x - source) / GROWS

    def there(x, y, side):
        """What is on this edge: "wall", an opening, or None"""
        if not (0 <= x < WING_L and 0 <= y < WING_D):
            return None
        return openings.get(p.edge(x, y, side)) or ("wall" if o.wall(x, y, side) else None)

    def line(side, spots, step):
        """The crust on the walls along a line: 1 patches, 2 halfway up, 3 all over."""
        walls = [there(x, y, side) for x, y in spots]
        slow, drift = 0.0, []
        for _ in spots:                         # it doesn't end at the same place everywhere
            slow = 0.8 * slow + rng.uniform(-0.045, 0.045)
            drift.append(slow)
        far = [max(0, abs(y - MIDDLE) - 2) * 0.02 for _, y in spots]
        level = [0 if wall is None else sum(much(x) + d - e > least for least in (0.05, 0.28, 0.5))
                 for (x, _), wall, d, e in zip(spots, walls, drift, far)]
        for k, ((x, y), wall, have) in enumerate(zip(spots, walls, level)):
            if not have:
                continue
            q = (x if side == "N" else y) % 4
            before, after = (level[k + d] if 0 <= k + d < len(spots) and walls[k + d] else 3 for d in (-1, 1))
            if wall != "wall":
                kinds = [wall] if have == 3 and min(before, after) == 3 else []
            elif have == 1:
                kinds = ["patches"] if rng.random() < 0.75 else []
            else:
                name = "low" if have == 2 else "high"
                kinds = [f"{name}, left end" if before < have else f"{name}, right end" if after < have else name]
                if have == 3 and kinds == ["high"] and rng.random() < 1.5 * much(x) - 0.75:
                    kinds = ["alive"]
                if have == 3 and min(before, after) < 3:                # the lower crust goes on under its end
                    kinds.insert(0, "low")
            if side == "W":                     # its left end, as one looks at it, is the southern one
                turn = {"left end": "right end", "right end": "left end"}
                kinds = [f"{a}, {turn[b]}" if b else a for a, _, b in (kind.partition(", ") for kind in kinds)]
            for kind in kinds:
                p.furniture(K.GROWTH[kind][q], side, x, y)
    for y in range(WING_D):
        reach = range(WING_L) if y == FLAT_D else range(max(0, source - 15), min(WING_L, source + 16))
        line("N", [(x, y) for x in reach], 1)   # farther away the flats are clean
    for x in range(max(1, source - 14), min(WING_L, source + 15)):
        for y0, y1 in ((0, FLAT_D), (SOUTH, WING_D)):
            line("W", [(x, y) for y in range(y0, y1)], 1)
    for y in range(WING_D):
        inside = FLAT_D <= y < SOUTH
        for x in range(WING_L):
            a = much(x) - (0 if inside else 0.2) + rng.uniform(-0.05, 0.05)
            if a > 0.16:
                kind, (gx, gy) = "thick" if a > 0.58 else "thin", p.sq(x, y)
                p.furniture(K.GROWTH_FLOOR[kind][3 * (gy % 3) + gx % 3], "N", x, y)
    for x in range(1, WING_L - 1):              # beside the way
        for y in (FLAT_D, LOW):
            doorway = there(x, y, "N") == "door" if y == FLAT_D else there(x, SOUTH, "N") == "door"
            if not doorway and rng.random() < 0.55 * much(x) - 0.22 and o.free(x, y):
                p.furniture(rng.choice(K.MOUNDS), "N", x, y)
    for side, i in sorted(FLATS, key=lambda at: abs(FLAT_W * at[1] + 3 - source))[:6]:
        q = o.flat(side, i)
        for x, y, look in poses(rng):
            if not any(it.ftiles.layer == "Furniture" for it, _ in f.pieces.get(q.sq(x, y), ())):
                q.furniture(rng.choice(K.DUMMIES), look, x, y)


# ---------------------------------------------------------------------------------------
# On the floor of an ordinary corridor: what somebody has drawn or painted there. It means that a strange floor isn't far
# ---------------------------------------------------------------------------------------
MARKS = ("hopscotch", "footprints", "arrow", "here", "letter")


def mark(f, x0, y0, vertical, kind, rng):
    p = Place(f, x0, y0, WING_L, WING_D, swap=vertical)
    bare = [x for x in range(10, WING_L - 10) if p.edge(x, FLAT_D, "N") not in f.openings]
    if kind == "hopscotch":                     # from gate to gate, where children would have stopped at ten
        for x in range(1, WING_L - 1):
            p.furniture(K.MARKS[f"box {WING_L - 1 - x if vertical else x}"], "N", x, MIDDLE)
    elif kind == "footprints":                  # somebody went up to a wall, and didn't come back
        to, east = rng.choice(bare), rng.random() < 0.5
        for x in range(0, to) if east else range(WING_L - 1, to, -1):
            p.furniture(K.MARKS["walk"], "E" if east else "W", x, MIDDLE)
        p.furniture(K.MARKS["walk"], "N", to, MIDDLE)
        p.furniture(K.MARKS["stand"], "N", to, FLAT_D)
    elif kind == "arrow":                       # to a bare wall
        p.furniture(K.MARKS["arrow"], "N", rng.choice(bare), MIDDLE)
    elif kind == "here":
        p.furniture(K.MARKS["here"], "N", rng.choice(bare), MIDDLE)
    else:                                       # that of a floor which the block doesn't have
        p.furniture(K.MARKS["letter"], "N", rng.choice((2, WING_L - 3)), MIDDLE)


# ---------------------------------------------------------------------------------------
# Overgrown: grass in the corridor, creepers on the walls, here and there a tree. It is dark in there, and
# nobody has watered them
# ---------------------------------------------------------------------------------------
def overgrown(o):
    p, rng = o.p, o.rng
    o.wing(o.stories({"poor": 30, "empty": 25, "abandoned": 45}), dirty=True)
    for x in range(WING_L):
        for y in range(FLAT_D, SOUTH):
            o.lay("grass" if rng.random() < 0.9 else "soil", x, y)
    creepers(o, FLAT_D, 0.62)
    for side, i in FLATS:
        q = o.flat(side, i)
        if rng.random() < 0.35:                     # up through the floor of the room
            spot = next(((x, y) for x, y in ((2, 2), (1, 2), (2, 3)) if not o.f.pieces.get(q.sq(x, y))), None)
            if spot:
                trunk, leaves = rng.choice(K.TREES)
                q.furniture(trunk, "N", *spot)
                q.furniture(leaves, "N", *spot)
    for x in rng.sample([x for x in range(2, WING_L - 2) if x % FLAT_W in (0, 6)], 5):
        y = rng.choice((FLAT_D, LOW))
        if o.free(x, y):
            tree(o, x, y)
    scatter(o, 0.55, 0, FLAT_D, WING_L, CORRIDOR)
    scatter(o, 0.22, 0, 0, WING_L, FLAT_D)
    scatter(o, 0.22, 0, SOUTH, WING_L, FLAT_D)
    for y in (0, SOUTH):
        creepers(o, y, 0.25)
    outside(o, lambda item, x, y, d: rng.random() < 0.55, K.CREEPERS)


def creepers(o, y, share):
    """On the wall north of row y: from one plant to the next they grow taller and lower again."""
    height = o.rng.randrange(8)
    for x in range(WING_L):
        height = max(-2, min(7, height + o.rng.choice((-2, -1, 1, 2))))
        if height >= 0 and o.rng.random() < share and o.wall(x, y):
            o.p.furniture(K.CREEPERS[height], "N", x, y)


def outside(o, where, items):
    """Something on the outer wall that one sees from the courtyard, beside the windows."""
    for x in range(WING_L):
        beyond = o.p.outside(x, WING_D - 1, "S")
        if beyond and o.p.edge(x, WING_D - 1, "S") not in o.f.openings and where(None, x, WING_D, "N"):
            o.f.furniture(o.rng.choice(items), o.p.side("N"), *beyond)


# ---------------------------------------------------------------------------------------
# Burnt out: black walls, ash, charred furniture, windows without glass, soot over them on the outside
# ---------------------------------------------------------------------------------------
CINDERS = [kit._f("cinders", **{side: [(0, 0, f"floors_burnt_01_{n:03d}")] for side in "WNES"}) for n in (1, 2)]


def burnt(o):
    p, rng, first = o.p, o.rng, len(o.f.objects)
    ash = kit.GROUND["ash"]
    p.fill(Room(f"Corridor {o.tag}", "hall", (80, 76, 72), kit.W_BURNT, ash), 0, FLAT_D, WING_L, CORRIDOR)
    for side, i in FLATS:
        R = {key: Room(f"Flat {o.tag}{side}{i + 1}: {label}", "derelict", colour, kit.W_BURNT, ash)
             for key, label, colour in (("living", "living room", (110, 90, 80)), ("kitchen", "kitchen", (120, 110, 80)),
                                        ("flat_hall", "hall", (110, 100, 80)), ("bath", "bathroom", (90, 105, 115)))}
        R["kitchen"].part_of, R["bath"].part_of = R["living"], R["flat_hall"]
        G.flat(o.flat(side, i), R, random.Random(f"{o.seed}/{side}{i}"), "burnt")
    for w in [w for w in o.f.objects[first:] if w.kind == "window"]:
        half = next(h for h, tile in kit.WINDOW_CHARRED.items() if tile is w.tile)
        o.f.furniture(kit.RUINS[f"soot {half}"], w.dir, w.x, w.y)
    for x in range(WING_L):
        for y in range(WING_D):
            if (y != MIDDLE and rng.random() < (0.16 if FLAT_D <= y < SOUTH else 0.24) and o.free(x, y)
                    and not any(o.p.edge(x, y, s) in o.f.openings for s in "NSWE")):
                p.furniture(rng.choice(CINDERS), "N", x, y)
    o.names(FLAT_D)
    for k in range(FLATS_PER_SIDE):                 # no light switch works, but there are the lamps
        p.furniture(kit.EMERGENCY_LAMP, "N", 7 * k + 3, FLAT_D)


# ---------------------------------------------------------------------------------------
# Never finished: at one end four flats without doors, then walls as high as the bricks lasted, then only the
# outer walls and what the builders left
# ---------------------------------------------------------------------------------------
LOW_BRICKS = dict(exterior=kit._e("exterior_walls", "bricks", West="construction_01_000", North="construction_01_001",
                                  NorthWest="construction_01_002", SouthEast="construction_01_003"),
                  interior=kit._e("interior_walls", "bricks", West="construction_01_000",
                                  North="construction_01_001", NorthWest="construction_01_002",
                                  SouthEast="construction_01_003"))
BUILT, BEGUN = 2, 2                             # flats on each side that have walls, and that have some bricks


def unfinished(o):
    p, rng = o.p, o.rng
    site = o.fill("Building site", "construction", kit.W_UTILITY, kit.F_UTILITY, 0, 0, WING_L, WING_D, (200, 180, 120))
    for side in "NS":
        for i in range(BUILT):
            R = {key: Room(f"Shell {o.tag}{side}{i + 1}: {key}", "construction", (180, 170, 130), kit.W_UTILITY,
                           kit.F_UTILITY) for key in ("living", "kitchen", "flat_hall", "bath")}
            for key in ("kitchen", "flat_hall", "bath"):
                R[key].part_of = R["living"]
            G.flat(o.flat(side, i), R, random.Random(f"{o.seed}/{side}{i}"), "shell")
        windows(p, side, modules=range(BUILT, FLATS_PER_SIDE))
    # Walls that end at the knee, or were never begun
    x0 = FLAT_W * BUILT
    for i in range(BUILT, BUILT + BEGUN):
        for side in "NS":
            front, line = (FLAT_D - 1, FLAT_D) if side == "N" else (SOUTH, SOUTH)
            for x in range(FLAT_W * i, FLAT_W * (i + 1)):
                if x != G.flat_door(i) and rng.random() < 1.15 - 0.45 * (i - BUILT):
                    P.edge_wall(p, x, line, "N", LOW_BRICKS)
            for y in range(6):
                if rng.random() < 0.85 - 0.3 * (i - BUILT):
                    P.edge_wall(p, FLAT_W * (i + 1), y if side == "N" else WING_D - 1 - y, "W", LOW_BRICKS)
    p.furniture(kit.EMERGENCY_LAMP, "N", 6, FLAT_D)
    for x in range(x0 + 6, WING_L, FLAT_W):
        p.furniture(kit.EMERGENCY_LAMP, "N", x, 0)
    p.furniture(kit.LIGHT_SWITCH, "N", 1, FLAT_D)
    p.furniture(kit.LIGHT_SWITCH, "N", 45, 0)
    # What the builders left: sand and a mixer, bricks, planks, and the corner where they had their tea
    fit = rooms.Fit(Place(p.f, *p.rect(28, 0, 21, WING_D)[:2], 21, WING_D, swap=p.sw), 21, WING_D,
                    [(20, MIDDLE, "E")], rng)
    fit.keep |= {(x, MIDDLE) for x in range(21)}
    fit.put(K.SAND_PILE, "N", 2, 2)
    fit.put(K.MIXER, "W", 5, 3)
    for x, y in ((7, 2), (8, 2), (7, 3), (3, 10), (4, 10)):
        fit.put(kit.PALLET_FULL, "N", x, y)
    for x, y in ((9, 3), (5, 11)):
        fit.put(kit.PALLET, "N", x, y)
    for x, y in ((11, 1), (12, 1), (11, 2), (16, 11), (17, 11)):
        fit.put(kit.CRATE, "N", x, y)
    fit.put(kit.OLD_BENCH, "N", 14, 3)
    fit.put(kit.TOOL_CABINET, "N", 17, 0, cover=True)
    fit.put(kit.BARREL, "N", 1, 5)
    fit.put(kit.BARREL, "N", 0, 5)
    fit.put(K.FLOODLIGHT, "N", 9, 5)
    fit.put(K.BARRIER, "N", 0, 9)
    fit.put(K.BARRIER, "N", 1, 9)
    fit.put(kit.FOLDING_TABLE, "N", 11, 11)
    for x, y, side in ((11, 10, "N"), (12, 10, "N"), (11, 12, "S")):
        fit.put(kit.OLD_CHAIR, side, x, y)
    fit.put(K.WOOD_STOVE, "S", 13, 13, cover=True)
    fit.put(kit.TALL_LOCKER, "S", 15, 14, cover=True)
    fit.put(kit.TALL_LOCKER, "S", 16, 14, cover=True)
    for x, y in ((x0 + 3, 2), (x0 + 9, 12), (x0 + 11, 3)):
        p.furniture(kit.PALLET_FULL, "N", x, y)
    for x, y in ((3, 2), (10, 12)):                 # left in the flats
        if o.free(x, y):
            p.furniture(rng.choice([kit.BOXES, kit.BARREL]), "N", x, y)
    p.furniture(K.LADDER, "N", 9, FLAT_D)
    return site


# ---------------------------------------------------------------------------------------
# People who hid here made a home of a whole floor: bunks, a kitchen for all, a garden in one flat and graves in
# another. It didn't last
# ---------------------------------------------------------------------------------------
def camp(o):
    p, rng = o.p, o.rng
    special = {("N", 1): (_store, "khruschcampfood"), ("N", 2): (_cookhouse, None),
               ("N", 4): (_sickbay, "khruschcampmedical"), ("S", 1): (_garden, "khruschcampgarden"),
               ("S", 4): (_graves, None), ("N", 6): (_workroom, "khruschcampwork"),
               ("S", 6): (_watchroom, "khruschcampwatch")}
    stories = {key: "bare" if key in special or key[1] in (0, 3, 5) else "normal" for key in FLATS}
    o.wing(stories, dirty=True, names=[(at, "living", name) for at, (_, name) in special.items() if name])
    for (side, i), story in stories.items():
        q, r = o.flat(side, i), random.Random(f"{o.seed}/{side}{i}/camp")
        if (side, i) in special:
            special[side, i][0](o, q, r)
        elif story == "bare":
            _bunks(o, q, r)
    # The corridor: sandbags behind the gates, tables where everybody ate, sleeping bags for those who came last
    for x, against in ((3, "W"), (45, "E")):
        for y in (FLAT_D, LOW):
            p.furniture(K.SANDBAGS, against, x, y)
    for x in (5, 43):
        p.furniture(K.BURN_BARREL, "N", x, LOW)
    for x in (17, 19, 21):
        p.furniture(K.BIG_TABLE, "N", x, FLAT_D)
        p.furniture(kit.BENCH_SEAT, "S", x, LOW)
    p.furniture(K.WOOD_STOVE, "N", 23, FLAT_D)
    for x in (31, 33, 35, 37):
        p.furniture(K.SLEEPING_BAGS[rng.randrange(4)], rng.choice("WE"), x, rng.choice((FLAT_D, LOW)))
    for x, y, item in ((7, FLAT_D, kit.CRATE), (8, FLAT_D, kit.CRATE), (13, LOW, K.WATER_BARREL), (14, LOW, K.WATER_BARREL),
                       (27, LOW, kit.BAGS), (28, LOW, kit.BAGS2), (41, FLAT_D, kit.BOXES)):
        p.furniture(item, "N", x, y)
    free = [x for x in (26, 35, 7) if o.wall(x, FLAT_D) and o.wall(x + 1, FLAT_D)]
    p.furniture(kit.SIGNS["scrawl checked"], "N", free[0], FLAT_D)


def _set(q, things):
    """Pieces at their places in a bare flat: (item, side, x, y). The room is 0-3 x 0-3, the kitchen 4-6 x 0-3,
    the hall 0-4 x 4-5."""
    for item, side, x, y in things:
        q.furniture(item, side, x, y)


def _bunks(o, q, r):
    _set(q, [(kit.MATTRESS, "N", x, y) for x, y in ((0, 0), (1, 0), (3, 0), (0, 2), (3, 2), (4, 0), (6, 0), (6, 2))])
    _set(q, [(kit.BOXES, "W", 0, 4), (kit.BAGS, "N", 3, 5), (kit.LITTER, "N", 5, 1)])


def _store(o, q, r):
    _set(q, [(kit.CRATE, "N", x, 0) for x in range(4)] + [(kit.CRATE, "N", 0, y) for y in (1, 2)]
         + [(kit.CRATE, "N", 6, y) for y in range(4)] + [(kit.BOXES, "N", 3, 2), (kit.BARREL, "N", 4, 0),
                                                         (kit.BARREL, "N", 5, 0)])


def _cookhouse(o, q, r):
    row = G.kitchen_row(q)
    _set(q, [(kit.STOVE, "E", 6, row[1]), (kit.COUNTER, "E", 6, row[2]), (kit.COUNTER, "E", 6, row[3]),
             (kit.COUNTER, "E", 6, row[0]), (kit.KITCHEN_SINK, "E", 6, row[2]), (kit.BARREL, "N", 4, 0),
             (kit.CRATE, "N", 0, 0), (kit.CRATE, "N", 0, 1), (kit.KITCHEN_TABLE, "N", 2, 1), (kit.KITCHEN_TABLE, "N", 3, 1),
             (kit.BAGS, "N", 3, 5), (kit.BAGS2, "N", 0, 5)])


def _sickbay(o, q, r):
    for x, y in ((0, 0), (2, 0), (0, 2)):
        q.furniture(kit.MATTRESS, "N", x, y)
    _set(q, [(kit.KITCHEN_TABLE, "N", 3, 3), (kit.CHAIR, "N", 3, 1), (kit.LITTER, "N", 1, 1), (kit.BOXES, "N", 6, 0),
             (kit.BOXES, "N", 6, 1), (kit.MATTRESS, "N", 4, 0), (kit.BAGS, "N", 0, 5)])


def _garden(o, q, r):
    """Earth carried up in buckets, by the windows."""
    for x in range(7):
        for y in range(4):
            if (x, y) not in ((1, 3), (4, 3)):
                o.f.paving[q.sq(x, y)] = kit.GROUND["soil"].tile("Floor")
    for x, y in ((0, 0), (2, 0), (0, 2), (2, 2), (4, 0), (6, 0), (6, 2)):
        q.furniture(K.PLANTBED if r.random() < 0.3 else r.choice(K.TUFTS[12:]), "N", x, y)
    _set(q, [(K.WATER_BARREL, "N", 0, 5), (kit.CRATE, "N", 4, 5)])


def _graves(o, q, r):
    """They couldn't take their dead downstairs."""
    for x in range(7):
        for y in range(4):
            o.f.paving[q.sq(x, y)] = kit.GROUND["soil"].tile("Floor")
    for x in (0, 2):
        q.furniture(K.GRAVE, "N", x, 1)
        q.furniture(K.CROSS, "N", x, 0)
    q.furniture(K.GRAVE, "N", 4, 1)
    q.furniture(K.CROSS, "N", 4, 0)
    q.furniture(K.OPEN_GRAVE, "N", 6, 1)


def _workroom(o, q, r):
    _set(q, [(kit.OLD_BENCH, "N", 2, 0), (kit.TOOL_CABINET, "W", 0, 0), (kit.CRATE, "N", 0, 2), (kit.CRATE, "N", 6, 0),
             (kit.CRATE, "N", 6, 1), (kit.BARREL, "N", 6, 3), (kit.BOXES, "N", 3, 3)])


def _watchroom(o, q, r):
    """By the gate: whoever had the watch slept here, with one eye open."""
    _set(q, [(kit.MATTRESS, "N", 0, 0), (kit.MATTRESS, "N", 1, 0), (kit.KITCHEN_TABLE, "N", 3, 0), (kit.CHAIR, "S", 3, 1),
             (K.CLOTHES_LOCKER, "W", 0, 2), (K.CLOTHES_LOCKER, "W", 0, 3), (kit.CRATE, "N", 6, 0), (kit.LITTER, "N", 5, 2)])


# ---------------------------------------------------------------------------------------
# All kinds. crowd: the zone in ProjectKhrusch_Crowds.lua with the clothes of the zombies there, None for
# everyday ones; start: what the start screen calls such a floor
# ---------------------------------------------------------------------------------------
# at: how far along the corridor a character starts who starts there
Kind = namedtuple("Kind", "draw start crowd at", defaults=(None, WING_L // 2))
KINDS = {
    "street": Kind(street, "Strange: street"),
    "yard": Kind(yard, "Strange: courtyard"),
    "kitchens": Kind(kitchens, "Strange: kitchens"),
    "open": Kind(open_doors, "Strange: open doors"),
    "curtains": Kind(curtains, "Strange: curtains"),
    "one room": Kind(one_room, "Strange: one room", at=10),
    "rats": Kind(rats, "Strange: rats", "KhruschRats", at=3),
    "feast": Kind(feast, "Strange: laid table", at=4),
    "moved": Kind(moved, "Strange: moved furniture"),
    "bricked": Kind(bricked, "Strange: bricked up"),
    "dummies": Kind(dummies, "Strange: dummies", "KhruschDummies"),
    "plaster": Kind(plaster, "Strange: plaster", "KhruschDummies"),
    "overgrown": Kind(overgrown, "Ruined: overgrown"),
    "burnt": Kind(burnt, "Ruined: burnt out"),
    "unfinished": Kind(unfinished, "Ruined: never finished", "KhruschBuilders"),
    "camp": Kind(camp, "Ruined: survivors", "KhruschCamp"),
}
RUINED = {kind for kind, spec in KINDS.items() if spec.start.startswith("Ruined")}


def lay_out(kind, f, level, x0, y0, vertical, seed, tag, code, paint):
    """Draw such a floor in the wing whose north-west square is (x0, y0). See Story."""
    KINDS[kind].draw(Story(f, level, x0, y0, vertical, seed, tag, code, paint))
