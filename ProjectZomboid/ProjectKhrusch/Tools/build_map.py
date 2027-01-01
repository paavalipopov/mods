"""Build the playable map into the mod folder.

    python build_map.py                          # 33 x 33 courtyards, 6 floors, a factory in the middle
    python build_map.py --courts 3 --no-previews # one cell, for a quick look

Writes ProjectKhrusch/common/media/maps/ProjectKhrusch/: every cell's .lotheader, .lotpack
and chunkdata, map.info, spawnpoints*.lua, spawnregions.lua, objects.lua, worldmap* and the picture
for the start screen, plus build_info.json (what was generated, for the notes). The names on the in-game
map go to ../ProjectKhrusch/42.0/media/lua/shared/Translate/EN/MapLabel.json, previews to
../Previews/map_*.png.

The map is a world of its own (no lots= line in map.info), with its cells from 0, 0 on.
"""
import argparse
import json
import math
import multiprocessing
import os
import re
import shutil
import time
import zlib
from collections import Counter, defaultdict

import khrusch_block as KB
import khrusch_places as P
import khrusch_power as Power
import kit
import lotfile
import lotgen
import start_map
import tile_signs
import world_map
from pzdata import TileDefs

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
MAP_NAME = "ProjectKhrusch"
# The map goes in common/, not in the 42.0/ version folder: in 42.23 the game listed a map kept
# only in 42.0/media/maps when the mod also had a common/ folder, and missed it when it did not.
MAP_DIR = os.path.join(ROOT, "ProjectKhrusch", "common", "media", "maps", MAP_NAME)
OLD_MAP_DIR = os.path.join(ROOT, "ProjectKhrusch", "42.0", "media", "maps")   # before Dec 20
TRANSLATIONS = os.path.join(ROOT, "ProjectKhrusch", "42.0", "media", "lua", "shared", "Translate", "EN")
PREVIEWS = os.path.join(ROOT, "Previews")
TITLE = "Khrusch"

Z_BLOCK = 3          # zombie intensity per chunk inside the block (vanilla B42: 0-10)
Z_STAIRS = 1         # ... in the crossings, where the stair halls are
Z_OUTSIDE = 1

PROFESSIONS = ["burgerflipper", "burglar", "carpenter", "chef", "constructionworker",
               "doctor", "electrician", "engineer", "farmer", "fireofficer", "fisherman",
               "fitnessInstructor", "lumberjack", "mechanics", "metalworker", "nurse",
               "parkranger", "policeofficer", "rancher", "repairman", "securityguard",
               "smither", "tailor", "unemployed", "veteran"]


def _pick(options, x, y, salt=0):
    return options[zlib.crc32(f"{x},{y},{salt}".encode()) % len(options)]


def make_ground(plan, cx, cy):
    """Grass, with paving along the walls, paths across the courtyards and a road around the block.
    The paths lead to the passages in the middle of each side. Farms have fields, power plants a yard."""
    ox, oy = plan.origin
    ext = plan.extent
    soil = plan.soil()

    def ground(x, y):
        x, y = x + cx * KB.CELL, y + cy * KB.CELL
        if (x, y) in soil:
            return [_pick(kit.GROUND_SOIL, x, y)]
        d = max(ox - x, x - (ox + ext - 1), oy - y, y - (oy + ext - 1))
        if d <= 0:
            # Courtyard squares run from CROSS to MODULE - 1 in both directions
            lx, ly = (x - ox) % KB.MODULE - KB.CROSS, (y - oy) % KB.MODULE - KB.CROSS
            if ((x - ox) // KB.MODULE, (y - oy) // KB.MODULE) in plan.plants:
                return [_pick(Power.ground(lx, ly), x, y)]
            edge = min(lx, KB.WING_L - 1 - lx, ly, KB.WING_L - 1 - ly)
            paved = edge == 0 or lx in PATH or ly in PATH
        else:
            paved = d <= 2
            if 6 <= d <= 11:
                return [_pick(kit.GROUND_ASPHALT, x, y)]
        return [_pick(kit.GROUND_PAVING if paved else kit.GROUND_GRASS, x, y)]
    return ground


PATH = (KB.PASSAGE * 7 + 1, KB.PASSAGE * 7 + 2)     # rows and columns of a courtyard's two paths


def make_vents(plan, cx, cy):
    """Vent boxes on the roof over the flats' bathrooms: one for every second pair of flats."""
    spots = set()
    for w in KB.wing_list(plan.courts):
        if w not in plan.paints:
            continue                                # a factory's wing has no flats
        x0, y0 = plan.wing_at(w)
        x0, y0 = x0 - cx * KB.CELL, y0 - cy * KB.CELL
        for k in (1, 3, 5):
            for across in (2, 12):
                along = 7 * k + 3
                spots.add((x0 + across, y0 + along) if w[2] else (x0 + along, y0 + across))
    return lambda x, y, z: kit.ROOF_VENT if z == plan.floors and (x, y) in spots else None


def make_zombies(plan, cx, cy):
    ox, oy = plan.origin
    ext = plan.extent

    def z(chunk_x, chunk_y):
        x0, y0 = cx * KB.CELL + chunk_x * 8, cy * KB.CELL + chunk_y * 8
        overlaps = x0 + 8 > ox and x0 < ox + ext and y0 + 8 > oy and y0 < oy + ext
        if not overlaps:
            return Z_OUTSIDE
        # Stair halls are open and close to the entrances: fewer zombies there
        in_crossing = all((v - o) % KB.MODULE < KB.CROSS + 1 for v, o in ((x0, ox), (y0, oy)))
        return Z_STAIRS if in_crossing else Z_BLOCK
    return z


def write_text(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def write_spawns(name, spawns, middle):
    """The one nearest to the middle of the start screen's picture comes first: the game centres that screen
    on the first one."""
    first = min(spawns, key=lambda s: math.dist(s[:2], middle))
    spawns = [first] + [s for s in spawns if s != first]
    lines = [f"        {{ posX = {x}, posY = {y}, posZ = {z} }}," for x, y, z in spawns]
    body = ["function SpawnPoints()", "    local spots = {"] + lines + ["    }", "    return {"]
    body += [f"        {p} = spots," for p in PROFESSIONS]
    write_text(os.path.join(MAP_DIR, name), "\n".join(body + ["    }", "end", ""]))


# The block that never ends. Its home region is a copy of all parts, so far away from the map files that nobody ever
# sees those, and moved by whole cells
HOME = 120 * KB.CELL
DISTRICT = 11                   # parts along a side of a district, which gets its share of each kind of place
# Places of 2 x 2 parts in a district: about as many as at home, like all others
SHARES = {"factory": 0.75, "sewing": 0.75, "plant": 0.75, "pool": 0.75, "food": 0.75, "water": 0.5, "radio": 0.5,
          "printing": 0.5}


def write_parts(plan):
    """ProjectKhrusch_Layout.lua for the block that never ends: which part is what, counted from the north-west
    one along the rows, and who the zombies there were."""
    n = plan.courts - 1
    x0, y0 = plan.crossing_at(1, 1)
    parts, share = plan.parts(), DISTRICT ** 2 / n ** 2

    def number(i, j):
        return (j - 1) * n + i - 1
    big, taken = [], set()
    works = {kind: [ij for ij, what in plan.factories.items() if what == kind] for kind in KB.WORKS}
    for kind, courts in (*works.items(), ("plant", plan.plants)):
        big.append((kind, SHARES[kind], [number(i, j) for i, j in courts]))
        taken |= {(i + a, j + b) for i, j in courts for a in (0, 1) for b in (0, 1)}
    first = {(kind, at[:2]): -1 if kind in P.WINGS or kind in ("farm", "plant") else lv for kind, at, lv in plan.listing}
    counts = Counter(kind for kinds in parts.values() for kind in kinds)
    special, plain = defaultdict(list), []
    for at in sorted(parts, key=lambda at: number(*at)):
        kinds = [kind for kind in parts[at] if not kind.startswith("plant")]
        if at in taken:
            continue
        if at in plan.strange:
            continue
        if kinds:                       # if a part has two, the rarer one counts
            special[min(kinds, key=lambda kind: (counts[kind], kind))].append(number(*at))
        else:
            plain.append(number(*at))
    zones = defaultdict(list)
    for name, kind, x, y, z, w, h in plan.zones():
        i, j = (x - x0) // KB.MODULE, (y - y0) // KB.MODULE
        if 0 <= i < n and 0 <= j < n:
            zones[j * n + i].append(f'{{ "{name}", "{kind}", {x - x0 - i * KB.MODULE}, {y - y0 - j * KB.MODULE}, '
                                    f"{z}, {w}, {h} }}")

    def row(kind, much, bricks):
        """floors: the lowest one that is that place, -1 if it is a whole wing or stands in a courtyard"""
        floors = [first.get((kind, (k % n + 1, k // n + 1)), -1) for k in bricks]
        return (f'        {{ kind = "{kind}", share = {much:.3g}, bricks = {{ {", ".join(map(str, bricks))} }},\n'
                f'            floors = {{ {", ".join(map(str, floors))} }} }},')
    titles = {name[3:]: at for name, (at, _) in tile_signs.sign_index(tile_signs.plates).items()
              if name.startswith("to ") and name[3:] in {kind for kind, *_ in big} | set(special)}
    # What is behind the gates of the wings that lead east and south from a stair hall, floor by floor: its sign
    # (ProjectKhrusch_Names.lua), 0 for flats
    signs, gates = tile_signs.sign_index(tile_signs.gates), defaultdict(lambda: [0] * plan.floors)
    for ((i, j, south), lv), (place, part) in plan.places.items():
        gates[i, j, south][lv] = signs["gate " + P.stories(place, plan.floors)[part].get("title", place)][0]
    for (i, j), kind in plan.factories.items():
        for at in ((i, j, False), (i, j, True), (i, j + 1, False), (i + 1, j, True)):
            gates[at] = [signs["gate " + kind][0]] * plan.floors
    middle, letters = plan.courts // 2, tile_signs.ALPHABET
    named = sum(letters.index(ch) * len(letters) ** k for k, ch in enumerate(reversed(plan.hall(middle, middle)[0])))
    # Every cell of the block goes by the header of one of the map files, best the one with the most levels
    x, y = plan.court_at(*plan.plants[0]) if plan.plants else (x0, y0)
    lines = ["-- Generated by build_map.py. ProjectKhrusch_Plan.lua says what it means", "ProjectKhruschOrigin = 0",
             "ProjectKhruschPlants = { %s }" % ", ".join("{ %d, %d }" % plan.crossing_at(*ij) for ij in plan.plants),
             "ProjectKhruschBox = {",
             f"    x = {x0}, y = {y0}, n = {n}, home = {(x0 + HOME) // KB.MODULE}, district = {DISTRICT},",
             f'    floors = {plan.floors}, tallest = {Power.LEVELS}, header = "{x // KB.CELL}_{y // KB.CELL}.lotheader",',
             "    big = {", *(row(*it) for it in big if it[2]), "    },",
             "    special = {", *(row(kind, len(b) * share, b) for kind, b in sorted(special.items())), "    },",
             "    plain = { %s }," % ", ".join(map(str, plain)),
             # No fog in these yards (ProjectKhrusch_Yards.lua): halls, power plants, and farms where somebody works
             "    clean = { %s }," % ", ".join(map(str, sorted(number(*ij) for ij in (
                 *plan.factories, *plan.plants, *(ij for ij, farm in plan.farms.items() if farm.kind != "abandoned"))))),
             # Strange parts: those with one strange floor, with some, and with nothing else
             "    strange = {", *("        { %s }," % ", ".join(
                 str(number(*at)) for at in sorted(plan.strange, key=lambda at: number(*at)) if plan.strange[at] == step)
                 for step in (1, 2, 3)), "    },",
             # The stair hall in this column and row has the name whose letters are this number and whose number is that
             f"    names = {{ at = {(x0 + HOME) // KB.MODULE + middle - 1}, letters = {len(letters)}, row = {named}, "
             f"column = {plan.hall(middle, middle)[1]} }},",
             "    titles = { %s }," % ", ".join(f"{name} = {at}" for name, at in titles.items()),
             "    gates = {", *(f"        [{2 * number(i, j) + south}] = {{ {', '.join(map(str, floors))} }},"
                                for (i, j, south), floors in sorted(gates.items()) if 1 <= i <= n and 1 <= j <= n), "    },",
             "    zones = {", *(f"        [{k}] = {{ {', '.join(z)} }}," for k, z in sorted(zones.items())), "    },",
             # Where the test window goes (ProjectKhrusch_TestWindow.lua): x, y, level, x, y, level, ...
             "    starts = {", *(f'        {{ name = "{name}", ' + ", ".join(
                 f"{x + HOME}, {y + HOME}, {z}" for x, y, z in nearest(spots, plan.court_at(middle, middle))) + " },"
                 for name, spots in plan.starts().items()), "    },",
             f"    version = {rooms_number()},",
             "}", ""]
    write_text(os.path.join(os.path.dirname(os.path.dirname(TRANSLATIONS)), "ProjectKhrusch_Layout.lua"),
               "\n".join(lines))


def nearest(spots, middle, most=12):
    return sorted(spots, key=lambda s: (math.dist(s[:2], middle), s))[:most]


def rooms_number():
    """A number that changes with any room of the map. The block that never ends makes its rooms from the map files
    each time a world is loaded, so they have to be the same as when the world began."""
    number = 0
    for name in sorted(name for name in os.listdir(MAP_DIR) if name.endswith(".lotheader")):
        with open(os.path.join(MAP_DIR, name), "rb") as f:
            rooms = lotfile.read_header(f.read()).rooms
        number = zlib.crc32(repr([(r.name, r.level, r.rects) for r in rooms]).encode(), number)
    return number


def write_layout(plan):
    """Share generated bounds and plant origins with Lua."""
    if plan.endless:
        return write_parts(plan)
    sites = "".join("    {%d, %d},\n" % plan.crossing_at(i, j) for i, j in plan.plants)
    write_text(os.path.join(os.path.dirname(os.path.dirname(TRANSLATIONS)), "ProjectKhrusch_Layout.lua"),
               "-- Generated by build_map.py\nProjectKhruschPlants = {\n" + sites +
               "}\nProjectKhruschOrigin = %d\n" % plan.origin[0] +
               "ProjectKhruschBounds = { last = %d, floors = %d, step = %d, width = %d }\n" %
               (plan.origin[0] + plan.extent - 1, plan.floors, KB.MODULE, KB.CROSS))


# The start screen offers homes only. All other places are a surprise, and the test window jumps to them (write_parts)
HOMES = ("Better flats", "Dormitory", "Run-down wing")


def write_map_files(plan, spawns):
    write_layout(plan)
    factory = " There is a factory in the middle." if plan.factories else ""
    if plan.plants:
        factory += f" Power plants: {len(plan.plants)}."
    write_text(os.path.join(MAP_DIR, "map.info"),
               f"title={TITLE}\n"
               "fixed2x=true\n"
               "description=The Khrusch megastructure: "
               + ("a block that never ends" if plan.endless else f"{plan.courts} x {plan.courts} courtyards") +
               f", {plan.floors} floors.{factory}\n"
               "zoomX=0\nzoomY=0\nzoomS=0\n")       # the start screen shows the whole picture
    write_text(os.path.join(MAP_DIR, "objects.lua"), "\n".join(["objects = {"] + [
        f'  {{ name = "{name}", type = "{kind}", x = {x}, y = {y}, z = {z}, width = {w}, height = {h} }},'
        for name, kind, x, y, z, w, h in plan.zones()] + ["}", ""]))
    world_map.write(plan, MAP_DIR, TRANSLATIONS, HOME if plan.endless else 0)
    w, h = start_map.write(plan, MAP_DIR)
    regions = [(MAP_NAME, "spawnpoints.lua")]        # listed under the map's title
    write_spawns("spawnpoints.lua", spawns, (w / 2, h / 2))
    places = {"Beside the factory": plan.spawns(near=KB.CROSS)} if plan.factories else {}
    for name, spots in {**places, **{name: spots for name, spots in plan.starts().items() if name in HOMES}}.items():
        regions.append((name, f"spawnpoints_{re.sub('[^a-z]+', '_', name.lower())}.lua"))
        write_spawns(regions[-1][1], spots, (w / 2, h / 2))
    write_text(os.path.join(MAP_DIR, "spawnregions.lua"), "\n".join(
        ["function SpawnRegions()", "    return {"] +
        [f'        {{ name = "{name}", file = "media/maps/{MAP_NAME}/{f}" }},' for name, f in regions] +
        ["    }", "end", ""]))


def build_one(job):
    """Build and write one cell. -> its numbers, for build_info.json"""
    plan, cx, cy, keep = job
    t0 = time.time()
    problems = []
    dx, dy = cx * KB.CELL, cy * KB.CELL
    b = KB.build_cell(plan, cx, cy)
    cm = lotgen.from_building(b, ground=make_ground(plan, cx, cy), problems=problems,
                              roof_extra=make_vents(plan, cx, cy),
                              beyond=lambda x, y: plan.under_roof(x + dx, y + dy),
                              part=lambda x, y: plan.part(x + dx, y + dy), top=plan.floors)
    warnings, away = lotgen.write(cm, cx, cy, MAP_DIR, tiledefs=TileDefs(),
                                  zombies=make_zombies(plan, cx, cy), home=plan.home)
    problems += warnings
    info = {"cell": [cx, cy], "rooms": len(cm.rooms), "buildings": len(cm.buildings),
            "largest_building_rooms": max((len(x) for x in cm.buildings), default=0),
            "squares": sum(len(st) for st in cm.levels.values()),
            "room_names": Counter(r.name for r in cm.rooms), "seconds": round(time.time() - t0, 1)}
    return info, problems, away, cm if keep else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--courts", type=int, default=KB.COURTS)
    ap.add_argument("--floors", type=int, default=6)
    ap.add_argument("--seed", default="khrusch")
    ap.add_argument("--no-factory", action="store_true", help="leave the middle courtyard empty")
    ap.add_argument("--endless", action="store_true", help="the parts for the block that never ends")
    ap.add_argument("--no-places", action="store_true", help="flats everywhere")
    ap.add_argument("--no-previews", action="store_true")
    ap.add_argument("--reuse-tiles", action="store_true", help="cache verified tiles for --no-previews development builds")
    ap.add_argument("--jobs", type=int, default=os.cpu_count(), help="cells built at once")
    a = ap.parse_args()

    t0 = time.time()
    import build_tiles   # our own tiles first: the map uses them
    if a.reuse_tiles and a.no_previews:
        import tile_cache
        tile_cache.build(build_tiles)
    else:
        build_tiles.build(preview=not a.no_previews)
    TileDefs()           # fill the cache once, before the cells need it
    middle = a.courts // 2
    plan = KB.standard(a.courts, a.floors, a.seed, not a.no_factory, not a.no_places, a.endless)
    cells = plan.cells()
    print(f"block: {a.courts} x {a.courts} courtyards, {a.floors} floors, {len(cells)} cells "
          f"({time.time() - t0:.1f}s)")

    if os.path.isdir(OLD_MAP_DIR):   # a second copy of the map would clash with this one
        shutil.rmtree(OLD_MAP_DIR)
    shutil.rmtree(MAP_DIR, ignore_errors=True)
    os.makedirs(MAP_DIR)
    hall = plan.crossing_at(middle, middle)
    shown = (hall[0] // KB.CELL, hall[1] // KB.CELL)
    jobs = [(plan, cx, cy, (cx, cy) == shown and not a.no_previews) for cx, cy in cells]
    infos, picture, away = [], None, defaultdict(dict)       # away: rooms for the headers of other cells
    with multiprocessing.Pool(min(a.jobs, len(jobs))) as pool:
        for info, problems, left, cm in pool.imap(build_one, jobs):
            for (cell, part), rooms in left.items():
                away[cell].setdefault(part, []).extend(rooms)
            infos.append(info)
            picture = cm or picture
            print(f"  cell {info['cell']}: {info['rooms']} rooms, {info['buildings']} building(s), "
                  f"{info['seconds']}s")
            for p in problems[:10]:
                print("    problem:", p)
    for cell, more in away.items():
        lotgen.add_rooms(*cell, MAP_DIR, more, plan.part)
    spawns = plan.spawns()
    write_map_files(plan, spawns)
    names = sum((i.pop("room_names") for i in infos), Counter())
    summary = {
        "courts": a.courts, "floors": a.floors, "seed": a.seed, "origin": plan.origin,
        "factories": [(*ij, kind) for ij, kind in plan.factories.items()], "plants": plan.plants, "rooms": sum(i["rooms"] for i in infos),
        "squares": sum(i["squares"] for i in infos), "room_names": dict(names.most_common()),
        "flat_stories": dict(KB.flat_stories(plan)),
        "wing_floor_themes": dict(Counter(plan.themes.values())),
        "places": dict(Counter(kind for kind, *_ in plan.listing)),
        "odd_floors": dict(Counter(plan.odd.values()), alike=len(plan.alike)),
        "spawn_points": len(spawns), "starts": {name: len(spots) for name, spots in plan.starts().items()},
        "cells": infos,
        "bytes": sum(os.path.getsize(os.path.join(MAP_DIR, f)) for f in os.listdir(MAP_DIR)),
    }
    write_text(os.path.join(MAP_DIR, "build_info.json"), json.dumps(summary, indent=1) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k not in ("room_names", "cells")}, indent=1))
    print(f"map written in {time.time() - t0:.1f}s")

    if not a.no_previews:
        import render
        os.makedirs(PREVIEWS, exist_ok=True)
        start_map.draw(plan).save(os.path.join(PREVIEWS, "map_places.png"))
        x, y = hall[0] - shown[0] * KB.CELL, hall[1] - shown[1] * KB.CELL
        render.cell_plan(picture, os.path.join(PREVIEWS, "map_plan_ground.png"), level=0)
        render.cell_plan(picture, os.path.join(PREVIEWS, "map_plan_floor1.png"), level=1)
        # The crossing north-west of the middle courtyard, with the wings that lead to it
        for name, level, back, size in (("ground", 0, 25, 40), ("floor1", 1, 10, 25)):
            render.cell_iso(picture, max(0, x - back), max(0, y - back), size, size, [level],
                            os.path.join(PREVIEWS, f"map_iso_{name}.png"))
        print(f"previews drawn in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
