"""Build the playable test map into the mod folder.

    python build_map.py                 # 3 x 3 courtyards, 6 floors
    python build_map.py --courts 2 --floors 4 --no-previews

Writes ProjectKhrusch/common/media/maps/ProjectKhrusch/: the cell's .lotheader, .lotpack
and chunkdata, map.info, spawnpoints.lua and objects.lua, plus build_info.json (what was
generated, for the notes). Previews go to ../Previews/map_*.png.

The map is a world of its own (no lots= line in map.info), one cell at CELL.
"""
import argparse
import json
import os
import shutil
import time
import zlib
from collections import Counter

import khrusch_block as KB
import kit
import lotgen
from pzdata import TileDefs

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
MAP_NAME = "ProjectKhrusch"
# The map goes in common/, not in the 42.0/ version folder: in 42.23 the game listed a map kept
# only in 42.0/media/maps when the mod also had a common/ folder, and missed it when it did not.
MAP_DIR = os.path.join(ROOT, "ProjectKhrusch", "common", "media", "maps", MAP_NAME)
OLD_MAP_DIR = os.path.join(ROOT, "ProjectKhrusch", "42.0", "media", "maps")   # before Dec 20
PREVIEWS = os.path.join(ROOT, "Previews")
CELL = (0, 0)
TITLE = "Khrusch: test block"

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


def make_ground(info):
    """Paths along the walls, grass elsewhere: in the courtyards and around the block."""
    ox, oy = info["origin"]
    ext = info["extent"]

    def inside(x, y):
        return ox <= x < ox + ext and oy <= y < oy + ext

    def ground(x, y):
        if inside(x, y):
            lx, ly = (x - ox) % KB.MODULE, (y - oy) % KB.MODULE
            # Courtyard squares run from CROSS to MODULE - 1 in both directions
            edge = min(lx - KB.CROSS, KB.MODULE - 1 - lx, ly - KB.CROSS, KB.MODULE - 1 - ly)
            if edge == 0:
                return [_pick(kit.GROUND_PAVING, x, y)]
            return [_pick(kit.GROUND_GRASS, x, y)]
        d = max(ox - x, x - (ox + ext - 1), oy - y, y - (oy + ext - 1))
        if d <= 2:
            return [_pick(kit.GROUND_PAVING, x, y)]
        if 6 <= d <= 11:
            return [_pick(kit.GROUND_ASPHALT, x, y)]
        return [_pick(kit.GROUND_GRASS, x, y)]
    return ground


def make_vents(info):
    """Vent boxes on the roof over the flats' bathrooms: one for every second pair of flats."""
    ox, oy = info["origin"]
    spots = set()
    for i, j, vertical in KB.wing_list(info["courts"]):
        x0 = ox + KB.MODULE * i + (0 if vertical else KB.CROSS)
        y0 = oy + KB.MODULE * j + (KB.CROSS if vertical else 0)
        for k in (1, 3, 5):
            for across in (2, 12):
                along = 7 * k + 3
                spots.add((x0 + across, y0 + along) if vertical else (x0 + along, y0 + across))
    return lambda x, y, z: kit.ROOF_VENT if z == info["floors"] and (x, y) in spots else None


def make_zombies(info):
    ox, oy = info["origin"]
    ext = info["extent"]

    def z(cx, cy):
        x0, y0 = cx * 8, cy * 8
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


def write_map_files(info):
    cx, cy = CELL
    write_text(os.path.join(MAP_DIR, "map.info"),
               f"title={TITLE}\n"
               "fixed2x=true\n"
               "description=One test block of the Khrusch megastructure: "
               f"{info['courts']} x {info['courts']} courtyards, {info['floors']} floors.\n"
               f"zoomX={cx * 256 + 128}\nzoomY={cy * 256 + 128}\nzoomS=3.0\n")
    lines = [f"        {{ posX = {cx * 256 + x}, posY = {cy * 256 + y}, posZ = {z} }},"
             for x, y, z in info["spawns"]]
    body = ["function SpawnPoints()", "    local flats = {"] + lines + ["    }", "    return {"]
    body += [f"        {p} = flats," for p in PROFESSIONS]
    body += ["    }", "end", ""]
    write_text(os.path.join(MAP_DIR, "spawnpoints.lua"), "\n".join(body))
    write_text(os.path.join(MAP_DIR, "objects.lua"), "objects = {\n}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--courts", type=int, default=3)
    ap.add_argument("--floors", type=int, default=6)
    ap.add_argument("--seed", default="khrusch")
    ap.add_argument("--factory", action="store_true",
                    help="put the draft factory in the middle courtyard")
    ap.add_argument("--no-previews", action="store_true")
    a = ap.parse_args()

    t0 = time.time()
    import build_tiles   # our own tiles first: the map uses them
    build_tiles.build(preview=not a.no_previews)
    b, info = KB.build_block(courts=a.courts, floors=a.floors, seed=a.seed,
                             origin=(24, 24) if a.courts == 3 else (40, 40),
                             factories=[(a.courts // 2, a.courts // 2)] if a.factory else [])
    print(f"block: {a.courts} x {a.courts} courtyards, {a.floors} floors, "
          f"{len(b.rooms())} BuildingEd rooms ({time.time() - t0:.1f}s)")

    problems = []
    cm = lotgen.from_building(b, ground=make_ground(info), problems=problems,
                              roof_extra=make_vents(info))
    for p in problems[:20]:
        print("  layout:", p)
    td = TileDefs()
    if os.path.isdir(OLD_MAP_DIR):   # a second copy of the map would clash with this one
        shutil.rmtree(OLD_MAP_DIR)
    os.makedirs(MAP_DIR, exist_ok=True)
    warnings = lotgen.write(cm, *CELL, MAP_DIR, tiledefs=td, zombies=make_zombies(info))
    for w in warnings:
        print("  warning:", w)
    write_map_files(info)
    sizes = {f: os.path.getsize(os.path.join(MAP_DIR, f)) for f in sorted(os.listdir(MAP_DIR))}
    biggest = max(len(bb) for bb in cm.buildings)
    summary = {
        "courts": a.courts, "floors": a.floors, "seed": a.seed, "cell": CELL,
        "levels": sorted(cm.levels), "rooms": len(cm.rooms), "buildings": len(cm.buildings),
        "largest_building_rooms": biggest,
        "room_names": dict(Counter(r.name for r in cm.rooms).most_common()),
        "flat_stories": dict(info["stories"]),
        "wing_floor_themes": dict(Counter(info["themes"].values())),
        "spawn_points": len(info["spawns"]),
        "squares": sum(len(st) for st in cm.levels.values()),
        "files": sizes,
    }
    write_text(os.path.join(MAP_DIR, "build_info.json"), json.dumps(summary, indent=1) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "room_names"}, indent=1))
    print(f"map written in {time.time() - t0:.1f}s")

    if not a.no_previews:
        import render
        os.makedirs(PREVIEWS, exist_ok=True)
        render.cell_plan(cm, os.path.join(PREVIEWS, "map_plan_floor1.png"), level=1)
        ox, oy = info["origin"]
        render.cell_iso(cm, ox, oy, 40, 40, [0], os.path.join(PREVIEWS, "map_iso_ground.png"))
        render.cell_iso(cm, ox, oy, 24, 24, [1], os.path.join(PREVIEWS, "map_iso_floor1.png"))
        print(f"previews drawn in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
