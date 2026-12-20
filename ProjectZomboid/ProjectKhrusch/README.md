# ProjectKhrusch

A Project Zomboid Build 42 map set inside one endless Soviet apartment block (a khrushchyovka megastructure) with small inner courtyards. Work in progress. `IDEAS.md` is the design document.

This folder holds BuildingEd templates for the megastructure's generic kit, and the Python tools that generate, check and preview them.

## Contents

- `Templates/`: BuildingEd files (`.tbx`, version 3). Open them in TileZed with Tools > Building Editor, then File > Open.
  - `flat_7x6.tbx`: one flat.
    - Rooms: hall 5×2, bathroom 2×2, kitchen 3×4, living room 4×4.
    - Windows face north (the courtyard); the entrance is on the south side (the corridor).
    - The kitchen table stands under the window with a chair either side, in one line.
    - Furniture varies from flat to flat: wardrobe, sideboard or bookcases; double or single bed; TV, bookcase, plant or lamp; sometimes a rug or a coffee table.
  - `stair_core_3f.tbx`: the crossing's stair hall (four arms and the hub) over 3 floors.
    - Flights climb north and swap columns every floor.
    - Each upper floor has a 2×3 hole (the open well plus the opening over the flight below), fenced with railings except where you step off.
  - `laundry_5x5.tbx`: 6 washers, 4 dryers, 2 folding tables.
  - `rubbish_5x5.tbx`: chute hatch, wheelie bins, bin bags, litter, and a junk pile to break down for wood.
  - `rubbish_ground_5x5.tbx`: the same room on the ground floor, with dumpsters under the chute.
  - `crossing_wing_3f.tbx`: preview of a crossing with all four corner rooms (laundry, rubbish, electrical, storage) and one wing of 14 flats, over 3 floors.
- `Previews/`: floor plans, and isometric views drawn with the game's own sprites.
- `Tools/`: the generator.

## Rebuilding

- Needs Python 3.9+ and Pillow (`pip install pillow`).
- Run `python Tools/build_phase1.py` to write the templates, check them and draw the previews. Add `--no-previews` to skip drawing.
- The tools read game data (tile definitions and texture packs) from a copy of the game's media folder named `pz_media_src`. They look next to Item Merge's tools and in `Zomboid\Workshop\MyMod\modding_docs`; set `KHRUSCH_MEDIA` to use another copy.

## Tile images for TileZed

- TileZed draws red question marks when it has no tile images. It looks for them in `Tools/Tiles/2x`, next to its own folder.
- Run `python Tools/make_tilesheets.py <Zomboid>/Tools/Tiles --all` to export every B42 tileset from the game's texture packs (about 270 MB). Sheets already there are skipped.

## Tools

- `kit.py`: every tile, room type and furniture piece. Restyle here.
- `khrusch_gen.py`: the templates, and `Place`, which moves, mirrors and turns a template.
- `tbx.py`: the `.tbx` model, writer and reader.
- `layout.py`: BuildingEd's rules for walls, doors, windows, stairs and grime, used by the checks and previews.
- `check.py`: the checks.
  - Doors and windows sit on walls.
  - Furniture doesn't overlap, block doors or stand on holes.
  - Every free square is reachable on foot from the stair hall, up and down the stairs.
- `render.py` and `previews.py`: plans and isometric views.
- `make_tilesheets.py`: exports the game's tiles for TileZed.
- `sheet.py`, `furnsheet.py`, `pzdata.py`, `pzpack.py`, `simplefile.py`: browse tiles and furniture when picking new ones.

## Rules the templates rely on

- BuildingEd puts walls only between *different* rooms. So every flat has its own room objects (the preview has 63 rooms), or neighbouring kitchens would merge.
- Stairs only climb north or west. A stairs object covers 5 squares (landing, 3 steps, landing) and removes the floor above its steps.
- The open well is a room with no floor and no walls ("Stair well (open)"), so BuildingEd generates nothing around it.
  - The railings are wall objects drawn around it.
  - The TIS B42 tools give every room of a version 3 file a default ceiling on load. The well's empty floor replaces the ceiling from the floor below, so the well stays open.
- Railings use the wall-type railing tiles `fixtures_railings_01_028`–`031` (steel balusters, wooden handrail). They are hoppable, and a sheet rope can be tied to them.
- Furniture orientation (W/N/E/S) names the wall a piece stands against: a W piece faces east. Pieces against south or east walls face away from the camera, as in vanilla.
- Rugs sit in BuildingEd's floor-furniture layer, under other furniture.
- Grime (dirt along the bottom of walls and the floor beside them) is set per room: dark in corridors and service rooms, brown in flats. The stair hall has floor grime only, because wall grime would also smear the railings.
- Each flat's furniture comes from a random generator seeded with the flat's place and floor, so rebuilding gives the same flats.
- All tiles used exist both in the B42 tile definitions and in the B41 TileZed tilesets.

## To test in game

- Climbing over the railings, falling down the well, and zombies falling.
- Light and rain in the well.
- Generating lots from the templates with B42 tools.

## Next

- A one-cell generator: crossings on the 64-tile grid, wings in both directions, the checkerboard of common rooms and one random room per crossing.
- Regrouping game buildings after Generate Lots (per flat or per courtyard module).
