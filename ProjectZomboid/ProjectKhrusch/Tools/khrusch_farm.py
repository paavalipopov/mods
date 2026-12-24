"""A courtyard that is a farm: two greenhouses, a vegetable field, a cow shed with its yard, a hen run.

Four plots of 20 x 20 around the crossing of the courtyard's paths, shuffled from farm to farm. Each is drawn
with the paths to its east and south, and mirrored into its corner.

The game makes the real thing of what stands here when it first loads (media/lua/server/Map/MapObjects):
crops grow and can be picked, troughs hold feed, hens live in the hutches. Crops grow at any time of the year
in a room with "greenhouse" in its name. The animals come from the "Ranch" zones in objects.lua."""
import random

import kit
import kit_places as K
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


class Farm:
    """The plan of one farm in the courtyard whose north-west square is (x0, y0) of the world."""

    def __init__(self, x0, y0, seed):
        self.x0, self.y0 = x0, y0
        self.rng = random.Random(seed)
        self.plots = dict(zip(self.rng.sample(["greenhouses", "field", "cattle", "poultry"], 4), CORNERS))
        self.herd = self.rng.choice(["cow", "cow", "pig", "sheep"])

    def place(self, plot, f=None, dx=0, dy=0):
        """-> the Place of a plot, on floor f of a building whose origin is (dx, dy)."""
        x, y, flip_x, flip_y = self.plots[plot]
        return Place(f, self.x0 + x - dx, self.y0 + y - dy, PLOT, PLOT, flip_x=flip_x, flip_y=flip_y)

    def rect(self, plot, lx, ly, w, h):
        """A rectangle of a plot, in squares of the world."""
        return self.place(plot).rect(lx, ly, w, h)

    def soil(self):
        """Squares of bare earth, in the world."""
        rects = [self.rect("field", 1, 1, 18, 18), self.rect("cattle", 1, 9, 18, 10),
                 self.rect("poultry", 1, 1, 18, 11)]
        return {(x + i, y + j) for x, y, w, h in rects for i in range(w) for j in range(h)}

    def buildings(self):
        """What stands under a roof, in rectangles of the world."""
        return [self.rect("greenhouses", 1, 1, GH_W, GH_D), self.rect("greenhouses", 1, 11, GH_W, GH_D),
                self.rect("cattle", 1, 1, 14, 7), self.rect("poultry", 1, 13, 9, 6)]

    def zones(self):
        """Zones for objects.lua: who the zombies were, and the animals."""
        return [("Farm", "ZombiesType", self.x0, self.y0, YARD, YARD),
                (self.herd, "Ranch", *self.rect("cattle", 1, 9, 18, 10)),
                ("chicken", "Ranch", *self.rect("poultry", 1, 1, 18, 11))]

    def draw(self, f, dx, dy, tag):
        """Draw it on the ground floor of the building whose origin is (dx, dy)."""
        for plot in self.plots:
            DRAW[plot](self.place(plot, f, dx, dy), random.Random(f"{tag}/{plot}"), tag)


# ---------------------------------------------------------------------------------------
# Fences and crops
# ---------------------------------------------------------------------------------------
def enclose(p, fence, gate, x, y, w, h, gates):
    """A fence around a rectangle of a plot. gates: (x, y, side) squares inside it where one goes through."""
    edges = [(x + i, y + j, s) for s, line in (
        ("N", [(i, 0) for i in range(w)]), ("S", [(i, h - 1) for i in range(w)]),
        ("W", [(0, j) for j in range(h)]), ("E", [(w - 1, j) for j in range(h)])) for i, j in line]
    for lx, ly, side in edges:
        ex, ey, d = p.edge(lx, ly, side)
        if (lx, ly, side) in gates:
            p.f.door(ex, ey, d, tile=gate).in_fence = True
            p.f.objects[-1].frame = None
        elif (ex, ey, d) not in p.f.openings:
            p.f.furniture(fence, d, ex, ey)


def crop_row(p, crop, xs, y, rng):
    """One kind of plant along a row, much of a size, some of them ailing."""
    tileset, first, order = CROPS[crop]
    age = rng.choice((4, 5, 5, 6))
    for x in xs:
        if rng.random() < 0.06:
            continue                            # nothing came up here
        stage = order[max(2, min(6, age + rng.choice((-1, 0, 0, 0, 1))))]
        health = rng.choices(list(HEALTH), list(HEALTH.values()))[0]
        tile = f"vegetation_farming_{health}{tileset}_{first + stage:03d}"
        p.f.furniture(_f(crop, N=[(0, 0, tile)]), "N", *p.sq(x, y))


def field(p, rng, tag):
    enclose(p, LOW_MESH, LOW_GATE, 1, 1, 18, 18, {(18, 10, "E"), (10, 18, "S")})
    kinds = rng.sample(IN_FIELD, len(IN_FIELD))
    for k, y in enumerate((2, 4, 6, 8, 12, 14, 16)):
        crop_row(p, kinds[k], [x for x in range(2, 18) if x != 10], y, rng)
    for item, x, y in ((BARREL_OF_WATER, 19, 1), (BARREL_OF_WATER, 19, 2), (COMPOST, 19, 4), (COMPOST, 19, 5),
                       (kit.CRATE, 19, 7)):
        p.furniture(item, "N", x, y)


# ---------------------------------------------------------------------------------------
# Greenhouses, 18 x 8: beds along them, a path between every two, glass all round and above
# ---------------------------------------------------------------------------------------
GH_W, GH_D = 18, 8


def greenhouse(p, y0, beds, doors, rng, tag):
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
    for k, row in enumerate(beds):
        for x in range(3, GH_W):
            p.f.paving[p.sq(x, y0 + row)] = F_SOIL
        crop_row(p, kinds[k], range(3, GH_W), y0 + row, rng)
    p.furniture(kit.METAL_SHELF, "W", 1, y0 + 2)
    p.furniture(kit.TOOL_CABINET, "W", 1, y0 + 4)
    p.furniture(BARREL_OF_WATER, "W", 1, y0 + 5)


def greenhouses(p, rng, tag):
    greenhouse(p, 1, (0, 2, 3, 5, 6), {(9, 8, "S"), (18, 5, "E")}, rng, tag + " A")
    greenhouse(p, 11, (7, 5, 4, 2, 1), {(9, 11, "N"), (18, 14, "E")}, rng, tag + " B")
    for x in (3, 4, 14):                        # in the lane between them
        p.furniture(rng.choice([kit.CRATE, BARREL_OF_WATER, COMPOST]), "N", x, 9)


# ---------------------------------------------------------------------------------------
# Cow shed 14 x 7 with a yard, hen run with two hutches, store
# ---------------------------------------------------------------------------------------
def cattle(p, rng, tag):
    w, d = 14, 7
    p.fill(Room(f"Cow shed {tag}", "barn", (200, 160, 110), kit.W_UTILITY, kit.F_DIRTY,
                grime_floor=kit.GRIME_FLOOR_DARK), 1, 1, w, d)
    enclose(p, WOOD_FENCE, WOOD_GATE, 1, 9, 18, 10, {(18, 14, "E"), (7, 9, "N")})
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


def poultry(p, rng, tag):
    enclose(p, MESH, MESH_GATE, 1, 1, 18, 11, {(18, 6, "E")})
    for x in (4, 12):
        corners = [p.sq(x + i, 3 + j) for i in (0, 1) for j in (0, 1)]
        at = min(q[0] for q in corners), min(q[1] for q in corners)
        p.f.furniture(HUTCH, "N", *at)
        p.f.furniture(HUTCH_DOOR, "N", at[0], at[1] + 1)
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


DRAW = {"greenhouses": greenhouses, "field": field, "cattle": cattle, "poultry": poultry}
