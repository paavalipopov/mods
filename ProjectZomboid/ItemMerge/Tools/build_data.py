"""Collect what the item-merge scripts read from a copy of the game's media folder.

Usage: build_data.py <pz_media_src> [<previous data/pz for the BetterSorting copy>]
Writes data/pz next to this script: item, recipe, entity and vehicle scripts (the
game keeps them under scripts/generated), loot and foraging Lua, English names, and
the "Base.X" / ItemTag references found in all vanilla Lua.
"""
import collections
import glob
import os
import re
import shutil
import sys

SRC = sys.argv[1]
OLD = sys.argv[2] if len(sys.argv) > 2 else None
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "pz")
LOOT_FILES = ["AcceptItemFunction", "ApplianceOverlays", "BentFences", "BrokenFences", "CounterOverlays",
              "Distribution_BagsAndContainers", "Distribution_BinJunk", "Distribution_ClosetJunk",
              "Distribution_CounterJunk", "Distribution_DeskJunk", "Distribution_ShelfJunk",
              "Distribution_SideTableJunk", "Distributions", "FixturesOverlays", "FloorStreetOverlays",
              "FloorTileOverlays", "FloorWoodOverlays", "FurnitureOfficeOverlays", "ItemBindingHandler",
              "ItemPicker", "KeyNamer", "LootLog", "ProceduralDistributions", "ScriptItemInterface",
              "SeatingOverlays", "StorageOverlays", "SuburbsDistributions", "TileOverlays",
              "TileOverlaysSmooth", "WallsBrickOverlays", "WorldFiller"]
VEHICLE_LOOT = ["VehicleDistribution_GloveBoxJunk", "VehicleDistribution_SeatJunk",
                "VehicleDistribution_TrunkJunk", "VehicleDistributions"]

keep_bettersort = os.path.join(HERE, "bettersort_keep")
if os.path.exists(os.path.join(OUT, "bettersort")):
    shutil.rmtree(keep_bettersort, ignore_errors=True)
    shutil.copytree(os.path.join(OUT, "bettersort"), keep_bettersort)
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)

generated = os.path.join(SRC, "scripts", "generated")
for name in ("items", "recipes", "entities", "vehicles"):
    shutil.copytree(os.path.join(generated, name), os.path.join(OUT, name))
for name in ("evolvedrecipes.txt", "fixing.txt"):
    shutil.copy(os.path.join(generated, name), os.path.join(OUT, name))
lua = os.path.join(SRC, "lua")
shutil.copytree(os.path.join(lua, "shared", "Foraging"), os.path.join(OUT, "foraging"))
for folder, names, source in (("lua_items", LOOT_FILES, ("server", "Items")),
                              ("vehicle_lua", VEHICLE_LOOT, ("server", "Vehicles"))):
    os.makedirs(os.path.join(OUT, folder))
    for name in names:
        shutil.copy(os.path.join(lua, *source, name + ".lua"), os.path.join(OUT, folder))
os.makedirs(os.path.join(OUT, "translate"))
for name in ("IG_UI.json", "ItemName.json"):
    shutil.copy(os.path.join(lua, "shared", "Translate", "EN", name), os.path.join(OUT, "translate"))
shutil.copy(os.path.join(SRC, "VERSION.txt"), OUT)
bettersort = OLD and os.path.join(OLD, "bettersort") or keep_bettersort
shutil.copytree(bettersort, os.path.join(OUT, "bettersort"))

pairs, tags = set(), collections.Counter()
for path in glob.glob(os.path.join(lua, "**", "*.lua"), recursive=True):
    rel = os.path.relpath(path, lua).replace(os.sep, "/")
    text = open(path, encoding="utf-8", errors="ignore").read()
    pairs.update((m.group(0), rel) for m in re.finditer(r'"Base\.[A-Za-z0-9_]+"', text))
    tags.update(m.group(0) for m in re.finditer(r"ItemTag\.[A-Z0-9_]+", text))
with open(os.path.join(OUT, "lua_item_refs.tsv"), "w") as f:
    f.writelines("%s\t%s\n" % p for p in sorted(pairs))
with open(os.path.join(OUT, "lua_tag_refs.txt"), "w") as f:
    f.writelines("%7d %s\n" % (c, t) for t, c in sorted(tags.items(), key=lambda kv: (-kv[1], kv[0])))
print(open(os.path.join(OUT, "VERSION.txt")).readline().strip(), "->", OUT)
