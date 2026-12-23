"""Build Khrusch's own tiles: python build_tiles.py

Redraws vanilla wall sprites, so the new tiles keep the vanilla shapes (and with them
how the game treats them), and writes:
  ProjectKhrusch/42.0/media/texturepacks/ProjectKhrusch.pack   the sprites
  ProjectKhrusch/42.0/media/ProjectKhrusch.tiles               their properties
  ProjectKhrusch/common/media/depthmaps/DEPTH_*.png            depth maps (windows, curtains)
  ProjectKhrusch/common/media/tileGeometry.txt                 their shapes, and where curtains hang
  Previews/custom_tiles.png                                    a contact sheet
  .cache/khrusch_walls_01.png                                  the tilesheet, for TileZed

Tileset khrusch_walls_01 (8 columns). Wall styles follow the vanilla sheet layout:
plain pieces at base..base+3 (W, N, NW, SE), window and door pieces at base+8..base+11.

Tileset khrusch_fixtures_01 (8 columns): 0-3 the red emergency lamp on a W, N, E or S wall.
Its light comes from media/lua/server/ProjectKhrusch_EmergencyLights.lua, not from the tile,
so it shines with the power off.

Tileset khrusch_windows_01 (8 columns): the living-room window, two squares wide, in two halves
(A 0-7, B 8-15; each W, N closed, then open, smashed and without glass, as in vanilla), and
the narrow window for kitchens and stair halls (C, 16-23).
Tileset khrusch_walls_02 (8 columns): wall pieces with the wide opening, 4 per wall style
in the order of kit.WIDE_WALLS, then the same for wall grime (kit.WIDE_GRIME).
Tileset khrusch_walls_03 (8 columns): the same for the narrow window, 2 pieces per wall style in
the order of kit.NARROW_WALLS, then grime.
Tileset khrusch_curtains_01 (8 columns): curtains for the windows (A, B, C as above).
"""
import os
import shutil

import numpy as np
from PIL import Image

import kit
import paths
import tilepack as T
from pzdata import norm
from pzpack import Sprites
from tile_base import corner_geometry, frame, wall_columns
from tile_props import LAMP_FACINGS, emergency_lamp, lamp_props
from tile_walls import PAINTS, aggregate, faded, panel, two_tone
from tile_windows import (CURTAIN_SIDES, SHAPE, STATES, curtain_props, wide_curtain, wide_grime,
                          wide_wall, wide_window, window_props)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
MEDIA = os.path.join(ROOT, "ProjectKhrusch", "42.0", "media")
COMMON = os.path.join(ROOT, "ProjectKhrusch", "common", "media")
PACK_NAME = "ProjectKhrusch"
TILESET = "khrusch_walls_01"
FIXTURES = "khrusch_fixtures_01"
WINDOWS = "khrusch_windows_01"
WIDE_WALLS = "khrusch_walls_02"
NARROW_WALLS = "khrusch_walls_03"
CURTAINS = "khrusch_curtains_01"
COLUMNS = 8
SEAM_BASE = 12          # khrusch_walls_01: outer walls with a seam (free, as parapets have no doors)
OFFSETS = (0, 1, 2, 3, 8, 9, 10, 11)

# (label, base in our sheet, vanilla tileset, vanilla base, how to redraw)
STYLES = [
    ("concrete panels", 0, "walls_garage_02", 16, "panel"),
    ("concrete parapet", 4, "walls_garage_02", 20, "aggregate"),
    ("green paint, whitewash", 16, "walls_interior_house_03", 20, "green"),
    ("blue paint, whitewash", 20, "walls_interior_house_03", 20, "blue"),
    ("brown paint, whitewash", 32, "walls_interior_house_03", 20, "brown"),
    ("faded floral wallpaper", 48, "walls_interior_house_03", 52, "faded"),
    ("faded pink wallpaper", 52, "walls_interior_house_04", 52, "faded"),
    ("faded green damask", 64, "walls_interior_house_02", 84, "faded"),
]


def tile_name(i):
    return f"{TILESET}_{i}"


# Depth (B42): the game sorts what stands on a square by depth maps, one picture per tileset.
# Ours are vanilla's: without them the curtains hung in front of a bed against the same wall.
# (tileDepthTextureAssignments.txt can't lend a mod's tile a vanilla map.)
CURTAIN_OFFSET = {"W": "-0.4062 1.9688 0.0000", "N": "0.0000 1.9688 -0.4062"}


def depth_map(tileset, images, source):
    """The depth picture for one of our tilesets; source(i) -> (vanilla tileset, tile index)."""
    sheets = {}
    out = np.zeros((tileset.rows * T.FRAME_H, COLUMNS * T.FRAME_W), np.uint8)
    for i in range(len(tileset.tiles)):
        name, idx = source(i)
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


# Vanilla's curtain shapes (W, E, N, S): boxes in 1/10000 of a square, x east, y up, z south
CURTAIN_BOXES = [
    [("-4284x0x1", "-247x0x-5000", "247x24494x5000")],
    [("4220x0x-78", "-229x0x-5000", "229x24494x5000"), ("0x0x0", "4900x0x-8000", "5000x24495x8000")],
    [("0x0x0", "-5000x0x-4500", "5000x24495x-4300")],
    [("0x0x0", "-4500x0x4500", "5000x24495x5000")]]


def geometry_file(n_windows, n_curtains):
    """tileGeometry.txt: curtain positions for the windows, shapes for the curtains. Curtains
    must be Translucent, as vanilla's are, or the game draws them over a bed in front of them."""
    def tile(tileset, i, boxes, prop):
        out = [f"        /* {tileset}_{i} */", "        tile", "        {",
               f"            xy = {i % COLUMNS}x{i // COLUMNS},", ""]
        for move, lo, hi in boxes:
            out += ["            box", "            {", f"                translate = {move},",
                    "                rotate = 0x0x0,", f"                min = {lo},",
                    f"                max = {hi},", "            }", ""]
        return out + ["            properties", "            {", f"                {prop},",
                      "            }", "        }", ""]

    geo = ["tileGeometry", "{", "    VERSION = 2,", ""]
    for name, n, boxes, prop in (
            (WINDOWS, n_windows, lambda i: [], lambda i: f"CurtainOffset = {CURTAIN_OFFSET['WN'[i % 2]]}"),
            (CURTAINS, n_curtains, lambda i: CURTAIN_BOXES[i % 4], lambda i: "Translucent = true")):
        geo += ["    tileset", "    {", f"        name = {name},", ""]
        for i in range(n):
            geo += tile(name, i, boxes(i), prop(i))
        geo += ["    }", ""]
    return "\n".join(geo + ["}", ""])


def build(preview=True):
    import tilepack
    sprites = Sprites(paths.texture_packs())
    vanilla = {t.name: t for t in tilepack.read_tiles(open(
        paths.tile_definitions().replace(".tiles.txt", ".tiles"), "rb").read())}
    rows = (max(b for _, b, *_ in STYLES) + 12 + COLUMNS - 1) // COLUMNS
    ts = T.Tileset(TILESET, COLUMNS, rows, ident=1)
    images = {}
    for label, base, src, sbase, how in STYLES:
        # Wall geometry comes from the plain W and N pieces of the same vanilla style
        geo_w = wall_columns(frame(sprites, f"{src}_{sbase}"))
        geo_n = wall_columns(frame(sprites, f"{src}_{sbase + 1}"))
        for off in OFFSETS:
            vname = f"{src}_{sbase + off}"
            if label == "concrete parapet" and off > 3:
                continue                  # a low wall has no window or door pieces
            img = frame(sprites, vname)
            if how in ("aggregate", "panel"):
                img = aggregate(img, tile_name(base + off))
                if how == "panel":
                    img = panel(img, tile_name(base + off), corner_geometry(off, geo_w, geo_n))
            elif how == "faded":
                img = faded(img, tile_name(base + off))
            else:
                img = two_tone(PAINTS[how])(img, tile_name(base + off),
                                            corner_geometry(off, geo_w, geo_n))
            images[tile_name(base + off)] = img
            props = dict(vanilla[src].tiles[sbase + off])
            for key in ("CornerNorthWall", "CornerWestWall"):
                if key in props:
                    vidx = int(props[key].rsplit("_", 1)[1]) - sbase
                    props[key] = tile_name(base + vidx)
            ts.tiles[base + off] = props
    # Outer walls with the seam between two panels on their left edge: W and N, plain pieces only
    src, sbase = "walls_garage_02", 16
    for k, facing in enumerate("WN"):
        i = SEAM_BASE + k
        img = aggregate(frame(sprites, f"{src}_{sbase + k}"), tile_name(k))
        geo = wall_columns(frame(sprites, f"{src}_{sbase + k}"))
        images[tile_name(i)] = panel(img, tile_name(k), geo, seam=facing)
        ts.tiles[i] = dict(vanilla[src].tiles[sbase + k])
    fixtures = T.Tileset(FIXTURES, COLUMNS, 1, ident=2)
    for i, facing in enumerate(LAMP_FACINGS):
        images[f"{FIXTURES}_{i}"] = emergency_lamp(facing)
        fixtures.tiles[i] = lamp_props(facing)

    # The wide window (A in 0-7, B in 8-15), the narrow one (C in 16-23) and the wall pieces
    windows = T.Tileset(WINDOWS, COLUMNS, 3, ident=3)
    for h, half in enumerate("ABC"):
        for s, state in enumerate(STATES):
            for f, facing in enumerate("WN"):
                i = 8 * h + 2 * s + f
                images[f"{WINDOWS}_{i}"] = wide_window(facing, half, state)
                windows.tiles[i] = window_props(facing, half, state)
    pieces = 4 * (len(kit.WIDE_WALLS) + len(kit.WIDE_GRIME))
    wide = T.Tileset(WIDE_WALLS, COLUMNS, (pieces + COLUMNS - 1) // COLUMNS, ident=4)

    def picture(tile):
        return images[norm(tile)] if norm(tile) in images else frame(sprites, norm(tile))

    for k, entry in enumerate(kit.WIDE_WALLS):
        for h, half in enumerate("AB"):
            for f, facing in enumerate("WN"):
                i = 4 * k + 2 * h + f
                name = {"W": "West", "N": "North"}[facing]
                images[f"{WIDE_WALLS}_{i}"] = wide_wall(
                    picture(entry.tile(name)), picture(entry.tile(name + "Window")), facing, half)
                wide.tiles[i] = {"Window" + facing: "", "WindowShape": SHAPE[half], "wall": ""}
    for k, entry in enumerate(kit.WIDE_GRIME, len(kit.WIDE_WALLS)):
        for h, half in enumerate("AB"):
            for f, facing in enumerate("WN"):
                i = 4 * k + 2 * h + f
                src = norm(entry.tile({"W": "West", "N": "North"}[facing]))
                images[f"{WIDE_WALLS}_{i}"] = wide_grime(frame(sprites, src), facing, half)
                sheet_, idx = src.rsplit("_", 1)
                wide.tiles[i] = dict(vanilla[sheet_].tiles[int(idx)])

    # The same for the narrow window: 2 pieces per wall style, then grime
    pieces = 2 * (len(kit.NARROW_WALLS) + len(kit.WIDE_GRIME))
    narrow = T.Tileset(NARROW_WALLS, COLUMNS, (pieces + COLUMNS - 1) // COLUMNS, ident=6)
    for k, entry in enumerate(kit.NARROW_WALLS + kit.WIDE_GRIME):
        for f, facing in enumerate("WN"):
            i = 2 * k + f
            name = {"W": "West", "N": "North"}[facing]
            if k < len(kit.NARROW_WALLS):
                img = wide_wall(picture(entry.tile(name)), picture(entry.tile(name + "Window")),
                                facing, "C")
                props = {"Window" + facing: "", "WindowShape": SHAPE["C"], "wall": ""}
            else:
                src = norm(entry.tile(name))
                img = wide_grime(frame(sprites, src), facing, "C")
                sheet_, idx = src.rsplit("_", 1)
                props = dict(vanilla[sheet_].tiles[int(idx)])
            images[f"{NARROW_WALLS}_{i}"], narrow.tiles[i] = img, props

    # Curtains (A in 0-7, B in 8-15, C in 16-23; closed W, E, N, S, then the same drawn back)
    curtains = T.Tileset(CURTAINS, COLUMNS, 3, ident=5)
    for h, half in enumerate("ABC"):
        for s, state in enumerate(("closed", "open")):
            for k, side in enumerate(CURTAIN_SIDES):
                i = 8 * h + 4 * s + k
                images[f"{CURTAINS}_{i}"] = wide_curtain(
                    frame(sprites, f"fixtures_windows_curtains_01_{8 + k}"),
                    frame(sprites, f"fixtures_windows_curtains_01_{12 + k}"), side, half, state)
                curtains.tiles[i] = curtain_props(side, state)

    os.makedirs(os.path.join(MEDIA, "texturepacks"), exist_ok=True)
    with open(os.path.join(MEDIA, "texturepacks", PACK_NAME + ".pack"), "wb") as f:
        # Pages named like vanilla's (Tiles2x0, ...) and no wider than its 1024: a page
        # named like one of its sprites could stand in for that sprite.
        f.write(T.build_pack(images, page_size=1024, page_prefix="ProjectKhrusch"))
    with open(os.path.join(MEDIA, PACK_NAME + ".tiles"), "wb") as f:
        f.write(T.write_tiles([ts, fixtures, windows, wide, curtains, narrow]))

    # Depth data goes in common/: in 42.23 the game did not read it from the 42.0/ folder
    os.makedirs(os.path.join(COMMON, "depthmaps"), exist_ok=True)
    with open(os.path.join(COMMON, "tileGeometry.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(geometry_file(len(windows.tiles), len(curtains.tiles)))
    for tset, source in ((windows, lambda i: ("fixtures_windows_01", i % 2)),
                         (curtains, lambda i: ("fixtures_windows_curtains_01", i % 4))):
        depth_map(tset, images, source).save(
            os.path.join(COMMON, "depthmaps", f"DEPTH_{tset.name}.png"), transparency=0)
    for old in ("tileDepthTextureAssignments.txt", "tileGeometry.txt", "depthmaps"):
        p = os.path.join(MEDIA, old)          # from earlier builds
        if os.path.isdir(p):
            shutil.rmtree(p)
        elif os.path.exists(p):
            os.remove(p)

    # The tilesheet for TileZed, and a contact sheet
    os.makedirs(paths.CACHE, exist_ok=True)
    for tset in (ts, fixtures, windows, wide, curtains, narrow):
        sheet = Image.new("RGBA", (COLUMNS * T.FRAME_W, tset.rows * T.FRAME_H), (0, 0, 0, 0))
        for name, img in images.items():
            if name.rsplit("_", 1)[0] == tset.name:
                i = int(name.rsplit("_", 1)[1])
                sheet.alpha_composite(img, ((i % COLUMNS) * T.FRAME_W, (i // COLUMNS) * T.FRAME_H))
        sheet.save(os.path.join(paths.CACHE, tset.name + ".png"))
    if not preview:
        print(f"{len(images)} tiles in 6 tilesets; pack and .tiles written to {MEDIA}")
        return ts
    from sheet import grid
    cells = []
    for label, base, *_ in STYLES:
        for off in (0, 1, 8) if tile_name(base + 8) in images and base != 4 else (0, 1, 2):
            cells.append((f"{base + off} {label[:6]}", [tile_name(base + off)]))
    # The lamp on painted walls (W, N), and its E and S versions alone
    cells.append(("lamp W", [tile_name(16), f"{FIXTURES}_0"]))
    cells.append(("lamp N", [tile_name(17), f"{FIXTURES}_1"]))
    cells.append(("lamp E", [f"{FIXTURES}_2"]))
    cells.append(("lamp S", [f"{FIXTURES}_3"]))
    # The wide window in its concrete wall: both halves on a north wall, in every state
    for s, state in enumerate(STATES):
        for h, half in enumerate("ABC"):
            cells.append((f"window {half} {state}",
                          [f"{NARROW_WALLS}_1" if half == "C" else f"{WIDE_WALLS}_{2 * h + 1}",
                           f"{WINDOWS}_{8 * h + 2 * s + 1}"]))
    grid(cells, os.path.join(ROOT, "Previews", "custom_tiles.png"), cols=9, scale=0.6,
         title="Khrusch's own tiles: walls (W, N, window piece), emergency lamp, wide window",
         sprites=dict(images))
    print(f"{len(images)} tiles in 6 tilesets; pack and .tiles written to {MEDIA}")
    return ts


if __name__ == "__main__":
    build()
