"""Export the game's B42 tiles as TileZed tilesheets (Tiles/2x/<tileset>.png).

    python make_tilesheets.py <out_dir> [tileset ...]
    python make_tilesheets.py <out_dir> --all [--limit N]

- TileZed looks for tile images in <Tiles>/2x, where <Tiles> defaults to the folder
  next to its own (Zomboid/Tools/Tiles).
- Each sheet is a grid of 128 x 256 cells, as many columns and rows as the tile
  definitions give the tileset.
- Existing sheets are skipped, so an interrupted --all run can just be started again.
"""
import functools
import io
import os
import sys

from PIL import Image

import paths
from pzdata import TileDefs
from pzpack import index_pack

CELL_W, CELL_H = 128, 256


@functools.lru_cache(maxsize=24)
def _page(path, off, ln):
    with open(path, "rb") as f:
        f.seek(off)
        img = Image.open(io.BytesIO(f.read(ln)))
        img.load()
    return img.convert("RGBA")


def sprite_index():
    """Return {tileset: {index: (pack path, entry)}} for every tile sprite in the packs."""
    out = {}
    for path in reversed(paths.texture_packs()):          # first pack wins
        for name, entry in index_pack(path).items():
            ts, _, idx = name.rpartition("_")
            if ts and idx.isdigit():
                out.setdefault(ts, {})[int(idx)] = (path, entry)
    return out


def make_sheet(ts, sprites, grid, out_dir):
    cols, rows = grid
    sheet = Image.new("RGBA", (cols * CELL_W, rows * CELL_H), (0, 0, 0, 0))
    for idx, (path, e) in sprites.items():
        if idx >= cols * rows:
            continue
        off, ln, x, y, w, h, ox, oy, fx, fy = e
        sp = _page(path, off, ln).crop((x, y, x + w, y + h))
        sheet.alpha_composite(sp, ((idx % cols) * CELL_W + ox, (idx // cols) * CELL_H + oy))
    sheet.save(os.path.join(out_dir, ts + ".png"))


def main():
    out_dir = os.path.join(sys.argv[1], "2x")
    args = sys.argv[2:]
    os.makedirs(out_dir, exist_ok=True)
    defs = TileDefs()
    sprites = sprite_index()

    # Pick the tilesets to write, skipping ones already there
    limit = None
    if "--limit" in args:
        limit = int(args[args.index("--limit") + 1])
    names = sorted(sprites) if "--all" in args else [a for a in args if not a.startswith("--")
                                                     and not a.isdigit()]
    todo = [n for n in names if not os.path.exists(os.path.join(out_dir, n + ".png"))]
    if limit:
        todo = todo[:limit]

    for ts in todo:
        if ts in defs.sets:
            cols, rows = defs.sets[ts][0], defs.sets[ts][1]
        else:
            cols = 8
            rows = max(sprites[ts]) // cols + 1
        make_sheet(ts, sprites[ts], (cols, rows), out_dir)
    left = len([n for n in names if not os.path.exists(os.path.join(out_dir, n + ".png"))])
    print(f"wrote {len(todo)} sheets, {left} left")


if __name__ == "__main__":
    main()
