"""Game and TileZed data: B42 tile definitions (which tiles exist, their properties) and
BuildingEd's tile and furniture lists (handy when picking new tiles for kit.py)."""
import os
import pickle
import re

import paths
from simplefile import parse


def norm(name):
    """'walls_01_007' -> 'walls_01_7' (game spelling)."""
    ts, idx = name.rsplit("_", 1)
    return f"{ts}_{int(idx)}"


def pad(name):
    """'walls_01_7' -> 'walls_01_007' (BuildingEd spelling)."""
    ts, idx = name.rsplit("_", 1)
    return f"{ts}_{int(idx):03d}"


def _parse_tiledefs(path):
    """Parse the text dump of newtiledefinitions.tiles into
    {tileset: (columns, rows, {tile name: {property: value}})}."""
    txt = open(path, encoding="utf-8", errors="replace").read()
    sets = {}
    for blk in re.finditer(r"tileset\s*\{\s*file = (\S+)\s*size = (\d+),(\d+)\s*id = \d+(.*?)\n\}",
                           txt, re.S):
        tiles = {}
        for t in re.finditer(r"// (\S+)\s*tile\s*\{\s*xy = \d+,\d+(.*?)\}", blk.group(4), re.S):
            props = {}
            for line in t.group(2).strip().splitlines():
                if "=" in line:
                    k, v = line.split("=", 1)
                    props[k.strip()] = v.strip()
            tiles[t.group(1)] = props
        sets[blk.group(1)] = (int(blk.group(2)), int(blk.group(3)), tiles)
    return sets


class TileDefs:
    """What the game knows about its tiles, and about ours."""

    def __init__(self):
        files = paths.tile_definitions(), paths.plant_definitions()
        cache = os.path.join(paths.CACHE, "tiledefs.pkl")
        stamp = [os.path.getmtime(path) for path in files]
        if os.path.exists(cache):
            with open(cache, "rb") as f:
                st, sets = pickle.load(f)
            if st == stamp:
                self.sets = sets
                self.add_mod_tiles()
                return
        self.sets = {}
        for path in files:
            self.sets.update(_parse_tiledefs(path))
        os.makedirs(paths.CACHE, exist_ok=True)
        with open(cache, "wb") as f:
            pickle.dump((stamp, self.sets), f)
        self.add_mod_tiles()

    def add_mod_tiles(self):
        """Add Khrusch's own tilesets (build_tiles.py) to the vanilla ones."""
        p = paths.mod_tiledefs()
        if not p:
            return
        import tilepack
        for ts in tilepack.read_tiles(open(p, "rb").read()):
            tiles = {f"{ts.name}_{i}": props for i, props in enumerate(ts.tiles) if props}
            self.sets[ts.name] = (ts.columns, ts.rows, tiles)

    def exists(self, name):
        ts, idx = name.rsplit("_", 1)
        if ts not in self.sets:
            return False
        w, h, _ = self.sets[ts]
        return 0 <= int(idx) < w * h

    def props(self, name):
        ts, idx = name.rsplit("_", 1)
        if ts not in self.sets:
            return None
        return self.sets[ts][2].get(f"{ts}_{int(idx)}", {})


class BuildingTiles:
    """Categories of BuildingTiles.txt: name -> list of entries (dict enum -> tile)."""

    def __init__(self, path=None):
        root = parse(path or paths.tilezed_file("BuildingTiles.txt"))
        self.cats = {}
        for cat in root.blocks:
            if cat.name != "category":
                continue
            entries = []
            for e in cat.blocks:
                if e.name == "entry":
                    entries.append({k: v for k, v in e.values if k != "offset" and v})
            self.cats[cat.value("name")] = entries


class Furniture:
    def __init__(self, group, layer, corners, entries):
        self.group = group
        self.layer = layer
        self.corners = corners
        self.entries = entries      # orient -> {"tiles": {(x, y): tile}, "grime": bool}

    def size(self, orient):
        tiles = self.entries[orient]["tiles"]
        return (max(x for x, y in tiles) + 1, max(y for x, y in tiles) + 1)


class FurnitureLib:
    """Items of BuildingFurniture.txt, in file order."""

    def __init__(self, path=None):
        root = parse(path or paths.tilezed_file("BuildingFurniture.txt"))
        self.items = []
        for g in root.blocks:
            if g.name != "group":
                continue
            for f in g.blocks:
                if f.name != "furniture":
                    continue
                entries = {}
                for e in f.blocks:
                    if e.name != "entry":
                        continue
                    tiles = {}
                    for k, v in e.values:
                        m = re.match(r"(\d+),(\d+)$", k)
                        if m:
                            tiles[(int(m.group(1)), int(m.group(2)))] = v
                    if tiles:
                        entries[e.value("orient")] = {
                            "tiles": tiles, "grime": e.value("grime", "true") != "false"}
                if entries:
                    self.items.append(Furniture(g.value("label"), f.value("layer", "Furniture"),
                                                f.value("corners", "false") == "true", entries))

    def group(self, label):
        return [f for f in self.items if f.group == label]
