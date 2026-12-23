# ProjectKhrusch

A Project Zomboid Build 42 map set inside one endless Soviet apartment block (a khrushchyovka megastructure) with small inner courtyards. Work in progress. `IDEAS.md` is the design document.

This folder holds a playable test map, the BuildingEd templates for the megastructure's generic kit, and the Python tools that generate, check and preview them.

## Test map

- One block of 3 × 3 courtyards, 6 floors and a flat roof, in a world of its own (one 256 × 256 cell), with paths and grass around it. Pictures: `Previews/map_*.png`.
- 1,344 flats with stories: most are lived in, some poor (mattresses, boxes), empty (only the fittings) or abandoned (what was left behind, junk, darker grime). Some wings are poor on every floor, and some single floors are poor.
- Every room has a light switch. The outer crossings have entrances on the ground floor. You spawn in a flat's hall.
- Build: `python Tools/build_map.py` (`--courts`, `--floors`, `--seed`, and `--factory` for the draft factory in the middle courtyard). It writes the map into `ProjectKhrusch/common/media/maps/ProjectKhrusch/`, which git ignores. The map must stay in `common/`: in 42.23 the game missed a map kept in the `42.0/` version folder when the mod had no `common/` folder.
- Play: `Tools\Stage-Release.ps1` copies the mod to `Zomboid\mods\ProjectKhrusch`. Enable it in Mods and restart the game; Solo then shows Select World, with "Khrusch: test block". `TESTING.md` lists what to look at.


## Contents

- `Templates/`: BuildingEd files (`.tbx`, version 3). Open them in TileZed with Tools > Building Editor, then File > Open.
  - `flat_7x6.tbx`: one flat.
    - Rooms: hall 5×2, bathroom 2×2, kitchen 3×4, living room 4×4.
    - Windows face north (the courtyard): the wide window in the living room, a narrow one in the kitchen. Curtains are closed, drawn back or missing. The entrance is on the south side (the corridor).
    - The kitchen table stands under the window with a chair either side, in one line.
    - Furniture varies from flat to flat: wardrobe, sideboard or bookcases; double or single bed; TV, bookcase, plant or lamp; sometimes a rug or a coffee table.
  - `stair_core_3f.tbx`: the crossing's stair hall (four arms and the hub) over 3 floors.
    - Flights climb north and swap columns every floor.
    - Each upper floor has a 2×3 hole (the open well plus the opening over the flight below), fenced with railings except where you step off.
  - `laundry_5x5.tbx`: 6 washers, 4 dryers, 2 folding tables.
  - `rubbish_5x5.tbx`: chute hatch, wheelie bins, bin bags, litter, and a junk pile to break down for wood.
  - `rubbish_ground_5x5.tbx`: the same room on the ground floor, with dumpsters under the chute.
  - `crossing_wing_3f.tbx`: preview of a crossing with all four corner rooms (laundry, rubbish, electrical, storage) and one wing of 14 flats, over 3 floors.
- `Previews/`: floor plans, and isometric views drawn with the game's own sprites. `map_*` show the test map, drawn from its map files.
- `ProjectKhrusch/`: the mod folder (`42.0/`) as the game loads it from `Zomboid\mods`.
- `Tools/`: the generator.

## Rebuilding

- Needs Python 3.9+ and Pillow (`pip install pillow`).
- Run `python Tools/build_phase1.py` to write the templates, check them and draw the previews. Add `--no-previews` to skip drawing.
- The tools read game data (tile definitions and texture packs) from a copy of the game's media folder named `pz_media_src`. They use the one next to Item Merge's tools (`ItemMerge/Tools/pz_media_src`, made by its `update_pz_media.cmd`); set `KHRUSCH_MEDIA` to use another copy.

## Our own tiles

- `Tools/build_tiles.py` redraws vanilla walls into the tileset `khrusch_walls_01` (picture: `Previews/custom_tiles.png`):
  - concrete panels with small stones in them, for the outer walls: seams along every floor and between panels, one panel per room (`layout.py` places the vertical seams; rooms over 5 squares get several panels); and a low parapet with a rail in the same concrete for the roof edge (from `walls_garage_02`);
  - corridor paint: green, blue or brown oil paint below, whitewash above, with a thin dark line between (from `walls_interior_house_03`); each wing and each stair hall keeps one colour on every floor;
  - three faded wallpapers (from `walls_interior_house_02`–`04`), in the flats' wallpaper mix.
- It also draws the tileset `khrusch_fixtures_01`: a small red emergency lamp for W, N, E and S walls (0–3). The lamps sit beside each north flat's door in the corridors and on the four arms of each stair hall.
- `khrusch_windows_01` holds the windows, white with a small vent pane: the living-room one is a squarish window over two squares, drawn in two halves (A 0–7, B 8–15) that open and break on their own; the narrow one (C 16–23) is for kitchens and stair halls. `khrusch_curtains_01` holds their curtains.
  - `khrusch_walls_02` and `khrusch_walls_03` hold the wall pieces for them, in the order of `WIDE_WALLS` and `NARROW_WALLS` in `kit.py`; `layout.py` puts them in. A new wall style needs a place in those lists first.
  - Nothing that lies on the wall may share a pixel with the window: they are at the same depth, and the game mixes them in a dotted pattern. So the reveal stops where the frame starts, and wall grime has its own pieces (`WIDE_GRIME`).
  - `common/media/depthmaps/DEPTH_*.png` and `common/media/tileGeometry.txt` tell the game what stands in front of what. They must be in `common/` (in 42.23 the game skipped them in `42.0/`), and curtains must be `Translucent`; otherwise curtains hang in front of a bed against the same wall.
- It writes `ProjectKhrusch/42.0/media/texturepacks/ProjectKhrusch.pack` and `ProjectKhrusch/42.0/media/ProjectKhrusch.tiles`, which git ignores; `mod.info` loads them (`pack=`, `tiledef=`). `build_map.py` runs it first.
- TileZed doesn't know these tilesets yet, so the templates show those walls, lamps and windows as missing tiles there.

## Scripts

Lua in `ProjectKhrusch/42.0/media/lua/server/`:

- `ProjectKhrusch_IndoorZombies.lua`: the game empties the building a new character starts in, and the whole block is one building. Right after a start, this marks a quarter of the flats and half of the service rooms as not visited again, except the start flat, so the game fills them with zombies as they load; rooms already loaded get zombies at once, at least 12 squares from the start. Corridors, stair halls and other rooms over 30 squares it fills itself as they load, because the game puts up to 40 zombies in one corridor; the list is kept in the world's mod data. Densities are at the top of the file. With the defaults, about 430 zombies are loaded around a start near the block's edge and about 725 around its middle (42.23, 6 floors). It logs one line to `console.txt`.
- `ProjectKhrusch_EmergencyLights.lua`: puts a barely visible red light at each emergency lamp when its square loads. The light isn't on the grid, so it stays on after the power goes out.
- `ProjectKhrusch_Weather.lua`: weather isn't stored in the map; the game simulates it while you play. In the Khrusch world only, this pins the fog (0.7 of the thickest) and the cloud cover, keeps rain and snow at zero and stops each weather period as it starts.

The block stays one building on purpose: the game hides the upper floors of the building you are in, so separate buildings side by side would draw their upper floors over you.

## Tile images for TileZed

- TileZed draws red question marks when it has no tile images. It looks for them in `Tools/Tiles/2x`, next to its own folder.
- Run `python Tools/make_tilesheets.py <Zomboid>/Tools/Tiles --all` to export every B42 tileset from the game's texture packs (about 270 MB). Sheets already there are skipped.

## Tools

- `kit.py`: every tile, room type and furniture piece. Restyle here.
- `khrusch_gen.py`: the templates, flat stories, and `Place`, which moves, mirrors and turns a template.
- `khrusch_factory.py`: the factory module (draft): a courtyard as a hall open to the roof, its four wings with rooms, galleries and offices. Run it to check the module and draw `Previews/factory_*.png`.
- `khrusch_block.py`: the test block: crossings, wings in both directions, services, entrances, stories and spawn points.
- `lotgen.py`: turns a building that covers a cell into the game's map files, as the TIS tools would (tile order, B42 ceilings, rooms, buildings, room objects, chunkdata).
- `build_tiles.py`: our own tileset (see above); `tilepack.py` reads and writes `.tiles` files and builds `.pack` files.
- `lotfile.py`: reads and writes `.lotheader`, `.lotpack` and `chunkdata` (Build 42 formats; round-trips vanilla cells byte for byte).
- `build_map.py`: builds the test map, its `map.info`, `spawnpoints.lua` and `objects.lua`, and the map previews.
- `Stage-Release.ps1`: copies the built mod into `Zomboid\mods`.
- `server/`: the Linux dedicated server in Claude's device shell. It loads the mod, but with nobody connected it reads no map cells, so it can't test the map itself.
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
- Doors: flat entrances are full-height solid doors (`fixtures_doors_01_012`, some `_004`), doors inside flats plain white panel doors (`_000`); the glazed dark door (`_040`) is for section doors and entrances. A door's frame comes from the wall it sits in, so it follows the room's wallpaper.
- Light switches are wall furniture beside each room's door. The bathroom and kitchen fittings (basin, toilet, bath, counter, sink, stove) are in every flat, whatever its story.
- All vanilla tiles used exist both in the B42 tile definitions and in the B41 TileZed tilesets. The map files add three B42-only kinds: the ceiling tile (`ceilings_01_0`), and the ground tiles around and inside the block.

## Map files

- `lotgen.py` follows TIS's own Generate Lots code (pzworlded, basements branch): tiles per square in BuildingEd's layer order, room rects in cell coordinates, room objects for doors and light switches, and buildings merged wherever rooms touch, on any level.
- Flat roofs: a square with no room over a room below gets `ceilings_01_0` and, on top, the concrete roof floor vanilla uses (`floors_exterior_street_01_17`, some `_16`, a few stains), with our low parapet along every open edge (you can climb over it or tie a sheet rope to it). Vent boxes stand over the flats.
- The roof is one more BuildingEd floor: it holds only the booths over the stair cores, 5 × 5 with a metal door on the south side.
- Zombies are set per 8 × 8 chunk. Vanilla B42 cells use 0 to 10, mostly 0; the test block uses 3 inside and 1 outside.
- The whole block is one building, as the TIS tools would make it, because its rooms touch. `lotgen` could split it (per flat or per section) by changing the building list only.

## Next

- Play the test map (`TESTING.md`) and decide what to change.
- Style: concrete panel outer walls, wide two-tile windows, half-painted corridors, plain wallpapers, tiled bathrooms; vanilla tiles first, custom ones if they fall short.
- Crossings: the checkerboard of common rooms and one random room per crossing.
- More floors, the world map, and blocks spanning several cells.
