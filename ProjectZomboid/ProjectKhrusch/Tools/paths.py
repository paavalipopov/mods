"""Where the tools find game data. Everything is optional except for the step that needs it:

  B42 tile definitions (checks, finding furniture facings), and those of plants:
      <media>/tile_definitions/newtiledefinitions.tiles.txt, tiledefinitions_erosion.tiles.txt
  B42 texture packs (isometric previews, tilesheets):
      <media>/texturepacks/Tiles2x.pack, Tiles2x.floor.pack
  TileZed config (browsing BuildingEd's tile and furniture lists):
      <tilezed>/BuildingTiles.txt, BuildingFurniture.txt

<media> is a copy of the game's media folder. Set KHRUSCH_MEDIA or KHRUSCH_TILEZED to choose.
Otherwise the tools look for pz_media_src walking up from Tools/ (Item Merge keeps one in
ProjectZomboid/ItemMerge/Tools), and for Zomboid/Tools/TileZed.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, ".cache")


def _up_find(*rels):
    d = HERE
    while True:
        for rel in rels:
            p = os.path.join(d, rel)
            if os.path.isdir(p):
                return p
        nd = os.path.dirname(d)
        if nd == d:
            return None
        d = nd


def _zomboid_homes():
    """The Zomboid folder on Windows, and where Claude's device shell mounts it."""
    home = os.path.expanduser("~")
    return [os.path.join(home, "Zomboid"), os.path.join(home, "mnt", "Zomboid")]


def _first_dir(paths):
    return next((p for p in paths if os.path.isdir(p)), None)


def media():
    return os.environ.get("KHRUSCH_MEDIA") or _up_find(
        "pz_media_src", os.path.join("ItemMerge", "Tools", "pz_media_src"))


def tilezed():
    found = os.environ.get("KHRUSCH_TILEZED") or _up_find(os.path.join("Tools", "TileZed"))
    return found or _first_dir(os.path.join(z, "Tools", "TileZed") for z in _zomboid_homes())


MOD_MEDIA = os.path.normpath(os.path.join(HERE, "..", "ProjectKhrusch", "42.0", "media"))


def mod_packs():
    """Our own texture packs, once build_tiles.py has made them."""
    p = os.path.join(MOD_MEDIA, "texturepacks", "ProjectKhrusch.pack")
    return [p] if os.path.exists(p) else []


def mod_tiledefs():
    p = os.path.join(MOD_MEDIA, "ProjectKhrusch.tiles")
    return p if os.path.exists(p) else None


def need(path, what):
    if not path or not os.path.exists(path):
        raise FileNotFoundError(f"{what} not found ({path}); see paths.py")
    return path


def tile_definitions():
    m = media()
    return need(m and os.path.join(m, "tile_definitions", "newtiledefinitions.tiles.txt"),
                "B42 tile definitions")


def plant_definitions():
    """Grass, bushes, trees, creepers and snow, which the game itself puts on the map as time goes by."""
    return need(os.path.join(os.path.dirname(tile_definitions()), "tiledefinitions_erosion.tiles.txt"),
                "B42 definitions of plants")


def texture_packs():
    m = need(media(), "game media copy")
    return [need(os.path.join(m, "texturepacks", n), n)
            for n in ("Tiles2x.pack", "Tiles2x.floor.pack")]


def depth_map(tileset):
    m = need(media(), "game media copy")
    return need(os.path.join(m, "depthmaps", f"DEPTH_{tileset}.png"), f"depth map of {tileset}")


def tilezed_file(name):
    t = tilezed()
    return need(t and os.path.join(t, name), name)
