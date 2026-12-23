"""A test block for the game: courts x courts courtyards ringed by wings and crossings,
set inside one 256 x 256 cell with open ground around it.

  - Crossings sit every 64 squares (MODULE); wings run east and south between them.
  - The outer crossings get an entrance on the ground floor and a window above.
  - Every stair core goes on up to the roof, into a small booth with a door.
  - Each crossing gets four corner services, shuffled per crossing, the same on every
    floor (so rubbish chutes stack).
  - Flats get stories (normal, poor, empty, abandoned); some wings are poor throughout
    and some floors of a wing are poor. Everything is seeded, so rebuilding gives the
    same block.
  - A courtyard can be a factory instead, with its four wings (khrusch_factory.py).
"""
import random
from collections import Counter

import kit
import khrusch_factory as F
import khrusch_gen as G
from khrusch_gen import CROSS, WING_L, FLAT_D, FLATS_PER_SIDE

MODULE = CROSS + WING_L          # 64
SERVICES = ("laundry", "rubbish", "storage", "electrical")

P_POOR_WING = 0.15               # whole wing poor, all floors
P_POOR_FLOOR = 0.12              # one floor of a wing poor
MIX_NORMAL = {"normal": 78, "poor": 8, "empty": 7, "abandoned": 7}
MIX_POOR = {"poor": 80, "abandoned": 12, "empty": 8}


def block_size(courts):
    return courts * MODULE + CROSS


def wing_list(courts):
    """(i, j, vertical) for every wing: east of crossing (i, j), or south of it."""
    n = courts + 1
    return ([(i, j, False) for j in range(n) for i in range(courts)] +
            [(i, j, True) for j in range(courts) for i in range(n)])


def wing_name(w):
    i, j, vertical = w
    return f"{'V' if vertical else 'H'}{i}{j}"


def court_wings(i, j):
    """The four wings around courtyard (i, j): north, south, west and east."""
    return [(i, j, False), (i, j + 1, False), (i, j, True), (i + 1, j, True)]


def plan_stories(wings, floors, seed):
    """-> ({(wing, level): {(side, i): story}}, {(wing, level): theme})"""
    plan, themes = {}, {}
    for w in wings:
        poor_wing = random.Random(f"{seed}/{wing_name(w)}/theme").random() < P_POOR_WING
        for lv in range(floors):
            r = random.Random(f"{seed}/{wing_name(w)}/{lv}/theme")
            theme = "poor wing" if poor_wing else ("poor floor" if r.random() < P_POOR_FLOOR
                                                   else "mixed")
            mix = MIX_NORMAL if theme == "mixed" else MIX_POOR
            stories = {}
            for side in "NS":
                for k in range(FLATS_PER_SIDE):
                    rf = random.Random(f"{seed}/{wing_name(w)}/{lv}/{side}{k}/story")
                    stories[side, k] = rf.choices(list(mix), list(mix.values()))[0]
            plan[w, lv] = stories
            themes[w, lv] = theme
    return plan, themes


def build_block(courts=3, floors=6, origin=(24, 24), size=256, seed="khrusch", factories=()):
    """-> (building, info). The building covers the whole size x size cell.

    factories: courtyards (i, j) that become factories.

    info: "spawns" [(x, y, z)] in flat halls, "stories" Counter, "themes", "origin",
    "extent" (block width).
    """
    b = G.new_building(size, size, floors + 1)     # the last one is the roof, with its booths
    R = kit.rooms()
    ox, oy = origin
    n = courts + 1
    ext = block_size(courts)
    if ox + ext > size or oy + ext > size:
        raise ValueError("block does not fit the cell")

    rng = random.Random(f"{seed}/services")
    corners = {}
    for j in range(n):
        for i in range(n):
            kinds = list(SERVICES)
            rng.shuffle(kinds)
            corners[i, j] = tuple(kinds)

    taken = {w for ij in factories for w in court_wings(*ij)}
    wings = [w for w in wing_list(courts) if w not in taken]
    plan, themes = plan_stories(wings, floors, seed)
    info = {"spawns": [], "stories": Counter(), "themes": themes, "origin": origin,
            "extent": ext, "courts": courts, "floors": floors}

    # Each wing and each crossing keeps one corridor paint on every floor
    paint_rng = random.Random(f"{seed}/paints")
    hall_rooms = {ij: kit.stairhall_room(paint_rng.choice(kit.CORRIDOR_PAINTS)) for ij in corners}
    corridor_rooms = {w: kit.corridor_room(paint_rng.choice(kit.CORRIDOR_PAINTS)) for w in wings}

    for i, j in corners:
        G.roof_booth(b.floors[floors], floors, ox + MODULE * i, oy + MODULE * j, R)

    for i, j in factories:
        F.factory(b, ox + MODULE * i + CROSS, oy + MODULE * j + CROSS, floors,
                  seed=f"{seed}/factory{i}{j}")

    for lv, f in enumerate(b.floors[:floors]):
        for (i, j), kinds in corners.items():
            x0, y0 = ox + MODULE * i, oy + MODULE * j
            G.crossing(f, lv, floors, x0, y0, dict(R, stairhall=hall_rooms[i, j]),
                       corners=kinds)
            # Entrances on the ground floor where an arm reaches the outside, windows above
            ends = []
            if i == 0:
                ends.append((x0, y0 + 7, "W"))
            if i == courts:
                ends.append((x0 + CROSS, y0 + 7, "W"))
            if j == 0:
                ends.append((x0 + 7, y0, "N"))
            if j == courts:
                ends.append((x0 + 7, y0 + CROSS, "N"))
            for x, y, d in ends:
                if lv == 0:
                    f.door(x, y, d, tile=kit.DOOR_SECTION, frame=kit.FRAME_DARK)
                else:
                    f.window(x, y, d, curtains=None)

        for w in wings:
            i, j, vertical = w
            if vertical:
                x0, y0 = ox + MODULE * i, oy + MODULE * j + CROSS
            else:
                x0, y0 = ox + MODULE * i + CROSS, oy + MODULE * j
            stories = plan[w, lv]
            rooms = {key: kit.flat_rooms(
                f"{wing_name(w)} {lv}{key[0]}{key[1] + 1}", dirty=st in ("poor", "abandoned"),
                rng=random.Random(f"{seed}/{wing_name(w)}/{lv}/{key[0]}{key[1]}/walls"))
                for key, st in stories.items()}
            G.wing(f, lv, x0, y0, dict(R, corridor=corridor_rooms[w]), rooms,
                   seed=f"{seed}/{wing_name(w)}", vertical=vertical, stories=stories)
            info["stories"].update(stories.values())

            # Doors between the corridor and the crossing arms at both ends
            if vertical:
                G.section_door(f, x0 + FLAT_D + 1, y0, "N")
                G.section_door(f, x0 + FLAT_D + 1, y0 + WING_L, "N")
            else:
                G.section_door(f, x0, y0 + FLAT_D + 1, "W")
                G.section_door(f, x0 + WING_L, y0 + FLAT_D + 1, "W")

            # Spawn in the halls of normal flats, a few per wing and floor
            r = random.Random(f"{seed}/{wing_name(w)}/{lv}/spawn")
            normal = [k for k, st in sorted(stories.items()) if st == "normal"]
            for side, k in r.sample(normal, min(2, len(normal))):
                x, y = G.flat_place(f, x0, y0, side, k, vertical).sq(2, 4)
                info["spawns"].append((x, y, lv))
    return b, info
