"""Rooms of the places that aren't flats: what each kind is called, its walls and floor, the vanilla room
name that gives it its loot, and its furniture.

A room is furnished in its own squares, always with a wall we see to the north (y 0) and another to the
west (x 0). Fit places pieces one after the other and refuses whatever doesn't fit: a taken square, the
way in, a wall that has no picture of the piece, a tall piece before a window, or a piece that would cut
off part of the room. So a layout below is a list of wishes, and works for rooms of any width."""
from functools import lru_cache

import kit
import kit_places as K
from check import solid
from khrusch_gen import OPPOSITE
from tbx import Room

W_TILES, W_GREY_TILES, W_KITCHEN, W_CONCRETE = kit.BATH_TILES[1], kit.W_LAUNDRY, kit.W_KITCHEN, kit.W_UTILITY
F_BOARDS = kit._e("floors", "light boards", Floor="floors_interior_tilesandwood_01_042")
F_PARQUET = kit._e("floors", "parquet", Floor="floors_interior_tilesandwood_01_049")
F_CHECKS = kit._e("floors", "pale green tiles", Floor="floors_interior_tilesandwood_01_021")
F_GREY = kit._e("floors", "grey linoleum", Floor="floors_interior_tilesandwood_01_028")
F_DARK = kit._e("floors", "dark grey linoleum", Floor="floors_interior_tilesandwood_01_029")
F_BROWN = kit._e("floors", "brown linoleum", Floor="floors_interior_tilesandwood_01_034")
F_CARPET = kit._e("floors", "red carpet", Floor="floors_interior_carpet_01_043")
F_WHITE = kit._e("floors", "white tiles", Floor="floors_interior_tilesandwood_01_054")

TALL = 125                      # px from the top of a tile: pieces that reach higher hide a window
KNEES = {"N": 1, "S": 0, "W": 0, "E": 1}    # which half of an office desk has no drawers, by where its back is


@lru_cache(maxsize=None)
def _tall(tile):
    from sheet import frame
    from pzdata import norm
    box = frame(norm(tile))[0].getbbox()
    return bool(box) and box[1] < TALL


def _size(item, side):
    """A piece's squares, west to east and north to south, with its back to a local side."""
    return item.size("W" if side in "WE" else "N")


class Fit:
    """One room being furnished. doors: [(x, y, side)], the first is the way in."""

    def __init__(self, p, w, h, doors, rng):
        self.p, self.w, self.h, self.doors, self.rng = p, w, h, doors, rng
        self.m = max(1, w // 7)             # how many flats wide it is
        self.blocked, self.taken, self.hung = set(), set(), set()
        self.keep = {(x, y) for x, y, _ in doors}
        self.door = doors[0][:2]

    def seen(self, side):
        return self.p.side(side) in "NW"

    def opening(self, x, y, side):
        return self.p.edge(x, y, side) in self.p.f.openings

    def connected(self, blocked):
        """Can one still walk from the door to every free square?"""
        todo, seen = [self.door], {self.door}
        while todo:
            x, y = todo.pop()
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= q[0] < self.w and 0 <= q[1] < self.h and q not in blocked and q not in seen:
                    seen.add(q)
                    todo.append(q)
        return len(seen) == self.w * self.h - len(blocked)

    def put(self, item, side, x, y, cover=False):
        """Stand a piece with its back to a side, its north-west square at (x, y). cover: it may stand
        before a window. -> did it fit?"""
        g = self.p.side(side)
        if g not in item.entries:
            return False
        fw, fh = _size(item, side)
        squares = [(x + i, y + j) for i in range(fw) for j in range(fh)]
        if any(not (0 <= a < self.w and 0 <= b < self.h) or (a, b) in self.taken or (a, b) in self.keep
               for a, b in squares):
            return False
        tiles = item.entries[g].values()
        if not cover and any(_tall(t) for t in tiles) and any(
                self.opening(a, b, s) for a, b in squares
                for s, at in (("N", b == 0), ("S", b == self.h - 1), ("W", a == 0), ("E", a == self.w - 1)) if at):
            return False
        if any(solid(t) for t in tiles):
            blocked = self.blocked | set(squares)
            if not self.connected(blocked):
                return False
            self.blocked = blocked
        self.taken |= set(squares)
        self.p.furniture(item, side, x, y)
        return True

    def partition(self, x, y, side, entry):
        """A thin wall on one side of a square. entry: exterior= and interior="""
        gx, gy, d = self.p.edge(x, y, side)
        self.p.f.wall(gx, gy, "W" if d == "N" else "N", 1, **entry)

    def lay(self, item, x, y, side="N"):
        """A rug, for other things to stand on, or a drape."""
        self.p.furniture(item, side, x, y)

    def on(self, item, side, x, y):
        """Put something on top of the piece at (x, y)."""
        if self.p.side(side) in item.entries and (x, y) in self.taken:
            self.p.furniture(item, side, x, y)

    def line(self, item, side, at=None, start=0, stop=None, gap=0, n=99, cover=False):
        """Pieces side by side along a wall, or along row or column `at`. -> their places"""
        along_x = side in "NS"
        fw, fh = _size(item, side)
        step, deep = (fw, fh) if along_x else (fh, fw)
        if at is None:
            at = {"N": 0, "W": 0, "S": self.h - deep, "E": self.w - deep}[side]
        k, out = start, []
        stop = (self.w if along_x else self.h) if stop is None else stop
        while k + step <= stop and len(out) < n:
            x, y = (k, at) if along_x else (at, k)
            if self.put(item, side, x, y, cover):
                out.append((x, y))
                k += step + gap
            else:
                k += 1
        return out

    def hang(self, item, side, n=1, start=0, gap=1):
        """Something on a wall, on the first free places."""
        if self.p.side(side) not in item.entries:
            return
        fw, fh = _size(item, side)
        long_, step = (self.w, fw) if side in "NS" else (self.h, fh)
        k = start
        while k + step <= long_ and n:
            squares = [{"N": (i, 0), "S": (i, self.h - 1), "W": (0, i), "E": (self.w - 1, i)}[side]
                       for i in range(k, k + step)]
            if any(self.opening(*q, side) or (q, side) in self.hung for q in squares):
                k += 1
                continue
            self.hung |= {(q, side) for q in squares}
            self.p.furniture(item, side, *squares[0])
            k, n = k + step + gap, n - 1

    def barre(self, side):
        """A rail for dancers under the mirrors, in stretches between the windows' squares and the door."""
        k, long_ = 0, self.w
        while k < long_:
            n = 0
            while k + n < long_ and n < 4 and (k + n, 0) not in self.keep:
                n += 1
            if n >= 2:
                self.p.furniture(K.BARRES[n], side, k, 0)
            k += max(n, 1)

    def seat(self, table, side, x, y, chair, chairs="NS"):
        """A table with chairs on the given sides of it, turned to it."""
        fw, fh = _size(table, side)
        if not self.put(table, side, x, y):
            return False
        for s in chairs:
            if s in "NS":
                for i in range(fw):
                    self.put(chair, s, x + i, y - 1 if s == "N" else y + fh)
            else:
                for j in range(fh):
                    self.put(chair, s, x - 1 if s == "W" else x + fw, y + j)
        return True

    def sit(self, side, x, y, before=None, beside=None):
        """The chair of the office desk at (x, y), where the desk has room for one's knees. before: what lies on
        the desk there; beside: what stands over the drawers."""
        k, (ax, ay) = KNEES[self.p.side(side)], {"N": (0, 1), "S": (0, -1), "W": (1, 0), "E": (-1, 0)}[side]
        halves = [(x + n, y) if side in "NS" else (x, y + n) for n in (0, 1)]
        self.put(K.OFFICE_CHAIR, OPPOSITE[side], halves[k][0] + ax, halves[k][1] + ay)
        for item, half in ((before, halves[k]), (beside, halves[1 - k])):
            if item:
                self.on(item, side, *half)

    def some(self, items, n):
        """A few odd pieces wherever they fit, by the walls first."""
        spots = [(x, y) for x in range(self.w) for y in range(self.h)
                 if x in (0, self.w - 1) or y in (0, self.h - 1)]
        self.rng.shuffle(spots)
        for x, y in spots:
            if n <= 0:
                return
            if self.put(self.rng.choice(items), self.rng.choice("WN"), x, y):
                n -= 1


# ---------------------------------------------------------------------------------------
# Everywhere
# ---------------------------------------------------------------------------------------
def storeroom(r):
    r.line(kit.METAL_SHELF, "N", cover=True)
    for y in range(2, r.h - 1, 2):
        r.line(kit.METAL_SHELF, "N", at=y, start=1, gap=1)
    r.some([kit.BOXES, kit.CRATE], 2 + r.w // 7)


def _desks(r, side, on=(), at=None, start=1, gap=1, n=99):
    """Office desks side by side with a chair at each, and things on them in turns."""
    for k, (x, y) in enumerate(r.line(K.OFFICE_DESK, side, at=at, start=start, gap=gap, n=n)):
        item = on[k % len(on)] if on else None
        r.sit(side, x, y, **{"before" if item is K.TYPEWRITER else "beside": item})


def _across(r):
    """For a counter between those who come in and those who work: the side of the room across from the door, and the
    counter's row. Its front looks at the door."""
    return ("N", 2) if r.door[1] else ("S", r.h - 3)


def _waiting_side(r, table=True):
    """The other half of such a room: seats beside the door, a table to write at, a notice board."""
    far, y = _across(r)
    row = y + 2 if far == "N" else y - 2
    if table:
        for x in range(r.door[0] + 3, r.w - 2, 9):
            r.seat(K.BIG_TABLE, "N", x, row, K.CHAIR_PLAIN)
    r.line(K.WAITING_SEATS, OPPOSITE[far], gap=1, n=r.m)
    r.hang(K.PINBOARD, "W", start=row - 1)
    r.some([kit.PLANT], 1)


def office(r):
    things = r.rng.sample([K.PHONE_BLACK, K.LIBRARY_LAMP, K.TYPEWRITER, None], 4)
    r.line(K.FILES, "W", n=2)
    _desks(r, "N", things, gap=2)
    r.line(kit.BOOKCASE, "E", n=2)
    if r.w > 7:
        _desks(r, "S", things[::-1], gap=2)
    else:
        r.line(K.WAITING_SEATS, "S", start=3, n=1)
    r.put(kit.PLANT, "W", 0, r.h - 1)
    r.hang(K.CLOCK, "W")


def archive(r):
    r.line(K.FILES, "N")
    r.line(K.FILES, "W", start=1)
    for y in range(2, r.h - 1, 2):
        r.line(kit.METAL_SHELF, "N", at=y, start=2, gap=1)


def washroom(r):
    """Stalls along the wall across from the door, five to a module, and basins on the west wall."""
    if r.w < 7:                                 # those of the prison have no room for stalls
        r.line(kit.TOILET, "N", gap=1)
        r.line(kit.BATH_SINK, "W", start=2, gap=1)
        r.hang(K.SOAP, "W")
        return
    back, y = ("S", r.h - 1) if r.door[1] == 0 else ("N", 0)
    front = y - 1 if y else 1                   # where one stands
    for m in range(r.m):
        for x in range(7 * m + 2, 7 * m + 7):
            r.put(kit.TOILET, back, x, y, cover=True)
            for at in (y, front):
                r.partition(x, at, "W", K.STALL_WALLS)
                if x % 7 == 6 and x < r.w - 1:
                    r.partition(x + 1, at, "W", K.STALL_WALLS)
            r.partition(x, front, OPPOSITE[back], K.STALL_WALLS)
            r.p.door(x, front, OPPOSITE[back], tile=K.STALL_DOOR, frame=K.STALL_FRAME)
    r.line(kit.BATH_SINK, "W", start=1 - (y == 0), stop=r.h - 1, gap=1)
    r.hang(K.SOAP, "W")


def staffroom(r):
    """A table and something to eat. A big one also has a corner to sit in before the television."""
    r.seat(K.BIG_TABLE, "N", 2, 2, K.CHAIR_PLAIN)
    r.line(kit.FRIDGE, "N", n=1, cover=True)        # in line with the counters, or they would be in the way of its door
    r.line(kit.COUNTER, "N", start=1, n=2)
    if r.w > 7:
        r.seat(K.BIG_TABLE, "N", 6, 2, K.CHAIR_PLAIN)
        r.lay(K.PERSIAN_RUGS[r.rng.randrange(len(K.PERSIAN_RUGS))], r.w - 4, 2)
        r.put(kit.COFFEE_TABLE, "N", r.w - 4, 3)
        r.line(kit.TV, "N", start=r.w - 4, n=1)
        r.line(kit.SOFA, "S", start=r.w - 5, n=1, cover=True)
        r.line(kit.ARMCHAIR, "E", start=2, n=1)
        r.line(kit.PLANT, "S", start=5, n=1)
        r.hang(K.COAT_HOOKS, "N", n=2, gap=0)
    r.line(kit.SOFA, "E", n=1)
    r.line(kit.TALL_LOCKER, "E", n=2, cover=True)
    r.hang(K.CLOCK, "W")


def cloakroom(r):
    for y in range(1, r.h - 1, 2):
        r.line(K.CLOTHES_RAIL, "N", at=y, start=1, gap=1)
    r.hang(K.COAT_HOOKS, "N", n=4, gap=0)
    r.line(K.SHOP_COUNTER, "E", n=2)


def cleaner(r):
    r.line(kit.METAL_SHELF, "N", n=1, cover=True)
    r.line(kit.TALL_LOCKER, "W", n=2)
    r.put(kit.SINK_BIG, "E", r.w - 1, 1)
    r.some([kit.BOXES], 1)


def cloak_children(r):
    """A narrow locker for each child, benches to change shoes on."""
    r.line(K.YELLOW_LOCKER, "N", cover=True)
    r.line(K.YELLOW_LOCKER, "W", start=1, cover=True)
    for y in (2, 4) if r.door[1] == 0 else (2, 3):
        r.line(kit.BENCH_SEAT, "N", at=y, start=2, gap=1)


def dining(r):
    """Tables with chairs. A big hall also has the counter where one takes the food and pays at its end."""
    first = 1
    if r.w >= 21:
        r.line(K.FRIDGE_STEEL, "W", start=1, n=1, cover=True)
        r.line(K.STEEL_COUNTER, "W", start=2, n=3)
        top = 0 if r.door[1] else 1
        r.line(K.SERVING_LINE, "W", at=2, start=top, n=1)
        for x, y in r.line(K.STEEL_COUNTER, "W", at=2, start=top + 3, n=1):
            r.on(K.REGISTER, "W", x, y)
        first = 5
    for y in range(1, r.h - 1, 3):
        for x in range(first, r.w - 2, 4):
            r.seat(K.RED_TABLE, "N", x, y, K.CAFE_CHAIR)
    r.some([kit.PLANT], 1)


def kitchen_big(r):
    n = max(1, r.w // 7)
    r.line(K.RANGE, "N", n=n, cover=True)
    r.line(kit.STOVE, "N", n=n)
    r.line(kit.SINK_BIG, "N", n=n)
    r.line(K.FRIDGE_STEEL, "W", start=1, n=2)
    for x in range(1, r.w - 3, 4):
        r.line(K.STEEL_COUNTER, "N", at=2, start=x, stop=x + 3)
    r.line(kit.METAL_SHELF, "E", n=1, cover=True)


def coldstore(r):
    r.line(K.FRIDGE_STEEL, "N", gap=0, cover=True)
    r.line(K.FRIDGE_STEEL, "W", start=1)
    r.line(kit.METAL_SHELF, "N", at=3, start=1, gap=1)


def lobby(r):
    """The way in from a courtyard: grates, benches, a notice board."""
    r.line(K.PARK_BENCH, "W", start=1, n=1)
    r.line(K.PARK_BENCH, "E", start=1, n=1)
    r.hang(K.PINBOARD, "W", start=1)
    r.hang(K.CLOCK, "W")
    r.some([kit.PLANT], 1)


# ---------------------------------------------------------------------------------------
# Shops: goods on shelves along the walls, a counter with the till, or free-standing shelves
# ---------------------------------------------------------------------------------------
def _till(r, item=K.SHOP_COUNTER, n=3):
    """A short counter by the door with the till on it, on the side of the room where it fits."""
    dx, dy = r.door
    y = r.h - 2 if dy else 1
    for start in (dx + 2, max(0, dx - n - 1)):
        spots = r.line(item, "N", at=y, start=start, stop=min(r.w, start + n), n=n)
        if spots:
            r.on(K.REGISTER, "N", *spots[0])
            return


def _shelves(r, *items):
    """Pieces in turns along the walls, whichever have a picture for them."""
    for side in "NWE":
        for item in items:
            r.line(item, side, n=2 if len(items) > 1 else 99, cover=True)
    for side in "NWE":
        r.line(items[0], side, cover=True)


def grocery(r):
    r.line(K.FRIDGE_OPEN, "W", start=1 if r.door[1] == 0 else 0, n=1)
    r.line(K.SHOP_SHELF, "N", cover=True)
    _till(r)
    for y in range(2, r.h - 1, 2):
        r.line(K.GONDOLA, "N", at=y, start=2, gap=1)
    r.line(K.FRIDGE_GLASS, "E", n=2, cover=True)


def bakery(r):
    r.line(K.SHOP_SHELF, "N", n=2 * r.m, cover=True)
    r.line(K.BREAD_CASE, "N", at=2, start=1, n=2 * r.m)
    _till(r, n=2)
    r.line(K.SHOP_SHELF, "E", n=1, cover=True)


def butcher(r):
    r.line(K.FRIDGE_STEEL, "N", n=2 * r.m, cover=True)
    r.line(K.STEEL_COUNTER, "N", n=3 * r.m)
    r.line(K.MEAT_CASE, "N", at=2, start=1, n=r.m, gap=1)
    _till(r, K.STEEL_COUNTER, n=2)


def produce(r):
    r.line(K.PRODUCE_STAND, "N")
    r.line(K.PRODUCE_BIN, "N", at=2, start=1, gap=1)
    r.line(K.PRODUCE_BIN, "W", start=1, gap=1)
    _till(r, n=1)


def clothes(r):
    r.line(K.CLOTHES_CLOSET, "N", n=1, cover=True)
    r.line(K.CLOTHES_SHELF, "N", cover=True)
    for y in range(2, r.h - 1, 2):
        r.line(K.CLOTHES_RAIL, "N", at=y, start=1, gap=1)
    _till(r, n=2)
    r.some([K.CLOTHES_STAND], 1)


def shoes(r):
    r.line(K.SHOE_SHELF, "N", cover=True)
    r.line(K.SHOE_SHELF, "W", start=1)
    r.line(K.PUBLIC_BENCH, "N", at=2, start=2, n=r.m, gap=4)
    _till(r, n=2)


def shelves_shop(r):
    """Household goods, tools, toys, books: shelves all round and a counter."""
    _shelves(r, K.SHOP_SHELF)
    if r.w > 7:
        r.line(K.GONDOLA, "N", at=2, start=2, gap=1)
    else:
        r.line(K.SHOP_SHELF, "N", at=2, start=2, n=1)
    _till(r, n=2)


def glass_shop(r):
    """Radios, watches, medicines, tobacco: a glass counter before the shelves."""
    r.line(K.SHOP_SHELF, "N", cover=True)
    spots = r.line(K.DISPLAY, "N", at=2, start=0, stop=r.w - 1)
    if spots:
        r.on(K.REGISTER, "N", *spots[-1])
    r.line(K.SHOP_SHELF, "E", start=3, n=1, cover=True)


def cafe(r):
    r.line(K.BAR_SHELF, "N", n=1, cover=True)
    spots = r.line(K.BREAD_CASE, "N", at=2, start=0, n=1) + r.line(K.SHOP_COUNTER, "N", at=2, start=2, n=1)
    if spots:
        r.on(K.REGISTER, "N", *spots[-1])
    for x in range(4 if r.w > 7 else 5, r.w - 1, 3):
        for y in (1, r.h - 2):
            r.seat(K.ROUND_TABLE, "W", x, y, K.CAFE_CHAIR, "WE")


def flowers(r):
    r.line(kit.PLANT, "N")
    r.line(K.PRODUCE_STAND, "W", start=1, gap=1)
    r.line(K.SHOP_COUNTER, "N", at=2, start=2, n=2)
    r.some([kit.PLANT], 3)


def secondhand(r):
    for _ in range(r.m):
        r.line(kit.WARDROBE, "N", n=1, cover=True)
        r.line(kit.BOOKCASE, "N", n=1, cover=True)
        r.line(kit.TV, "N", n=1)
    r.line(kit.DRESSER, "W", start=1, n=1)
    r.line(kit.ARMCHAIR, "E", n=1)
    r.line(K.DISPLAY, "N", at=2, start=2, n=2 * r.m)
    r.some([kit.BOXES, kit.CHAIR, kit.SHELF_LOW], 2 * r.m)


def furniture_shop(r):
    for item in (kit.WARDROBE, kit.SOFA, kit.SIDEBOARD, kit.DRESSER, kit.BOOKCASE) * r.m:
        r.line(item, "N", n=1, cover=True)
    r.line(kit.ARMCHAIR, "W", start=1, n=1)
    for x in range(3, r.w - 2, 6):
        r.seat(kit.KITCHEN_TABLE, "W", x, 2, kit.CHAIR, "WE")
    r.line(kit.BED_SINGLE, "E", n=1)
    _till(r, n=1)


# ---------------------------------------------------------------------------------------
# Workshops of the "house of everyday life"
# ---------------------------------------------------------------------------------------
def barber(r):
    """Chairs before the mirrors; along the other wall hair dryers with a seat under each."""
    r.hang(K.WALL_MIRROR, "W", n=2)
    r.hang(K.WALL_MIRROR, "N", n=1 + r.m)
    r.line(K.BARBER_CHAIR, "S" if r.door[1] == 0 else "N", at=1, gap=1)
    r.line(kit.COUNTER, "N", gap=1)
    r.put(kit.BATH_SINK, "W", 0, 3)
    for x, y in r.line(K.HAIR_DRYER, "S", start=4 if r.w > 7 else 3, stop=r.w - 2, gap=1):
        r.put(kit.CHAIR, "S", x, y - 1)
    r.line(K.WAITING_SEATS, "E", n=r.m, gap=1)
    r.some([kit.PLANT], r.m - 1)


def tailor(r):
    """Sewing machines, a table to cut on, an ironing board, and what somebody meant to fetch."""
    for x in range(1, r.w - 5, 2):
        r.seat(K.SEWING_MACHINE, "N", x, 1, K.CHAIR_PLAIN, "S")
    r.seat(kit.FOLDING_TABLE, "N", r.w - 5, 1, K.CHAIR_PLAIN, "S")
    r.put(K.IRONING_BOARD, "N", r.w - 2, 1)
    r.line(K.CLOTHES_RAIL, "N", at=r.h - 2 if r.door[1] else 3, start=1, gap=1)
    r.line(K.SHOP_SHELF, "W", start=1, n=1)
    r.hang(K.WALL_MIRROR, "W")


def cobbler(r):
    r.line(kit.OLD_BENCH, "N", n=1)
    r.line(K.SHOE_SHELF, "N", cover=True)
    r.line(K.SHOP_COUNTER, "N", at=2, start=1, n=3)
    r.line(kit.TOOL_CABINET, "W", start=1, n=1)


def repair(r):
    """Televisions, radios, watches, waiting for a part since the spring."""
    r.line(kit.WORKBENCH, "N", n=1 + r.w // 14)
    r.line(kit.METAL_SHELF, "N", cover=True)
    for x, y in r.line(kit.STEEL_BENCH, "N", at=2, start=1, gap=1):
        r.on(kit.TV, "N", x, y)
    r.line(kit.TV, "W", start=1, gap=1, n=2)


def photo(r):
    r.put(K.SCREEN_WALL, "N", 1, 1)
    r.put(kit.CHAIR, "N", 2, 2)
    r.line(kit.DRESSER, "E", n=1)
    r.hang(K.WALL_MIRROR, "W")
    r.line(K.SHOP_COUNTER, "N", at=r.h - 2 if r.door[1] else 3, start=4, n=2)
    r.line(kit.TALL_LOCKER, "W", start=2, n=1)


# ---------------------------------------------------------------------------------------
# Hospital
# ---------------------------------------------------------------------------------------
def reception(r):
    r.line(K.RECEPTION, "N", at=1, start=1, n=1 + r.w // 14)
    r.line(K.FILES_CREAM, "N")
    for y in (3, 4):
        r.line(K.WAITING_SEATS, "N", at=y, start=6 if r.w > 7 else 4, gap=1)
    r.line(K.WAITING_SEATS, "E", n=1)


def waiting(r):
    r.line(K.WAITING_SEATS, "N", gap=1)
    r.line(K.WAITING_SEATS, "S", gap=1)
    r.some([kit.PLANT], 2)


def _couches(r, n=99, start=0):
    """Examination couches with a curtain between every two."""
    spots = r.line(K.COUCH, "N", start=start, gap=2, n=n)
    for x, y in spots[:-1]:
        for j in (0, 1):
            r.put(K.BED_CURTAIN, "W", x + 1, y + j, cover=True)


def emergency(r):
    _couches(r)
    r.line(K.WAITING_SEATS, "S", n=r.m, start=4)
    r.line(K.STRETCHER, "S", start=9 if r.w > 7 else 4, gap=2)
    r.line(K.INSTRUMENTS, "W", start=2, n=1, cover=True)
    r.line(K.DRIP, "N", n=r.m)
    r.line(K.TROLLEY, "E", n=2, gap=1)
    r.hang(K.FIRST_AID, "W")


def doctor(r):
    """A desk, a chair for the patient, a couch behind a curtain."""
    _desks(r, "N", (r.rng.choice([K.PHONE_BLACK, K.LIBRARY_LAMP]),), n=1)
    r.line(K.INSTRUMENTS, "N", n=1, cover=True)
    for x, y in r.line(K.COUCH, "S", start=4, n=1):
        for j in (0, 1):
            r.put(K.BED_CURTAIN, "W", x - 1, y + j, cover=True)
    r.line(K.CHAIR_PLAIN, "E", start=1, n=1)
    r.line(K.SCALE, "W", start=2, n=1)
    r.hang(r.rng.choice([K.EYE_CHART, K.ANATOMY]), "W")


def treatment(r):
    _couches(r, 2, start=1 if r.door[1] else 0)
    r.line(K.INSTRUMENTS, "N", n=2, cover=True)
    r.line(K.TROLLEY, "W", start=2, n=1)
    r.line(kit.BATH_SINK, "E", n=1)
    r.hang(K.FIRST_AID, "W")


def dentist(r):
    r.line(K.DENTIST_CHAIR, "N", start=1, gap=2)
    r.line(K.DENTIST_UNIT, "N", gap=1, n=2)
    r.line(K.INSTRUMENTS, "W", start=2, n=1, cover=True)
    r.line(kit.BATH_SINK, "E", n=1)


def xray(r):
    """The machine; a desk behind a screen; on the walls what it has seen."""
    side = "N" if r.p.sw else "W"               # turned the other way, vanilla's pictures of it don't stop anybody
    r.put(K.XRAY_MACHINE, side, 2, 1)
    r.line(K.COUCH, "N", start=5, n=r.m)
    r.put(K.SCREEN_WALL, "N", r.w - 3, 3)
    for x, y in r.line(K.OFFICE_DESK, "N", start=r.w - 3, n=1):
        r.sit("N", x, y, beside=K.LIBRARY_LAMP)
    r.line(K.WAITING_SEATS, "S", start=5, gap=1, n=r.m)
    r.hang(K.LIGHT_BOX, "W")
    for k, picture in enumerate(K.XRAYS):
        r.hang(picture, "WN"[k % 2], start=2)
    r.line(K.FILES, "E", n=1)


def laboratory(r):
    for y in (0, 3):
        for x, yy in r.line(kit.STEEL_BENCH, "N", at=y, start=1, gap=1):
            r.on(K.MICROSCOPE, "N", x, yy)
            r.put(K.BAR_STOOL, "S", x + 1, yy + 1)
    r.line(K.INSTRUMENTS, "W", start=1, n=1, cover=True)
    r.line(K.FRIDGE_STEEL, "E", n=1, cover=True)


def ward(r):
    for side in "NS":
        for x, y in r.line(K.WARD_BED, side, start=1, gap=1):
            r.put(K.BEDSIDE, side, x - 1, y if side == "N" else y + 1)
    r.line(K.DRIP, "W", start=2, n=1)
    r.line(K.BEDSIDE, "E", start=2, n=1)


def nurses(r):
    r.line(K.RECEPTION, "N", at=2, start=1, n=1)
    r.put(K.OFFICE_CHAIR, "N", 2, 1)
    r.line(K.INSTRUMENTS, "N", n=2, cover=True)
    r.line(K.FILES_CREAM, "W", n=1)
    r.line(kit.TALL_LOCKER, "E", n=2, cover=True)


def surgery(r):
    for x in range(3, r.w - 2, 7):
        if r.put(K.SURGERY_TABLE, "N", x, 2):
            r.lay(K.SURGERY_LAMP, x, 1)
        r.put(K.TROLLEY, "W", x - 1, 2)
        r.put(K.DRIP, "E", x + 1, 2)
    r.line(K.INSTRUMENTS, "N", cover=True, n=2 + r.w // 7)
    r.line(K.STEEL_COUNTER, "E", n=2)
    r.line(kit.SINK_BIG, "W", n=1)
    r.hang(K.LIGHT_BOX, "W")


def scrub(r):
    r.line(kit.SINK_BIG, "N", gap=1)
    r.line(K.WHITE_CABINET, "W", start=1, n=2, cover=True)
    r.line(kit.BENCH_SEAT, "N", at=3, start=2, n=1)


def morgue(r):
    r.hang(K.MORGUE_DRAWERS, "W", n=4, gap=0)
    r.hang(K.MORGUE_DRAWERS, "N", n=6, gap=0)
    r.line(K.AUTOPSY_TABLE, "N", at=2, start=3, gap=3)
    r.line(K.STRETCHER, "E", start=1, gap=1, n=2)
    r.line(K.STEEL_COUNTER, "S", n=2)


def medstore(r):
    r.line(K.WHITE_CABINET, "N", cover=True)
    r.line(K.INSTRUMENTS, "W", start=1, n=1, cover=True)
    r.line(kit.METAL_SHELF, "N", at=2, start=2, gap=1)
    r.line(kit.METAL_SHELF, "N", at=4, start=2, gap=1)
    r.line(K.FRIDGE_STEEL, "E", n=1, cover=True)


# ---------------------------------------------------------------------------------------
# School and kindergarten
# ---------------------------------------------------------------------------------------
def _board(r):
    r.hang(kit.CHALKBOARD, "W", start=1)


def classroom(r, desk=K.SCHOOL_DESK, chair=K.CAFE_CHAIR):
    """Rows of desks towards the board on the west wall, the teacher's desk before it."""
    _board(r)
    r.put(K.OFFICE_DESK, "W", 1, 2)
    r.put(K.CHAIR_PLAIN, "W", 0, 2)
    for x in range(4, r.w - 1, 2):
        for y in ((0, 2, 4) if r.door[1] else (1, 3, 5)):
            if r.put(desk, "E", x, y):
                r.put(chair, "E", x + 1, y)
    r.line(kit.BOOKCASE, "E", n=2, cover=True)
    r.hang(K.CLOCK, "W")


def class_dark(r):
    classroom(r, K.SCHOOL_DESK_RED)


def chemistry(r):
    _board(r)
    r.put(kit.STEEL_BENCH, "W", 1, 1)
    for x in range(4, r.w - 2, 3):
        for y in (1, 3):
            if r.put(kit.STEEL_BENCH, "N", x, y):
                r.on(K.MICROSCOPE, "N", x, y)
                r.put(K.BAR_STOOL, "S", x, y + 1)
    r.line(K.INSTRUMENTS, "N", cover=True, n=2)
    r.line(kit.SINK_BIG, "E", n=1)


def workshop(r):
    """Woodwork: benches with vices, tool cabinets."""
    for y in (1, 3):
        r.line(kit.VICE_BENCH, "N", at=y, start=2, gap=2)
    r.line(kit.WORKBENCH, "N", n=1)
    r.line(kit.TOOL_CABINET, "W", gap=1, n=2)
    r.line(kit.BANDSAW, "E", n=1)
    r.line(kit.DRILL, "E", n=1)
    _board(r)


def kids_music(r):
    """A piano, small chairs in rows before it, a carpet with a table to draw at, low shelves, what they drew."""
    r.line(K.PIANO, "W", start=1, n=1)
    r.put(K.PIANO_BENCH, "W", 1, 1)
    for x in (3, 5):
        r.line(K.KID_CHAIR, "E", at=x, start=1, stop=r.h - 1)
    r.lay(K.PERSIAN_RUGS[r.rng.randrange(len(K.PERSIAN_RUGS))], 9, 2)
    r.seat(K.KID_TABLE, "N", 9, 2, K.KID_CHAIR, "NSWE")
    r.line(K.WIDE_SHELF, "N", start=8, n=2, gap=1)
    r.line(kit.BOOKCASE, "E", n=2, cover=True)
    r.line(kit.PLANT, "S", gap=6, n=2)
    r.hang(K.KID_DRAWINGS, "N", n=2)
    r.hang(K.CLOCK, "W")


def music(r):
    """A piano and chairs before it. In a big room also a drum set, and a corner with books, a carpet and a table to
    draw at."""
    big = r.w > 7
    r.line(K.PIANO, "W", start=1, n=1)
    r.put(K.PIANO_BENCH, "W", 1, 1)
    for x in (3, 5) if big else (4, 6):
        r.line(K.CAFE_CHAIR, "E", at=x, start=1 if big else 0, stop=r.h - 1 if big else None, gap=0)
    if not big:
        r.line(K.WIDE_SHELF, "N", n=1)
        r.line(kit.BOOKCASE, "E", n=1, cover=True)
        return
    r.put(K.DRUM_STOOL, "N", 7, 0)
    for item, x, y in ((K.SNARE_DRUM, 6, 0), (K.TOM_DRUM, 8, 0), (K.KICK_DRUM, 7, 1), (K.AMPLIFIER, 5, 0),
                       (K.MICROPHONE, 6, 2)):
        r.put(item, "N", x, y)
    r.lay(K.PERSIAN_RUGS[r.rng.randrange(len(K.PERSIAN_RUGS))], 10, 2)
    r.seat(K.WHITE_TABLE, "N", 10, 2, K.CAFE_CHAIR)
    r.line(kit.BOOKCASE, "E", n=3, cover=True)
    r.line(K.WIDE_SHELF, "N", start=9, n=1)
    r.put(kit.SOFA, "S", 8, r.h - 1)
    r.line(kit.PLANT, "S", start=10, n=1)
    r.hang(K.KID_DRAWINGS, "N", start=8)
    r.hang(K.CLOCK, "W")


def art(r):
    for x in range(2, r.w - 2, 3):
        r.seat(K.WHITE_TABLE, "N", x, 2, K.CAFE_CHAIR)
    r.line(K.WIDE_SHELF, "W", start=1, n=1)
    r.line(kit.SINK_BIG, "E", n=1)
    _board(r)


def library(r):
    """Stacks: bookcases along the walls and back to back in rows."""
    r.line(kit.BOOKCASE, "N", cover=True)
    r.line(kit.BOOKCASE, "W", start=1)
    for x in range(2, r.w - 1, 3):
        r.line(kit.BOOKCASE, "W", at=x, start=2, stop=r.h - 1)
    r.line(K.SHOP_COUNTER, "E", n=2)


def reading(r):
    for y in (1, 4):
        for x in range(1, r.w - 2, 4):
            if r.seat(K.BIG_TABLE, "N", x, y, K.CHAIR_PLAIN, "N" if y > 1 else "S"):
                r.on(K.LIBRARY_LAMP, "W", x, y)
    r.line(K.PALE_BOOKCASE, "W", cover=True)
    r.line(K.PALE_BOOKCASE, "E", cover=True)
    r.hang(K.CLOCK, "W")


def playroom(r):
    for x in range(2, r.w - 2, 4):
        r.seat(K.KID_TABLE, "N", x, 2, K.KID_CHAIR, "NSWE")
        r.lay(K.PERSIAN_RUGS[(x // 4) % len(K.PERSIAN_RUGS)], x, 4 if r.door[1] == 0 else 2)
    r.line(K.WIDE_SHELF, "N", gap=1, n=3)
    r.line(K.WIDE_SHELF, "W", start=1, n=1)
    r.line(kit.WARDROBE, "E", n=1, cover=True)
    r.hang(K.KID_DRAWINGS, "N")
    r.hang(K.CLOCK, "W")


def naproom(r):
    r.line(K.PLAIN_BED, "N", gap=1)
    r.line(K.PLAIN_BED, "S", gap=1)
    r.line(kit.DRESSER, "E", start=2, n=1)


# ---------------------------------------------------------------------------------------
# Police
# ---------------------------------------------------------------------------------------
def duty(r):
    r.line(K.RECEPTION, "N", at=3 if r.door[1] else 2, start=1, n=1 + r.w // 14)
    r.line(K.MONITORS, "N", n=1, cover=True)
    r.line(K.FILES, "N", n=3)
    r.put(K.OFFICE_CHAIR, "N", 2, 2 if r.door[1] else 1)
    r.line(K.OFFICE_DESK, "E", n=1)
    r.line(K.PARK_BENCH, "E", n=1)
    r.line(kit.TALL_LOCKER, "W", n=2, cover=True)


def interrogation(r):
    x = r.w // 2 + (1 if r.door[1] == 0 else 0)
    if r.seat(kit.KITCHEN_TABLE, "N", x, 2, K.METAL_CHAIR, "NS"):
        r.on(K.LIBRARY_LAMP, "N", x, 2)
    r.line(K.FILES, "W", n=1)


def lockers(r):
    r.line(K.CLOTHES_LOCKER, "N", cover=True)
    r.line(K.CLOTHES_LOCKER, "W", start=1, cover=True)
    for y in (2, 4):
        r.line(kit.BENCH_SEAT, "N", at=y, start=2, gap=1)
    r.line(K.CLOTHES_LOCKER, "E", n=3, cover=True)


def evidence(r):
    storeroom(r)
    r.line(K.FILES, "E", n=2)


def armoury(r):
    r.line(K.CLOTHES_LOCKER, "N", cover=True)
    r.line(K.CLOTHES_LOCKER, "W", start=1, cover=True)
    r.line(kit.METAL_SHELF, "N", at=3, start=2, gap=1)
    r.line(K.STEEL_TRUNK, "E", n=2, cover=True)


# ---------------------------------------------------------------------------------------
# Civil defense
# ---------------------------------------------------------------------------------------
def _stacks(r, item, side, at=None, start=0, stop=None, gap=0, n=99):
    """Army crates side by side, some with another one on top."""
    for x, y in r.line(item, side, at=at, start=start, stop=stop, gap=gap, n=n):
        if r.rng.random() < 0.45:
            r.on(K.ARMY_CRATE_UP, side, x, y)


def _poster(r, *names):
    """Posters, on whichever of the two walls we see has room."""
    for k, name in enumerate(names):
        r.hang(kit.POSTERS[f"poster {name}"], "NW"[k % 2], start=1)


def gasmasks(r):
    """Where they hand out gas masks: a counter across the room, lockers and crates behind it."""
    far, _ = _across(r)
    r.line(K.SHOP_COUNTER, far, at=3 if far == "N" else 2, start=0, stop=r.w - 1)
    r.line(K.ARMY_LOCKER, far, cover=True)
    _stacks(r, K.ARMY_CRATE, "E", n=2)
    _poster(r, "gas mask")


def suits(r):
    r.line(K.ARMY_LOCKER, "N", cover=True, n=3 * r.m)
    r.line(K.CLOTHES_LOCKER, "W", start=1, cover=True)
    for y in (2, 4):
        r.line(K.CLOTHES_RAIL, "N", at=y, start=2, gap=1)
    _stacks(r, K.ARMY_CRATE, "E", n=3)


def decon(r):
    """Showers that everybody passes who comes to the shelter from outside."""
    showers(r)


def command(r):
    """A long table under the plan of the block, telephones, files."""
    r.hang(kit.POSTERS["plan of the block"], "N", start=r.w // 2)
    r.hang(kit.POSTERS["plan of the block"], "W")
    for x in range(3, r.w - 4, 5):
        if r.seat(K.RED_TABLE, "N", x, 2, K.CHAIR_PLAIN) and r.seat(K.RED_TABLE, "N", x + 2, 2, K.CHAIR_PLAIN):
            r.on(K.PHONE_BLACK, "N", x + 3, 2)
    for x, y in r.line(K.OFFICE_DESK, "W", start=1, n=1):
        r.sit("W", x, y, beside=K.PHONE_RED)
    r.line(K.FILES, "E")
    r.line(K.FILES, "N", n=3)
    r.hang(K.CLOCK, "W")
    r.some([kit.PLANT], 1)


def sirens(r):
    """The desk that all the sirens of the district answer to."""
    for x, y in r.line(K.TERMINAL, "N", start=1, n=4):
        r.put(K.OFFICE_CHAIR, "S", x, y + 1)
    r.line(K.MONITORS, "W", start=1, n=2, cover=True)
    for x, y in r.line(K.OFFICE_DESK, "E", n=1):
        r.on(K.PHONE_RED, "E", x, y)
    r.line(K.FILES, "E", n=2)
    r.hang(K.CLOCK, "N")


def radioroom(r):
    for x, y in r.line(K.OFFICE_DESK, "N", start=0, gap=1):
        r.sit("N", x, y, K.HAM_RADIO)
    for x, y in r.line(K.OFFICE_DESK, "W", start=2, n=1):
        r.on(K.PHONE_BLACK, "W", x, y)
    r.line(kit.METAL_SHELF, "E", n=2, cover=True)
    r.hang(K.CLOCK, "W")


def cdclass(r):
    classroom(r, K.SCHOOL_DESK_RED)
    _poster(r, "gas mask", "shelter")


def dosimetry(r):
    laboratory(r)
    r.line(K.ARMY_LOCKER, "E", n=1, cover=True)


def shelter(r):
    """Bunks for a whole corridor, and what it needs for a week."""
    for side in "NS":
        r.line(K.BUNK, side, start=0, gap=1)
    r.line(K.ARMY_LOCKER, "E", start=2, n=2, cover=True)
    r.put(K.WATER_COOLER, "W", 0, 2) or r.put(K.WATER_COOLER, "W", 0, 3)
    _poster(r, "shelter")


def waterstore(r):
    for x in (0, 3, 6, 9, 12):
        r.put(K.WATER_TANK, "N", x, 0, cover=True)
    r.line(kit.BARREL, "E", start=2)
    r.line(K.WATER_COOLER, "W", start=2, n=2)
    _stacks(r, K.ARMY_CRATE, "S", start=3, n=2)


def rations(r):
    r.line(kit.METAL_SHELF, "N", cover=True)
    for y in range(2, r.h - 1, 2):
        _stacks(r, K.ARMY_CRATE, "N", at=y, start=1, gap=0 if y % 4 else 1, stop=r.w - 1)


def filters(r):
    """Clean air for the shelter: filter units, ducts, spare cartridges."""
    r.line(K.FILTER_UNIT, "N", start=0, gap=1, cover=True)
    r.hang(K.DUCT, "N", n=3, gap=1)
    r.hang(K.DUCT, "W", n=2, start=1, gap=1)
    r.line(kit.BARREL, "E", start=1, n=2)
    _stacks(r, K.ARMY_CRATE, "S", start=1, n=2)
    r.line(kit.TOOL_CABINET, "W", start=2, n=1)


def generator(r):
    r.line(kit.TALL_LOCKER, "N", n=3, cover=True)
    r.line(K.GENERATOR, "N", at=2, start=1, gap=1, n=2)
    r.line(kit.BARREL, "E", n=3)
    r.line(K.FIRE_CART, "W", start=1, n=1)
    r.line(kit.METAL_SHELF, "E", n=1, cover=True)


def rescue(r):
    """Shovels, ropes, axes, fire extinguishers: to dig people out."""
    r.line(kit.METAL_SHELF, "N", cover=True)
    r.line(kit.TOOL_CABINET, "W", start=1, gap=1, n=2)
    r.line(K.FIRE_CART, "E", n=2, gap=1)
    r.line(K.OXYGEN_CART, "E", n=1)
    _stacks(r, K.ARMY_CRATE, "N", at=2, start=2, gap=1)
    r.line(kit.OLD_BENCH, "N", at=4, start=2, gap=2)


def riotgear(r):
    r.line(K.CLOTHES_LOCKER, "N", cover=True)
    r.line(K.CLOTHES_LOCKER, "W", start=1, cover=True)
    r.line(kit.BENCH_SEAT, "N", at=2, start=2, n=1)
    r.line(K.STEEL_TRUNK, "E", n=2, cover=True)
    r.line(K.ARMY_LOCKER, "N", at=4 if r.door[1] == 0 else 3, start=4, n=2)


# ---------------------------------------------------------------------------------------
# Offices: the administration of the block, and the design bureau that planned it
# ---------------------------------------------------------------------------------------
def accounts(r):
    """Two rows of desks, cards on everybody, a safe."""
    r.line(K.SAFE, "W", n=1, cover=True)
    r.line(K.FILES_CREAM, "E", n=3)
    _desks(r, "N", (K.TYPEWRITER, K.PHONE_BLACK, K.LIBRARY_LAMP))
    _desks(r, "N", (K.LIBRARY_LAMP, None, K.TYPEWRITER), at=3 if r.door[1] else 4, start=2)
    r.line(K.FILES_CREAM, "W", start=1)
    r.hang(K.CLOCK, "W")
    r.some([kit.PLANT], 1)


def cashdesk(r):
    """Where wages were paid out, behind a counter with a window."""
    far, y = _across(r)
    r.line(K.BANK_WINDOW, far, at=y, start=0, stop=r.w - 1)
    r.line(K.SAFE, far, n=2, cover=True)
    _desks(r, far, (K.REGISTER,), start=3, n=1)
    _waiting_side(r, table=False)


def personnel(r):
    """Cards on everybody. One waits before the counter."""
    far, _ = _across(r)
    r.line(K.FILES, far)
    r.line(K.SHOP_COUNTER, far, at=3 if far == "N" else 2, start=1)
    _desks(r, "E", (K.TYPEWRITER,), start=1 if far == "N" else 3, n=1)
    r.line(K.FILES, "W", start=1, n=2)
    r.line(K.WAITING_SEATS, OPPOSITE[far], n=1)
    r.hang(K.CLOCK, "W")


def typists(r):
    """Rows of typewriters. Each still has the page in it."""
    for at in (0, 2, 4) if r.door[1] == 0 else (0, 2):
        _desks(r, "N", (K.TYPEWRITER,), at=at, start=1 + (at == 2), gap=1)
    r.line(kit.BOOKCASE, "E", n=2, cover=True)
    r.hang(K.CLOCK, "W")
    r.some([kit.PLANT], 1)


def secretary(r):
    _desks(r, "N", (K.TYPEWRITER,), start=1, n=1)
    r.line(K.FILES_CREAM, "N", n=2)
    r.line(K.WAITING_SEATS, "E", n=1, start=1)
    r.line(K.WAITING_SEATS, "W", n=1, start=1)
    r.hang(K.COAT_HOOKS, "N", n=2, gap=0)
    r.hang(K.CLOCK, "W")
    r.some([kit.PLANT], 2)


def director(r):
    """A desk, a long table set against it for the others, a safe, a bust, books nobody opened."""
    r.line(kit.BOOKCASE, "W", n=2)
    r.line(K.SAFE, "W", n=1, cover=True)
    r.lay(K.PERSIAN_RUGS[2], 3, 2)
    if r.put(kit.DESK, "E", 3, 2):
        r.on(K.PHONE_RED, "E", 3, 2)
        r.on(K.PHONE_BLACK, "E", 3, 3)
        r.put(K.CHESTERFIELD, "W", 2, 2)
    for x in (5, 7):
        r.seat(K.RED_TABLE, "N", x, 2, K.FANCY_CHAIR)
    r.line(K.CHESTERFIELD, "E", start=1, gap=1, n=2)
    r.line(kit.SIDEBOARD, "N", n=1)
    r.put(K.BUST, "N", r.w - 3, 0, cover=True) or r.put(K.BUST, "N", r.w - 4, 0, cover=True)
    r.hang(K.RED_BANNER, "W", start=1)
    r.hang(K.CLOCK, "N")
    r.some([kit.PLANT], 2)


def meetings(r):
    """A long table under a red banner, a lectern, rows of chairs."""
    r.hang(K.RED_BANNER, "W", n=2, start=1, gap=1)
    r.put(K.BUST, "W", 0, 0, cover=True) or r.put(K.BUST, "W", 0, r.h - 1, cover=True)
    if r.put(K.RED_TABLE, "W", 2, 2):
        for y in (2, 3):
            r.put(K.FANCY_CHAIR, "W", 1, y)
    r.put(K.LECTERN, "W", 2, 0 if r.door[1] else 5) or r.put(K.LECTERN, "W", 2, 4)
    for x in range(5, r.w - 1, 2):
        r.line(K.FANCY_CHAIR, "E", at=x, start=0 if r.door[1] else 1, stop=r.h if r.door[1] == 0 else r.h - 1)
    r.hang(K.CLOCK, "N")


def drawingoffice(r):
    """A hall of drawing boards, a stool before each. What is on them is one plan, over and over."""
    r.line(K.FILES, "W", n=2)
    r.line(kit.METAL_SHELF, "E", n=1, cover=True)
    rows = (0, 3) if r.door[1] else (1, 4)
    for q, y in enumerate(rows):
        for x in range(2 + q, r.w - 2, 3):
            if r.put(K.DRAWING_BOARD, "N", x, y, cover=True):
                r.put(K.BAR_STOOL, "S", x, y + 1)
    r.hang(kit.POSTERS["plan of the block"], "W", start=1)
    r.hang(kit.POSTERS["plan of the block"], "N", start=r.w // 2)
    r.hang(K.CLOCK, "N", start=2)


def engineer(r):
    _desks(r, "W", (K.PHONE_BLACK,), start=1, n=1)
    r.put(K.DRAWING_BOARD, "N", 3, 0, cover=True) or r.put(K.DRAWING_BOARD, "N", 4, 0, cover=True)
    r.line(kit.BOOKCASE, "E", n=3)
    r.line(K.SAFE, "W", n=1, cover=True)
    r.hang(kit.POSTERS["plan of the block"], "N", start=1) or r.hang(K.CLOCK, "W")
    r.some([kit.PLANT], 1)


def copying(r):
    """Drawings were copied here with ammonia, which is why it still smells."""
    r.line(kit.STEEL_BENCH, "N", n=2, gap=1)
    r.line(kit.BARREL, "W", start=1, n=2)
    r.line(kit.FOLDING_TABLE, "N", at=2, start=2, n=1)
    r.line(kit.METAL_SHELF, "E", n=2, cover=True)
    r.line(K.FILES, "N", n=1)


def computing(r):
    """One computer. It takes up the whole room."""
    r.line(K.TAPE_CABINET, "N", start=1, n=r.w // 3, cover=True)
    r.line(K.LOGIC_CABINET, "N", cover=True)
    r.line(K.LOGIC_CABINET, "W", start=1, cover=True)
    y = 3 if r.door[1] else 2
    for x, yy in r.line(K.CONSOLE, "S", at=y, start=5, n=3):
        r.put(K.OFFICE_CHAIR, "N", x, yy - 1) or r.put(K.OFFICE_CHAIR, "S", x, yy + 1)
    _desks(r, "N", (K.TYPEWRITER, K.PHONE_BLACK), at=y, start=10, gap=2, n=2)
    r.line(K.FILES, "E", n=3)
    r.hang(K.CLOCK, "W")


def drawings(r):
    archive(r)
    r.hang(kit.POSTERS["plan of the block"], "W", start=1)


def models(r):
    """The block in miniature. On the shelves there is more of it."""
    r.put(K.BLOCK_MODEL, "N", 3, 2)
    r.line(kit.METAL_SHELF, "N", n=2, cover=True)
    r.line(kit.WORKBENCH, "N", n=1)
    r.put(K.BLOCK_MODEL, "S", r.w - 6, 2)
    r.line(K.WIDE_SHELF, "W", start=1, n=1)
    r.line(kit.TOOL_CABINET, "E", n=1)
    for x, y in r.line(K.WHITE_TABLE, "S", n=2, gap=2):
        r.put(K.BAR_STOOL, "N", x, y - 1)
    r.hang(kit.POSTERS["plan of the block"], "N", start=r.w // 2)


# ---------------------------------------------------------------------------------------
# Baths, club, post, housing office, dormitory
# ---------------------------------------------------------------------------------------
def showers(r):
    r.line(kit.SHOWER, "N", gap=0)
    r.line(kit.SHOWER, "S", gap=0)
    r.line(kit.BENCH_SEAT, "N", at=2, start=2, gap=2)
    r.line(kit.SHOWER_TRAY, "W", start=1, gap=0)


def steam(r):
    """Benches across from the door, an iron stove and a barrel of water beside it."""
    for y in range(0, 3) if r.door[1] else range(r.h - 3, r.h):
        r.line(kit.BENCH_SEAT, "N", at=y, start=0, stop=r.w - 2)
    by_door = r.h - 1 if r.door[1] else 0
    r.put(K.WOOD_STOVE, "E", r.w - 1, by_door)
    r.put(K.WATER_BARREL, "E", r.w - 2, by_door)


def laundry_big(r):
    r.line(kit.WASHER, "N")
    r.line(kit.DRYER, "W", start=1)
    r.line(kit.FOLDING_TABLE, "N", at=2, start=2, gap=2)
    r.line(kit.WASHER, "E", start=1, n=2)
    r.line(K.CLOTHES_RAIL, "N", at=4, start=2, gap=2)


def billiards(r):
    r.line(K.BILLIARDS, "N", at=2, start=2, gap=3)
    r.line(K.PARK_BENCH, "N", gap=1, n=2)
    r.line(kit.ARMCHAIR, "E", gap=1, n=2)


def chess(r):
    for x in range(1, r.w - 1, 3):
        for y in (1, 4):
            if r.seat(kit.KITCHEN_TABLE, "W", x, y, kit.CHAIR, "WE") and r.rng.random() < 0.7:
                r.on(K.CHESS_BOARD, "W", x, y)
    r.line(kit.BOOKCASE, "E", n=1, cover=True)


def dance(r):
    """By day lessons before the mirrors, with a barre and a piano; on Saturdays dances: a stage in the corner, chairs
    along the walls for those whom nobody asked."""
    r.hang(K.WALL_MIRROR, "W", n=2)
    r.hang(K.WALL_MIRROR, "N", n=4)
    if (0, "N") not in r.hung:
        r.barre("N")
    r.line(K.PIANO, "W", start=2, n=1)
    r.put(K.PIANO_BENCH, "W", 1, 2)
    for y in (0, r.h - 1):
        r.put(K.SPEAKER, "E", r.w - 1, y, cover=True)
    r.put(K.AMPLIFIER, "E", r.w - 1, 1)
    r.put(K.MICROPHONE, "E", r.w - 2, 2)
    r.put(K.BAR_STOOL, "E", r.w - 1, 3)
    for x in range(4, r.w - 4, 6):
        r.line(K.CAFE_CHAIR, "S", start=x, stop=min(x + 4, r.w - 3))
    r.line(kit.PLANT, "S", start=3, gap=11, n=2)
    r.hang(K.CLOCK, "W")


def weights(r):
    """Benches with weights before mirrors, and a mat to stretch on."""
    r.hang(K.WALL_MIRROR, "N", n=9, gap=0)
    for y in range(0 if r.door[1] else 1, r.h - 2, 3):
        r.line(K.WEIGHT_BENCH, "N", at=y, start=1, gap=1, n=4 * r.m)
    r.line(kit.BENCH_SEAT, "S", n=r.m, gap=2)
    r.some([kit.METAL_SHELF], 1)


def mats(r):
    """Mats side by side, to wrestle on, and wall bars."""
    r.hang(kit.STEELWORK["wall bars"], "N", n=99, gap=3)
    x0, y0, w, h = r.p.rect(1, 1, r.w - 2, r.h - 2)         # they only lie one way
    for y in range(y0, y0 + h - 1, 2):
        for x in range(x0, x0 + w):
            r.p.f.furniture(K.GYM_MAT, "N", x, y)
    r.line(kit.BENCH_SEAT, "W", n=1)
    r.line(kit.BENCH_SEAT, "E", n=2)


def cinema(r):
    """Rows of seats towards a screen on the west wall, between drapes and loudspeakers."""
    for y in (0, r.h - 1):
        r.lay(K.DRAPES["full"], 0, y, "W")
        r.put(K.SPEAKER, "W", 1, y)
    r.hang(K.CINEMA_SCREEN, "W", start=1)
    for x in range(4, r.w - 1, 2):
        r.line(K.THEATRE_SEATS, "E", at=x, start=0 if r.door[1] else 1, stop=r.h if r.door[1] == 0 else r.h - 1)


def bar(r):
    """What a house of culture calls a buffet."""
    far, y = _across(r)
    if far == "N":
        r.line(K.BAR_SHELF, "N", n=1 + r.w // 14, cover=True)
    else:
        r.line(K.SHOP_SHELF, "S", n=1 + r.w // 14, cover=True)
    for x, _ in r.line(K.BAR, far, at=y, start=0, stop=r.w - 2):
        r.put(K.BAR_STOOL, "S", x, y + 1 if far == "N" else y - 1)
    r.line(K.FRIDGE_GLASS, far, n=1, cover=True)
    r.line(K.SODA_MACHINE, "W", start=3 if far == "N" else 0, n=1)
    r.line(kit.TV, "E", start=3 if far == "N" else 0, n=1)


def _counter_with_windows(r):
    """-> the side where they work. A chair behind every second window."""
    far, y = _across(r)
    r.line(K.BANK_WINDOW, far, at=y, start=0, stop=r.w - 1)
    for x in range(2, r.w - 2, 4):
        r.put(K.OFFICE_CHAIR, far, x, y - 1 if far == "N" else y + 1)
    return far


def post(r):
    """Also the place to call another town from."""
    far = _counter_with_windows(r)
    r.line(kit.METAL_SHELF, far, cover=True, n=2 * r.m)
    r.line(K.FILES, far, n=2)
    r.line(K.PHONES, "E", start=3 if far == "N" else 0, stop=r.h if far == "N" else 3, gap=1, cover=True)
    _waiting_side(r)


def sorting(r):
    r.line(kit.METAL_SHELF, "N", cover=True)
    for y in (2, 4):
        r.line(kit.FOLDING_TABLE, "N", at=y, start=1, gap=2)
    r.some([kit.BOXES], 4)


def bank(r):
    far = _counter_with_windows(r)
    r.line(K.SAFE, far, n=2, cover=True)
    r.line(K.FILES_CREAM, far, n=4)
    r.hang(K.DEPOSIT_BOXES, "W", start=0 if far == "N" else 4, n=2, gap=0)
    _waiting_side(r)


def plumbers(r):
    """The housing office's workshop: pipes, taps, tools."""
    r.line(kit.WORKBENCH, "N", n=1 + r.w // 14)
    r.line(kit.METAL_SHELF, "N", cover=True)
    r.line(kit.TOOL_CABINET, "W", start=1, n=2, gap=1)
    r.line(kit.OLD_BENCH, "N", at=3, start=2, gap=2)
    r.some([kit.BARREL, kit.CRATE, kit.BOXES], 2)


# ---------------------------------------------------------------------------------------
# The wings of the power plant
# ---------------------------------------------------------------------------------------
def machineshop(r):
    """Lathes and drills in a row, vices under the windows."""
    r.line(kit.VICE_BENCH, "N", start=1, gap=1, cover=True)
    for y, items in ((2, (kit.LATHE, kit.LATHE_BLUE)), (4, (kit.DRILL, kit.BANDSAW, kit.PRESS, kit.PRESS_BLUE))):
        x = 1
        while x < r.w - 1:
            item = r.rng.choice(items)
            x += _size(item, "N")[0] + 1 if r.put(item, "N", x, y) else 1
    r.line(kit.TOOL_CABINET, "W", start=1, gap=1, n=2)
    r.line(kit.METAL_SHELF, "E", n=1, cover=True)


def weldshop(r):
    r.line(kit.OLD_BENCH, "N", start=1, gap=1, cover=True)
    r.line(K.OXYGEN_CART, "W", start=1, gap=1, n=2)
    for x in range(2, r.w - 3, 5):
        if r.put(kit.STEEL_BENCH, "N", x, 3):
            r.put(K.OXYGEN_CART, "N", x + 3, 3)
    r.line(kit.BARREL, "E", start=2, n=2)
    r.line(K.FIRE_CART, "E", n=1)


def compressors(r):
    r.line(kit.power("compressor"), "N", at=1, start=1, gap=2)
    r.line(kit.TOOL_CABINET, "W", start=2, n=1)
    r.line(kit.BARREL, "E", start=2, n=2)
    r.line(K.FIRE_CART, "E", n=1)


def pumproom(r):
    """Pumps in two rows, and what the water flows through on its way."""
    r.line(kit.power("pump"), "N", at=1, start=1, gap=1)
    r.line(kit.power("pump"), "N", at=3, start=2, gap=2)
    r.line(kit.power("heater"), "E", n=3)
    r.line(kit.TOOL_CABINET, "W", start=3, n=1)


def heaters(r):
    """Where steam heats the water for the radiators of the whole district."""
    r.line(kit.power("heater"), "N", at=1, start=1, gap=1)
    r.line(kit.power("pump"), "N", at=3, start=1, gap=3)
    r.line(kit.power("control board, boiler"), "W", start=1, n=2, cover=True)


def instruments(r):
    """Where gauges are mended and compared."""
    for x, y in r.line(kit.STEEL_BENCH, "N", start=0, gap=1, cover=True):
        r.put(K.OFFICE_CHAIR, "S", x, y + 1)
    r.line(kit.power("control board, recorders"), "W", start=1, n=1, cover=True)
    r.line(kit.power("control board, turbine"), "W", start=2, n=1, cover=True)
    r.line(kit.METAL_SHELF, "E", n=2, cover=True)
    for x, y in r.line(kit.WORKBENCH, "N", at=3, start=2, gap=2):
        r.put(K.OFFICE_CHAIR, "S", x, y + 1)


def switchroom(r):
    """Rows of switch cabinets. One walks between them and touches nothing."""
    r.line(kit.SWITCHGEAR, "N", start=1, cover=True)
    for y in (3,) if r.door[1] else (2, 4):
        r.line(kit.SWITCHGEAR, "N", at=y, start=2, gap=1)
    r.line(K.FIRE_CART, "W", start=2, n=1)
    r.hang(kit.SIGNS["danger"], "W", start=3)


def relayroom(r):
    for y in (0, 3) if r.door[1] else (0, 2, 4):
        for x in range(1, r.w - 1):
            r.put(kit.power(f"control board, {r.rng.choice(('protection', 'protection', 'recorders', 'generator'))}"),
                  "N", x, y, cover=True)
    for x, y in r.line(K.OFFICE_DESK, "E", start=1, n=1):
        r.sit("E", x, y)


def batteryroom(r):
    r.line(kit.power("accumulators"), "N", cover=True)
    for y in (3,) if r.door[1] else (2, 4):
        r.line(kit.power("accumulators"), "N", at=y, start=1, stop=r.w - 1)
    r.line(kit.power("control board, generator"), "W", start=1, n=1, cover=True)


def chemfilters(r):
    """Tanks of sand and resin: the boilers must not get water from the tap."""
    r.line(kit.power("water filter"), "N", at=1, start=1, gap=1, cover=True)
    r.line(kit.power("pump"), "N", at=4, start=2, gap=3)
    r.line(K.FILES, "W", start=2, n=1)


def reagents(r):
    """Acid, lye and salt in barrels and sacks."""
    r.line(kit.TANK, "N", start=1, n=1 + r.w // 14, gap=1, cover=True)
    r.line(kit.BARREL, "N", at=2, start=1, gap=1)
    r.line(kit.PALLET_FULL, "N", at=4, start=2, gap=2)
    r.line(kit.BARREL, "E", start=1)


def chlorine(r):
    """Bottles of it, chained to racks, and masks by the door."""
    for y in (1, 3):
        r.line(kit.WATERWORKS["Chlorine"], "N", at=y, start=2, stop=r.w - 2, gap=1)
    r.line(K.ARMY_LOCKER, "W", n=3)
    r.line(K.SCALE, "N", start=1, n=1, cover=True)
    r.line(K.FIRE_CART, "E", n=1, cover=True)


def cablestore(r):
    r.line(kit.power("cable reel"), "N", start=1, gap=1, cover=True)
    r.line(kit.power("cable reel"), "N", at=3, start=3, gap=2)
    r.line(kit.METAL_SHELF, "E", start=1, cover=True)
    r.some([kit.CRATE, kit.BOXES], 2)


def fanroom(r):
    r.line(kit.power("compressor"), "N", at=1, start=1, n=1)
    r.line(K.FILTER_UNIT, "N", start=5, gap=1, cover=True)
    r.line(K.FILTER_UNIT, "N", at=3, start=7, stop=r.w - 2, gap=2)
    r.hang(K.DUCT, "N", n=3, gap=1)
    r.hang(K.DUCT, "W", n=2, start=1, gap=1)
    r.line(kit.TOOL_CABINET, "W", start=2, n=1)
    r.line(kit.CRATE, "E", start=1, n=2)


def dispatcher(r):
    """He talks to the other plants, and to the district."""
    r.line(kit.power("control board, network"), "N", start=1, cover=True)
    for x, y in r.line(K.OFFICE_DESK, "N", at=2, start=2, gap=1):
        r.sit("N", x, y, beside=K.PHONE_BLACK)
    r.line(K.FILES, "E", n=2)
    r.hang(K.CLOCK, "W")


# ---------------------------------------------------------------------------------------
# Better flats, two of the ordinary ones in one (khrusch_rich.py), and what their floor shares
# ---------------------------------------------------------------------------------------
def _pictures(r, n=2):
    for k, item in enumerate(r.rng.sample(K.PICTURES, n)):
        r.hang(item, "NW"[k % 2], start=r.rng.randrange(2))


def salon(r):
    """A dining table for eight, a sofa before the television, a piano, cut glass in the cabinet."""
    middle = r.w // 2 - 1
    r.lay(r.rng.choice(K.PERSIAN_RUGS), middle, 1)
    r.seat(K.RED_TABLE, "N", middle, 1 if r.door[1] else 2, K.FANCY_CHAIR, "WE")
    r.line(K.PIANO, "W", n=1)
    r.line(kit.SOFA, "E", start=0 if r.door[1] else 1, n=1)
    r.line(kit.SIDEBOARD, "N", n=1)
    r.line(kit.BOOKCASE, "N", n=2)
    r.line(kit.TV, "W", n=1) or r.line(kit.TV, "N", n=1)
    r.line(K.LEATHER_CHAIR, "S", n=1)
    r.line(kit.LAMP, "E", n=1)
    r.line(kit.PLANT, "N", n=1)
    for side in "NS":
        r.line(K.FANCY_CHAIR, side, at=(1 if r.door[1] else 2) + (1 if side == "S" else -1), start=middle, n=2)
    _pictures(r)


def rich_kitchen(r):
    r.line(kit.FRIDGE, "N", n=1, cover=True)
    long_ = "E" if r.door[0] == 0 else "W"
    r.line(kit.STOVE, long_, start=1, n=1)
    for x, y in r.line(kit.COUNTER, long_, start=1, n=3)[:1]:
        r.on(kit.KITCHEN_SINK, long_, x, y)
    r.line(kit.COUNTER, "N", n=2)
    r.seat(kit.KITCHEN_TABLE, "W", 1 if long_ == "E" else r.w - 1, 2, K.FANCY_CHAIR, "NS")


def rich_bedroom(r):
    """A double bed between two bedside tables, a rug, a wardrobe for two, a dressing table."""
    bed = next((x for x in (2, 1, 0) if r.put(kit.BED_DOUBLE, "N", x, 0, cover=True)), None)
    if bed is not None:
        r.lay(r.rng.choice(K.PERSIAN_RUGS), bed, 1)
        for x in (bed - 1, bed + 2):
            r.put(kit.COFFEE_TABLE, "N", x, 0)
    r.line(kit.WARDROBE, "W", start=1, n=1, cover=True)
    r.line(kit.WARDROBE, "E", n=1, cover=True)
    r.line(kit.DRESSER, "E", n=1)
    r.line(kit.DRESSER, "S", n=1)
    r.hang(K.WALL_MIRROR, "W")
    r.line(kit.ARMCHAIR, "S", n=1)
    _pictures(r, 1)


def rich_bath(r):
    r.line(kit.BATHTUB, "W", n=1) or r.line(kit.BATHTUB, "N", n=1) or r.line(kit.SHOWER_TRAY, "N", n=1)
    for side in "NESW":
        if r.line(kit.TOILET, side, n=1):
            break
    for side in "NWES":
        if r.line(kit.BATH_SINK, side, n=1):
            break


def rich_hall(r):
    r.line(kit.WARDROBE, "N", n=1, cover=True)
    r.hang(K.WALL_MIRROR, "N", start=1)
    r.line(kit.DRESSER, "S", n=1)
    r.line(kit.SHELF_LOW, "S", n=1)
    r.hang(K.COAT_HOOKS, "N", n=2, gap=0)
    r.line(kit.PLANT, "E", n=1)
    _pictures(r, 1)


def study(r):
    for side in "WNE":
        spots = r.line(kit.DESK, side, n=1)
        if spots:
            x, y = spots[0]
            r.on(K.PHONE_BLACK, side, x, y)
            r.put(K.LEATHER_CHAIR, OPPOSITE[side], x + (side == "W") - (side == "E"), y + (side == "N"))
            break
    r.line(kit.BOOKCASE, "N", cover=True)
    r.line(kit.BOOKCASE, "S", n=2)
    r.line(kit.BOOKCASE, "E", n=1)
    _pictures(r, 1)


def dressing(r):
    r.line(kit.WARDROBE, "N", n=1, cover=True) or r.line(kit.WARDROBE, "W", n=1, cover=True)
    r.line(K.CLOTHES_RAIL, "W", n=1) or r.line(K.CLOTHES_RAIL, "E", n=1)
    r.line(K.SHOE_SHELF, "W", n=1) or r.line(K.SHOE_SHELF, "N", n=1)


def homeclub(r):
    """A billiard table, a bar and armchairs, for the residents only."""
    r.put(K.BILLIARDS, "N", 2, 2)
    r.line(K.BAR_SHELF, "N", n=1, cover=True)
    r.line(K.LEATHER_CHAIR, "W", start=1, gap=1, n=2)
    r.line(K.LEATHER_CHAIR, "E", start=1, gap=1, n=2)
    r.line(kit.TV, "N", n=1)
    r.line(kit.BOOKCASE, "S", n=2)
    _pictures(r)


def redcorner(r):
    """The room that every Soviet house had for newspapers, meetings and chess."""
    r.seat(K.RED_TABLE, "N", 3, 2, K.FANCY_CHAIR, "NSWE")
    r.on(K.LIBRARY_LAMP, "W", 3, 2)
    r.on(K.CHESS_BOARD, "W", 4, 2)
    r.line(kit.BOOKCASE, "N", cover=True, n=3)
    r.line(kit.BOOKCASE, "W", start=1, n=2)
    r.line(K.PALE_BOOKCASE, "E", cover=True, n=2)
    r.line(K.LEATHER_CHAIR, "E", n=2)
    r.line(kit.TV, "N", n=1)
    r.some([kit.PLANT], 2)
    _pictures(r)


def dorm(r):
    """Four to a room."""
    r.line(K.CAMP_BED, "N", start=0, gap=2, n=2)
    r.line(K.CAMP_BED, "S", start=0, gap=2, n=2)
    r.line(K.CLOTHES_LOCKER, "E", n=2, cover=True)
    r.line(kit.DRESSER, "W", start=2, n=1)
    r.seat(kit.KITCHEN_TABLE, "W", 3, 2, kit.CHAIR, "WE")


def dorm_kitchen(r):
    r.line(kit.STOVE, "N", n=2)
    r.line(kit.COUNTER, "N", n=2)
    r.line(kit.SINK_BIG, "N", n=1)
    r.line(kit.FRIDGE, "W", start=1, n=2)
    r.seat(K.BIG_TABLE, "N", 2, 3 if r.door[1] == 0 else 2, kit.CHAIR)


# ---------------------------------------------------------------------------------------
# kind -> (label, vanilla room name, colour in plans, walls, floor, furniture). Walls "paint": the oil
# paint of the place
# ---------------------------------------------------------------------------------------
PAINT = "paint"
KINDS = {
    "store": ("Store", "storage", (170, 150, 120), W_CONCRETE, kit.F_UTILITY, storeroom),
    "office": ("Office", "office", (210, 180, 140), kit.PAINTS[1], F_BROWN, office),
    "archive": ("Archive", "officestorage", (170, 160, 130), kit.PAINTS[2], F_BROWN, archive),
    "wc": ("Toilets", "bathroom", (120, 200, 230), W_TILES, kit.F_BATH, washroom),
    "staff": ("Staff room", "breakroom", (230, 210, 150), kit.PAINTS[1], F_BROWN, staffroom),
    "cloak": ("Cloakroom", "changeroom", (190, 170, 200), PAINT, F_GREY, cloakroom),
    "kidscloak": ("Children's cloakroom", "daycare", (190, 170, 200), kit.WALLPAPERS[0], F_GREY, cloak_children),
    "cleaner": ("Cleaner's room", "janitor", (200, 170, 80), W_CONCRETE, kit.F_UTILITY, cleaner),
    "lobby": ("Way in", "lobby", (170, 210, 160), PAINT, kit.F_UTILITY, lobby),
    "dining": ("Dining hall", "cafeteria", (240, 220, 120), PAINT, F_CHECKS, dining),
    "kitchen": ("Kitchen", "cafeteriakitchen", (250, 190, 110), W_KITCHEN, kit.F_KITCHEN, kitchen_big),
    "coldstore": ("Cold store", "cafeteriakitchen", (180, 210, 240), W_GREY_TILES, kit.F_LAUNDRY, coldstore),
    "drystore": ("Food store", "grocerystorage", (190, 160, 100), W_CONCRETE, kit.F_UTILITY, storeroom),
    # Shops
    "grocery": ("Grocery", "grocery", (150, 200, 110), PAINT, kit.F_BATH, grocery),
    "bakery": ("Bakery", "bakery", (240, 200, 130), PAINT, kit.F_BATH, bakery),
    "butcher": ("Butcher", "butcher", (230, 140, 130), W_TILES, kit.F_BATH, butcher),
    "produce": ("Fruit and vegetables", "grocery", (140, 210, 120), PAINT, kit.F_BATH, produce),
    "clothes": ("Clothes", "clothingstore", (200, 150, 210), PAINT, F_BROWN, clothes),
    "shoes": ("Shoes", "shoestore", (190, 150, 120), PAINT, F_BROWN, shoes),
    "household": ("Household goods", "housewarestore", (180, 200, 210), PAINT, F_GREY, shelves_shop),
    "tools": ("Tools", "toolstore", (200, 160, 80), PAINT, F_GREY, shelves_shop),
    "pharmacy": ("Pharmacy", "pharmacy", (170, 230, 210), PAINT, kit.F_BATH, glass_shop),
    "books": ("Books", "bookstore", (190, 170, 140), PAINT, F_BROWN, shelves_shop),
    "toys": ("Toys", "toystore", (240, 170, 190), PAINT, F_BROWN, shelves_shop),
    "electronics": ("Electrical goods", "electronicstore", (150, 170, 220), PAINT, F_GREY, glass_shop),
    "fabrics": ("Fabrics", "tailoringstore", (220, 180, 200), PAINT, F_BROWN, clothes),
    "sport": ("Sports goods", "sportstore", (150, 210, 180), PAINT, F_GREY, clothes),
    "cafe": ("Snack bar", "cafe", (240, 210, 150), PAINT, F_CHECKS, cafe),
    "commission": ("Second-hand shop", "pawnshop", (180, 160, 150), PAINT, F_BROWN, secondhand),
    "florist": ("Flowers", "florist", (170, 220, 140), PAINT, kit.F_BATH, flowers),
    "music": ("Culture goods", "musicstore", (180, 170, 220), PAINT, F_BROWN, glass_shop),
    "tobacco": ("Tobacco", "tobaccostore", (170, 140, 110), PAINT, F_GREY, glass_shop),
    "furniture": ("Furniture", "furniturestore", (200, 170, 130), PAINT, F_BROWN, furniture_shop),
    # Workshops
    "tailor": ("Tailor", "tailoringworkshop", (210, 170, 200), PAINT, F_BROWN, tailor),
    "barber": ("Barber", "aesthetic", (200, 210, 230), W_TILES, F_CHECKS, barber),
    "cobbler": ("Shoe repair", "cobbler", (180, 140, 110), PAINT, F_BROWN, cobbler),
    "watches": ("Watch repair", "clockrepair", (190, 190, 170), PAINT, F_BROWN, repair),
    "tvrepair": ("Television repair", "electronicstore", (150, 170, 210), PAINT, F_GREY, repair),
    "photo": ("Photographer", "photoroom", (170, 170, 190), PAINT, F_BROWN, photo),
    "laundry": ("Laundry", "laundry", (110, 160, 230), W_GREY_TILES, kit.F_LAUNDRY, laundry_big),
    # Hospital
    "reception": ("Registry", "waitingroom", (190, 220, 210), PAINT, F_CHECKS, reception),
    "waiting": ("Waiting room", "waitingroom", (190, 220, 210), PAINT, F_CHECKS, waiting),
    "emergency": ("Emergency room", "medical", (240, 160, 160), W_TILES, F_CHECKS, emergency),
    "doctor": ("Doctor's office", "medicaloffice", (200, 220, 230), PAINT, F_CHECKS, doctor),
    "treatment": ("Treatment room", "medical", (230, 190, 190), W_TILES, F_CHECKS, treatment),
    "dentist": ("Dentist", "dentist", (180, 220, 240), W_TILES, F_CHECKS, dentist),
    "xray": ("X-ray room", "medical", (160, 180, 210), PAINT, F_GREY, xray),
    "laboratory": ("Laboratory", "laboratory", (160, 220, 190), W_TILES, F_CHECKS, laboratory),
    "ward": ("Ward", "hospitalroom", (210, 230, 240), PAINT, F_CHECKS, ward),
    "nurses": ("Nurses' station", "hospitalroom", (230, 210, 220), PAINT, F_CHECKS, nurses),
    "surgery": ("Operating room", "medical", (150, 220, 210), W_TILES, F_WHITE, surgery),
    "scrub": ("Scrub room", "medicalstorage", (180, 220, 220), W_TILES, F_WHITE, scrub),
    "morgue": ("Morgue", "morgue", (150, 160, 170), W_GREY_TILES, kit.F_LAUNDRY, morgue),
    "medstore": ("Medicine store", "medicalstorage", (200, 200, 220), W_CONCRETE, F_GREY, medstore),
    # School and kindergarten
    "class": ("Classroom", "secondaryclassroom", (230, 220, 150), PAINT, F_BOARDS, classroom),
    "class2": ("Classroom", "elementaryclassroom", (230, 220, 150), PAINT, F_BOARDS, class_dark),
    "chemistry": ("Chemistry", "schoollab", (180, 220, 170), PAINT, F_GREY, chemistry),
    "workshop": ("Woodwork", "carpentryworkshop", (200, 160, 110), W_CONCRETE, kit.F_UTILITY, workshop),
    "musicroom": ("Music room", "musicschool", (200, 180, 220), PAINT, F_BOARDS, music),
    "art": ("Art room", "classroom", (220, 190, 170), PAINT, F_BOARDS, art),
    "teachers": ("Teachers' room", "office", (230, 210, 150), kit.PAINTS[1], F_BROWN, staffroom),
    "principal": ("Principal's office", "office", (210, 180, 140), kit.PAINTS[1], F_BROWN, office),
    "schoolstore": ("School store", "schoolstorage", (170, 150, 120), W_CONCRETE, kit.F_UTILITY, storeroom),
    "gymstore": ("Sports store", "schoolgymstorage", (170, 150, 120), W_CONCRETE, kit.F_UTILITY, storeroom),
    "library": ("Book stacks", "library", (190, 160, 120), kit.PAINTS[2], F_PARQUET, library),
    "reading": ("Reading room", "library", (200, 170, 130), kit.PAINTS[2], F_PARQUET, reading),
    "playroom": ("Playroom", "daycare", (250, 210, 140), kit.WALLPAPERS[0], F_BOARDS, playroom),
    "naproom": ("Nap room", "daycare", (220, 210, 240), kit.WALLPAPERS[4], F_BOARDS, naproom),
    "kidsmusic": ("Music hall", "daycare", (210, 180, 220), kit.WALLPAPERS[2], F_PARQUET, kids_music),
    # Police
    "duty": ("Duty office", "policestorage", (150, 170, 210), PAINT, F_DARK, duty),
    "detective": ("Detectives", "detectiveoffice", (170, 180, 210), PAINT, F_BROWN, office),
    "policeoffice": ("Police office", "policeoffice", (170, 180, 210), PAINT, F_BROWN, office),
    "passports": ("Passport office", "policeoffice", (190, 200, 220), PAINT, F_GREY, reception),
    "chief": ("Chief's office", "policeoffice", (210, 180, 140), PAINT, F_PARQUET, office),
    "briefing": ("Briefing room", "policeoffice", (230, 220, 150), PAINT, F_BROWN, classroom),
    "interrogation": ("Interrogation room", "interrogationroom", (140, 140, 160), W_CONCRETE,
                      kit.F_UTILITY, interrogation),
    "policelockers": ("Police lockers", "policelocker", (150, 190, 190), PAINT, F_DARK, lockers),
    "evidence": ("Evidence room", "evidenceroom", (180, 160, 140), W_CONCRETE, kit.F_UTILITY, evidence),
    "armoury": ("Armoury", "policegunstorage", (200, 110, 100), W_CONCRETE, kit.F_UTILITY, armoury),
    "policearchive": ("Police archive", "policearchive", (170, 160, 130), PAINT, F_BROWN, archive),
    "belongings": ("Prisoners' belongings", "prisonerbelongings", (180, 160, 120), W_CONCRETE,
                   kit.F_UTILITY, storeroom),
    # Civil defense. Rooms named "khrusch..." have loot of their own (ProjectKhrusch_Loot.lua)
    "gasmasks": ("Gas mask issue", "khruschgasmasks", (190, 200, 140), PAINT, F_DARK, gasmasks),
    "suits": ("Protective clothing", "khruschsuits", (210, 200, 120), PAINT, F_DARK, suits),
    "decon": ("Decontamination", "bathroom", (120, 200, 230), W_TILES, kit.F_BATH, decon),
    "medpost": ("Medical post", "medical", (230, 190, 190), W_TILES, F_CHECKS, treatment),
    "command": ("Command room", "office", (200, 150, 140), PAINT, F_PARQUET, command),
    "sirens": ("Siren control", "khruschsirens", (220, 130, 110), PAINT, F_DARK, sirens),
    "radioroom": ("Radio room", "khruschradio", (170, 180, 150), PAINT, F_DARK, radioroom),
    "cdclass": ("Civil defense class", "classroom", (230, 220, 150), PAINT, F_BOARDS, cdclass),
    "dosimetry": ("Dosimetry post", "laboratory", (160, 220, 190), W_TILES, F_CHECKS, dosimetry),
    "shelter": ("Shelter", "khruschshelter", (170, 170, 150), W_CONCRETE, kit.F_UTILITY, shelter),
    "waterstore": ("Water reserve", "khruschshelter", (140, 180, 210), W_CONCRETE, kit.F_UTILITY, waterstore),
    "rations": ("Food reserve", "khruschrations", (190, 160, 100), W_CONCRETE, kit.F_UTILITY, rations),
    "filters": ("Air filters", "khruschfilters", (200, 170, 110), W_CONCRETE, kit.F_UTILITY, filters),
    "generator": ("Generator room", "technical", (180, 160, 90), W_CONCRETE, kit.F_UTILITY, generator),
    "rescue": ("Rescue equipment", "khruschrescue", (210, 150, 90), W_CONCRETE, kit.F_UTILITY, rescue),
    "riotgear": ("Riot gear", "khruschriotgear", (200, 110, 100), W_CONCRETE, kit.F_UTILITY, riotgear),
    # Offices
    "accounts": ("Accounts", "office", (210, 190, 140), PAINT, F_BROWN, accounts),
    "cashdesk": ("Cash desk", "office", (200, 210, 160), PAINT, F_GREY, cashdesk),
    "personnel": ("Personnel", "officestorage", (190, 180, 150), PAINT, F_BROWN, personnel),
    "typists": ("Typists", "office", (220, 200, 170), PAINT, F_BROWN, typists),
    "secretary": ("Secretary", "office", (210, 200, 170), PAINT, F_PARQUET, secretary),
    "director": ("Director's office", "office", (200, 150, 120), kit.W_PANELS, F_PARQUET, director),
    "meetings": ("Meeting hall", "office", (210, 140, 130), PAINT, F_PARQUET, meetings),
    "drawingoffice": ("Drawing office", "office", (220, 200, 160), PAINT, F_BOARDS, drawingoffice),
    "engineer": ("Chief engineer", "office", (200, 170, 140), PAINT, F_PARQUET, engineer),
    "copying": ("Copying room", "officestorage", (170, 180, 190), W_GREY_TILES, F_GREY, copying),
    "computing": ("Computer hall", "controlroom", (160, 180, 200), PAINT, F_GREY, computing),
    "drawings": ("Drawings", "officestorage", (180, 170, 140), PAINT, F_BROWN, drawings),
    "models": ("Model room", "office", (200, 190, 150), PAINT, F_BOARDS, models),
    # Baths
    "changing": ("Changing room", "changeroom", (120, 200, 200), W_GREY_TILES, kit.F_LAUNDRY, lockers),
    "showers": ("Wash room", "bathroom", (120, 200, 230), W_TILES, kit.F_BATH, showers),
    "steam": ("Steam room", "bathroom", (210, 170, 140), W_CONCRETE, F_BOARDS, steam),
    # Club, post, housing office, dormitory
    "billiards": ("Billiard room", "recreation", (120, 180, 130), PAINT, F_PARQUET, billiards),
    "chess": ("Chess club", "recreation", (200, 190, 160), PAINT, F_PARQUET, chess),
    "dance": ("Dance hall", "recreation", (230, 190, 200), PAINT, F_PARQUET, dance),
    "weights": ("Weights", "gym", (170, 190, 200), PAINT, F_DARK, weights),
    "mats": ("Wrestling", "gym", (200, 180, 160), PAINT, F_BOARDS, mats),
    "cinema": ("Cinema", "theatre", (150, 110, 130), PAINT, F_CARPET, cinema),
    "bar": ("Bar", "bar", (190, 140, 100), PAINT, F_PARQUET, bar),
    "postoffice": ("Post office", "post", (230, 200, 120), PAINT, F_GREY, post),
    "sorting": ("Sorting room", "poststorage", (210, 190, 130), W_CONCRETE, kit.F_UTILITY, sorting),
    "bank": ("Savings bank", "office", (200, 210, 160), PAINT, F_GREY, bank),
    "plumbers": ("Plumbers", "toolstorestorage", (190, 160, 100), W_CONCRETE, kit.F_UTILITY, plumbers),
    "electricians": ("Electricians", "electronicsstorage", (200, 190, 100), W_CONCRETE, kit.F_UTILITY,
                     plumbers),
    # The power plant
    "workclothes": ("Workers' changing room", "khruschworkclothes", (120, 200, 200), W_GREY_TILES, kit.F_LAUNDRY,
                    lockers),
    "machineshop": ("Machine shop", "metalfabrication", (170, 160, 150), W_CONCRETE, kit.F_UTILITY, machineshop),
    "weldshop": ("Welding shop", "metalfabrication", (190, 150, 120), W_CONCRETE, kit.F_UTILITY, weldshop),
    "compressors": ("Compressors", "metalfabrication", (150, 170, 180), W_CONCRETE, kit.F_UTILITY, compressors),
    "pumproom": ("Pumps", "metalfabrication", (140, 180, 200), W_CONCRETE, kit.F_UTILITY, pumproom),
    "heaters": ("Water heaters", "metalfabrication", (200, 150, 130), W_CONCRETE, kit.F_UTILITY, heaters),
    "instruments": ("Instruments", "electronicsstorage", (180, 190, 160), PAINT, F_GREY, instruments),
    "switchroom": ("Switch room", "electronicsstorage", (190, 180, 110), W_CONCRETE, F_DARK, switchroom),
    "relayroom": ("Relay room", "electronicsstorage", (190, 190, 130), PAINT, F_GREY, relayroom),
    "batteryroom": ("Battery room", "electronicsstorage", (150, 190, 150), W_TILES, kit.F_LAUNDRY, batteryroom),
    "chemfilters": ("Water treatment", "metalfabrication", (130, 190, 200), W_GREY_TILES, kit.F_LAUNDRY, chemfilters),
    "reagents": ("Reagents", "factorystorage", (190, 180, 140), W_CONCRETE, kit.F_UTILITY, reagents),
    "chlorine": ("Chlorine store", "khruschchlorine", (190, 200, 130), W_GREY_TILES, kit.F_LAUNDRY, chlorine),
    "cablestore": ("Cable store", "factorystorage", (170, 150, 120), W_CONCRETE, kit.F_UTILITY, cablestore),
    "fanroom": ("Ventilation", "factorystorage", (150, 160, 170), W_CONCRETE, kit.F_UTILITY, fanroom),
    "dispatcher": ("Dispatcher", "controlroom", (170, 200, 210), PAINT, F_CHECKS, dispatcher),
    # Better flats, "paint" being their wallpaper, and the rooms their floor shares
    "salon": ("salon", "khruschsalon", (230, 150, 110), PAINT, F_PARQUET, salon),
    "richkitchen": ("kitchen", "kitchen", (240, 220, 120), W_KITCHEN, F_CHECKS, rich_kitchen),
    "richbedroom": ("bedroom", "khruschbedroom", (220, 170, 190), PAINT, F_PARQUET, rich_bedroom),
    "richbath": ("bathroom", "bathroom", (120, 200, 230), kit.BATH_TILES[0], kit.F_BATH, rich_bath),
    "richhall": ("hall", "khruschhall", (210, 180, 140), kit.W_PANELS, F_PARQUET, rich_hall),
    "study": ("study", "khruschstudy", (180, 150, 120), kit.W_PANELS, F_PARQUET, study),
    "dressing": ("dressing room", "khruschbedroom", (200, 180, 200), PAINT, F_PARQUET, dressing),
    "homeclub": ("Residents' club", "recreation", (120, 180, 130), kit.W_PANELS, F_PARQUET, homeclub),
    "redcorner": ("Red corner", "library", (210, 120, 110), kit.RICH_WALLPAPERS[2], F_PARQUET, redcorner),
    "dorm": ("Dormitory room", "bedroom", (220, 190, 170), kit.PAINTS[1], F_BROWN, dorm),
    "dormkitchen": ("Shared kitchen", "kitchen", (240, 220, 120), W_KITCHEN, kit.F_KITCHEN, dorm_kitchen),
}


def make(kind, tag, paint):
    """A fresh Room of a kind (BuildingEd puts walls only between different Room objects)."""
    label, internal, colour, wall, floor, _ = KINDS[kind]
    return Room(f"{label} {tag}".strip(), internal, colour, paint if wall is PAINT else wall, floor,
                grime_floor=kit.GRIME_FLOOR_DARK)


def furnish(kind, p, w, h, doors, rng):
    fit = Fit(p, w, h, doors, rng)
    # Reserve space beside the door. With the entrance on a blind wall, save the
    # closest strip of the perpendicular wall that the camera can see.
    x, y, side = doors[0]
    if side in "NS":
        spot = (x-1 if x else 1, y, "N") if side == "N" else (0, y, "W")
    else:
        spot = (x, y-1 if y else 1, "W") if side == "W" else (x, 0, "N")
    if not fit.opening(*spot):
        fit.keep.add(spot[:2])
        fit.hung.add(spot)
    KINDS[kind][5](fit)
