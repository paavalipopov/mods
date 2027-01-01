"""Furnished 7 x 6 flats. Only the contents change. The block owns the mix."""
import kit
import kit_places as K
import khrusch_gen as G
import tile_lives
import tile_pieces

OWN = {name: kit._f(name, **sides) for (name, _), sides in tile_pieces.looks(tile_lives).items()}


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
    p.furniture(kit.LAMP, "W", 0, 0)
    p.furniture(K.TROLLEY, "E", 3, 2)


def crowded(p, rng):
    everyday(p, rng)
    for x in (0, 1, 2, 3):
        p.furniture(kit.MATTRESS, "N", x, 0)
    p.furniture(kit.BOXES, "W", 0, 2)
    p.furniture(kit.BOXES, "E", 3, 2)


def departure(p, rng):
    everyday(p, rng)
    p.furniture(OWN["Cases"], "W", 0, 3)
    p.furniture(OWN["Cases"], "W", 0, 5)
    p.furniture(kit.BED_SINGLE, "N", 3, 0)
    p.furniture(kit.CHAIR, "W", 0, 0)
    p.furniture(kit.BOXES, "N", 0, 1)


def birthday(p, rng):
    everyday(p, rng)
    p.furniture(OWN["Cake"], "N", 1, 1)
    p.furniture(kit.CHAIR, "N", 1, 0)
    p.furniture(kit.CHAIR, "W", 0, 1)
    p.furniture(kit.CHAIR, "E", 2, 1)
    p.furniture(kit.SOFA, "E", 3, 0)


def painting(p, rng):
    everyday(p, rng)
    p.furniture(OWN["Paint"], "N", 1, 0)
    p.furniture(OWN["Paint"], "N", 0, 0)
    p.furniture(kit.SOFA, "E", 3, 0)
    p.furniture(kit.BOXES, "N", 2, 0)
    p.furniture(kit.CHAIR, "N", 2, 1)


def stores(p, rng):
    everyday(p, rng)
    for x, y in ((0, 0), (0, 1), (1, 0), (2, 0)):
        p.furniture(OWN["Tins"], "N", x, y)
    p.furniture(kit.BED_SINGLE, "N", 3, 0)
    p.furniture(kit.BOXES, "W", 0, 2)


def laundry(p, rng):
    everyday(p, rng)
    for x in (0, 2):
        p.furniture(OWN["Drying rack"], "N", x, 1)
    p.furniture(K.IRONING_BOARD, "N", 0, 0)
    p.furniture(kit.SOFA, "E", 3, 0)


def chess(p, rng):
    everyday(p, rng)
    p.furniture(kit.KITCHEN_TABLE, "N", 1, 0)
    p.furniture(K.CHESS_BOARD, "W", 1, 0)
    p.furniture(kit.ARMCHAIR, "W", 0, 0)
    p.furniture(kit.ARMCHAIR, "E", 2, 0)
    p.furniture(kit.BOOKCASE, "N", 3, 0)
    p.furniture(kit.LAMP, "W", 0, 2)


def broadcast(p, rng):
    everyday(p, rng)
    p.furniture(kit.TV, "N", 1, 0)
    p.furniture(kit.SOFA, "S", 2, 2)
    for x in (0, 1, 2):
        p.furniture(kit.CHAIR, "S", x, 1)
    p.furniture(kit.ARMCHAIR, "S", 0, 2)


def moving(p, rng):
    everyday(p, rng, kit.BOXES)
    for x, y in ((0, 0), (1, 0), (0, 1), (3, 2), (0, 2)):
        p.furniture(kit.BOXES, "N", x, y)
    p.furniture(kit.MATTRESS, "N", rng.choice([2, 3]), 0)


LIVES = {
    "Radio amateur": (1, radio),
    "Home seamstress": (1, sewing),
    "Too many books": (1, books),
    "Children at home": (1, nursery),
    "Window garden": (1, plants),
    "Piano teacher": (1, piano),
    "Convalescence": (1, recovery),
    "Room for four": (1, crowded),
    "Packed to leave": (1, departure),
    "Birthday": (1, birthday),
    "Fresh paint": (1, painting),
    "Stocked for winter": (1, stores),
    "Wash day": (1, laundry),
    "Unfinished chess game": (1, chess),
    "Neighbours watching TV": (1, broadcast),
    "Just moved in": (1, moving),
}


def preview(seed, scale):
    """Check both sides of both wing axes, including alternate plumbing mirrors."""
    import random
    from PIL import Image, ImageDraw, ImageFont
    import render
    import sheet
    from check import check

    problems, pictures = [], []
    for first, name, *_ in tile_pieces.order(tile_lives):
        if not sheet.frame(f"{tile_lives.SET}_{first:03d}")[1]:
            problems.append(f"Missing {name}. Rebuild the tile pack with build_tiles.py.")
    for name in LIVES:
        for vertical in (False, True):
            for south in (False, True):
                for mirror in (False, True):
                    w, h = (6, 7) if vertical else (7, 6)
                    b = G.new_building(w, h, 1)
                    p = G.Place(b.floors[0], 0, 0, 7, 6, flip_x=mirror, flip_y=south, swap=vertical)
                    rng = random.Random(f"{seed}/flats/{name}")
                    G.flat(p, kit.flat_rooms(rng=rng), rng, story=name)
                    errors, _ = check(b, starts=[(*p.sq(2, 4), 0)])
                    problems.extend(f"{name} {vertical}/{south}/{mirror} {e}" for e in errors)
                    if not vertical and not south and not mirror:
                        image = render.iso(b, [0], None, cut=lambda s: s.x >= 4 or s.y >= 4, scale=scale)
                        pictures.append((name, image))

    w, h = pictures[0][1].size
    caption = round(80*scale)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", round(39*scale))
    except OSError:
        font = ImageFont.load_default(size=round(39*scale))
    page = Image.new("RGB", (4*w, ((len(pictures)+3)//4)*(h+caption)), (30, 32, 36))
    draw = ImageDraw.Draw(page)
    for i, (name, image) in enumerate(pictures):
        x, y = i%4*w, i//4*(h+caption)
        page.paste(image, (x, y))
        draw.text((x+w//2, y+h), name, fill=(244, 215, 160), anchor="ma", font=font)
    return page, problems
