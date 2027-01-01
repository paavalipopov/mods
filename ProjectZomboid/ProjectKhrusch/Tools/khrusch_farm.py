"""A courtyard that is a farm: most have greenhouses, a field and animals, others only milk, poultry, vegetables or meat, and
some have been given up (KINDS).

Four plots of 20 x 20 around the crossing of the courtyard's paths, shuffled from farm to farm. Each is drawn
with the paths to its east and south, and mirrored into its corner.

The game makes the real thing of what stands here when it first loads (media/lua/server/Map/MapObjects):
crops grow and can be picked, troughs hold feed, hens live in the hutches. Crops grow at any time of the year
in a room with "greenhouse" in its name. The animals come from the "Ranch" zones in objects.lua."""
import random

import kit
import kit_places as K
import tile_farm
import tile_food
from kit import _f
from khrusch_gen import Place
from tbx import Room

YARD = 49                       # squares from wall to wall
PLOT = 20
# North-west corner of each plot in the courtyard, and which way it is mirrored
CORNERS = [(1, 1, False, False), (26, 1, True, False), (1, 26, False, True), (26, 26, True, True)]
# Crops: tileset, first tile, and the order of its eight stages (the last is overripe)
STAGES, SWAPPED = (0, 1, 2, 3, 4, 5, 6, 7), (0, 1, 2, 3, 4, 6, 5, 7)
CROPS = {"cabbage": ("01", 16, SWAPPED), "potatoes": ("01", 40, SWAPPED), "carrots": ("01", 32, STAGES),
         "onions": ("01", 120, STAGES), "turnips": ("01b", 96, STAGES), "pumpkins": ("01b", 88, STAGES),
         "beets": ("01b", 40, STAGES), "sunflowers": ("01b", 48, STAGES),
         "tomatoes": ("01", 64, STAGES), "cucumbers": ("01b", 80, STAGES), "peppers": ("01b", 64, STAGES),
         "lettuce": ("01b", 112, STAGES), "radishes": ("01", 48, SWAPPED), "marrows": ("01b", 104, STAGES)}
IN_FIELD = ["cabbage", "cabbage", "potatoes", "potatoes", "carrots", "onions", "turnips", "beets", "pumpkins",
            "sunflowers"]
UNDER_GLASS = ["tomatoes", "tomatoes", "cucumbers", "cucumbers", "peppers", "lettuce", "radishes", "marrows"]
HEALTH = {"": 74, "unhealthy_": 12, "dying_": 6, "dead_": 8}

F_SOIL = "blends_natural_01_64"
GLASS_ROOF = ["roofs_02_54"]


def _fence(label, w, n):
    """A fence on a west or a north edge (BuildingEd keeps fences in the Walls layer)."""
    return _f(label, layer="Walls", W=[(0, 0, w)], N=[(0, 0, n)])


WOOD_FENCE = _fence("plank fence", "fencing_01_034", "fencing_01_033")
WOOD_GATE = kit._e("doors", "plank gate", West="fixtures_doors_fences_01_004", North="fixtures_doors_fences_01_005",
                   WestOpen="fixtures_doors_fences_01_006", NorthOpen="fixtures_doors_fences_01_007")
MESH = _fence("wire mesh", "fencing_01_058", "fencing_01_057")
MESH_GATE = kit._e("doors", "mesh gate", West="fixtures_doors_fences_01_128", North="fixtures_doors_fences_01_129",
                   WestOpen="fixtures_doors_fences_01_130", NorthOpen="fixtures_doors_fences_01_131")
LOW_MESH = _fence("low wire mesh", "fencing_01_026", "fencing_01_025")
LOW_GATE = kit._e("doors", "low mesh gate", West="fixtures_doors_fences_01_016",
                  North="fixtures_doors_fences_01_017", WestOpen="fixtures_doors_fences_01_018",
                  NorthOpen="fixtures_doors_fences_01_019")
BARREL_OF_WATER = _f("water barrel", **{s: [(0, 0, "carpentry_02_054")] for s in "WNES"})
COMPOST = _f("compost heap", **{s: [(0, 0, "camping_01_020")] for s in "WNES"})
HAY = _f("hay on the floor", layer="FloorFurniture", **{s: [(0, 0, "vegetation_farm_01_012")] for s in "WNES"})
# A hutch of 2 x 2 squares: the game replaces all of it with one that works
_HUTCH = "location_farm_accesories_01"
HUTCH = _f("hutch", N=[(0, 0, f"{_HUTCH}_041"), (1, 0, f"{_HUTCH}_043"), (0, 1, f"{_HUTCH}_050"),
                       (1, 1, f"{_HUTCH}_042")])
HUTCH_DOOR = _f("hutch door", N=[(0, 0, f"{_HUTCH}_044"), (1, 0, f"{_HUTCH}_045")])


def _own(tiles):
    """{name: piece} of a tileset of ours. What is drawn from one side only looks the same from behind"""
    sides = {}
    for first, name, _, w, h, *side in tiles.pieces():
        sides.setdefault(name, {})[side[0] if side else "N"] = [
            (x, y, f"{tiles.SET}_{first + y * w + x:03d}") for y in range(h) for x in range(w)]
    return {name: _f(name, N=looks["N"], S=looks.get("S", looks["N"])) for name, looks in sides.items()}


OWN = _own(tile_farm) | {name: piece for name, piece in _own(tile_food).items() if name in ("Dairy vat", "Milk bottles")}


# Farms of several kinds: how often each comes, and what is on its four plots. After a colon: whose yard it is
# (RanchZoneDefinitions), or else chance decides (HERDS)
KINDS = {
    "mixed": (5, ("greenhouses", "field", "cattle", "poultry:chicken")),
    "dairy": (3, ("cattle:cowlarge", "milking", "fodder", "field")),
    "poultry": (3, ("poultry:chicken", "henhouses:chicken", "pen:turkey", "fodder")),
    "greenhouse": (3, ("greenhouses", "greenhouses", "seedlings", "field")),
    "livestock": (3, ("cattle:piglarge", "pen:sheeplarge", "cattle:cow", "fodder")),
    "abandoned": (2, ("wild greenhouses", "wild field", "wild cattle", "wild poultry")),
}
HERDS = "cow", "cow", "pig", "sheep"
# Rectangles of a plot: bare earth, roofs, and the yards of animals
SOIL = {"field": [(1, 1, 18, 18)], "cattle": [(1, 9, 18, 10)], "poultry": [(1, 1, 18, 11)], "pen": [(1, 1, 18, 11)],
        "milking": [(1, 11, 11, 8)], "fodder": [(1, 11, 18, 5)], "henhouses": [(1, 1, 18, 7), (1, 11, 11, 8)],
        "seedlings": [(1, 11, 12, 8)], "wild cattle": [(2, 10, 7, 4), (11, 13, 5, 4)], "wild poultry": [(3, 3, 9, 5)]}
ROOFS = {"greenhouses": [(1, 1, 18, 8), (1, 11, 18, 8)], "cattle": [(1, 1, 14, 7)], "poultry": [(1, 13, 9, 6)],
         "pen": [(1, 13, 10, 6)], "milking": [(1, 1, 16, 9)], "fodder": [(1, 1, 14, 8)], "henhouses": [(13, 11, 6, 7)],
         "seedlings": [(1, 1, 18, 8)]}
ROOFS |= {f"wild {plot}": ROOFS[plot] for plot in ("greenhouses", "cattle", "poultry")}
YARDS = {"cattle": [(1, 9, 18, 10)], "poultry": [(1, 1, 18, 11)], "pen": [(1, 1, 18, 11)],
         "henhouses": [(1, 1, 18, 7), (1, 11, 11, 8)]}


def deal(n, rng):
    """The kinds of n farms, each as often as it should come."""
    share = sum(often for often, _ in KINDS.values())
    out = [kind for kind, (often, _) in KINDS.items() for _ in range(max(1, round(often * n / share)))]
    out = (out + ["mixed"] * n)[:n]
    rng.shuffle(out)
    return out


class Farm:
    """The plan of one farm in the courtyard whose north-west square is (x0, y0) of the world."""

    def __init__(self, x0, y0, seed, kind="mixed"):
        self.x0, self.y0, self.kind = x0, y0, kind
        self.rng = random.Random(seed)
        herd = self.rng.choice(HERDS)
        self.plots = []                         # (what is there, whose yard it is, its corner)
        for what, corner in zip(self.rng.sample(KINDS[kind][1], 4), CORNERS):
            plot, _, whose = what.partition(":")
            self.plots.append((plot, whose or herd, corner))

    def place(self, corner, f=None, dx=0, dy=0):
        """-> the Place of the plot in a corner, on floor f of a building whose origin is (dx, dy)."""
        x, y, flip_x, flip_y = corner
        return Place(f, self.x0 + x - dx, self.y0 + y - dy, PLOT, PLOT, flip_x=flip_x, flip_y=flip_y)

    def rects(self, what):
        """[(plot, whose yard, rectangle in squares of the world)] of SOIL, ROOFS or YARDS"""
        return [(plot, whose, self.place(corner).rect(*r)) for plot, whose, corner in self.plots for r in what.get(plot, ())]

    def soil(self):
        """Squares of bare earth, in the world."""
        return {(x + i, y + j) for _, _, (x, y, w, h) in self.rects(SOIL) for i in range(w) for j in range(h)}

    def buildings(self):
        """What stands under a roof, in rectangles of the world."""
        return [r for _, _, r in self.rects(ROOFS)]

    def zones(self):
        """Zones for objects.lua: who the zombies were, and the animals."""
        return [("Farm", "ZombiesType", self.x0, self.y0, YARD, YARD),
                *((whose, "Ranch", *r) for _, whose, r in self.rects(YARDS))]

    def draw(self, f, dx, dy, tag):
        """Draw it on the ground floor of the building whose origin is (dx, dy)."""
        for k, (plot, _, corner) in enumerate(self.plots):
            p, name = self.place(corner, f, dx, dy), f"{tag} {k}"
            rng = random.Random(f"{tag}/{plot}/{k}")
            if plot.startswith("wild "):
                DRAW[plot[5:]](p, rng, name, wild=True)
                overgrow(p, rng)
            else:
                DRAW[plot](p, rng, name)


# ---------------------------------------------------------------------------------------
# Fences and crops
# ---------------------------------------------------------------------------------------
def enclose(p, fence, gate, x, y, w, h, gates, gaps=None):
    """A fence around a rectangle of a plot. gates: (x, y, side) squares inside it where one goes through. gaps: a
    random.Random, if parts of it have fallen down."""
    edges = [(x + i, y + j, s) for s, line in (
        ("N", [(i, 0) for i in range(w)]), ("S", [(i, h - 1) for i in range(w)]),
        ("W", [(0, j) for j in range(h)]), ("E", [(w - 1, j) for j in range(h)])) for i, j in line]
    for lx, ly, side in edges:
        ex, ey, d = p.edge(lx, ly, side)
        if gaps and gaps.random() < 0.3:
            continue
        if (lx, ly, side) in gates:
            p.f.door(ex, ey, d, tile=gate).in_fence = True
            p.f.objects[-1].frame = None
        elif (ex, ey, d) not in p.f.openings:
            p.f.furniture(fence, d, ex, ey)


def crop_row(p, crop, xs, y, rng, wild=False, young=False):
    """One kind of plant along a row, much of a size, some of them ailing. wild: few are left, and those are dead."""
    tileset, first, order = CROPS[crop]
    age = 2 if young else rng.choice((4, 5, 5, 6))
    for x in xs:
        if rng.random() < (0.7 if wild else 0.06):
            continue                            # nothing came up here
        stage = order[max(1 if young else 2, min(6, age + rng.choice((-1, 0, 0, 0, 1))))]
        health = "dead_" if wild else rng.choices(list(HEALTH), list(HEALTH.values()))[0]
        tile = f"vegetation_farming_{health}{tileset}_{first + stage:03d}"
        p.f.furniture(_f(crop, N=[(0, 0, tile)]), "N", *p.sq(x, y))


def field(p, rng, tag, wild=False):
    enclose(p, LOW_MESH, LOW_GATE, 1, 1, 18, 18, {(18, 10, "E"), (10, 18, "S")}, rng if wild else None)
    kinds = rng.sample(IN_FIELD, len(IN_FIELD))
    for k, y in enumerate((2, 4, 6, 8, 12, 14, 16)):
        crop_row(p, kinds[k], [x for x in range(2, 18) if x != 10], y, rng, wild)
    for item, x, y in ((BARREL_OF_WATER, 19, 1), (BARREL_OF_WATER, 19, 2), (COMPOST, 19, 4), (COMPOST, 19, 5),
                       (kit.CRATE, 19, 7)):
        p.furniture(item, "N", x, y)


# ---------------------------------------------------------------------------------------
# Greenhouses, 18 x 8: beds along them, a path between every two, glass all round and above
# ---------------------------------------------------------------------------------------
GH_W, GH_D = 18, 8


def greenhouse(p, y0, beds, doors, rng, tag, wild=False):
    """beds: the rows with plants. None: tables with seedlings instead"""
    r = Room(f"Greenhouse {tag}", "greenhouse", (190, 230, 200), kit.W_UTILITY, kit.F_UTILITY)
    r.roof = GLASS_ROOF
    p.fill(r, 1, y0, GH_W, GH_D)
    for lx, ly, side in doors:
        p.door(lx, ly, side, tile=kit.DOOR_YARD, frame=kit.FRAME_DARK)
    hosts = set()                               # a square can hold one window only
    for lx, ly, side in [(1 + i, y0 + j, s) for s, line in (
            ("W", [(0, j) for j in range(GH_D)]), ("E", [(GH_W - 1, j) for j in range(GH_D)]),
            ("N", [(i, 0) for i in range(GH_W)]), ("S", [(i, GH_D - 1) for i in range(GH_W)]))
            for i, j in line]:
        x, y, d = p.edge(lx, ly, side)
        if (x, y, d) not in p.f.openings and (x, y) not in hosts:
            hosts.add((x, y))
            p.window(lx, ly, side, tile=kit.WINDOW_METAL, curtains=None)
    kinds = rng.sample(UNDER_GLASS, len(UNDER_GLASS))
    for y in (0, 2, 5) if beds is None else ():
        for x in range(3, GH_W - 1, 2):
            p.furniture(OWN["Potting bench"], "N", x, y0 + y)
    for k, row in enumerate(beds or ()):
        for x in range(3, GH_W):
            p.f.paving[p.sq(x, y0 + row)] = F_SOIL
        crop_row(p, kinds[k], range(3, GH_W), y0 + row, rng, wild)
    p.furniture(kit.METAL_SHELF, "W", 1, y0 + 2)
    p.furniture(kit.TOOL_CABINET, "W", 1, y0 + 4)
    p.furniture(BARREL_OF_WATER, "W", 1, y0 + 5)


def greenhouses(p, rng, tag, wild=False):
    greenhouse(p, 1, (0, 2, 3, 5, 6), {(9, 8, "S"), (18, 5, "E")}, rng, tag + " A", wild)
    greenhouse(p, 11, (7, 5, 4, 2, 1), {(9, 11, "N"), (18, 14, "E")}, rng, tag + " B", wild)
    for x in (3, 4, 14):                        # in the lane between them
        p.furniture(rng.choice([kit.CRATE, BARREL_OF_WATER, COMPOST]), "N", x, 9)


def seedlings(p, rng, tag):
    """Where everything begins: tables with pots under glass, beds for what is to go out soon, a pump for the water."""
    greenhouse(p, 1, None, {(9, 8, "S"), (18, 5, "E")}, rng, tag)
    kinds = rng.sample(IN_FIELD + UNDER_GLASS, 7)
    for k, y in enumerate((11, 12, 14, 15, 17, 18)):
        crop_row(p, kinds[k], range(1, 13), y, rng, young=True)
    p.furniture(K.WATER_TANK, "N", 15, 11)
    p.furniture(kit.power("pump"), "N", 15, 14)
    for x, y in ((18, 11), (18, 12), (14, 11)):
        p.furniture(BARREL_OF_WATER, "N", x, y)
    for x, y in ((14, 17), (15, 17), (17, 17)):
        p.furniture(rng.choice([kit.CRATE, COMPOST]), "N", x, y)


# ---------------------------------------------------------------------------------------
# Cow shed 14 x 7 with a yard, hen run with two hutches, store
# ---------------------------------------------------------------------------------------
def cattle(p, rng, tag, wild=False):
    w, d = 14, 7
    p.fill(Room(f"Cow shed {tag}", "barn", (200, 160, 110), kit.W_UTILITY, kit.F_DIRTY,
                grime_floor=kit.GRIME_FLOOR_DARK), 1, 1, w, d)
    enclose(p, WOOD_FENCE, WOOD_GATE, 1, 9, 18, 10, {(18, 14, "E"), (7, 9, "N")}, rng if wild else None)
    p.door(7, d, "S", tile=kit.DOOR_SERVICE, frame=kit.FRAME_DARK)
    p.door(w, 4, "E", tile=kit.DOOR_SERVICE, frame=kit.FRAME_DARK)
    for x in (3, 10, 13):
        p.window(x, 1, "N", tile=kit.WINDOW, curtains=None)
        p.window(x, d, "S", tile=kit.WINDOW, curtains=None)
    for x in (4, 7, 10):                        # stalls along the far wall
        for y in (1, 2):
            ex, ey, dd = p.edge(x, y, "W")
            p.f.furniture(WOOD_FENCE, dd, ex, ey)
    for x in (2, 5, 8, 11):
        p.furniture(HAY, "N", x, 1)
        p.furniture(HAY, "N", x, 2)
    for x, y in ((1, 6), (1, 7), (2, 7), (13, 1), (14, 1)):
        p.furniture(rng.choice([K.BALE, K.BALES]), "W", x, y)
    p.furniture(kit.METAL_SHELF, "W", 1, 4)
    p.furniture(kit.CRATE, "N", 14, 7)
    for x in (3, 12):                           # in the yard
        p.furniture(K.TROUGH, "N", x, 12)
    p.furniture(K.TROUGH, "W", 1, 14)
    for x, y in ((3, 13), (4, 13), (5, 12), (12, 13), (13, 13), (14, 13), (2, 15), (2, 16)):
        p.furniture(HAY, "N", x, y)
    for x, y in ((16, 2), (17, 2), (16, 3), (17, 4)):
        p.furniture(rng.choice([K.BALE, K.BALES]), "W", x, y)
    p.furniture(COMPOST, "N", 16, 6)
    p.furniture(COMPOST, "N", 17, 6)


def hutch(p, x, y):
    corners = [p.sq(x + i, y + j) for i in (0, 1) for j in (0, 1)]
    at = min(q[0] for q in corners), min(q[1] for q in corners)
    p.f.furniture(HUTCH, "N", *at)
    p.f.furniture(HUTCH_DOOR, "N", at[0], at[1] + 1)


def poultry(p, rng, tag, wild=False):
    enclose(p, MESH, MESH_GATE, 1, 1, 18, 11, {(18, 6, "E")}, rng if wild else None)
    for x in (4, 12):
        hutch(p, x, 3)
    p.furniture(K.TROUGH, "N", 8, 8)
    p.furniture(K.TROUGH, "W", 2, 6)
    for x, y in ((8, 7), (9, 7), (10, 8), (6, 6), (14, 7), (15, 7)):
        p.furniture(HAY, "N", x, y)
    w, d, y0 = 9, 6, 13                         # the farm's store
    p.fill(Room(f"Farm store {tag}", "farmstorage", (180, 160, 120), kit.W_UTILITY, kit.F_UTILITY), 1, y0, w, d)
    p.door(w, y0 + 2, "E", tile=kit.DOOR_SERVICE, frame=kit.FRAME_DARK)
    p.window(3, y0, "N", tile=kit.WINDOW, curtains=None)
    p.window(5, y0 + d - 1, "S", tile=kit.WINDOW, curtains=None)
    for x in (5, 7):
        p.furniture(kit.METAL_SHELF, "N", x, y0)
    for x in (1, 7):
        p.furniture(kit.METAL_SHELF, "S", x, y0 + d - 1)
    p.furniture(kit.METAL_SHELF, "W", 1, y0 + 1)
    p.furniture(kit.TOOL_CABINET, "W", 1, y0 + 3)
    for x, y in ((3, y0 + 3), (4, y0 + 3), (6, y0 + 2)):
        p.furniture(rng.choice([kit.CRATE, kit.BOXES]), "N", x, y)
    for x, y in ((12, 14), (13, 14), (12, 15), (15, 17)):
        p.furniture(rng.choice([K.BALE, K.BALES]), "W", x, y)
    p.furniture(BARREL_OF_WATER, "N", 11, 18)


# ---------------------------------------------------------------------------------------
# What only some farms have
# ---------------------------------------------------------------------------------------
def shed(p, label, internal, x, y, w, h, doors, windows=()):
    """A building with its doors, (x, y, side), and windows."""
    p.fill(Room(label, internal, (200, 160, 110), kit.W_UTILITY, kit.F_DIRTY, grime_floor=kit.GRIME_FLOOR_DARK), x, y, w, h)
    for at in doors:
        p.door(*at, tile=kit.DOOR_SERVICE, frame=kit.FRAME_DARK)
    for at in windows:
        p.window(*at, tile=kit.WINDOW, curtains=None)


def row(p, name, xs, y, side="N"):
    for x in xs:
        p.furniture(OWN[name] if isinstance(name, str) else name, side, x, y)


def milking(p, rng, tag):
    """The cows come in from a yard in the south. Next door the milk cools in vats, and the cans wait outside."""
    shed(p, f"Milking shed {tag}", "barn", 1, 1, 11, 9, [(4, 9, "S"), (9, 9, "S")],
         [(x, 1, "N") for x in (3, 6, 10)] + [(6, 9, "S")])
    shed(p, f"Milk room {tag}", "khruschdairy", 12, 1, 5, 9, [(12, 6, "W"), (16, 6, "E")], [(14, 1, "N"), (14, 9, "S")])
    for y in (1, 5):
        row(p, "Milking stall", (2, 4, 6, 8), y)
        for x in rng.sample(range(2, 10), 5):
            p.furniture(HAY, "N", x, y + 1)
    row(p, BARREL_OF_WATER, (1,), 8)
    row(p, K.BALE, (1,), 9)
    row(p, "Dairy vat", (12, 15), 1)
    row(p, "Milk cans", (14, 16), 4)
    row(p, kit.SINK_BIG, (13,), 9, "S")
    row(p, K.STEEL_COUNTER, (15,), 9, "S")
    row(p, "Milk bottles", (16,), 9)
    enclose(p, WOOD_FENCE, WOOD_GATE, 1, 11, 11, 8, {(6, 11, "N"), (11, 15, "E")})
    row(p, K.TROUGH, (2, 8), 17)
    for x in rng.sample(range(2, 11), 5):
        p.furniture(HAY, "N", x, rng.choice((13, 14)))
    row(p, "Milk cans", (14, 15, 17), 12)           # for the cart that takes them
    row(p, kit.PALLET, (14, 16), 14)
    row(p, kit.CRATE, (14, 15), 16)
    row(p, K.PARK_BENCH, (14,), 18, "S")


def fodder(p, rng, tag):
    """A barn full of straw, and three bins with grain in front of it."""
    shed(p, f"Hay barn {tag}", "barn", 1, 1, 14, 8, [(4, 8, "S"), (11, 8, "S"), (14, 5, "E")],
         [(x, 1, "N") for x in (2, 5, 9, 12)])
    for x in range(1, 15):
        for y in range(1, 1 + rng.choice((1, 2, 2, 2, 3, 3, 3))):
            p.furniture(K.BALES if y < 3 or rng.random() < 0.5 else K.BALE, "N", x, y)
    for x in rng.sample(range(2, 14), 6):
        p.furniture(HAY, "N", x, rng.choice((4, 5, 6)))
    row(p, kit.PALLET_FULL, (1, 2), 7)
    row(p, kit.METAL_SHELF, (7,), 8, "S")
    row(p, "Grain bin", (2, 8, 14), 12)
    row(p, "Feed hopper", (6, 12), 12)
    for x, y in ((6, 14), (12, 14), (17, 2), (18, 2), (17, 6)):
        p.furniture(rng.choice([kit.CRATE, kit.PALLET_FULL, K.BALES]), "N", x, y)
    row(p, "Hay rack", (2, 5, 11), 17)
    row(p, BARREL_OF_WATER, (17, 18), 17)


def henhouses(p, rng, tag):
    """Two more runs, and a room where the eggs are sorted."""
    enclose(p, MESH, MESH_GATE, 1, 1, 18, 7, {(18, 4, "E")})
    enclose(p, MESH, MESH_GATE, 1, 11, 11, 8, {(11, 15, "E")})
    for x, y in ((3, 2), (9, 2), (15, 2), (3, 12), (8, 12)):
        hutch(p, x, y)
    row(p, "Feed hopper", (6, 12), 5)
    row(p, "Feed hopper", (6,), 16)
    row(p, K.TROUGH, (8,), 6)
    row(p, K.TROUGH, (2,), 17)
    for x, y in ((2, 5), (4, 6), (10, 5), (14, 6), (16, 5), (4, 15), (8, 17), (10, 15)):
        p.furniture(HAY, "N", x, y)
    for x in (2, 3, 7, 14):                         # in the lane between them
        p.furniture(rng.choice([kit.CRATE, kit.PALLET_FULL, BARREL_OF_WATER]), "N", x, 9)
    shed(p, f"Egg room {tag}", "khruscheggs", 13, 11, 6, 7, [(18, 14, "E"), (13, 14, "W")],
         [(15, 11, "N"), (17, 11, "N"), (16, 17, "S")])
    row(p, "Egg trays", (14, 15, 17), 11)
    row(p, K.FRIDGE_STEEL, (13, 14), 17, "S")
    row(p, kit.METAL_SHELF, (16,), 17, "S")
    row(p, K.BIG_TABLE, (15,), 14)
    row(p, K.CHAIR_PLAIN, (15, 16), 15, "S")


def pen(p, rng, tag):
    """A fold for sheep or turkeys, with a shelter to the south of it."""
    enclose(p, WOOD_FENCE, WOOD_GATE, 1, 1, 18, 11, {(18, 6, "E"), (6, 11, "S")})
    row(p, "Hay rack", (3, 8, 13), 2)
    row(p, K.TROUGH, (4, 11), 7)
    for x, y in ((3, 3), (4, 3), (9, 3), (14, 3), (13, 4), (6, 5), (15, 9), (2, 9)):
        p.furniture(HAY, "N", x, y)
    shed(p, f"Shelter {tag}", "barn", 1, 13, 10, 6, [(6, 13, "N"), (10, 16, "E")],
         [(3, 13, "N"), (9, 13, "N"), (3, 18, "S"), (8, 18, "S")])
    for x in range(1, 6):
        p.furniture(K.BALES if x < 4 else K.BALE, "N", x, 13)
    for x, y in ((2, 15), (4, 16), (7, 16), (8, 14), (3, 17)):
        p.furniture(HAY, "N", x, y)
    row(p, kit.WORKBENCH, (1,), 18, "S")
    row(p, kit.TOOL_CABINET, (5,), 18, "S")
    row(p, kit.METAL_SHELF, (9,), 18, "S")
    row(p, "Feed hopper", (13, 14), 14)
    for x, y in ((13, 17), (14, 17), (16, 17), (17, 14)):
        p.furniture(rng.choice([kit.CRATE, K.BALES, kit.PALLET]), "N", x, y)


def overgrow(p, rng):
    """Nobody has been here for a long time."""
    busy = {at for at in p.f.pieces}
    for y in range(PLOT - 1):
        for x in range(PLOT - 1):
            at, under = p.sq(x, y), p.f.room_at(*p.sq(x, y))
            if at in busy or rng.random() > (0.3 if under is None else 0.14):
                continue
            some = rng.random()
            if some < 0.07 and under is None and 1 < x < 17 and 1 < y < 17:
                for part in rng.choice(K.TREES):
                    p.furniture(part, "N", x, y)
            else:
                p.furniture(rng.choice(K.BUSHES) if some < 0.3 and under is None else rng.choice(K.TUFTS[:6]), "N", x, y)


DRAW = {"greenhouses": greenhouses, "field": field, "cattle": cattle, "poultry": poultry, "seedlings": seedlings,
        "milking": milking, "fodder": fodder, "henhouses": henhouses, "pen": pen}
