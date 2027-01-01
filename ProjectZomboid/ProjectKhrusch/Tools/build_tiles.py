"""Build Khrusch's own tiles: python build_tiles.py

Redraws vanilla sprites, so the new tiles keep the vanilla shapes (and with them how the game
treats them), and writes:
  ProjectKhrusch/42.0/media/texturepacks/ProjectKhrusch.pack   the sprites
  ProjectKhrusch/42.0/media/ProjectKhrusch.tiles               their properties
  ProjectKhrusch/common/media/depthmaps/DEPTH_*.png            depth maps
  ProjectKhrusch/common/media/tileGeometry.txt                 their shapes, and where curtains hang
  Previews/custom_tiles.png                                    a contact sheet
  .cache/khrusch_*.png                                         the tilesheets, for TileZed

The drawing is in the tile_*.py files. Tilesets (8 columns each):
  khrusch_walls_01     walls in the vanilla sheet layout: plain pieces at base..base+3 (W, N, NW,
                       SE), window and door pieces at base+8..base+11 (see STYLES)
  khrusch_walls_02     wall pieces with the wide opening, 4 per wall style in the order of
                       kit.WIDE_WALLS, then the same for wall grime (kit.WIDE_GRIME)
  khrusch_walls_03     the same for the narrow window, 2 per wall style (kit.NARROW_WALLS)
  khrusch_walls_04     worn variants of the corridor paints: 10 per paint, W and N for each; the
                       three tidy ones, the three dirty ones, those of kit.PLACE_PAINTS, soot
  khrusch_walls_05     wall pieces for vanilla's shop window, 2 per wall style (kit.FRONT_WALLS)
  khrusch_windows_01   the living-room window, two squares wide, in two halves (A 0-7, B 8-15; each
                       W, N closed, then open, smashed and without glass, as in vanilla), and the
                       narrow window for kitchens and stair halls (C, 16-23), and charred frames (24-29)
  khrusch_windows_02   the same with a sunburst grille: 24 for each of tile_windows.GRILLES
  khrusch_curtains_01  curtains for the windows (A, B, C as above)
  khrusch_fixtures_01  red emergency lamps: on a W, N, E or S wall (0-3), on a steel column (4, 5); a floor
                       lamp that always burns (6). Their light comes from ProjectKhrusch_EmergencyLights.lua,
                       not from the tile, so it shines with the power off
  khrusch_switches_01  a light switch in the middle of a W, N, E or S wall
  khrusch_doors_01     doors, 4 per style (tile_props.DOORS, all of steel, and the wooden one of better
                       flats): W, N, open W, open N; then the gate with its bar across (32-35), and a bar on the
                       far side of a W or N gate, for the square behind it (36, 37)
  khrusch_floors_01    old concrete, 8 variants: tidy (0-7) and dirty (8-15)
  khrusch_floors_02    grass, soil, asphalt, slabs and ash inside a building (tile_ruins.GROUND)
  khrusch_props_01     foot grates (0, 1), rag mats (2, 3), a carpet runner (4, 5), mailboxes (8-23)
  khrusch_stairs_01    concrete steps in vanilla's layout: W 0-2, N 8-10
  khrusch_railings_01  painted railings, 8 per paint: level W, N, NW, SE, then for a north flight
  khrusch_railings_02  a railing with a wire mesh, which nobody can climb: W, N, NW, SE
  khrusch_clothes_01   protective suits on vanilla's clothes rail: a full one (0, 1), a half-empty one (2, 3), the same
                       along a west wall (4 to 7). ProjectKhrusch_Loot.lua hangs them there
  khrusch_clothes_02   vanilla's dresses in the colours of coats, for the four tiles of tile_props.HANGERS: a full rail, a
                       half-empty one, and both again with other dresses
  khrusch_ruins_01     bricked-up doorways, holes in walls, soot over windows (tile_ruins.ON_WALLS)
  khrusch_burnt_01     vanilla's furniture after a fire (kit.CHARRED)
  khrusch_dummies_01   mannequins in everyday clothes, four each: looking N, E, S, W (kit_places.DUMMIES)
  khrusch_chalk_01     what is left of a mannequin, three heaps of plaster (0-2), and the puff before (8-14)
  khrusch_blind_01     windows that are only painted on an outer wall, 4 for each of A, B, C: closed curtains (W, N),
                       curtains drawn back (W, N)
  khrusch_school_01    drapes for a stage, W and N of each (tile_school.DRAPES)
  khrusch_school_02    parts of a cinema's screen and a barre, W and N of each (tile_school.FLAT), and children's drawings
                       for W walls
  khrusch_growth_01    plaster that grows on floors, and mounds of it (tile_growth.index)
  khrusch_growth_02    the same on walls
  khrusch_pool_01      the bottom of a swimming pool with its lanes, the deck and its edges (tile_pool.FLOORS)
  khrusch_marks_01     what somebody drew or painted on the floor (tile_marks.index)
  khrusch_models_01    furniture vanilla doesn't have, W, N, E, S of each (tile_models.MODELS)
  khrusch_power_01...  the machines of the power plant, a tile for each square and floor (tile_power.PIECES)
"""
import os
import shutil

import numpy as np
from PIL import Image

import kit
import kit_places as K
import paths
import tile_chalk as chalk
import tile_frost
import tile_growth as growth
import tile_marks as marks
import tile_models as models
import tile_pool as pool
import tile_posters as posters
import tile_power as power
import tile_props as P
import tile_ruins as ruins
import tile_school as school
import tile_bakery
import tile_farm
import tile_food
import tile_sewing
import tile_water
import tile_printing
import tile_lives
import tile_radio
import tile_signs as signs
import tile_steam
import tile_steel as steel
import tilepack as T
from pzdata import norm
from pzpack import Sprites
from tile_base import DIRTY, TIDY, corner_geometry, frame, wall_columns
from tile_walls import WEAR, aggregate, covered, faded, painted, panel, veneer
from tile_windows import (CHARRED, CURTAIN_SIDES, GRILLES, SHAPE, STATES, barred_props, barred_window,
                          blind_window, curtain_props, front_wall, opening_masks, wide_curtain, wide_grime, wide_wall,
                          wide_window, window_props)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
MEDIA = os.path.join(ROOT, "ProjectKhrusch", "42.0", "media")
COMMON = os.path.join(ROOT, "ProjectKhrusch", "common", "media")
PACK_NAME = "ProjectKhrusch"
COLUMNS = 8
SIDES = {"W": "West", "N": "North"}
SEAM_BASE = 12          # khrusch_walls_01: outer walls with a seam (free, as parapets have no doors)
OFFSETS = (0, 1, 2, 3, 8, 9, 10, 11)

# (label, base in our sheet, vanilla tileset, vanilla base, how to redraw)
STYLES = [
    ("concrete panels", 0, "walls_garage_02", 16, "panel"),
    ("concrete parapet", 4, "walls_garage_02", 20, "aggregate"),
    ("leaf paint, whitewash", 16, "walls_interior_house_03", 20, ("leaf", TIDY)),
    ("pine paint, whitewash", 20, "walls_interior_house_03", 20, ("pine", TIDY)),
    ("washed paint, whitewash", 32, "walls_interior_house_03", 20, ("washed", TIDY)),
    ("dirty leaf paint", 36, "walls_interior_house_03", 20, ("leaf", DIRTY)),
    ("dirty pine paint", 68, "walls_interior_house_03", 20, ("pine", DIRTY)),
    ("dirty washed paint", 80, "walls_interior_house_03", 20, ("washed", DIRTY)),
] + [(f"{paint} paint, whitewash", base, "walls_interior_house_03", 20, (paint, TIDY))
     for paint, base in (("sky", 84), ("mint", 96), ("ochre", 100), ("slate", 112), ("brown", 116))] + [
    ("faded floral wallpaper", 48, "walls_interior_house_03", 52, "faded"),
    ("faded pink wallpaper", 52, "walls_interior_house_04", 52, "faded"),
    ("faded green damask", 64, "walls_interior_house_02", 84, "faded"),
    ("veneer, olive paint", 128, "walls_interior_house_03", 20, "veneer"),
    ("soot", 132, "walls_interior_house_03", 20, ("burnt", DIRTY)),
]

# ---------------------------------------------------------------------------------------
# Depth and shapes (B42). The game sorts what stands on a square by depth maps, one picture per
# tileset, and by shapes in tileGeometry.txt. Ours are vanilla's: without them the curtains hung in
# front of a bed against the same wall. (tileDepthTextureAssignments.txt can't lend a mod's tile a
# vanilla map.) Walls need none.
# ---------------------------------------------------------------------------------------
ON_WALL = (1, 0, 2, 3)                              # W, N, E, S among lighting_indoor_01's switches
CURTAIN_OFFSET = ("-0.4062 1.9688 0.0000", "0.0000 1.9688 -0.4062")     # W, N
SHEER = "Translucent = true"        # as vanilla has it for curtains, railings and things on walls

# Boxes in 1/10000 of a square, x east, y up, z south: (where, lowest corner, highest corner)
CURTAIN_BOXES = (                                   # W, E, N, S
    [("-4284x0x1", "-247x0x-5000", "247x24494x5000")],
    [("4220x0x-78", "-229x0x-5000", "229x24494x5000"), ("0x0x0", "4900x0x-8000", "5000x24495x8000")],
    [("0x0x0", "-5000x0x-4500", "5000x24495x-4300")],
    [("0x0x0", "-4500x0x4500", "5000x24495x5000")])
WALL_BOXES = (                                      # something thin on a W, N, E, S wall
    [("0x0x0", "-4500x0x-5000", "-4000x24495x5000")],
    [("0x0x0", "-5000x0x-4500", "5000x24495x-4000")],
    [("0x0x0", "4500x0x-5000", "5000x24495x5000")],
    [("0x0x0", "-5000x0x4500", "5000x24495x5000")])
COLUMN_BOXES = (                                    # the two steel columns with lamps
    [("3767x0x826", "-465x0x-2656", "465x24494x2656"),
     ("-1317x0x826", "-465x0x-2656", "465x24494x2656"),
     ("1206x0x1111", "-2095x0x-465", "2095x24494x465")],
    [("1218x0x3261", "-2656x0x-465", "2656x24494x465"),
     ("1215x0x-1828", "-2656x0x-465", "2656x24494x465"),
     ("1409x0x707", "-465x0x-2095", "465x24494x2095")])
RAILING_BOXES = (                                   # level W, N, NW, SE, then one down a flight
    [("0x0x0", "-5000x0x-8000", "-4000x24495x5000")],
    [("0x0x0", "-8000x0x-5000", "5200x24495x-4000")],
    [("0x0x0", "-5000x0x-5000", "6000x24495x-4000"), ("0x0x0", "-5000x0x-4500", "-4000x24495x6000")],
    [("0x0x0", "-5000x0x-5000", "-4000x24495x-4000"),
     ("0x0x0", "-8000x0x-5000", "-5000x24495x-4000"),
     ("0x0x0", "-5000x0x-8000", "-4000x24495x-5000")],
    [("0x0x0", "-5000x0x-6000", "-4000x24495x6000")], [], [], [])


def depth_map(tileset, images, source):
    """The depth picture for one of our tilesets; source(i) -> (vanilla tileset, tile index), or the map itself."""
    sheets = {}
    out = np.zeros((tileset.rows * T.FRAME_H, COLUMNS * T.FRAME_W), np.uint8)
    for i in range(len(tileset.tiles)):
        if f"{tileset.name}_{i}" not in images:
            continue
        found = source(i)
        if isinstance(found, np.ndarray):
            x, y = i % COLUMNS * T.FRAME_W, i // COLUMNS * T.FRAME_H
            out[y:y + T.FRAME_H, x:x + T.FRAME_W] = found
            continue
        name, idx = found
        if name not in sheets:
            sheets[name] = np.asarray(Image.open(paths.depth_map(name)).convert("RGBA"))
        x, y = idx % COLUMNS * T.FRAME_W, idx // COLUMNS * T.FRAME_H
        tile = sheets[name][y:y + T.FRAME_H, x:x + T.FRAME_W]
        d = np.where(tile[..., 3] > 0, tile[..., 0], 0).astype(np.uint8)
        # Vanilla's maps can be a pixel or two narrower than our sprites: spread them outwards
        need = np.asarray(images[f"{tileset.name}_{i}"])[..., 3] > 0
        for _ in range(8):
            if not (need & (d == 0)).any():
                break
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                near = np.roll(d, (dy, dx), (0, 1))
                d = np.where((d == 0) & (near > 0), near, d)
        x, y = i % COLUMNS * T.FRAME_W, i // COLUMNS * T.FRAME_H
        out[y:y + T.FRAME_H, x:x + T.FRAME_W] = d
    img = Image.fromarray(out, "P")
    img.putpalette([v for g in range(256) for v in (g, g, g)])
    return img


def geometry_file(sheets):
    """tileGeometry.txt: shapes and properties of the tiles that have them."""
    def tile(tileset, i, boxes, prop):
        out = [f"        /* {tileset}_{i} */", "        tile", "        {",
               f"            xy = {i % COLUMNS}x{i // COLUMNS},", ""]
        for move, lo, hi in boxes:
            out += ["            box", "            {", f"                translate = {move},",
                    "                rotate = 0x0x0,", f"                min = {lo},",
                    f"                max = {hi},", "            }", ""]
        if prop:
            out += ["            properties", "            {", f"                {prop},",
                    "            }"]
        return out + ["        }", ""]

    geo = ["tileGeometry", "{", "    VERSION = 2,", ""]
    for ts in sheets.sets:
        if ts.name not in sheets.shapes:
            continue
        geo += ["    tileset", "    {", f"        name = {ts.name},", ""]
        for i in range(len(ts.tiles)):
            shape = sheets.shapes[ts.name](i) if f"{ts.name}_{i}" in sheets.images else None
            if shape:
                geo += tile(ts.name, i, *shape)
        geo += ["    }", ""]
    return "\n".join(geo + ["}", ""])


class Sheets:
    """The tilesets being built."""

    def __init__(self, sprites, vanilla):
        self.sprites, self.vanilla = sprites, vanilla
        self.images = {}                 # tile name -> picture
        self.sets = []
        self.depths = {}                 # tileset name -> function: tile -> vanilla tile's map
        self.shapes = {}                 # tileset name -> function: tile -> (boxes, property)

    def tileset(self, name, ident, count, depth=None, shape=None):
        # Saves know a tile by its tileset's number and its place there
        if count > 512 or any(ts.id == ident for ts in self.sets):
            raise ValueError(f"{name}: more than 512 tiles, or number {ident} is taken")
        ts = T.Tileset(name, COLUMNS, -(-count // COLUMNS), ident=ident)
        self.sets.append(ts)
        if depth:
            self.depths[name] = depth
        if shape:
            self.shapes[name] = shape
        return ts

    def put(self, ts, i, img, props):
        self.images[f"{ts.name}_{i}"] = img
        ts.tiles[i] = props

    def picture(self, tile):
        """One of our pictures or a vanilla one, by BuildingEd or game name."""
        tile = norm(tile)
        return self.images[tile] if tile in self.images else frame(self.sprites, tile)

    def props(self, tile):
        """A copy of a vanilla tile's properties."""
        name, i = norm(tile).rsplit("_", 1)
        return dict(self.vanilla[name].tiles[int(i)])


def walls(S):
    ts = S.tileset("khrusch_walls_01", 1, max(b for _, b, *_ in STYLES) + 12)
    paints = [how for *_, how in STYLES if isinstance(how, tuple)]
    worn = S.tileset("khrusch_walls_04", 7, 10 * len(paints))
    for label, base, src, sbase, how in STYLES:
        # Wall geometry comes from the plain W and N pieces of the same vanilla style
        geo_w = wall_columns(frame(S.sprites, f"{src}_{sbase}"))
        geo_n = wall_columns(frame(S.sprites, f"{src}_{sbase + 1}"))
        for off in OFFSETS:
            if label == "concrete parapet" and off > 3:
                continue                  # a low wall has no window or door pieces
            name = f"{ts.name}_{base + off}"
            img = frame(S.sprites, f"{src}_{sbase + off}")
            if how in ("aggregate", "panel"):
                img = aggregate(img, name)
                if how == "panel":
                    img = panel(img, name, corner_geometry(off, geo_w, geo_n))
            elif how == "faded":
                img = faded(img, name)
            elif how == "veneer":
                img = covered(veneer())(img, corner_geometry(off, geo_w, geo_n), off)
            else:
                img = painted(how[0], dirt=how[1])(img, corner_geometry(off, geo_w, geo_n), off)
            props = S.props(f"{src}_{sbase + off}")
            for key in ("CornerNorthWall", "CornerWestWall"):
                if key in props:
                    props[key] = f"{ts.name}_{base + int(props[key].rsplit('_', 1)[1]) - sbase}"
            S.put(ts, base + off, img, props)
        if how in paints:                 # the other variants of its plain W and N pieces
            for v in range(1, len(WEAR)):
                paint = painted(how[0], v, how[1])
                for f, geo in enumerate((geo_w, geo_n)):
                    S.put(worn, 10 * paints.index(how) + 2 * (v - 1) + f,
                          paint(frame(S.sprites, f"{src}_{sbase + f}"), geo, f),
                          S.props(f"{src}_{sbase + f}"))
    # Outer walls with the seam between two panels on their left edge: W and N, plain pieces only
    for f, facing in enumerate("WN"):
        plain = f"walls_garage_02_{16 + f}"
        img = aggregate(frame(S.sprites, plain), f"{ts.name}_{f}")
        S.put(ts, SEAM_BASE + f, panel(img, f"{ts.name}_{f}", wall_columns(frame(S.sprites, plain)),
                                       seam=facing), S.props(plain))


def windows(S):
    """The wide window (A in 0-7, B in 8-15) and the narrow one (C in 16-23), without and with a
    grille, their charred frames (24-29), and the wall pieces and grime around them."""
    def depth(i):
        return "fixtures_windows_01", i % 2

    def shape(i):
        return [], f"CurtainOffset = {CURTAIN_OFFSET[i % 2]}"

    plain = S.tileset("khrusch_windows_01", 3, 32, depth, shape)
    barred = S.tileset("khrusch_windows_02", 13, 24 * len(GRILLES), depth, shape)
    for h, half in enumerate("ABC"):
        for s, state in enumerate(STATES):
            for f, facing in enumerate("WN"):
                i = 8 * h + 2 * s + f
                S.put(plain, i, wide_window(facing, half, state), window_props(facing, half, state))
                for g, (sun, front) in enumerate(GRILLES):
                    S.put(barred, 24 * g + i, barred_window(facing, half, state, sun, front),
                          barred_props(facing, half, state))
        for f, facing in enumerate("WN"):
            S.put(plain, 24 + 2 * h + f, wide_window(facing, half, CHARRED), window_props(facing, half, CHARRED))
    for name, ident, halves, styles in (("khrusch_walls_02", 4, "AB", kit.WIDE_WALLS),
                                        ("khrusch_walls_03", 6, "C", kit.NARROW_WALLS)):
        step = 2 * len(halves)
        ts = S.tileset(name, ident, step * (len(styles) + len(kit.WIDE_GRIME)))
        for k, entry in enumerate(styles + kit.WIDE_GRIME):
            for h, half in enumerate(halves):
                for f, facing in enumerate("WN"):
                    tile = entry.tile(SIDES[facing])
                    if k < len(styles):
                        img = wide_wall(S.picture(tile), S.picture(entry.tile(SIDES[facing] + "Window")),
                                        facing, half)
                        props = {"Window" + facing: "", "WindowShape": SHAPE[half], "wall": ""}
                    else:
                        img, props = wide_grime(S.picture(tile), facing, half), S.props(tile)
                    S.put(ts, step * k + 2 * h + f, img, props)


def shop_fronts(S):
    """Wall pieces for vanilla's shop window, fixtures_windows_metal_8 and 9."""
    ts = S.tileset("khrusch_walls_05", 17, 2 * len(kit.FRONT_WALLS))
    for k, entry in enumerate(kit.FRONT_WALLS):
        for f, facing in enumerate("WN"):
            pattern = frame(S.sprites, f"walls_exterior_house_05_{8 + f}")
            S.put(ts, 2 * k + f, front_wall(S.picture(entry.tile(SIDES[facing])), pattern),
                  {"Window" + facing: "", "WindowShape": "5", "wall": ""})


def curtains(S):
    """A in 0-7, B in 8-15, C in 16-23: closed W, E, N, S, then the same drawn back."""
    ts = S.tileset("khrusch_curtains_01", 5, 24,
                   lambda i: ("fixtures_windows_curtains_01", i % 4),
                   lambda i: (CURTAIN_BOXES[i % 4], SHEER))
    for h, half in enumerate("ABC"):
        for s, state in enumerate(("closed", "open")):
            for k, side in enumerate(CURTAIN_SIDES):
                S.put(ts, 8 * h + 4 * s + k,
                      wide_curtain(frame(S.sprites, f"fixtures_windows_curtains_01_{8 + k}"),
                                   frame(S.sprites, f"fixtures_windows_curtains_01_{12 + k}"),
                                   side, half, state), curtain_props(side, state))


def blind_windows(S):
    """Windows painted on outer walls, for rooms that have none: per half A, B, C with closed curtains (W, N) and with
    curtains drawn back."""
    ts = S.tileset("khrusch_blind_01", 42, 12)
    for h, half in enumerate("ABC"):
        for s in range(2):
            for f, facing in enumerate("WN"):
                wall = [S.picture(kit.EXT_WALL.tile(SIDES[facing] + part)) for part in ("", "Window")]
                curtain = S.picture(f"khrusch_curtains_01_{8 * h + 4 * s + 2 * f}")
                S.put(ts, 4 * h + 2 * s + f, blind_window(*wall, facing, half, curtain), signs.sign_props(facing))


def props(S):
    """Lamps, doors, floors, stairs, railings and small things."""
    ts = S.tileset("khrusch_fixtures_01", 2, 8,
                   lambda i: ("lighting_indoor_01", ON_WALL[i] if i < 4 else 58) if i not in (4, 5) else
                   ("industry_01", 44 + i),
                   lambda i: (WALL_BOXES[i], SHEER) if i < 4 else (COLUMN_BOXES[i - 4], None) if i < 6 else None)
    for i, facing in enumerate(P.LAMP_FACINGS):
        S.put(ts, i, P.emergency_lamp(facing), P.lamp_props(facing))
    for k, (column, _) in enumerate(P.COLUMN_LAMPS):
        S.put(ts, 4 + k, P.column_lamp(S.sprites, k), S.props(column))
    S.put(ts, 6, P.burning_lamp(S.sprites), {"CustomName": "Lamp", "BlocksPlacement": ""})

    ts = S.tileset("khrusch_switches_01", 64, 4, lambda i: ("lighting_indoor_01", ON_WALL[i]),
                   lambda i: (WALL_BOXES[i], SHEER))
    for i, facing in enumerate(P.LAMP_FACINGS):
        S.put(ts, i, P.light_switch(facing), P.switch_props(S.props(f"lighting_indoor_01_{ON_WALL[i]}")))

    styles = *P.DOORS, "rich", *P.BARRED
    bars = 4 * len(styles)
    ts = S.tileset("khrusch_doors_01", 8, bars + 2,
                   lambda i: ("fixtures_doors_01", i % 4) if i < bars else ("lighting_indoor_01", ON_WALL[2 + i - bars]),
                   lambda i: None if i < bars else (WALL_BOXES[2 + i - bars], SHEER))
    for k in range(2):
        S.put(ts, bars + k, P.bar_behind(S.sprites, k), P.bar_props(k))
    for d, style in enumerate(styles):
        for k in range(4):
            tileset, base = P.RICH_DOOR if style == "rich" else P.DOOR_SOURCE
            vanilla = f"{tileset}_{base + k}"
            S.put(ts, 4 * d + k, frame(S.sprites, vanilla) if style == "rich" else P.steel_door(S.sprites, style, k),
                  P.door_props(S.props(vanilla), style))

    ts = S.tileset("khrusch_floors_01", 9, 2 * len(P.SLABS), lambda i: ("preset_depthmaps_01", 0))
    outline = frame(S.sprites, "floors_interior_tilesandwood_01_18")
    for k, dirt in enumerate((TIDY, DIRTY)):
        for v in range(len(P.SLABS)):
            S.put(ts, len(P.SLABS) * k + v, P.lay_flat(P.concrete_slab(v, dirt), outline),
                  {"CustomName": "Concrete Floor", "MaterialType": "Concrete", "attachedFloor": "",
                   "diamondFloor": "", "solidfloor": ""})

    first = ruins.ground_index()
    ts = S.tileset("khrusch_floors_02", 27, sum(count for _, count, *_ in ruins.GROUND.values()),
                   lambda i: ("preset_depthmaps_01", 0))
    for name, (draw, count, more, _) in ruins.GROUND.items():
        for v in range(count):
            S.put(ts, first[name] + v, P.lay_flat(np.clip(draw(v), 0, 255), outline),
                  {"CustomName": name.capitalize(), "attachedFloor": "", "diamondFloor": "", "solidfloor": "", **more})

    ts = S.tileset(pool.TILESET, 50, len(pool.FLOORS),
                   lambda i: ("preset_depthmaps_01" if pool.FLOORS[i] in pool.PLAIN else "floors_rugs_01", 0))
    for name, i in pool.index().items():
        S.put(ts, i, P.lay_flat(pool.floor(name), outline), {"CustomName": "Tiles", "MaterialType": "Ceramic", "attachedFloor": "",
              **({"diamondFloor": "", "solidfloor": ""} if name in pool.PLAIN else {})})

    ts = S.tileset("khrusch_props_01", 10, 24,
                   lambda i: ("floors_rugs_01", 0) if i < 8 else ("lighting_indoor_01", ON_WALL[i % 4]),
                   lambda i: (WALL_BOXES[i % 4], SHEER) if i >= 8 else None)
    for k, along in enumerate("xy"):
        S.put(ts, k, P.foot_grate(along), {"CustomName": "Foot Grate", "attachedFloor": ""})
        S.put(ts, 2 + k, P.rag_mat(along),
              {"CustomName": "Rag Mat", "IsMoveAble": "", "Material": "Fabric",
               "MoveType": "FloorRug", "PickUpWeight": "5", "attachedFloor": ""})
        S.put(ts, 4 + k, P.runner(along, outline), {"CustomName": "Carpet Runner", "attachedFloor": ""})
    for m, (paint, broken) in enumerate(P.MAILBOXES):
        for k, facing in enumerate("WNES"):
            S.put(ts, 8 + 4 * m + k, P.mailboxes(facing, paint, broken), P.mail_props(facing, paint))

    ts = S.tileset("khrusch_stairs_01", 11, 16, lambda i: ("fixtures_stairs_01", 16 + i))
    for i in (0, 1, 2, 8, 9, 10):
        S.put(ts, i, P.concrete_steps(S.sprites, 40 + i),
              dict(S.props(f"{P.STEPS_SOURCE}_{40 + i}"), MaterialType="Concrete"))

    ts = S.tileset("khrusch_railings_01", 12, 8 * len(P.RAILS),
                   lambda i: ("fixtures_railings_01", 28 + i % 8 if i % 8 < 4 else 4),
                   lambda i: (RAILING_BOXES[i % 8], SHEER))
    for r, paint in enumerate(P.RAILS):
        for k, src in enumerate(P.RAIL_TILES):
            rail = S.props(f"{P.RAIL_SOURCE}_{src}")
            for key in ("CornerNorthWall", "CornerWestWall"):
                if key in rail:
                    rail[key] = f"{ts.name}_{8 * r + int(rail[key].rsplit('_', 1)[1]) - 28}"
            S.put(ts, 8 * r + k, P.painted_railing(S.sprites, src, paint), rail)

    # Vanilla's steel railing under its wire mesh, without what makes them climbable
    ts = S.tileset("khrusch_railings_02", 62, 4)
    for k, mesh in enumerate((58, 57, 60, 61)):
        img = frame(S.sprites, f"fixtures_railings_01_{36 + k}")
        img.alpha_composite(frame(S.sprites, f"fencing_01_{mesh}"))
        S.put(ts, k, img, {"wall": "", "CustomName": "Railing", **(
            {"WallWTrans": ""}, {"WallNTrans": ""},
            {"WallNWTrans": "", "CornerNorthWall": f"{ts.name}_1", "CornerWestWall": f"{ts.name}_0"}, {"WallSE": ""})[k]})

    ts = S.tileset("khrusch_clothes_01", 20, 4 * len(P.SUITS))
    for f, fill in enumerate(P.SUITS):
        for k, img in enumerate(P.hanging_suits(fill)):
            S.put(ts, 2 * f + k, img, {})
            S.put(ts, 2 * len(P.SUITS) + 2 * f + 1 - k, img.transpose(Image.FLIP_LEFT_RIGHT), {})   # on a west wall
    ts = S.tileset("khrusch_clothes_02", 51, 2 * sum(map(len, P.DRESSES)))
    for i, (sheet, tile) in enumerate((sheet, tile) for sheet in ("01", "02") for tiles in P.DRESSES for tile in tiles):
        S.put(ts, i, P.everyday(frame(S.sprites, f"clothing_{sheet}_{tile}")), {})


def on_walls(S):
    """Signs, posters and steelwork: pictures the game lays on the wall itself."""
    for tileset, ident, sheet in signs.SHEETS:
        index = signs.sign_index(sheet)
        ts = S.tileset(tileset, ident, max(at + 2 * n for at, n in index.values()))
        for name, (squares, paint) in sheet().items():
            strip = signs.Strip(squares)
            paint(strip)
            mask, colour = signs.brushed(strip, name), signs.COLOURS.get(name, signs.PAINT)
            for q in range(squares):
                for f, facing in enumerate("WN"):
                    S.put(ts, index[name][0] + 2 * q + f, signs.on_wall(mask, facing, q, colour),
                          signs.sign_props(facing))
    index = posters.index()
    ts = S.tileset("khrusch_posters_01", 18, max(at + 2 * n for at, n in index.values()))
    for name, (first, squares) in index.items():
        flat = posters.SHEETS[name]().aged(name)
        for q in range(squares):
            for f, facing in enumerate("WN"):
                S.put(ts, first + 2 * q + f, posters.on_wall(flat, facing, q), signs.sign_props(facing))
    ts = S.tileset("khrusch_ruins_01", 28, 2 * len(ruins.ON_WALLS))
    for k, (name, draw) in enumerate(ruins.ON_WALLS.items()):
        for f, facing in enumerate("WN"):
            S.put(ts, 2 * k + f, ruins.on_wall(draw(name), facing), signs.sign_props(facing))
    ts = S.tileset("khrusch_steel_01", 15, 2 * len(steel.STEELWORK))
    for k, draw in enumerate(steel.STEELWORK.values()):
        for f, facing in enumerate("WN"):
            S.put(ts, 2 * k + f, draw(facing), signs.sign_props(facing))


def furniture(S):
    """Pieces modelled in space, each with a depth map of its own, and vanilla's after a fire."""
    maps = {}
    ts = S.tileset("khrusch_models_01", 26, models.count(), lambda i: maps[i])
    for name, (make, props_) in models.MODELS.items():
        for side in models.SIDES:
            tiles, first = models.paint(make(), side), models.index()[name, side]
            for k, square in enumerate(models.squares(name, side)):
                img, maps[first + k] = tiles[square]
                S.put(ts, first + k, img, dict(props_, CustomName=name.title(), Facing={
                    "W": "E", "N": "S", "E": "W", "S": "N"}[side]))

    def source(i):
        name, index = kit.CHARRED_FROM[i].rsplit("_", 1)
        return name, int(index)
    ts = S.tileset("khrusch_burnt_01", 29, len(kit.CHARRED_FROM), source)
    for i, tile in enumerate(kit.CHARRED_FROM):
        solid = {key: "" for key in ("BlocksPlacement", "solid", "solidtrans") if key in S.props(tile)}
        S.put(ts, i, ruins.charred(S.picture(tile), i), dict(solid, CustomName="Remains", GroupName="Charred"))


def standing():
    """The depth map of something that stands in the middle of a square."""
    y = np.mgrid[0:T.FRAME_H, 0:T.FRAME_W][0]
    return np.clip(np.where(y <= 224, 190 - (224 - y) * 2 / 3, 638 - 2 * y), 1, 255).astype(np.uint8)


def broken_plaster(S):
    """What a mannequin leaves when it shatters: heaps in 0-2, and the frames of the puff from 8 on."""
    body = standing()                                   # the cloud hangs where the mannequin was (dummies)
    ts = S.tileset("khrusch_chalk_01", 43, 16, lambda i: ("floors_rugs_01", 0) if i < chalk.FIRST_PUFF else body)
    for k in range(chalk.HEAPS):
        S.put(ts, k, chalk.heap(k), {"CustomName": "Broken Plaster", "container": "khruschplaster",
                                     "ContainerCapacity": "15", "BlocksPlacement": ""})
    for k in range(chalk.FRAMES):
        S.put(ts, chalk.FIRST_PUFF + k, chalk.puff(k), {})


def halls(S):
    """Drapes stand on an edge of a square; the screen, the barre and drawings are part of a wall, like signs."""
    ts = S.tileset("khrusch_school_01", 45, 2 * len(school.DRAPES), lambda i: school.depth("WN"[i % 2]),
                   lambda i: (WALL_BOXES[i % 2], SHEER))
    for k, name in enumerate(school.DRAPES):
        for f, facing in enumerate("WN"):
            S.put(ts, 2 * k + f, school.on_wall(school.picture(name), facing), {"CustomName": "Drape", "MaterialType": "Fabric"})
    first = 2 * len(school.FLAT)
    ts = S.tileset("khrusch_school_02", 49, first + len(school.DRAWINGS))
    for k, name in enumerate(school.FLAT):
        for f, facing in enumerate("WN"):
            S.put(ts, 2 * k + f, school.on_wall(school.picture(name), facing), signs.sign_props(facing))
    for k, tile in enumerate(school.DRAWINGS):
        S.put(ts, first + k, school.turned(S.picture(tile)), dict(S.props(tile), Facing="E"))


def plaster_growth(S):
    """On walls it is part of them, like signs; on the floor it lies like dirt; mounds stand there."""
    body, where = standing(), growth.index()
    mounds = {at for (kind, *_), (_, at) in where.items() if kind == "mound"}
    sets = {name: S.tileset(name, ident, sum(tileset == name for tileset, _ in where.values()), depth)
            for name, ident, depth in ((growth.ON_FLOORS, 46, lambda i: body if i in mounds else ("floors_rugs_01", 0)),
                                       (growth.ON_WALLS, 48, None))}
    holes = {}
    for f, facing in enumerate("WN"):
        plain, door = (np.asarray(S.picture(kit.EXT_WALL.tile(SIDES[facing] + part)))[..., 3] > 127 for part in ("", "Door"))
        holes["door", facing] = plain & ~door
        for half in "ABC":
            window, reveal = opening_masks(facing, half)
            holes[f"window {half}", facing] = window | reveal
    for img, kind, facing, tileset, i in growth.pictures(holes):
        S.put(sets[tileset], i, img, signs.sign_props(facing) if facing else
              {"CustomName": "Plaster Growth", "BlocksPlacement": "", "solidtrans": ""} if kind == "mound" else
              {"CustomName": "Plaster Growth", "attachedFloor": ""})
    return holes


def floor_marks(S):
    ts = S.tileset("khrusch_marks_01", 47, len(marks.index()), lambda i: ("floors_rugs_01", 0))
    for i, img in enumerate(marks.pictures()):
        S.put(ts, i, img, {"CustomName": "Marks on the Floor", "attachedFloor": ""})


def machines(S):
    """Those of the power plant, some of them several floors high."""
    pictures = power.pictures()
    for n in range(-(-len(pictures) // power.PER_SET)):
        mine = pictures[power.PER_SET * n:power.PER_SET * (n + 1)]
        ts = S.tileset(f"{power.TILESET}_{n + 1:02d}", power.FIRST_ID + n, len(mine), lambda i, mine=mine: mine[i][1])
        for i, (img, _, props_) in enumerate(mine):
            S.put(ts, i, img, props_)


def dummies(S):
    """Mannequins in everyday clothes, cut out of pictures from the game (lab/cut_dummies.py)."""
    sheet = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pictures", "dummies.png"))
    high, y = sheet.height // len(K.DUMMIES), np.mgrid[0:T.FRAME_H, 0:T.FRAME_W][0]
    maps = {}
    ts = S.tileset("khrusch_dummies_01", 30, 4 * len(K.DUMMIES), lambda i: maps[i])
    for i in range(4 * len(K.DUMMIES)):
        img = Image.new("RGBA", (T.FRAME_W, T.FRAME_H))
        img.paste(sheet.crop((i % 4 * T.FRAME_W, i // 4 * high, (i % 4 + 1) * T.FRAME_W, (i // 4 + 1) * high)),
                  (0, T.FRAME_H - high))
        alpha = np.asarray(img)[..., 3]
        # A figure stands upright in the middle of the square, and its shadow lies on the floor
        depth = np.where(alpha == 255, 190 - (224 - y) * 2 / 3, 638 - 2 * y)
        maps[i] = np.where(alpha > 0, np.clip(depth, 1, 255), 0).astype(np.uint8)
        S.put(ts, i, img, {"CustomName": "Dummy", "BlocksPlacement": "", "Facing": "NESW"[i % 4]})


def build(preview=True):
    vanilla = {t.name: t for t in T.read_tiles(open(
        paths.tile_definitions().replace(".tiles.txt", ".tiles"), "rb").read())}
    S = Sheets(Sprites(paths.texture_packs()), vanilla)
    walls(S)
    windows(S)
    shop_fronts(S)
    curtains(S)
    blind_windows(S)
    props(S)
    on_walls(S)
    furniture(S)
    dummies(S)
    broken_plaster(S)
    halls(S)
    holes = plaster_growth(S)
    tile_frost.build(S, holes)
    tile_steam.build(S, standing())
    floor_marks(S)
    machines(S)
    tile_sewing.build(S)
    tile_bakery.build(S)
    tile_food.build(S)
    tile_farm.build(S)
    tile_radio.build(S)
    tile_printing.build(S)
    tile_lives.build(S)
    tile_water.build(S, frame(S.sprites, "floors_interior_tilesandwood_01_18"), P.lay_flat)
    S.sets.sort(key=lambda ts: ts.id)

    os.makedirs(os.path.join(MEDIA, "texturepacks"), exist_ok=True)
    with open(os.path.join(MEDIA, "texturepacks", PACK_NAME + ".pack"), "wb") as f:
        # Pages named like vanilla's (Tiles2x0, ...) and no wider than its 1024: a page
        # named like one of its sprites could stand in for that sprite.
        f.write(T.build_pack(S.images, page_size=1024, page_prefix="ProjectKhrusch"))
    with open(os.path.join(MEDIA, PACK_NAME + ".tiles"), "wb") as f:
        f.write(T.write_tiles(S.sets))

    # Depth data goes in common/: in 42.23 the game did not read it from the 42.0/ folder
    depthmaps = os.path.join(COMMON, "depthmaps")
    shutil.rmtree(depthmaps, ignore_errors=True)
    os.makedirs(depthmaps)
    with open(os.path.join(COMMON, "tileGeometry.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(geometry_file(S))
    for ts in S.sets:
        if ts.name in S.depths:
            depth_map(ts, S.images, S.depths[ts.name]).save(
                os.path.join(depthmaps, f"DEPTH_{ts.name}.png"), transparency=0)

    # The tilesheets, for TileZed
    os.makedirs(paths.CACHE, exist_ok=True)
    for ts in S.sets:
        sheet = Image.new("RGBA", (COLUMNS * T.FRAME_W, ts.rows * T.FRAME_H), (0, 0, 0, 0))
        for i in range(len(ts.tiles)):
            img = S.images.get(f"{ts.name}_{i}")
            if img:
                sheet.alpha_composite(img, ((i % COLUMNS) * T.FRAME_W, (i // COLUMNS) * T.FRAME_H))
        sheet.save(os.path.join(paths.CACHE, ts.name + ".png"))
    if preview:
        contact_sheet(S)
        tile_steam.preview(S, os.path.join(ROOT, "Previews", "frost_and_steam.png"))
    print(f"{len(S.images)} tiles in {len(S.sets)} tilesets; pack and .tiles written to {MEDIA}")


def contact_sheet(S):
    from sheet import grid
    w1, w2, w3, w4 = (f"khrusch_walls_0{k}" for k in (1, 2, 3, 4))
    lamps, green = "khrusch_fixtures_01", f"{w1}_17"
    cells = []
    for label, base, *_ in STYLES:
        for off in (0, 1, 8) if f"{w1}_{base + 8}" in S.images and base != 4 else (0, 1, 2):
            cells.append((f"{base + off} {label[:7]}", [f"{w1}_{base + off}"]))
    for p in range(len(kit.CORRIDOR_PAINTS + kit.DIRTY_PAINTS)):
        for v in range(1, len(WEAR)):
            cells.append((WEAR[v], [f"{w4}_{10 * p + 2 * (v - 1) + 1}"]))
    cells += [("lamp W", [f"{w1}_16", f"{lamps}_0"]), ("lamp N", [green, f"{lamps}_1"]),
              ("on column", [f"{lamps}_4"]), ("on column", [f"{lamps}_5"])]
    # The windows in their concrete wall: both halves of the wide one, and the narrow one
    for s, state in enumerate(STATES):
        for h, half in enumerate("ABC"):
            wall = f"{w3}_1" if half == "C" else f"{w2}_{2 * h + 1}"
            cells.append((f"window {half} {state}", [wall, f"khrusch_windows_01_{8 * h + 2 * s + 1}"]))
    for g, (sun, front) in enumerate(GRILLES):
        for h, half in enumerate("ABC"):
            wall = f"{w3}_1" if half == "C" else f"{w2}_{2 * h + 1}"
            cells.append((f"grille {half} {'front' if front else 'behind'}",
                          [wall, f"khrusch_windows_02_{24 * g + 8 * h + 1}"]))
    for d, style in enumerate(P.DOORS):
        cells += [(f"door {style}", [f"khrusch_doors_01_{4 * d + k}"]) for k in range(4)]
    cells += [(what, [f"khrusch_floors_01_{v}"]) for v, what in enumerate(P.SLABS * 2)]
    cells += [("grate", ["khrusch_floors_01_0", f"khrusch_props_01_{k}"]) for k in (0, 1)]
    cells += [("rag mat", ["khrusch_floors_01_0", f"khrusch_props_01_{k}"]) for k in (2, 3)]
    for m, (paint, broken) in enumerate(P.MAILBOXES):
        for k in (0, 1):
            cells.append((f"mail {paint}", [f"{w1}_{16 + k}", f"khrusch_props_01_{8 + 4 * m + k}"]))
    cells += [("steps", [f"khrusch_stairs_01_{i}"]) for i in (0, 1, 2, 8, 9, 10)]
    for r, paint in enumerate(P.RAILS):
        cells += [(f"rail {paint}", [f"khrusch_railings_01_{8 * r + k}"]) for k in (0, 1, 4, 7)]
    cells += [("suits", [f"location_shop_generic_01_{50 + k % 2}", f"khrusch_clothes_01_{k}"]) for k in range(4)]
    cells += [("coats", [f"location_shop_generic_01_{P.HANGERS[k % 4]}", f"khrusch_clothes_02_{k}"]) for k in range(16)]
    cells += [(name, [f"khrusch_floors_02_{first}"]) for name, first in ruins.ground_index().items()]
    for k, name in enumerate(ruins.ON_WALLS):
        cells += [(name, [f"khrusch_walls_01_{16 + f}", f"khrusch_ruins_01_{2 * k + f}"]) for f in (0, 1)]
    cells += [(name, [f"khrusch_models_01_{models.index()[name, side]}"]) for name in models.MODELS for side in "WN"]
    cells += [(name, [item.entries["W"][0, 0]]) for name, item in kit.CHARRED.items()]
    cells += [(item.label, [item.entries[side][0, 0]]) for item in K.DUMMIES for side in "SE"]
    for module in (tile_frost, tile_steam):
        cells += [(f"{kind} {q}{side or ''}", [f"{ts}_{i}"]) for (kind, q, side), (ts, i) in module.index().items()]
    grid(cells, os.path.join(ROOT, "Previews", "custom_tiles.png"), cols=14, scale=0.6,
         title="Khrusch's own tiles", sprites=dict(S.images))


if __name__ == "__main__":
    build()
