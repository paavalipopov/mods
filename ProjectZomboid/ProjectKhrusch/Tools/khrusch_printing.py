"""Printing house. The press hall spans six floors beside a stack of workshops."""
import random

import kit
import kit_places as K
import khrusch_places as P
import switches
import tile_pieces
import tile_printing
from khrusch_gen import Place
from khrusch_hall import HALL, alone, cores, fences, row, wing
from tbx import Room

START = 20, 23, 0
CROSSINGS = {0: 23, 3: 9, 5: 37}


def equipment():
    looks = tile_pieces.looks(tile_printing)
    # The feed reel ends below Б. The painter omits the four blank tiles above it.
    upper = looks["Rotary press", 1]
    for side, tiles in upper.items():
        upper[side] = [tile for tile in tiles if tile[1] < 2]
    return {key: kit._f(key[0], **sides) for key, sides in looks.items()}


PARTS = equipment()
# Made here for shop windows. Scripts move some of them, so the path between the rows stays clear.
MANNEQUINS = [(x, y, 1) for y in (32, 36, 40) for x in (28, 31, 34)]
FAR = (
    [("books", 3), ("office", 2), ("cloak", 1), ("wc", 1)],
    [("toys", 2), ("furniture", 3), ("staff", 1), ("wc", 1)],
    [("workclothes", 2), ("showers", 2), ("changing", 2), ("wc", 1)],
    [("dining", 3), ("kitchen", 2), ("drystore", 1), ("wc", 1)],
    [("typists", 2), ("copying", 2), ("archive", 2), ("wc", 1)],
    [("director", 1), ("secretary", 1), ("meetings", 2), ("accounts", 2), ("wc", 1)],
)
NEAR = ("furniture", "toys", "tailor", "books", "drawingoffice", "archive")
TRADE = (("Showroom and dispatch", "furniturestore"), ("Toys", "toystore"),
         ("Joinery", "carpentryworkshop"), ("Binding", "bookstore"),
         ("Composition", "officestorage"), ("Paper store", "factorystorage"))


def wings(f, level, hx, hy, seed, names, stairs):
    for i, side in enumerate("NSWE"):
        shop = NEAR[level]
        if side == "N":
            near = [("stairs", 1), (shop, 2), ("store", 2), ("lobby", 1), ("staff", 1)]
        elif side == "S":
            near = [("cleaner", 1), ("workshop", 2), (shop, 2), ("lobby", 1), ("stairs", 1)]
        elif side == "E":
            near = [(shop, 3), ("lobby", 1), ("tools", 2), ("staff", 1)]
        elif level in CROSSINGS:
            bay = (CROSSINGS[level]-2) // 7
            near = [("store", bay), ("lobby", 1), ("machineshop", 6-bay)]
        else:
            near = [("engineer", 2), ("instruments", 2), ("electricians", 2), ("cleaner", 1)]
        wing(f, level, side, hx, hy, (FAR[(level+i) % 6], near), "printing",
             seed, names and names[side], stairs)


def hall(p, level, rooms):
    p.fill(rooms["void" if level else "press"], 0, 0, 24, HALL)
    if level < 2:
        for y in (3, 13, 27, 39):
            if level:
                # A steel service deck inside each machine supports its upper rollers.
                for x in (3, 13):
                    p.fill(rooms["frame"], x, y, 4, 2)
            row(p, PARTS["Rotary press", level], [3, 13], y)
            if not level:
                for x in (3, 13):
                    row(p, PARTS["Paper roll", 0], [x, x+1, x+3], y+5)
                    row(p, kit.BELT, range(x+4, x+8), y+1)
                    row(p, PARTS["Book stacks", 0], [x+8], y+1)
                    row(p, K.FIRE_CART, [x+6], y+5)
    if level == 0:
        for y in (1, 11, 22, 34, 47):
            row(p, kit.COLUMN_LAMP, [1, 11, 22], y)
        for k in range(3, 49, 7):
            p.furniture(kit.EMERGENCY_LAMP, "W", 0, k)
        for k in (3, 10, 17):
            p.furniture(kit.EMERGENCY_LAMP, "N", k, 0)
        switches.place_in(p, 0, 20, 3, 7, (0, 23))
    elif level in CROSSINGS:
        y = CROSSINGS[level]
        p.fill(rooms["bridge"], 0, y-1, 24, 3)
        row(p, kit.COLUMN_LAMP, [5, 16], y-1)
        switches.place_in(p, 0, y+1, 1, 1, (0, y))
    elif level == 4:
        for side, y in (("N", 16), ("S", 29)):
            row(p, kit.power("crane rail"), range(24), y, side)
        row(p, kit.power("bridge crane"), [12], 16)


def flat(p):
    # The south and east sides of the showroom set face the customers.
    p.fill(Room("Model flat", "furniturestore", (187, 152, 110),
                kit.W_LIVING, kit.F_LIVING), 27, 5, 9, 10)
    p.f.wall(*p.sq(27, 15), "W", 9)
    p.f.wall(*p.sq(36, 5), "N", 10)
    row(p, kit.SOFA, [28], 5)
    row(p, K.PALE_BOOKCASE, [30, 31], 5)
    row(p, kit.BED_SINGLE, [34], 5)
    row(p, K.STEEL_COUNTER, [33], 5)
    row(p, K.LIBRARY_LAMP, [33], 5)
    row(p, kit.ARMCHAIR, [27], 7, "W")
    row(p, kit.COFFEE_TABLE, [29], 7)
    row(p, K.STEEL_COUNTER, [32], 8)
    row(p, kit.TV, [32], 8)
    row(p, K.FRIDGE_STEEL, [27], 10, "W")
    row(p, K.STEEL_COUNTER, [27], 11, "W")
    row(p, kit.KITCHEN_TABLE, [30, 31], 12)
    row(p, K.CHAIR_PLAIN, [30, 31], 13, "S")
    row(p, K.CLOCK, [27], 9, "W")
    switches.place_in(p, 27, 5, 9, 10, (27, 14))


def workshop(p, level, rng):
    label, loot = TRADE[level]
    p.fill(Room(label, loot, (195, 175, 140), kit.W_FACTORY, kit.F_FACTORY), 24, 0, 25, HALL)
    if level in CROSSINGS:
        y = CROSSINGS[level]
        p.door(24, y, "W", tile=kit.DOOR_SECTION, frame=kit.FRAME_DARK)
    for y in range(0, 49, 7):
        for k in (1, 2, 4, 5):
            if abs(y+k-CROSSINGS.get(level, -5)) > 1:
                p.window(24, y+k, "W", tile=kit.WINDOW_METAL, curtains=None)
        p.furniture(kit.EMERGENCY_LAMP, "W", 24, y+3)
    for x in (24, 31, 45):
        p.furniture(kit.EMERGENCY_LAMP, "N", x, 0)
    for y in (1, 11, 22, 33, 47):
        row(p, kit.COLUMN_LAMP, [25, 36, 47], y)

    # Two work islands either side of the straight route from the north lobby.
    for x in (27, 39):
        for y in (3, 6, 12, 16, 19, 26, 30, 34, 40, 44):
            if not level and x == 27 and y < 16:
                continue
            if level == 1 and x == 27 and y >= 30:
                continue
            if level == 2 and x == 39:
                row(p, K.SEWING_MACHINE, [x, x+3], y)
                row(p, K.CHAIR_PLAIN, [x, x+3], y+1, "S")
                row(p, kit.SOFA if y%2 else kit.ARMCHAIR, [x+6], y)
            elif level == 2 and y in (3, 16, 30, 40):
                row(p, kit.BANDSAW, [x], y)
                row(p, kit.VICE_BENCH, [x+3], y)
                row(p, kit.TOOL_CABINET, [x+6], y)
            elif level == 4 and x == 39 and y in (6, 16, 26, 34, 44):
                row(p, K.FILES, [x, x+1, x+6, x+7], y)
                row(p, K.OFFICE_DESK, [x+3], y)
                row(p, K.LIBRARY_LAMP, [x+3], y)
                row(p, K.OFFICE_CHAIR, [x+4], y+1, "S")
            elif level == 3 and y in (12, 30, 40):
                row(p, kit.METAL_SHELF, [x, x+3], y)
                row(p, PARTS["Book stacks", 0], [x+6, x+7], y)
            elif level == 5:
                for dx in (0, 1, 3, 4, 6, 7):
                    row(p, kit.PALLET if rng.randrange(7) == 0 else PARTS["Paper roll", 0], [x+dx], y)
            elif not level:
                row(p, kit.METAL_SHELF, [x, x+3], y)
                row(p, kit.PALLET_FULL, [x+6], y)
                row(p, kit.CRATE, [x+7], y)
            else:
                name = ("", "Toy cars", "Joinery bench", "Binding press", "Type case")[level]
                row(p, PARTS[name, 0], [x, x+3, x+6], y)
                row(p, PARTS["Book stacks", 0] if level >= 3 else kit.CRATE, [x+1, x+7], y)
                row(p, K.CHAIR_PLAIN, [x, x+3, x+6], y+1, "S")
    if not level:
        flat(p)
    if level == 1:
        row(p, K.RED_TABLE, [28, 31, 34], 44)
        row(p, PARTS["Toy cars", 0], [27, 35], 30)
        for x, y, _ in MANNEQUINS:
            p.furniture(rng.choice(K.DUMMIES), rng.choice("NESW"), x, y)
    switches.place_in(p, 34, 0, 7, 3, (37, 0))
    if level in CROSSINGS:
        y = CROSSINGS[level]
        switches.place_in(p, 24, y-2, 2, 5, (24, y))


def house(b, hx, hy, floors, seed="printing", names=None):
    rooms = dict(void=P.open_space(kit.W_UTILITY), well=kit.rooms()["well"],
                 stairs=Room("Print stairs", "hallway", (140, 160, 150), kit.W_UTILITY, kit.F_UTILITY),
                 frame=Room("Press frame", "empty", (90, 105, 110), None, kit.F_BRIDGE),
                 press=Room("Press hall", "factorystorage", (180, 160, 130), kit.W_FACTORY, kit.F_FACTORY),
                 bridge=Room("Bridge", "hallway", (150, 150, 130), kit.W_UTILITY, kit.F_BRIDGE))
    for level, f in enumerate(b.floors[:floors]):
        wings(f, level, hx, hy, seed, names, rooms["stairs"])
        p = Place(f, hx, hy, HALL, HALL)
        hall(p, level, rooms)
        workshop(p, level, random.Random(f"{seed}/printing/{level}"))
        fences(p, [rooms["bridge"], rooms["frame"]], rooms["void"], bare=[rooms["frame"]])
        cores(f, level, floors, hx, hy, rooms["well"])
    return rooms


def build_house(floors=6, seed="printing"):
    return alone(house, floors, seed)
