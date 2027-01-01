"""Radio plant. Each upper floor connects the test tower to a different pair of wings."""
import random

import kit
import kit_places as K
import khrusch_places as P
import switches
import tile_pieces
import tile_radio
from khrusch_gen import Place
from khrusch_hall import HALL, alone, cores, fences, row, wing
from tbx import Room

START = 23, 13, 0
SIDES = ("NWSE", "NW", "WE", "NS", "WS", "NE")
DOOR = {"N": (23, 16), "W": (16, 23), "E": (32, 23), "S": (23, 32)}
WORK = ("Valve radio", "Coil winder", "Soldering station", "Picture tube", "Television test", "Transmitter")
PARTS = {name: kit._f(name, **sides) for (name, _), sides in tile_pieces.looks(tile_radio).items()}
FAR = (
    [("electronics", 3), ("tvrepair", 2), ("cloak", 1), ("wc", 1)],
    [("changing", 2), ("showers", 2), ("workclothes", 2), ("wc", 1)],
    [("laboratory", 3), ("instruments", 2), ("staff", 1), ("wc", 1)],
    [("dining", 3), ("kitchen", 2), ("drystore", 1), ("wc", 1)],
    [("engineer", 2), ("drawingoffice", 3), ("drawings", 1), ("wc", 1)],
    [("director", 1), ("secretary", 1), ("meetings", 2), ("accounts", 2), ("wc", 1)],
)
NEAR = ("electronics", "cablestore", "electricians", "laboratory", "tvrepair", "radioroom")


def wings(f, level, hx, hy, seed, names, stairs):
    for i, side in enumerate("NSWE"):
        centre = "lobby" if side in SIDES[level] else "store"
        near = [("stairs" if side == "N" else "cleaner", 1), (NEAR[level], 2),
                (centre, 1), (NEAR[(level+i+1) % 6], 2), ("stairs" if side == "S" else "staff", 1)]
        wing(f, level, side, hx, hy, (FAR[(level+i) % 6], near), "water",
             seed, names and names[side], stairs)


def assembly(p, rng):
    # Keep the four approaches to the tower clear for carts.
    for y in (1, 12, 22, 37, 47):
        for x in (1, 12, 22, 35, 47):
            if (x, y) != (22, 22):
                row(p, kit.COLUMN_LAMP, [x], y)
    for y in (3, 9, 17, 26, 34, 41):
        for x in (3, 36):
            row(p, kit.BELT, range(x, x+10), y)
            for dx, name in enumerate(("Soldering station", "Valve radio", "Television test")):
                at = x + 3*dx
                row(p, PARTS[name], [at], y+1)
                p.furniture(K.CHAIR_PLAIN, "S", at, y+2)
                row(p, K.STEEL_COUNTER, [at+1], y+1)
            row(p, kit.CRATE, [x+9], y+1)
    for x in (16, 26):
        for y in (2, 7, 12, 34, 39, 44):
            row(p, kit.METAL_SHELF, [x, x+3], y)
            for dx in (0, 2, 4):
                row(p, rng.choice((kit.PALLET_FULL, kit.CRATE, kit.PALLET)), [x+dx], y+2)
    for k in (3, 10, 17, 31, 38, 45):
        p.furniture(kit.EMERGENCY_LAMP, "N", k, 0)
        p.furniture(kit.EMERGENCY_LAMP, "W", 0, k)
    switches.place_in(p, 21, 0, 5, 2, (23, 0))
    switches.place_in(p, 0, 21, 2, 5, (0, 23))


def bridge(p, side, room):
    vertical = side in "NS"
    start = 0 if side in "NW" else 33
    x, y, w, h = (22, start, 3, 16) if vertical else (start, 22, 16, 3)
    p.fill(room, x, y, w, h)
    for d in (3, 13):
        row(p, kit.COLUMN_LAMP, [x if vertical else x+d], y+d if vertical else y)
    # South and east bridges have a visible wall at the tower end.
    if vertical:
        switches.place_in(p, x+2, y, 1, 1, (x+1, y))
    else:
        switches.place_in(p, x, y+2, 1, 1, (x, y+1))


def tower(p, level, rng):
    name = WORK[level]
    loot = ("electronicsstorage", "metalfabrication", "laboratory", "laboratory",
            "electronicstore", "electronicsstorage")[level]
    p.fill(Room(name, loot, (150, 180, 160), kit.W_LAUNDRY, kit.F_UTILITY), 16, 16, 17, 17)
    for side in SIDES[level]:
        p.door(*DOOR[side], side, tile=kit.DOOR_SECTION, frame=kit.FRAME_DARK)
    for side in "NSWE":
        for k in (18, 19, 21, 25, 29, 30):
            x, y = DOOR[side]
            p.window(k if side in "NS" else x, k if side in "WE" else y,
                     side, tile=kit.WINDOW_METAL, curtains=None)
    for k in (20, 26, 31):
        p.furniture(kit.EMERGENCY_LAMP, "N", k, 16)
        p.furniture(kit.EMERGENCY_LAMP, "W", 16, k)

    # The stair and its landings occupy the south-west quarter.
    for x, y in ((18, 18), (18, 21), (26, 18), (26, 21), (26, 25), (26, 29)):
        if level == 5 and x == 26:
            continue
        row(p, PARTS[name], [x, x+2], y)
        row(p, K.STEEL_COUNTER, [x+1], y)
        row(p, K.CHAIR_PLAIN, [x, x+2], y+1, "S")
        row(p, rng.choice((kit.CRATE, K.PALE_BOOKCASE)), [x+4], y)
    if level == 5:
        p.fill(Room("Aerial room", "electronicsstorage", (145, 160, 160),
                    kit.W_UTILITY, kit.F_FACTORY), 27, 16, 6, 17)
        p.door(27, 23, "W", tile=kit.DOOR_SECTION, frame=kit.FRAME_DARK)
        for y in (18, 27):
            row(p, PARTS["Aerial"], [29], y)
        row(p, PARTS["Transmitter"], [28, 29, 30], 31)
        row(p, K.TAPE_CABINET, [18, 19, 20], 25)
        row(p, PARTS["Soldering station"], [28, 30], 25)
        row(p, K.OFFICE_DESK, [24], 27)
        row(p, K.PHONE_BLACK, [24], 27)
        row(p, K.OFFICE_CHAIR, [24], 28, "S")
        switches.place_in(p, 27, 16, 6, 17, (27, 23))
        row(p, K.FILES, [24, 25], 31)
        row(p, K.OFFICE_DESK, [24], 19)
        row(p, K.HAM_RADIO, [24], 19)
        row(p, K.OFFICE_CHAIR, [25], 20, "S")
    side = SIDES[level][0]
    switches.place_in(p, 16, 16, 10, 10, DOOR[side])


def plant(b, hx, hy, floors, seed="radio", names=None):
    rooms = dict(void=P.open_space(kit.W_UTILITY), well=kit.rooms()["well"],
                 stairs=Room("Radio stairs", "hallway", (140, 160, 150), kit.W_UTILITY, kit.F_UTILITY),
                 hall=Room("Assembly", "factorystorage", (180, 160, 130), kit.W_FACTORY, kit.F_FACTORY),
                 bridge=Room("Bridge", "hallway", (150, 150, 130), kit.W_UTILITY, kit.F_BRIDGE))
    for level, f in enumerate(b.floors[:floors]):
        rng = random.Random(f"{seed}/radio/{level}")
        wings(f, level, hx, hy, seed, names, rooms["stairs"])
        p = Place(f, hx, hy, HALL, HALL)
        p.fill(rooms["void" if level else "hall"], 0, 0, HALL, HALL)
        if level:
            for side in SIDES[level]:
                bridge(p, side, rooms["bridge"])
        else:
            assembly(p, rng)
        tower(p, level, rng)
        fences(p, [rooms["bridge"]], rooms["void"])
        cores(f, level, floors, hx, hy, rooms["well"], (hx+17, hy+26))
    return rooms


def build_plant(floors=6, seed="radio"):
    return alone(plant, floors, seed)
