# ProjectKhrusch

A Project Zomboid Build 42 map set inside one endless Soviet apartment block (a khrushchyovka megastructure) with small inner courtyards. Work in progress. `IDEAS.md` is the design document.

This folder holds a playable test map, the BuildingEd templates for the megastructure's generic kit, and the Python tools that generate, check and preview them.

## The map

- A world of its own on 5 × 5 cells of 256 × 256 squares: 17 × 17 courtyards, 6 floors and a flat roof, with grass and a road around it. A factory takes the courtyard in the middle. `Previews/map_places.png` shows the whole block and what is where; more pictures: `Previews/map_*.png` and `place_*.png`.
- About 46,000 flats with stories: most are lived in, some poor (mattresses, boxes), empty (only the fittings) or abandoned (what was left behind, junk, darker grime). Some wings are poor on every floor, and some single floors are poor.
- About one wing floor in fifteen is something other than flats, spread over the whole block (`PLACES` in `Tools/khrusch_block.py` says how many of each there are):
  - Whole wings: hospitals, schools (with a gym two floors high and an assembly hall) and civil defense centers. A center has showers, gas masks and protective clothing on the ground floor, the headquarters with the siren desk and the radio room above it, and then a shelter with bunks, filters, food and water. The upper three floors are the police's, two of them tiers of cells.
  - Markets on two floors: an aisle open to the floor above, with kiosks in it, shops on both sides, and more shops along galleries.
  - Single floors: kindergartens, canteens, libraries, public baths with a laundry, housing offices, clubs, household services, post offices, dormitories.
  - Better flats: a floor where each flat is two ordinary ones in one, with a salon, a study and a panelled hall. The two flats left over are for everybody: a laundry, a club or a reading room.
  - In eight courtyards, farms: soil beds, greenhouses where crops grow all year, a barn with cows, pigs or sheep, a hen house.
- On five floors all flats are the same, down to the chairs, with the same number on every door. One of them has nothing in it but a chair.
- The stairs go in circles: down from Б or up from Е one comes out on В, Г or Д, by chance. In one try out of five, on any staircase, they lead to the ground floor or the roof instead. From the ground floor and from the roof all stairs work as usual, and one can still climb out of a window on a rope. The board "ГРАФИК ВЫХОДОВ" in civil defense centers and housing offices (right-click it) is no help.
- The stairwell goes in circles too: whoever climbs over the railing (hold E facing it) falls past eight floors or more before he hits the ground. How badly he is hurt depends on the floor he jumped from: from Б lightly, from Д or Е he dies.
- Places have walls of their own colour, their name on the corridor wall near both ends, and glazed gates (civil defense has steel ones). In the corridors around, painted notices say what there is nearby and the crossing it is at ("БОЛЬНИЦА / ХРУХ-380").
- People there wore their work clothes: patients and nurses, pupils, prisoners.
- Civil defense posters hang in a third of the corridors and half of the stair halls, and notices are painted on the walls. A few of them are about the stairs.
- The in-game map (M) shows the block with the names of its crossings and places, and every place in the colour the game uses for its kind (`Tools/world_map.py`). The screen where one chooses where to start shows the same map with a legend (`Tools/start_map.py`).
- Halls are steel and concrete: leaf-green paint with a hint of blue, brushed over streaked whitewash; concrete floors, steel gates between corridors and crossings, dark steel railings, pipes, switch cabinets, painted notices.
- Poor wings and floors, crossings where two poor wings meet, and the factory are run down: darker streaks and stains, more damage, grime along the walls. The rest carries much less dirt.
- Every crossing has a name of letters and numbers, painted on its walls and beside the doors at the corridor ends. Names count from ХРУШ-374, the north-west corner of the factory: numbers go up to the east, letters to the south (ХРУЧ, ХРУШ, ХРУЩ, ХРУЭ, ХРФА; Ё, Й, Ъ, Ы, Ь, Ю and Я are left out). The block runs from ХРУР-366 to ХРФЖ-383. They are painted through a stencil, with the floor's letter as tall as both lines. Floors have Cyrillic letters from the ground up: А, Б, В, Г, Д, Е. North and west flats have their number by the door (05Б).
- On the ground floor, the flat in the middle of each side of a wing is a passage out to the courtyard, through steel doors with a window of wired glass, with mailboxes and a side room: a mailroom, a caretaker's post or a pram store. Ground-floor windows have sunburst grilles: a big sun in a lower corner and a few thick rays. The outer crossings have entrances.
- You start in a flat's hall on any floor but the ground floor, anywhere or beside the factory.
- Build: `python Tools/build_map.py` (`--courts`, `--floors`, `--seed`, `--no-factory`, `--no-places`, `--no-previews`, `--jobs`). It writes the map into `ProjectKhrusch/common/media/maps/ProjectKhrusch/`, which git ignores. `--courts 3` builds a block that fits in one cell, for quick tests. The map must stay in `common/`: in 42.23 the game missed a map kept in the `42.0/` version folder when the mod had no `common/` folder.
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
- `Previews/`: floor plans, and isometric views drawn with the game's own sprites. `map_*` show the map, drawn from its map files, and `place_*` some of its places.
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
| `khrusch_walls_01`, `_04` | outer concrete panels, roof parapet, corridor walls in three close shades of green, tidy and dirty, with worn variants, three faded wallpapers, the five colours of places, veneer for better flats | `tile_walls.py` |
| `khrusch_walls_02`, `_03`, `_05` | wall pieces around our windows and around shop windows, in the order of `WIDE_WALLS`, `NARROW_WALLS` and `FRONT_WALLS` in `kit.py`; a new wall style with such a window needs a place in those lists | `tile_windows.py` |
| `khrusch_windows_01`, `_02`, `khrusch_curtains_01` | the wide window in two halves (A 0–7, B 8–15) and the narrow one (C 16–23), plain and with grilles; their curtains | `tile_windows.py` |
| `khrusch_doors_01` | steel doors: four for flats, the gate, the service door, the courtyard door with a window; and vanilla's red wooden one, for better flats | `tile_props.py` |
| `khrusch_floors_01`, `khrusch_stairs_01`, `khrusch_railings_01` | concrete floors (tidy and dirty) and steps, painted railings (not in the map now) | `tile_props.py` |
| `khrusch_fixtures_01`, `khrusch_props_01`, `khrusch_clothes_01` | red lamps on walls and steel columns; foot grates, rag mats, a red runner, mailboxes; protective suits on a clothes rail | `tile_props.py` |
| `khrusch_signs_01`, `_02`, `_03` | names, floor letters, flat numbers, arrows, notices; names of places, plates beside their doors, what is nearby | `tile_signs.py` |
| `khrusch_posters_01` | civil defense posters, a plan of the block, the board of open staircases | `tile_posters.py` |
| `khrusch_steel_01` | cabinets, pipes, vents, conduit, wall bars | `tile_steel.py` |

- Outer walls: seams along every floor and between panels, one panel per room (`layout.py` places the vertical seams; rooms over 5 squares get several panels).
- Wear: `VARIANTS` in `kit.py` lists tiles that take turns on the map, picked by place. All variants of a wall or floor share their edges, so any two can stand side by side. Walls with a sign get no peeling paint and no scrawls.
- Dirt: `TIDY` and `DIRTY` in `tile_base.py` set how strong the streaks, stains and grime are. Rooms of the common space come in both kinds (`dirty=` in `kit.py`); `khrusch_block.py` decides where.
- Signs and steelwork are `WallOverlay` tiles: the game makes them part of the wall, and any number can share a square. They only work on north and west walls, the ones we see from inside. The letters are strokes of our own, so the build needs no font.
- Nothing that lies on the wall may share a pixel with a window: they are at the same depth, and the game mixes them in a dotted pattern. So the reveal stops where the frame starts, wall grime has its own pieces (`WIDE_GRIME`), and the grilles are drawn into the window itself.
- Barred windows carry the property of vanilla's jail windows, `makeWindowInvincible`.
- `common/media/depthmaps/DEPTH_*.png` and `common/media/tileGeometry.txt` tell the game what stands in front of what; ours are copied from the vanilla tile each one resembles. They must be in `common/` (in 42.23 the game skipped them in `42.0/`), and curtains must be `Translucent`; otherwise curtains hang in front of a bed against the same wall. A tileset without a depth map is drawn like a flat card.

## Scripts

Lua in `ProjectKhrusch/42.0/media/lua/`, in `server/` unless it says otherwise:

- `ProjectKhrusch_IndoorZombies.lua`: how many zombies stand in the block, and where.
  - The block is one building in each cell. Left alone, the game waits until a player first sees into a room that isn't explored, and then fills the whole building on his floor and the next one: hundreds of zombies at once, up to 40 in a corridor, some right in front of him. The building a new character starts in it empties. So this script marks every room as explored before anything loads, and places the zombies itself.
  - It fills each chunk when it loads, some 70 squares away from the player; where he could see zombies appear, it waits. A quarter of the flats and half of the service rooms get some (the chunk's own list of "spawned rooms" says which rooms are done), and all corridors, stair halls and other rooms over 30 squares. How many wait for each of those is kept in the world's mod data, by the 64 × 64 squares they begin in, because hordes take some along and leave others.
  - Around a new character it fills everything at once, except his flat and 12 squares around him. Densities are at the top of the file; the sandbox population multiplier applies. It logs a line for a world and one for a new character to `console.txt`.
  - Half of the zombies are women, except in prisons: what inmates and guards wear is for men only.
  - In worlds from before Dec 24, 2026, it doesn't fill flats.
- `ProjectKhrusch_EmergencyLights.lua`: puts a weak red light at each emergency lamp when its square loads, a wider one on the factory's columns. The light isn't on the grid, so it stays on after the power goes out.
- `ProjectKhrusch_Siren.lua`: the block's alarm. The game gives alarms to whole buildings, and ours are too big for that, so those are off. Instead, some sections (a courtyard with the wings north and west of it) have an air-raid siren: the first time somebody walks into one, it howls on the roof for 45 seconds and draws zombies from 100 squares around. The sandbox setting for house alarms decides how many sections have one, 1 in 10 by default. The sound is ours (`scripts/ProjectKhrusch_sounds.txt`, `sound/khrusch_siren.ogg`, made by `Tools/make_siren.py`); vanilla's house alarm stays as it is in other worlds.
- `client/ProjectKhrusch_Stairs.lua`: the stairs that go in circles.
  - All stair halls look alike. So on the first step down from Б, the script moves the player up two to four floors onto a flight like the one he is on, and he walks on down to В, Г or Д. On the last step up from Е it moves him down as many. On Г the stairwell is on his other side, since flights change sides with every floor. A body he drags comes along.
  - Whether they lead out is rolled at every try, with the same chance on every staircase. Sandbox option: the chance (20 percent; with 100, stairs and stairwells are ordinary ones).
  - Each time somebody who falls down a stairwell gets near the ground floor, the script moves him up two to five floors, until he has passed eight to twelve. It lets him fall no faster than 3.5 floors a second, because the game needs 0.2 seconds to light a floor. At the end he hits the ground as fast as straight from the floor he jumped from; the game decides the injuries by that speed.
  - It also opens the board, and lets a character wonder aloud the first time. Zombies aren't moved. Not tried in multiplayer yet.
- `ProjectKhrusch_Hordes.lua`: hordes that walk the block.
  - A horde follows a leader nobody sees: a point that goes along the corridors, up and down the stairs, and makes a noise that only zombies hear. At a shut gate it calls them from the other side until they have broken it; if they don't manage, it goes another way.
  - When the leader or a follower notices a player, the horde goes after him. When it has lost him, it searches the place for a while and then walks on. It also goes to loud sounds, such as shots.
  - The bigger a horde, the cleverer. With 12 followers or fewer it searches for a lost player for 18 seconds and gives up on a gate after 2 minutes; with 30 it takes 45 seconds and 5 minutes, with 60 or more 90 seconds and 10 minutes. It also sees and hears farther, and more often walks to a player's part of the block. Thinned out, it loses all that again.
  - Near a player the followers are real zombies. The leader waits only until about 20 of them are close, or on a new floor until nobody comes up the stairs any more, so a big horde loses its slow ones. Far from players the horde is only a number that takes zombies from the corridors it passes and leaves some there. At about 30 it loses as many as it finds, so it needs no fixed limit, and the block never gets more zombies.
  - Sandbox options, page Khrusch: how many hordes walk at a time (5), about how big they get (30), and when the first one sets out (after 24 hours).
  - In a `-debug` game, `ProjectKhruschHorde()` in the Lua console logs where they are, and `ProjectKhruschHorde(x, y, z, 15)` brings one to the corridor nearest to a square.
- `ProjectKhrusch_Locks.lua`: locked flats and wings, and the keys to them.
  - The game lets people through any door from inside the same building, locked or not, and each cell's part of the block is one building. Only a door whose tile has the property `forceLocked`, like vanilla's prison bars, needs its key from both sides. So our flat doors and gates have it (`WITH_LOCKS` in `tile_props.py`), and this script says which of them are locked when they first load. It must do so for every door with that property, because the game itself has locked some by chance.
  - Half of the flats are locked, and 15 percent of the corridors, at both ends. Which ones follows from the door's number and a number that the world gets when it begins, so both gates agree. Sandbox options: both shares. A change counts for places nobody has been to yet.
  - Every flat and every floor of a wing has a key of its own. "Key 05Б, ХРУЧ 378/379" opens the flat with 05Б on the wall, between crossings ХРУЧ-378 and ХРУЧ-379; "Gate key Б, ХРУЧ 378/379" opens both gates of that corridor. Even numbers are on the side whose wall we don't see.
  - Zombies carry them: whoever dies in a corridor, a flat or a stair hall may have the key to a locked door nearby that nobody has had yet. The fewer zombies the world has, the more of them have one (31 percent with the Apocalypse preset, 60 at most), so it comes to one to three keys in each corridor. In a prison they have the key to its cells, the guards always.
  - The game also puts keys in drawers, on key rings and in pockets. It cuts them for the building and names them after some room in it ("Movie Theatre"), so here they become keys to locked doors nearby too, or just "Key" if none is left.
  - A new character's flat and the gates of his corridor are open, and he has a "Home key", which also tells where he lives.
  - A server starts without the texts of mods, so the script loads them before it writes the first label. Not tried in multiplayer yet.
- `ProjectKhrusch_Cells.lua`: unlocks two thirds of the prison's barred doors, and leaves some of them open. The others need the cell key.
- `shared/ProjectKhrusch_Crowds.lua`: what the zombies of a place wore: the map's `objects.lua` lays a zone over every floor of it.
- `ProjectKhrusch_Loot.lua`: what flats hold. Halls (`khruschhall`) have coats, shoes and small things by the door; rooms (`khruschroom`) have clothes, linen, books, tapes and dishes. Vanilla's own `hall` is a utility closet full of tools and scrap. Rooms of places have vanilla's names (`daycare`, `pharmacy`, `policelocker`), so vanilla fills them; this adds cloakrooms and greenhouses. Better flats and the stores of civil defense (gas masks, protective clothing, food, rescue tools, riot gear) have lists of their own. It also hangs suits instead of vanilla's dresses on the clothes rails of civil defense.
- `ProjectKhrusch_Weather.lua`: weather isn't stored in the map; the game simulates it while you play. In the Khrusch world only, this pins the fog (0.7 of the thickest) and the cloud cover, keeps rain and snow at zero and stops each weather period as it starts.

Each cell's part of the block is one building on purpose: the game hides the upper floors of the building you are in, so many small buildings side by side would draw their upper floors over you. At a cell border that still happens: from about 24 squares away, the next cell's roof covers the far end of a corridor.

## Tile images for TileZed

- TileZed draws red question marks when it has no tile images. It looks for them in `Tools/Tiles/2x`, next to its own folder.
- Run `python Tools/make_tilesheets.py <Zomboid>/Tools/Tiles --all` to export every B42 tileset from the game's texture packs (about 270 MB). Sheets already there are skipped.

## Tools

- `kit.py`: every tile, room type and furniture piece. Restyle here.
- `khrusch_gen.py`: the templates, flat stories, and `Place`, which moves, mirrors and turns a template.
- `khrusch_factory.py`: the factory module (draft): a courtyard as a hall open to the roof, its four wings with rooms, galleries and offices. Run it to check the module and draw `Previews/factory_*.png`.
- `khrusch_block.py`: the block: `Block` plans crossings and their names, wings, services, stories, places and spawn points for the whole map; `build_cell` builds what stands in one cell.
- `khrusch_places.py`: floors and wings that are not flats: which rooms they have, and the ones laid out in their own way (market, gym, assembly hall, cells). `khrusch_rooms.py` furnishes about 115 kinds of room, with the furniture of `kit_places.py`.
- `khrusch_rich.py`: the floor of better flats.
- `khrusch_farm.py`: a farm in a courtyard. The game turns its tiles into real crops, troughs and hutches when they first load; the animals come from `Ranch` zones in `objects.lua`.
- `draw_place.py`: checks and draws one place without building the map (`python Tools/draw_place.py market market.png`).
- `world_map.py`: writes the in-game map and the file with the names on it, `MapLabel.json`. `start_map.py`: the picture for the start screen, and `Previews/map_places.png`.
- `switches.py`: puts a room's light switch on a wall we see, near the door and not behind furniture (tested with the real sprites).
- `lotgen.py`: turns a building that covers a cell into the game's map files, as the TIS tools would (tile order, B42 ceilings, rooms, buildings, room objects, chunkdata).
- `build_tiles.py` and `tile_*.py`: our own tiles (see above); `tilepack.py` reads and writes `.tiles` files and builds `.pack` files.
- `lotfile.py`: reads and writes `.lotheader`, `.lotpack` and `chunkdata` (Build 42 formats; round-trips vanilla cells byte for byte).
- `build_map.py`: builds the map cell by cell, several at once, with its `map.info`, spawn files and previews.
- `Stage-Release.ps1`: copies the built mod into `Zomboid\mods`.
- `server/`: the Linux dedicated server in Claude's device shell. With nobody connected it loads no squares, but it does read the headers and run the server Lua, so it can check rooms, buildings, zones and outfits (`check_rooms.py`) and let the hordes walk for hours (`test_hordes.lua`).
- `make_siren.py`: synthesizes the siren (needs numpy and ffmpeg). Its result is in git.
- `tbx.py`: the `.tbx` model, writer and reader.
- `layout.py`: BuildingEd's rules for walls, doors, windows, stairs and grime, used by the checks and previews.
- `check.py`: the checks.
  - Doors and windows sit on walls.
  - Furniture doesn't overlap, block doors or stand on holes.
  - Every free square is reachable on foot from the stair hall, up and down the stairs.
- `check_map.py`: the same checks for the whole block as it goes into the map, cell by cell, and that the corridors hordes take lead straight from crossing to crossing. It takes about 10 minutes; `--cells 2,2` checks one cell.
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
- Red lamps: in corridors and between cells, every 3 or 4 squares on alternate walls; two on every arm of a stair hall. No square of a corridor or stair hall is farther than about 4 squares from one.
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
- The in-game map is `worldmap.xml.bin`. The game only looks whether `worldmap.xml` is there; 42.23 can't read that one. Without `spawnSelectImagePyramid.zip`, the start screen draws this map itself and ends in an error box.
- One building over all cells is possible too: one header lists all rooms, with rects that run on into the other cells, as vanilla does for buildings that cross a border. It cured the roofs at the borders, but a new area took 11 seconds to load instead of 2, and running through new corridors stuttered (Dec 23, 42.23). So loading time grows with the number of rooms in a building.

## Next

- Play the map (`TESTING.md`) and decide what to change.
- Factory: where people get in.
- Crossings: the checkerboard of common rooms and one random room per crossing.
- More floors.
