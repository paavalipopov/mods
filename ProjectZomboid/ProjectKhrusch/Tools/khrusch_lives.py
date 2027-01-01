"""Furnished 7 x 6 flats. Only the contents change. The block owns the mix."""
import kit
import kit_places as K
import khrusch_gen as G


def everyday(p, rng, hall_item=None):
    p.furniture(kit.FRIDGE, "E", 6, G.kitchen_row(p)[0])
    p.furniture(kit.KITCHEN_TABLE, "W", 4, 1)
    p.furniture(kit.CHAIR, "N", 4, 0)
    p.furniture(hall_item or rng.choice([kit.BOOKCASE, kit.BOXES, kit.PLANT]), "W", 0, 4)


def radio(p, rng):
    everyday(p, rng)
    p.furniture(K.OFFICE_DESK, "N", 0, 0)
    p.furniture(K.HAM_RADIO, "N", 0, 0)
    p.furniture(K.LIBRARY_LAMP, "N", 1, 0)
    p.furniture(kit.CHAIR, "S", 0, 1)
    p.furniture(kit.BED_SINGLE, "N", 3, 0)
    p.furniture(kit.TOOL_CABINET, "E", 3, 2)


def sewing(p, rng):
    everyday(p, rng)
    p.furniture(K.SEWING_MACHINE, "W", 0, 1)
    p.furniture(kit.CHAIR, "E", 1, 1)
    p.furniture(K.IRONING_BOARD, "N", 3, 0)
    p.furniture(kit.BOXES, "N", 0, 0)
    p.furniture(kit.SOFA, "E", 3, 1)


def books(p, rng):
    everyday(p, rng, kit.BOOKCASE)
    for x, y, side in ((0, 0, "W"), (0, 1, "W"), (3, 0, "E"), (3, 1, "E"), (3, 2, "E")):
        p.furniture(rng.choice([kit.BOOKCASE, K.PALE_BOOKCASE]), side, x, y)
    p.furniture(kit.ARMCHAIR, "W", 0, 2)
    p.furniture(kit.LAMP, "N", 1, 0)


def nursery(p, rng):
    everyday(p, rng)
    p.furniture(kit.BED_SINGLE, "N", 3, 0)
    p.furniture(K.KID_TABLE, "W", 1, 1)
    p.furniture(K.KID_CHAIR, "W", 0, 1)
    p.furniture(K.KID_CHAIR, "E", 2, 1)
    if p.side("W") in "NW":
        p.furniture(K.KID_DRAWINGS, "W", 0, 0)
    else:
        p.furniture(K.KID_DRAWINGS, "E", 3, 0)
    p.furniture(kit.BOXES, "E", 3, 2)


def plants(p, rng):
    everyday(p, rng, kit.PLANT)
    for x in (0, 1, 2, 3, 5):
        p.furniture(kit.PLANT, "N", x, 0)
    p.furniture(kit.PLANT, "W", 0, rng.choice([1, 2]))
    p.furniture(kit.SOFA, "E", 3, 1)


def piano(p, rng):
    everyday(p, rng)
    # The piano has only north and west sprites. Keep the keys facing the camera.
    x = 0 if p.side("W") in "NW" else 3
    side = "W" if x == 0 else "E"
    p.furniture(K.PIANO, side, x, 0)
    p.furniture(K.PIANO_BENCH, side, 1 if x == 0 else 2, 0)
    p.furniture(kit.BED_SINGLE, "N", 3-x, 0)
    p.furniture(kit.BOOKCASE, "N", 3-x, 2)


def recovery(p, rng):
    everyday(p, rng)
    p.furniture(K.WARD_BED, "N", 2, 0)
    p.furniture(K.BEDSIDE, "N", 3, 0)
    p.furniture(kit.CHAIR, "W", 0, 1)
    p.furniture(K.TROLLEY, "E", 3, 2)


def crowded(p, rng):
    everyday(p, rng)
    for x in (0, 1, 2, 3):
        p.furniture(kit.MATTRESS, "N", x, 0)
    p.furniture(kit.BOXES, "W", 0, 2)
    p.furniture(kit.BOXES, "E", 3, 2)


LIVES = {
    "Radio amateur": (1, radio),
    "Home seamstress": (1, sewing),
    "Too many books": (1, books),
    "Children at home": (1, nursery),
    "Window garden": (1, plants),
    "Piano teacher": (1, piano),
    "Convalescence": (1, recovery),
    "Room for four": (1, crowded),
}
