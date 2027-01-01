"""Check a place of the block and draw it, without building the map:

    python draw_place.py market market.png                  # its wing between two crossings
    python draw_place.py hospital ward.png --vertical --levels 2
    python draw_place.py street street.png                  # a floor of khrusch_odd.py
    python draw_place.py farm farm.png                      # the courtyard of a 3 x 3 block that has one
    python draw_place.py "power plant" plant.png            # the same with a power plant, from outside
    python draw_place.py "power plant" turbines.png --levels 0,1       # its inside, up to some floor

Prints what check.py finds. Outer walls that we would see from outside are cut low, except with --walls. Names are
painted as in the block that never ends, everywhere the same one."""
import argparse

from PIL import Image

import khrusch_gen as G
import khrusch_odd as Odd
import khrusch_places as P
import kit
import render
import tile_signs
from check import check
from khrusch_gen import CROSS, FLAT_D, FLATS_PER_SIDE, WING_D, WING_L


def paint_names(b, letters="ХРУШ", digits="374"):
    """Fill the blank signs, as ProjectKhrusch_Names.lua does in the game."""
    blanks = {}
    for size, places in (("", "0112"), ("small ", "012")):
        for k in range(4):
            blanks[f"sign: {size}letter {k} {tile_signs.BLANK}"] = f"{size}letter {k} {letters[k]}"
        for k, which in enumerate(places):
            blanks[f"sign: {size}digit {k} {tile_signs.BLANK}"] = f"{size}digit {k} {digits[int(which)]}"
    for f in b.floors:
        for o in f.objects:
            if o.kind == "furniture" and o.ftiles.label in blanks:
                o.ftiles = kit.SIGNS[blanks[o.ftiles.label]]


def paint_gates(b, place, own, vertical):
    """The signs in the stair halls beside the two gates of a place, by what the game does with them."""
    if place not in P.WINGS and place not in P.FLOORS and place != "market":
        return
    end = 1 + CROSS + WING_L
    at = {(6, 14), (6, end)} if vertical else {(14, 6), (end, 6)}       # the first square of either sign
    for lv in own:
        title = P.stories(place, len(b.floors))[lv - own[0]].get("title", place)
        for o in b.floors[lv].objects:
            if o.kind == "furniture" and o.ftiles.label == f"sign: gate {tile_signs.BLANK}" and (o.x, o.y) in at:
                o.ftiles = kit.SIGNS[f"gate {title}"]


def wing(place, vertical, floors, first, seed):
    """-> (a building with the place between two crossings, its floors). first: the lowest one of a place
    that isn't a whole wing."""
    long = WING_L + 2 * CROSS
    b = G.new_building(*((WING_D + 2, long + 2) if vertical else (long + 2, WING_D + 2)), floors)
    name = tile_signs.LATER[vertical]
    own = (range(first, first + 1) if place in Odd.KINDS else range(floors) if place in P.WINGS else
           range(first, first + len(P.stories(place, floors))))
    shared, x0, y0 = kit.rooms(), *((1, 1 + CROSS) if vertical else (1 + CROSS, 1))
    for lv, f in enumerate(b.floors):
        far = (1, 1 + CROSS + WING_L) if vertical else (1 + CROSS + WING_L, 1)
        for at, side in zip(((1, 1), far), "SN" if vertical else "EW"):
            G.crossing(f, lv, floors - 1, *at, shared, wings={side: name})
        gates, door = (True, True), kit.DOOR_SECTION
        if lv in own and place in Odd.KINDS:
            Odd.lay_out(place, f, lv, x0, y0, vertical, seed, place, name, 0)
        elif lv in own:
            P.lay_out(f, lv, x0, y0, vertical, place, lv - own[0], seed, place, name, floors)
            *gates, door = P.gates(place, lv - own[0], floors)
        else:
            flats = {(s, k): kit.flat_rooms(f"{lv}{s}{k}") for s in "NS" for k in range(FLATS_PER_SIDE)}
            G.wing(f, lv, x0, y0, shared, flats, vertical=vertical, name=name)
        for has, k in zip(gates, (0, WING_L)):
            if has:
                f.door(*((x0 + FLAT_D + 1, y0 + k, "N") if vertical else (x0 + k, y0 + FLAT_D + 1, "W")),
                       tile=door, frame=kit.FRAME_DARK)
    return b, own


def court(what, path, scale, seed, levels):
    """The courtyard with a farm, or with a power plant: with the wings behind it, or only some of its floors."""
    import build_map
    import khrusch_block as KB
    import khrusch_power as Power
    import lotgen
    plan = KB.standard(3, seed=seed, factory=False)
    b, problems = KB.build_cell(plan, 0, 0), []
    cm = lotgen.from_building(b, ground=build_map.make_ground(plan, 0, 0), problems=problems, top=plan.floors)
    x, y = plan.court_at(*next(iter(plan.farms if what == "farm" else plan.plants)))
    if what == "farm":
        window = x - 1, y - 1, WING_L + 2, WING_L + 2
    elif levels:
        window = x, y, Power.W + 1, Power.DEPTH + 1
    else:
        window = x - CROSS, y - CROSS, WING_L + CROSS, WING_L + CROSS
    render.cell_iso(cm, *window, levels or ([0] if what == "farm" else range(len(b.floors))), path, cut=False,
                    scale=scale)
    save(Image.open(path), path)
    return problems + check(b, ground=True)[0]


def save(img, path):
    """With 256 colours, a third of the size and no visible difference."""
    img.convert("RGB").quantize(256).save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("place", choices=[*P.WINGS, "market", *P.FLOORS, *Odd.KINDS, "farm", "power plant", "sewing", "pool", "bakery", "food complex",
                                       "water station", "radio plant", "printing house", "flats"])
    ap.add_argument("out", help="the picture to write")
    ap.add_argument("--vertical", action="store_true", help="a wing that runs north to south")
    ap.add_argument("--floors", type=int, default=6)
    ap.add_argument("--first", type=int, default=1, help="where a place of one or two floors begins")
    ap.add_argument("--levels", help="floors to draw, such as 0,1; all of the place's own by default")
    ap.add_argument("--scale", type=float, default=0.5)
    ap.add_argument("--walls", action="store_true", help="draw all walls at full height")
    ap.add_argument("--seed", default="khrusch")
    a = ap.parse_args()
    levels = a.levels and [int(k) for k in a.levels.split(",")]
    if a.place == "flats":
        import khrusch_lives
        page, problems = khrusch_lives.preview(a.seed, a.scale)
        save(page, a.out)
    elif a.place in ("farm", "power plant"):
        problems = court(a.place, a.out, a.scale, a.seed, levels)
    else:
        if a.place in ("sewing", "pool", "bakery", "food complex", "water station", "radio plant", "printing house"):
            import khrusch_bakery
            import khrusch_food
            import khrusch_pool
            import khrusch_sewing
            import khrusch_water
            import khrusch_printing
            import khrusch_radio
            from check import halves
            build, module = {"sewing": (khrusch_sewing.build_factory, khrusch_sewing),
                             "food complex": (khrusch_food.build_factory, khrusch_food),
                             "bakery": (khrusch_bakery.build_factory, khrusch_bakery),
                             "pool": (khrusch_pool.build_pool, khrusch_pool),
                             "radio plant": (khrusch_radio.build_plant, khrusch_radio),
                             "printing house": (khrusch_printing.build_house, khrusch_printing),
                             "water station": (khrusch_water.build_station, khrusch_water)}[a.place]
            b, own = build(a.floors, a.seed), range(a.floors)
            x, y, lv = getattr(module, "START", (0, 0, 0))
            problems = check(b, starts=[(CROSS + x, CROSS + y, lv)])[0] + halves([kit, module])
        else:
            b, own = wing(a.place, a.vertical, a.floors, a.first, a.seed)
            problems = check(b)[0]
            paint_gates(b, a.place, own, a.vertical)
        paint_names(b)
        pictures = [render.iso(b, [lv], None, cut=not a.walls and (lambda s: s.exterior), scale=a.scale)
                    for lv in levels or own]
        img = Image.new("RGB", (max(p.width for p in pictures), sum(p.height for p in pictures)), (30, 32, 36))
        y = 0
        for p in pictures:
            img.paste(p, (0, y))
            y += p.height
        save(img, a.out)
    print(f"{a.place}: {len(problems)} problems", *problems[:20], sep="\n  ")


if __name__ == "__main__":
    main()
