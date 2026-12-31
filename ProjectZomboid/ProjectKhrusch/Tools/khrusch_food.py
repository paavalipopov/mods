"""Пищевой комбинат. Four production rooms around a freight aisle on each floor."""
import random

import kit
import kit_places as K
import khrusch_bakery as B
import khrusch_factory as F
import khrusch_gen as G
import tile_food as tiles
from khrusch_gen import CROSS, WING_L, Place

START = (24, 24, 0)
EQUIPMENT = {
    name: kit._f(name, N=[(x, y, f"{tiles.SET}_{first + y*w + x:03d}")
                          for y in range(h) for x in range(w)])
    for first, name, _, w, h in tiles.pieces()
} | B.EQUIPMENT


def row(p, x, y, *items):
    for i, item in enumerate(items):
        if item is not None:
            p.furniture(EQUIPMENT[item] if isinstance(item, str) else item, "N", x+i, y)


def vats(p, x, y, rng):
    for dy in (0, 6, 12):
        row(p, x, y+dy, "Dairy vat", None, kit.SWITCHGEAR, None, None, "Dairy vat")
        row(p, x, y+dy+3, kit.SINK_BIG, K.STEEL_COUNTER, None, None, None, K.STEEL_COUNTER, K.SCALE)


def ovens(p, x, y, rng):
    for dy in (2, 10):
        for i in range(7):
            if i in (0, 6):
                for j in (0, 1):
                    row(p, x+i, y+dy+j, kit.BELT)
            else:
                row(p, x+i, y+dy, "Oven end" if i in (1, 5) else "Oven")
        row(p, x, y+dy-2, "Empty trolley", None, "Empty trolley", None, None, "Bread trolley")
        row(p, x, y+dy+4, kit.SWITCHGEAR, None, None, K.FIRE_CART, None, "Bread trolley")


def store(item):
    def racks(p, x, y, rng):
        for dy in (1, 5, 9, 13):
            for i in ((0, 2, 5) if item is kit.METAL_SHELF else (0, 1, 3, 4, 5, 6)):
                if rng.randrange(8):
                    row(p, x+i, y+dy, item)
        row(p, x, y+16, K.STEEL_COUNTER, K.SCALE, None, None, kit.CRATE, None, kit.PALLET)
    return racks


def line(work, finish, stock, output):
    def stations(p, x, y, rng):
        for dy in (1, 7, 13):
            row(p, x, y+dy, stock, None, work, K.STEEL_COUNTER, finish, None, output)
            row(p, x, y+dy+2, kit.SINK_BIG, K.STEEL_COUNTER, None, K.SCALE, K.STEEL_COUNTER,
                None, output if rng.randrange(3) else None)
    return stations


def bottle(p, x, y, rng):
    for dy in (1, 7, 13):
        row(p, x, y+dy, "Milk bottles", *([kit.BELT]*5), "Milk bottles")
        row(p, x, y+dy+2, kit.SINK_BIG, K.STEEL_COUNTER, None, "Milk bottles",
            K.STEEL_COUNTER, None, kit.CRATE)


cold = store(K.FRIDGE_STEEL)
cheese = store("Cheese rack")
sausage = store("Sausage rack")
dry = store(kit.METAL_SHELF)
pallets = store(kit.PALLET_FULL)
cut = line("Cutting block", "Cutting block", K.FRIDGE_STEEL, K.STEEL_COUNTER)
grind = line("Cutting block", "Mincer", K.FRIDGE_STEEL, K.FRIDGE_STEEL)
dumplings = line("Dough table", "Pelmeni trays", K.FRIDGE_STEEL, K.FRIDGE_STEEL)
stuff = line("Sausage press", "Sausage press", K.FRIDGE_STEEL, "Sausage rack")
smoke = line("Smoking chamber", "Smoking chamber", "Sausage rack", "Sausage rack")
pack = line("Wrapping table", "Wrapping table", kit.CRATE, kit.PALLET_FULL)
wash = line(kit.SINK_BIG, kit.SINK_BIG, kit.CRATE, kit.PALLET)

# North-west, north-east, south-west, south-east. Each room has two seven-square bays.
# The names of the rooms are our own, because vanilla's shops and kitchens are packed with food
# (ProjectKhrusch_Loot.lua, ProjectKhrusch_IndoorZombies.lua).
FREIGHT, BREAD, MEAT, SAUSAGE, DAIRY = (f"khrusch{what}" for what in ("freight", "bread", "meat", "sausage", "dairy"))
PLAN = [
    [("Receiving", FREIGHT, pallets, dry), ("Crate wash", FREIGHT, wash, dry),
     ("Bread dispatch", BREAD, B.packing, B.packing), ("Chilled dispatch", SAUSAGE, cold, pack)],
    [("Filling", MEAT, stuff, stuff), ("Smoke room", SAUSAGE, smoke, smoke),
     ("Cooling", SAUSAGE, sausage, cold), ("Sausage packing", SAUSAGE, sausage, pack)],
    [("Meat chill", MEAT, cold, cold), ("Butchery", MEAT, cut, cut),
     ("Mincing", MEAT, grind, grind), ("Pelmeni", MEAT, dumplings, cold)],
    [("Milk reception", DAIRY, vats, wash), ("Pasteurisation", DAIRY, vats, vats),
     ("Bottling", DAIRY, bottle, pack), ("Cheese ripening", DAIRY, cheese, cheese)],
    [("Dough", BREAD, B.mixing, B.resting), ("Proofing", BREAD, B.shaping, B.shaping),
     ("Tunnel ovens", BREAD, ovens, ovens), ("Bread cooling", BREAD, store("Bread trolley"), B.packing)],
    [("Flour store", BREAD, store("Flour pallet"), store("Flour pallet")),
     ("Sifting", BREAD, B.flour, B.flour), ("Dry stores", BREAD, dry, pallets),
     ("Weighing", BREAD, B.flour, store("Flour pallet"))],
]


def hall(p, level, seed):
    for x in (1, 23, 47):
        for y in (1, 23, 47):
            if (x, y) != (23, 23):
                row(p, x, y, kit.COLUMN_LAMP)
    # Static freight doors. Raw goods travel on the west side, finished goods on the east.
    for x in (5, 41):
        row(p, x, 22, "Freight doors")
    for i, (name, loot, left, right) in enumerate(PLAN[level]):
        x, y = 2 + 25*(i % 2), 2 + 25*(i // 2)
        q = F.sub(p, x, y, 20, 20)
        q.fill(kit.Room(name, loot, (177, 193, 182), kit.W_LAUNDRY, kit.F_FACTORY), 0, 0, 20, 20)
        for end, side in ((0, "N"), (19, "S")):
            for d in (9, 10):
                q.door(d, end, side, tile=kit.DOOR_SECTION, frame=kit.FRAME_DARK)
        rng = random.Random(f"{seed}/food/{level}/{i}")
        left(q, 1, 1, rng)
        right(q, 12, 1, rng)
        for dy in (4, 14):
            row(q, 8, dy, kit.COLUMN_LAMP)
            row(q, 11, dy, kit.COLUMN_LAMP)
        # Keep the shift board and clock visible from the central aisle.
        row(q, 5, 0, K.PINBOARD)
        row(q, 12, 0, K.CLOCK)
        if right in (wash, pack, stuff, cut, grind, smoke, cold):
            row(q, 15, 0, K.STEEL_COUNTER, kit.SINK_BIG, K.STEEL_COUNTER)
            row(q, 16, 0, K.SOAP)
        else:
            row(q, 16, 0, K.COAT_HOOKS)
        B.light(q, [(8, 0), (11, 0)], (9, 0))
        B.light(p, [(x+8, y+20), (x+11, y+20)], (x+9, y+20))


def factory(b, hx, hy, floors, seed="food", names=None):
    if not 1 <= floors <= 6:
        raise ValueError("The food complex needs one to six floors.")
    rooms = kit.factory_rooms()
    rooms["hall"] = kit.Room("Freight gallery", FREIGHT, (186, 172, 145), kit.W_LAUNDRY, kit.F_FACTORY)
    rooms["corridor"] = kit.Room("Staff corridor", "hall", (140, 170, 160), kit.W_LAUNDRY, kit.F_FACTORY)
    well = kit.rooms()["well"]
    for level, f in enumerate(b.floors[:floors]):
        p = Place(f, hx, hy, WING_L, WING_L)
        p.fill(rooms["hall"], 0, 0, WING_L, WING_L)
        for side in "NSWE":
            B.wing(f, side, hx, hy, level, rooms, seed, names and names[side])
        hall(p, level, seed)
        for side in "NS":
            G.stair_core(f, level, floors-1, *F.core_at(side, hx, hy), {"well": well}, rail=F.RAIL)
    return rooms


def build_factory(floors=6, seed="food"):
    b = G.new_building(WING_L + 2*CROSS, WING_L + 2*CROSS, floors)
    shared = kit.rooms()
    for level, f in enumerate(b.floors):
        for x in (0, CROSS + WING_L):
            for y in (0, CROSS + WING_L):
                G.crossing(f, level, floors-1, x, y, shared)
    factory(b, CROSS, CROSS, floors, seed)
    return b
