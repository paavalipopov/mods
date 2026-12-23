# ProjectKhrusch

A Project Zomboid Build 42 map set inside one endless Soviet apartment block (a khrushchyovka megastructure) with small inner courtyards. Work in progress. `IDEAS.md` is the design document.

This folder holds a playable test map, the BuildingEd templates for the megastructure's generic kit, and the Python tools that generate, check and preview them.

## The map

- A world of its own on 3 × 3 cells of 256 × 256 squares: 9 × 9 courtyards, 6 floors and a flat roof, with grass and a road around it. A factory takes the courtyard in the middle. Pictures: `Previews/map_*.png`.
- About 14,400 flats with stories: most are lived in, some poor (mattresses, boxes), empty (only the fittings) or abandoned (what was left behind, junk, darker grime). Some wings are poor on every floor, and some single floors are poor.
- Halls are steel and concrete: leaf-green paint with a hint of blue, brushed over streaked whitewash; concrete floors, steel gates between corridors and crossings, dark steel railings, pipes, switch cabinets, painted notices.
- Poor wings and floors, crossings where two poor wings meet, and the factory are run down: darker streaks and stains, more damage, grime along the walls. The rest carries much less dirt.
- Every crossing has a name of letters and numbers, painted on its walls and beside the doors at the corridor ends. Names count from ХРУШ-374, the north-west corner of the factory: numbers go up to the east, letters to the south (ХРУЧ, ХРУШ, ХРУЩ, ХРУЭ, ХРФА; Ё, Й, Ъ, Ы, Ь, Ю and Я are left out). They are painted through a stencil, with the floor's letter as tall as both lines. Floors have Cyrillic letters from the ground up: А, Б, В, Г, Д, Е. North and west flats have their number by the door (05Б).
- On the ground floor, the flat in the middle of each side of a wing is a passage out to the courtyard, through steel doors with a window of wired glass, with mailboxes and a side room: a mailroom, a caretaker's post or a pram store. Ground-floor windows have sunburst grilles: a big sun in a lower corner and a few thick rays. The outer crossings have entrances.
- You start in a flat's hall, anywhere or beside the factory.
- Build: `python Tools/build_map.py` (`--courts`, `--floors`, `--seed`, `--no-factory`, `--no-previews`, `--jobs`). It writes the map into `ProjectKhrusch/common/media/maps/ProjectKhrusch/`, which git ignores. `--courts 3` builds a block that fits in one cell, for quick tests. The map must stay in `common/`: in 42.23 the game missed a map kept in the `42.0/` version folder when the mod had no `common/` folder.
- Play: `Tools\Stage-Release.ps1` copies the mod to `Zomboid\mods\ProjectKhrusch`. Enable it in Mods and restart the game; Solo then shows Select World, with "Khrusch". `TESTING.md` lists what to look at. A saved world keeps the map it was made with, so start a new one after a rebuild.

## Contents

- `Templates/`: BuildingEd files (`.tbx`, version 3). Open them in TileZed with Tools > Building Editor, then File > Open.
  - `flat_7x6.tbx`: one flat.
    - Rooms: hall 5×2, bathroom 2×2, kitchen 3×4, living room 4×4.
    - Windows face north (the courtyard): the wide window in the living room, a narrow one in the kitchen. Curtains are closed, drawn back or missing. The entrance is on the south side (the corridor).
    - Kitchen: fridge, stove, sink and a worktop in one line along the long wall; a chair, a table and a chair along the opposite one.
    - Furniture varies from flat to flat: wardrobe, sideboard or bookcases; double or single bed; TV, bookcase, plant or lamp; sometimes a rug or a coffee table.
  - `stair_core_3f.tbx`: the crossing's stair hall (four arms and the hub) over 3 floors.
    - Flights climb north and swap columns every floor.
    - Each upper floor has a 2×3 hole (the open well plus the opening over the flight below), fenced with railings except where you step off. A sloping railing runs along both sides of every flight.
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

`Tools/build_tiles.py` draws them, mostly from vanilla sprites (picture: `Previews/custom_tiles.png`), and writes `ProjectKhrusch/42.0/media/texturepacks/ProjectKhrusch.pack` and `ProjectKhrusch/42.0/media/ProjectKhrusch.tiles`, which git ignores; `mod.info` loads them (`pack=`, `tiledef=`). `build_map.py` runs it first. TileZed doesn't know these tilesets, so the templates show them as missing tiles there.

| Tileset | What | Drawn in |
| --- | --- | --- |
| `khrusch_walls_01`, `_04` | outer concrete panels, roof parapet, corridor walls in three close shades of green, tidy and dirty, with worn variants, three faded wallpapers | `tile_walls.py` |
| `khrusch_walls_02`, `_03` | wall pieces around our windows, in the order of `WIDE_WALLS` and `NARROW_WALLS` in `kit.py`; a new wall style with such a window needs a place in those lists | `tile_windows.py` |
| `khrusch_windows_01`, `_02`, `khrusch_curtains_01` | the wide window in two halves (A 0–7, B 8–15) and the narrow one (C 16–23), plain and with grilles; their curtains | `tile_windows.py` |
| `khrusch_doors_01` | steel doors: four for flats, the gate, the service door, the courtyard door with a window | `tile_props.py` |
| `khrusch_floors_01`, `khrusch_stairs_01`, `khrusch_railings_01` | concrete floors (tidy and dirty) and steps, painted railings (not in the map now) | `tile_props.py` |
| `khrusch_fixtures_01`, `khrusch_props_01` | red lamps on walls and steel columns; foot grates, rag mats, mailboxes | `tile_props.py` |
| `khrusch_signs_01`, `khrusch_steel_01` | names, floor letters, flat numbers, arrows, notices; cabinets, pipes, vents, conduit | `tile_signs.py`, `tile_steel.py` |

- Outer walls: seams along every floor and between panels, one panel per room (`layout.py` places the vertical seams; rooms over 5 squares get several panels).
- Wear: `VARIANTS` in `kit.py` lists tiles that take turns on the map, picked by place. All variants of a wall or floor share their edges, so any two can stand side by side. Walls with a sign get no peeling paint and no scrawls.
- Dirt: `TIDY` and `DIRTY` in `tile_base.py` set how strong the streaks, stains and grime are. Rooms of the common space come in both kinds (`dirty=` in `kit.py`); `khrusch_block.py` decides where.
- Signs and steelwork are `WallOverlay` tiles: the game makes them part of the wall, and any number can share a square. They only work on north and west walls, the ones we see from inside. The letters are strokes of our own, so the build needs no font.
- Nothing that lies on the wall may share a pixel with a window: they are at the same depth, and the game mixes them in a dotted pattern. So the reveal stops where the frame starts, wall grime has its own pieces (`WIDE_GRIME`), and the grilles are drawn into the window itself.
- Barred windows carry the property of vanilla's jail windows, `makeWindowInvincible`.
- `common/media/depthmaps/DEPTH_*.png` and `common/media/tileGeometry.txt` tell the game what stands in front of what; ours are copied from the vanilla tile each one resembles. They must be in `common/` (in 42.23 the game skipped them in `42.0/`), and curtains must be `Translucent`; otherwise curtains hang in front of a bed against the same wall. A tileset without a depth map is drawn like a flat card.

## Scripts

Lua in `ProjectKhrusch/42.0/media/lua/server/`:

- `ProjectKhrusch_IndoorZombies.lua`: how many zombies stand in the block. Left alone, the game puts up to 40 in every corridor and empties the whole building a new character starts in. So in a new world, before anything loads, this leaves a quarter of the flats and half of the service rooms for the game to fill and marks the rest as visited. Corridors, stair halls and other rooms over 30 squares it fills itself as they load; the list is kept in the world's mod data. After a start it gives the picked rooms of the start building back, except the start flat, and keeps 12 squares around you clear. Densities are at the top of the file. It logs two lines to `console.txt`.
- `ProjectKhrusch_EmergencyLights.lua`: puts a weak red light at each emergency lamp when its square loads, a wider one on the factory's columns. The light isn't on the grid, so it stays on after the power goes out.
- `ProjectKhrusch_Siren.lua`: the block's alarm. The game gives alarms to whole buildings, and ours are too big for that, so those are off. Instead, some sections (a courtyard with the wings north and west of it) have an air-raid siren: the first time somebody walks into one, it howls on the roof for 45 seconds and draws zombies from 100 squares around. The sandbox setting for house alarms decides how many sections have one, 1 in 10 by default. The sound is ours (`scripts/ProjectKhrusch_sounds.txt`, `sound/khrusch_siren.ogg`, made by `Tools/make_siren.py`); vanilla's house alarm stays as it is in other worlds.
- `ProjectKhrusch_Loot.lua`: what flats hold. Halls (`khruschhall`) have coats, shoes and small things by the door; rooms (`khruschroom`) have clothes, linen, books, tapes and dishes. Vanilla's own `hall` is a utility closet full of tools and scrap.
- `ProjectKhrusch_Weather.lua`: weather isn't stored in the map; the game simulates it while you play. In the Khrusch world only, this pins the fog (0.7 of the thickest) and the cloud cover, keeps rain and snow at zero and stops each weather period as it starts.

Each cell's part of the block is one building on purpose: the game hides the upper floors of the building you are in, so many small buildings side by side would draw their upper floors over you. At a cell border that still happens: from about 24 squares away, the next cell's roof covers the far end of a corridor.

## Tile images for TileZed

- TileZed draws red question marks when it has no tile images. It looks for them in `Tools/Tiles/2x`, next to its own folder.
- Run `python Tools/make_tilesheets.py <Zomboid>/Tools/Tiles --all` to export every B42 tileset from the game's texture packs (about 270 MB). Sheets already there are skipped.

## Tools

- `kit.py`: every tile, room type and furniture piece. Restyle here.
- `khrusch_gen.py`: the templates, flat stories, and `Place`, which moves, mirrors and turns a template.
- `khrusch_factory.py`: the factory module (draft): a courtyard as a hall open to the roof, its four wings with rooms, galleries and offices. Run it to check the module and draw `Previews/factory_*.png`.
- `khrusch_block.py`: the block: `Block` plans crossings and their names, wings, services, stories and spawn points for the whole map; `build_cell` builds what stands in one cell.
- `switches.py`: puts a room's light switch on a wall we see, near the door and not behind furniture (tested with the real sprites).
- `lotgen.py`: turns a building that covers a cell into the game's map files, as the TIS tools would (tile order, B42 ceilings, rooms, buildings, room objects, chunkdata).
- `build_tiles.py` and `tile_*.py`: our own tiles (see above); `tilepack.py` reads and writes `.tiles` files and builds `.pack` files.
- `lotfile.py`: reads and writes `.lotheader`, `.lotpack` and `chunkdata` (Build 42 formats; round-trips vanilla cells byte for byte).
- `build_map.py`: builds the map cell by cell, several at once, with its `map.info`, spawn files and previews.
- `Stage-Release.ps1`: copies the built mod into `Zomboid\mods`.
- `server/`: the Linux dedicated server in Claude's device shell. With nobody connected it loads no squares, but it does read the headers and run the server Lua, so it can check rooms, buildings and scripts (`check_rooms.py`).
- `make_siren.py`: synthesizes the siren (needs numpy and ffmpeg). Its result is in git.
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
- Level railings are walls (`fixtures_railings_01_028`–`031`, repainted): they are hoppable, and a sheet rope can be tied to them. The sloping ones beside the stairs are furniture on the west edges of three squares. `kit.Railing` holds both kinds of one style.
- Furniture orientation (W/N/E/S) names the wall a piece stands against: a W piece faces east. Pieces against south or east walls face away from the camera, as in vanilla.
- Rugs sit in BuildingEd's floor-furniture layer, under other furniture.
- Grime (vanilla's dirt along the bottom of walls and the floor beside them) is set per room: dark in run-down corridors, stair halls and flats, brown in some rooms of the other flats, none in tidy corridors.
- Each flat's furniture comes from a random generator seeded with the flat's place and floor, so rebuilding gives the same flats.
- Doors: ours are steel, for flats, service rooms, and the gates between corridors and crossings and on the way in; doors inside flats are vanilla's plain white panel doors (`fixtures_doors_01_000`). A door's frame comes from the wall it sits in, so it follows the room's wallpaper.
- Red lamps: in corridors, every 3 or 4 squares on alternate walls; two on every arm of a stair hall. No square of a corridor or stair hall is farther than about 4 squares from one.
- The game draws the inner faces of north and west walls only. So signs, switches and pipes go there; anything on a south or east wall shows its back.
- The bathroom and kitchen fittings are in every flat, whatever its story. A bathroom has a bath and a toilet, or a shower, a basin and a toilet, so there is room to stand. Baths and showers stand against a west or north wall: vanilla's give water only there.
- All vanilla tiles used exist both in the B42 tile definitions and in the B41 TileZed tilesets. The map files add three B42-only kinds: the ceiling tile (`ceilings_01_0`), and the ground tiles around and inside the block.

## Map files

- `lotgen.py` follows TIS's own Generate Lots code (pzworlded, basements branch): tiles per square in BuildingEd's layer order, room rects in cell coordinates, room objects for doors and light switches, and buildings merged wherever rooms touch, on any level.
- Flat roofs: a square with no room over a room below gets `ceilings_01_0` and, on top, the concrete roof floor vanilla uses (`floors_exterior_street_01_17`, some `_16`, a few stains), with our low parapet along every open edge (you can climb over it or tie a sheet rope to it). Vent boxes stand over the flats.
- The roof is one more BuildingEd floor: it holds only the booths over the stair cores, 5 × 5 with a metal door on the south side.
- Zombies are set per 8 × 8 chunk. Vanilla B42 cells use 0 to 10, mostly 0; the block uses 3 inside, 1 in crossings and 1 outside.
- The block starts at (64, 64), a multiple of the 64-square module, so no wing or crossing lies across a cell border. A door, wall or parapet on the border belongs to the square east or south of it, and so to that cell.
- The part of the block in one cell is one building, as the TIS tools would make it, because its rooms touch. `lotgen` could split it (per flat or per section) by changing the building list only.
- One building over all cells is possible too: one header lists all rooms, with rects that run on into the other cells, as vanilla does for buildings that cross a border. It cured the roofs at the borders, but a new area took 11 seconds to load instead of 2, and running through new corridors stuttered (Dec 23, 42.23). So loading time grows with the number of rooms in a building.

## Next

- Play the map (`TESTING.md`) and decide what to change.
- Factory: where people get in, and what the other courtyards could be.
- Crossings: the checkerboard of common rooms and one random room per crossing.
- More floors and the world map.
