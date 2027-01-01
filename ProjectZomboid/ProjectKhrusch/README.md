# ProjectKhrusch

A Project Zomboid Build 42 map set inside one Soviet apartment block (a khrushchyovka megastructure) that never ends, with small inner courtyards. Work in progress.

This folder holds a playable test map, the BuildingEd templates for the megastructure's generic kit, and the Python tools that generate, check and preview them.

## What is written where

| File | What is in it |
|---|---|
| `HOW_IT_WORKS.md` | how the mod plays: all its systems, their numbers, and how they act on each other |
| `IDEAS.md` | every idea and what became of it: not built, dropped or built. Then the details, and the first design |
| `DECISIONS.md` | why things are the way they are: an entry for every decision, with what else was possible and what was measured |
| `WORKING_ON.md` | what is being worked on right now, which faults are known, and what comes next |
| `TOPICS.md` | open questions to talk over |
| `TESTING.md` | what to look at in the game |
| `README.md` | this file: what there is in the block, the files, the tools, and how to build the map |
| `INDUSTRIAL_COURTYARDS.md`, `KHRUSCH_SURVIVAL.md` | longer proposals by Codex, with Claude's answers |
| `TASK_*.md` | jobs for a second developer (Codex), and what came out of them |
| `CLAUDE.md`, `AGENTS.md` | rules for the AI tools that work on it |

## The map

- A world of its own: a block with 6 floors and a flat roof that goes on in every direction, without an end and without anything around it.
  - It is made of parts of 64 × 64 squares: a stair hall, the wing to its east, the one to its south and the courtyard between them. The map files hold 22 × 22 of them. `ProjectKhrusch_Printer.lua` puts copies of them together around the player while he walks (`DECISIONS.md`, 035).
  - Everybody starts in the home region, 22 × 22 courtyards with a factory in the middle and a power plant. It is the same in every world, and the in-game map shows it. `Previews/map_places.png` shows what is where; more pictures: `Previews/map_*.png` and `place_*.png`.
  - Beyond it, parts come by chance, but special places at fixed rates, like cards that are dealt.
  - The block gets stranger with time, along a curve like the one for zombies, and with the distance from the factory at home: 59 of the 484 places at home on the first day, 181 after four weeks, 325 after two months. A place that nobody has seen can turn out to be a strange one. In places that he has seen, strange things creep in, and where he lives they stay away (`DECISIONS.md`, 063 to 065).
  - `build_map.py` without `--endless` makes a block that ends, with grass and a road around it.
- Flats with stories: most are lived in, some poor (mattresses, boxes), empty (only the fittings) or abandoned (what was left behind, junk, darker grime). Some wings are poor on every floor, and some single floors are poor. One ordinary flat in four is one of sixteen kinds that show who lived there or what happened last (`Tools/khrusch_lives.py`, `Previews/flats.png`).
- One wing floor in six isn't ordinary flats, so there is about one such floor to a wing: some wings have none, some two or three. Half of them are places, the other half is strange or in ruins (`PLACES`, `STRANGE`, `RUINED` and `ALIKE` in `Tools/khrusch_block.py` say how many of each there are).
- Places:
  - Factories (ЗАВОД), a courtyard and its four wings each. The one in the middle of the home region has a hall that is open up to the roof, with galleries around it (`Tools/khrusch_factory.py`).
  - Sewing factories (ШВЕЙНАЯ ФАБРИКА, `Tools/khrusch_sewing.py`): six halls on top of each other with 192 sewing machines in each, all alike, and stores, pattern rooms, sample rooms, a canteen and offices around them. Mostly women worked there.
  - Food plants (ПИЩЕКОМБИНАТ, `Tools/khrusch_food.py`): on each floor four big rooms around an aisle for freight, and staff rooms, stores and laboratories in the wings. From the top down: flour, bread, milk and cheese, meat, sausages, dispatch. The best place for food, but no shop: a container holds about one thing.
  - Swimming pools (БАССЕЙН, `Tools/khrusch_pool.py`), a courtyard and its four wings: a dry basin as deep as a floor, with eight lanes and windows for the coaches in its walls, among pumps and filters on А; a deck with benches, springboards and a paddling pool on Б; a diving tower with platforms on В, Г and Д; and around them changing rooms, showers, a steam bath, halls for weights, wrestling and dance, and an athletes' hostel.
  - Whole wings: clinics, schools (with a gym two floors high and an assembly hall) and police stations. A station has the duty room and the passport office on А, detectives and the armoury on Б, a civil defense post on В with its shelter on Г (showers, bunks, filters, food and water), and a prison of two tiers of cells on Д and Е.
  - Markets on two floors: an aisle open to the floor above, with kiosks in it, shops on both sides, and more shops along galleries.
  - Single floors: kindergartens, canteens, libraries, public baths with a laundry, housing offices, clubs, household services, post offices, dormitories.
  - Offices, also single floors: an administration (accounts, a cash desk, personnel, typists, a meeting hall, the director) and the bureau that designed the block, with a hall of drawing boards, a computer and a model of the block.
  - Better flats: a floor where each flat is two ordinary ones in one, with a salon, a study and a panelled hall. The two flats left over are for everybody: a laundry, a club or a reading room.
  - Water stations (ВОДОКАНАЛ, `Tools/khrusch_water.py`), a courtyard and its four wings: two halls side by side with a dry spine between them. Eight settling tanks on Г, as high as three floors, with bridges over them on Д and Е; 24 filters on В, two to four of them dry; big pumps and pipes on Б; and on А a dark reservoir with a forest of columns in it. One can fill bottles there and boil the water, and nobody can walk into it.
  - Radio plants (РАДИОЗАВОД, `Tools/khrusch_radio.py`), a courtyard and its four wings: assembly lines on А, and a tower in the middle of an open hall, with one trade on each floor (coils, circuit boards, picture tubes, televisions, transmitters) and bridges to it from other sides each time.
  - Printing houses (ТИПОГРАФИЯ, `Tools/khrusch_printing.py`), a courtyard and its four wings: eight presses two floors high in a hall that is open to the roof, and beside it workshops on top of each other: paper, typesetting, binding, furniture, toys and mannequins, and a showroom with a furnished flat that has only two walls.
  - Combined heat and power plants (ТЭЦ, `Tools/khrusch_power.py`), each a courtyard and its four wings: boilers five floors high with gratings around them, a turbine hall, coal mills, pumps, switchgear, a control room, water treatment and workshops, and a yard with transformers, a chimney and a cooling tower.
    They stand still, but one can get them running again: a belt, a coupling and a relay from machines in other big places, something that burns, and a control board that gives stair halls around the plant power. There, lights and fridges work, rooms are warm, and it gets calm. But hordes hear the turbine (`DECISIONS.md`, 078).
  - In some courtyards, farms of six kinds: mixed ones (a field, greenhouses where crops grow all year, a barn with cows, pigs or sheep, a hen house), and others for milk, poultry, vegetables or meat. Some have been given up, and the fog has come there (`DECISIONS.md`, 071).
- All other courtyards (`Tools/khrusch_yard.py`) have grass and two paths that cross in the middle. In each quarter some groups of things stand at random: swings, a sandbox with a slide and a roundabout, laundry lines with a carpet frame, a table under trees, flower beds, vegetable beds, bushes, bins, dumped furniture. About one in six is nearly empty.
  - They are deadly. The fog there burns bare skin and makes one ill, it takes people back to the middle, and a mannequin hunts in it. Clothes, a gas mask with a filter and the walls help (`DECISIONS.md`, 067). Farms where somebody works have clean air.
- Strange floors (`Tools/khrusch_odd.py`), about 40 of each kind among the parts. No official text mentions them, and they aren't on the map. From outside one can't tell them: where a floor has no windows, some are painted on the wall:
  - a street: houses with windows and doors, a pavement, a road, a kiosk, trees; a courtyard with grass and a playground, under a ceiling;
  - kitchens that only lead into kitchens; one room as big as the floor, without windows, where one lamp never goes out and all chairs but one face the middle;
  - flats that all stand open, with a chair in each hall that faces the corridor; flats whose curtains hang on bare walls;
  - flats that are bare, because everything that was in them stands in the corridor, sorted; flats without doors, because all of them have been bricked up, and holes in the walls between them;
  - flats where mannequins live, in everyday clothes. One or two of them also stand in about one ordinary flat in 130. Most never move. The others turn to you when you don't look, and on the strange floors some come closer (`ProjectKhrusch_Mannequins.lua`, `TASK_MANNEQUINS.md`);
  - flats that are all the same, down to the chairs, with the same number on every door. One of them has nothing in it but a chair;
  - a white tiled hall where some 80 rats sit in rings around a mannequin and look at it, until somebody comes too close (`ProjectKhrusch_Rats.lua`);
  - a floor of flats where plaster grows out of walls and floors, with hands in it;
  - a table laid for forty, with candles that burn. Only one has eaten.
- Strange things creep into ordinary corridors, step by step, and go away again where it gets calm: ice and rime, or far too much heat with peeling paint and pipes that leak steam; plaster that grows; mannequins; marks on the floor.
  - In each of those corridors lies a thing that doesn't belong there, in a pale light: a clock that has stopped, a hot kettle, a hand of plaster, an old doll, somebody's shoes. Whoever takes it to a rubbish room, any of them, has his peace in that corridor for a month (`DECISIONS.md`, 079).
- Far from home, some places with nothing but strange floors are stranger still: there is no zombie in them, only mannequins, and nearly all of them are awake.
- Marks on the floor of ordinary corridors, drawn by hand, are a hint that strange floors are near: hopscotch up to 49, footprints that end, "СТОЯТЬ ЗДЕСЬ", the letter Ё.
- Floors in ruins: overgrown with grass, creepers and small trees; burnt out; never finished, from flats without doors to bare concrete with bricks and a mixer; and one where survivors lived for a while, with a food store, a sickroom, a garden and graves, each in a flat.
- The stairs go in circles: down from Б or up from Е one comes out on В, Г or Д, by chance. In one try out of five, on any staircase, they lead to the ground floor or the roof instead. From the ground floor and from the roof all stairs work as usual, and one can still climb out of a window on a rope. Somebody wrote about it on the duty roster in police stations and housing offices: right-click it.
- The stairwell goes in circles too: whoever climbs over the railing (hold E facing it) falls past eight floors or more before he hits the ground. How badly he is hurt depends on the floor he jumped from: from Б lightly, from Д or Е he dies.
- Places have walls of their own colour and glazed gates (the police have steel ones). Their name stands outside, in the stair halls, beside the gate that leads there. In the corridors around, painted notices say what there is nearby, the stair hall its wing begins at, and the floor ("ПОЛИКЛИНИКА / ХРУТ 385 В").
- People in places wore their work clothes: patients and nurses, pupils, prisoners.
- Life in the block was ordinary until the apocalypse, a short while ago. So whatever is official there, notices, plates and posters, is short and plain, as in any such building, and knows nothing of stairs that go in circles. Only now and then has somebody written about those on a wall by hand.
- The in-game map (M) shows the home region with the names of its stair halls and places, and every place in the colour the game uses for its kind (`Tools/world_map.py`). The screen where one chooses where to start shows the same map with a legend (`Tools/start_map.py`).
- Halls are steel and concrete: leaf-green paint with a hint of blue, brushed over streaked whitewash; concrete floors, steel gates between corridors and crossings, dark steel railings, pipes, switch cabinets, painted notices.
- Poor wings and floors, crossings where two poor wings meet, and the factory are run down: darker streaks and stains, more damage, grime along the walls. The rest carries much less dirt.
- Only stair halls have names: four letters and a number, such as ХРУШ 374, the one north-west of the factory at home. Letters go up to the south (ХРУЧ, ХРУШ, ХРУЩ, ХРУЭ, ХРФА; Ё, Й, Ъ, Ы, Ь, Ю and Я are left out), numbers to the east, one step for each courtyard.
  - In the hall, and on the booth above it on the roof, the letters stand over the number.
  - At both ends of a corridor, a sign with an arrow says which hall is there, but only the part that changes: "← 374" and "375 →", or "ХРУШ" and "ХРУЩ".
  - A flat's address is the pair of halls around its wing, for example on keys, where only what changes is written twice: "ХРУЩ 375-6, 05Б" or "ХРУЩ-Э 375, 05Б".
  - Names are painted through a stencil. Floors have Cyrillic letters from the ground up: А, Б, В, Г, Д, Е. North and west flats have their number by the door (05Б).
- On the ground floor, the flat in the middle of each side of a wing is a passage out to the courtyard, through steel doors with a window of wired glass, with mailboxes and a side room: a mailroom, a caretaker's post or a pram store. Ground-floor windows have sunburst grilles: a big sun in a lower corner and a few thick rays.
- You start in a flat's hall on any floor but the ground floor, anywhere or beside the factory, in a dormitory, among the better flats or in a run-down wing; chance picks which of them (`HOMES` in `Tools/build_map.py`). The test window jumps to every kind of place (`STARTS` in `Tools/khrusch_block.py`).
- Build: `python Tools/build_map.py --courts 23 --endless` (also `--floors`, `--seed`, `--no-factory`, `--no-places`, `--no-previews`, `--jobs`; `DECISIONS.md`, 041, says which numbers of courtyards work). It writes the map into `ProjectKhrusch/common/media/maps/ProjectKhrusch/`, which git ignores. `--courts 3` builds a block that fits in one cell, for quick tests. The map must stay in `common/`: in 42.23 the game missed a map kept in the `42.0/` version folder when the mod had no `common/` folder.
- Play: `Tools\Stage-Release.ps1` copies the mod to `Zomboid\mods\ProjectKhrusch`. Enable it in Mods and restart the game; Solo then shows Select World, with "Khrusch". `TESTING.md` lists what to look at. A saved world keeps the map it was made with, so start a new one after a rebuild.

## Contents

- `Templates/`: BuildingEd files (`.tbx`, version 3). Open them in TileZed with Tools > Building Editor, then File > Open.
  - `flat_7x6.tbx`: one flat.
    - Rooms: hall 5×2, bathroom 2×2, kitchen 3×4, living room 4×4. On the map the kitchen counts as part of the living room and the bathroom as part of the hall (`part_of` in `kit.py`): they share their lights, and loot goes by the names `khruschroom` and `khruschhall`.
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
| `khrusch_doors_01` | steel doors: four for flats, the gate, the service door, the courtyard door with a window; vanilla's red wooden one, for better flats; the gate with a bar across, and a bar on its far side | `tile_props.py` |
| `khrusch_floors_01`, `khrusch_stairs_01`, `khrusch_railings_01` | concrete floors (tidy and dirty) and steps, painted railings (not in the map now) | `tile_props.py` |
| `khrusch_fixtures_01`, `khrusch_switches_01`, `khrusch_props_01`, `khrusch_clothes_01` | red lamps on walls and steel columns; light switches; foot grates, rag mats, a red runner, mailboxes; protective suits on a clothes rail | `tile_props.py` |
| `khrusch_signs_01` to `_04` | floor letters, flat numbers, arrows, notices; plates beside the doors of places, what is nearby | `tile_signs.py` |
| `khrusch_signs_05` | what is behind a gate, for the stair halls; the first one is blank | `tile_signs.py` |
| `khrusch_names_01` to `_05` | the letters and numbers in the names of wings, enough for 50 × 50 courtyards (`REACH`), for the block that ends | `tile_signs.py` |
| `khrusch_names_06`, `_07` | single letters, digits and arrows for the names of stair halls, big and small, with a blank for each place | `tile_signs.py` |
| `khrusch_posters_01` | the gas mask, the way to the shelter, a plan of the block, the duty roster | `tile_posters.py` |
| `khrusch_steel_01` | cabinets, pipes, vents, conduit, wall bars, a lifebelt | `tile_steel.py` |
| `khrusch_models_01` | what vanilla doesn't have: a drawing board, a typewriter, computer cabinets, a model of the block, a sandbox, a laundry line, a carpet frame, a street lamp, a chess board, a table laid for many, what stands around a swimming pool | `tile_models.py`, `tile_pool.py` |
| `khrusch_floors_02`, `khrusch_ruins_01`, `khrusch_burnt_01` | grass, soil, asphalt, slabs and ash inside a house; bricked-up doorways, holes in walls, soot over windows; vanilla's furniture after a fire | `tile_ruins.py` |
| `khrusch_power_01`, `_02` | the machines of the power plant, drawn from 3D models and cut into squares and floors | `tile_power.py` |
| `khrusch_sewing_01` | a sewing machine on its table, an ironing board, each against all four sides | `tile_sewing.py` |
| `khrusch_bakery_01`, `khrusch_food_01` | machines, bowls, trolleys and ovens for bread, flour on the floor, a plate for light switches; tanks, bottles, cutting tables, smoke chambers, racks with cheese and sausages, a freight lift | `tile_bakery.py`, `tile_food.py` |
| `khrusch_farm_01` | a grain bin, milk cans, a stall for milking, trays of eggs, tables with seedlings, a feed hopper, a hay rack | `tile_farm.py` |
| `khrusch_water_01`, `_02` | water in three colours and the sand of a dry filter, with the walls of their basins, kerbs; big pumps, pipes with valves, consoles, scraper bridges, chlorine, columns, vats | `tile_water.py` |
| `khrusch_radio_01`, `khrusch_printing_01` | benches with radios, televisions, coils, circuit boards and picture tubes, transmitters, an aerial; rotary presses two floors high, paper rolls, type cases, binding presses, stacks of books, joinery, toy cars | `tile_radio.py`, `tile_printing.py` |
| `khrusch_railings_02` | a steel railing with a wire mesh, which nobody can climb | `build_tiles.py` |
| `khrusch_school_01`, `_02` | red drapes for a stage; the screen of a cinema, a barre, children's drawings for west walls | `tile_school.py` |
| `khrusch_growth_01`, `_02` | plaster that grows on floors, with mounds, and on walls | `tile_growth.py` |
| `khrusch_marks_01` | what somebody drew on the floor of a corridor | `tile_marks.py` |
| `khrusch_pool_01` | the tiles of a swimming pool: its bottom, lanes, a drain, the deck and its edges | `tile_pool.py` |
| `khrusch_blind_01` | windows that are only painted on an outer wall | `tile_windows.py` |
| `khrusch_chalk_01` | broken plaster, and the puff before | `tile_chalk.py` |
| `khrusch_frost_01`, `_02` | cracked ice and puddles (52), rime and icicles on walls (53) | `tile_frost.py` |
| `khrusch_steam_01`, `_02` | steam jets (54), blistered and peeling paint and water streaks (55) | `tile_steam.py` |
| `khrusch_dummies_01` | twelve mannequins in everyday clothes, looking north, east, south and west: pictures of vanilla's, taken in the game (`lab/dummies.lua`, `lab/cut_dummies.py`) | `pictures/dummies.png` |

- Outer walls: seams along every floor and between panels, one panel per room (`layout.py` places the vertical seams; rooms over 5 squares get several panels).
- Wear: `VARIANTS` in `kit.py` lists tiles that take turns on the map, picked by place. All variants of a wall or floor share their edges, so any two can stand side by side. Walls with a sign get no peeling paint and no scrawls.
- Dirt: `TIDY` and `DIRTY` in `tile_base.py` set how strong the streaks, stains and grime are. Rooms of the common space come in both kinds (`dirty=` in `kit.py`); `khrusch_block.py` decides where.
- Signs, steelwork, a cinema's screen and plaster on walls are `WallOverlay` tiles: the game makes them part of the wall, and any number can share a square. They only work on north and west walls, the ones we see from inside, and only in a tileset without a depth map; with one, the game hides them behind the wall. The letters are strokes of our own, so the build needs no font.
- Nothing that lies on the wall may share a pixel with a window: they are at the same depth, and the game mixes them in a dotted pattern. So the reveal stops where the frame starts, wall grime has its own pieces (`WIDE_GRIME`), and the grilles are drawn into the window itself.
- Barred windows carry the property of vanilla's jail windows, `makeWindowInvincible`.
- Vanilla's grass and asphalt tell the game that a square is out of doors, so floors of a house use our own.
- `common/media/depthmaps/DEPTH_*.png` and `common/media/tileGeometry.txt` tell the game what stands in front of what; ours are copied from the vanilla tile each one resembles, or, for `khrusch_models_01`, worked out from the model. They must be in `common/` (in 42.23 the game skipped them in `42.0/`), and curtains must be `Translucent`; otherwise curtains hang in front of a bed against the same wall. A tileset without a depth map is drawn like a flat card.

## Scripts

Lua in `ProjectKhrusch/42.0/media/lua/`, in `server/` unless it says otherwise:

- The block that never ends (`DECISIONS.md`, 035, 038, 039, 041, 042 and 063). These do nothing on the map that ends:
  - `shared/ProjectKhrusch_Plan.lua`: which part stands where, what a stair hall is called, how strange a place is.
  - `ProjectKhrusch_Printer.lua`: writes the parts around the player into the save, 8 × 8 squares at a time and at least ten rows ahead, and makes their rooms. What somebody has not reached yet waits for idle moments, up to 18 rows away. If it can't keep up, the player runs against a wall for a moment. In `console.txt`, "the game was faster than the printer" means that a piece came too late. What stands where is also in `Zomboid/mod_storage/projectkhrusch`, one small file for each world, so that the world can go on after a crash (`DECISIONS.md`, 074).
  - `ProjectKhrusch_Names.lua`: paints the names on the blank signs when somebody comes to a place for the first time.
  - `ProjectKhrusch_Herds.lua`: fills the yards of farms with animals, once for each yard, as soon as all of it is loaded. The game would do it itself, but only on squares that are there when the first piece of a yard loads. Behind the loading screen it makes one of each kind, and a zombie that crawls, because the game stands still when it needs the first one.
  - `shared/ProjectKhrusch_Layout.lua` holds the list of parts and a number for the rooms of this map. `build_map.py` writes it, and git ignores it.
- `ProjectKhrusch_IndoorZombies.lua`: how many zombies stand in the block, and where.
  - Left alone, the game waits until a player first sees into a room that isn't explored, and then fills the whole building on his floor and the next one: up to 40 zombies in every corridor, some right in front of him. The building a new character starts in it empties. So this script marks every room as explored before anything loads, and places the zombies itself.
  - Twice a second it looks which chunks have loaded, 50 squares away from the player or more, and fills them; where he could see zombies appear, it waits. A quarter of the flats and half of the service rooms get some (the chunk's own list of "spawned rooms" says which of them are done), and all corridors, stair halls and other rooms over 30 squares. How many wait for each of those is decided when a player or a horde first comes near, and kept in the world's mod data by the 64 × 64 squares they begin in, because hordes take some along and leave others (`ProjectKhruschTrade`).
  - It works for 3 milliseconds in a frame at most and goes on in the next one, zombie by zombie, so that nobody notices when a new part of the block loads.
  - Around a new character it fills everything at once, except his flat and 12 squares around him. Densities are at the top of the file; the sandbox population multiplier applies. It logs a line for a world and one for a new character to `console.txt`.
  - Half of the zombies are women, except in prisons: what inmates and guards wear is for men only.
  - In worlds from before Dec 24, 2026, it doesn't fill flats.
- `ProjectKhrusch_EmergencyLights.lua`: puts a weak red light at each emergency lamp when its square has loaded, a wider one on the factory's columns, and two warm ones on the boiler deck of every power plant. The light isn't on the grid, so it stays on after the power goes out. Lamps that load one after the other light up together, because the game draws the place anew for each new light.
- `ProjectKhrusch_Siren.lua`: the block's alarm. The game's own alarms, which ring in one building, are off. Instead, some sections (a courtyard with the wings north and west of it) have an air-raid siren: the first time somebody walks into one, it howls on the roof for 45 seconds and draws zombies from 100 squares around. The sandbox setting for house alarms decides how many sections have one, 1 in 10 by default. The sound is ours (`scripts/ProjectKhrusch_sounds.txt`, `sound/khrusch_siren.ogg`, made by `Tools/make_siren.py`); vanilla's house alarm stays as it is in other worlds.
- `client/ProjectKhrusch_Stairs.lua`: the stairs that go in circles.
  - All stair halls look alike. So on the first step down from Б, the script moves the player up two to four floors onto a flight like the one he is on, and he walks on down to В, Г or Д. On the last step up from Е it moves him down as many. On Г the stairwell is on his other side, since flights change sides with every floor. A body he drags comes along.
  - Whether they lead out is rolled at every try, with the same chance on every staircase. Sandbox option: the chance (20 percent; with 100, stairs and stairwells are ordinary ones).
  - Each time somebody who falls down a stairwell gets near the ground floor, the script moves him up two to five floors, until he has passed eight to twelve. It lets him fall no faster than 3.5 floors a second, because the game needs 0.2 seconds to light a floor. At the end he hits the ground as fast as straight from the floor he jumped from; the game decides the injuries by that speed.
  - It also opens the duty roster. Zombies aren't moved. Not tried in multiplayer yet.
- `ProjectKhrusch_Hordes.lua`: hordes that walk the block.
  - A horde follows a leader nobody sees: a point that goes along the corridors, up and down the stairs, and makes a noise that only zombies hear. At a shut gate it takes a chance: its followers hit the gate for ten seconds, and then it tries another way, or it calls them from the other side until they have broken it. With each gate that it leaves, it gets likelier to break the next one (`DECISIONS.md`, 066). A gate holds for four or five minutes against eight or nine zombies of the game's own, and about half as long against a horde (`FORCE`).
  - Followers who hit the door of some flat on their way, or who still work on a gate when the horde has gone after a player, let go of it as soon as they are 8 squares behind (`TURN`).
  - When the leader or a follower notices a player, the horde goes after him. When it has lost him, it searches the place for a while and then walks on. It also goes to loud sounds, such as shots.
  - The bigger a horde, the cleverer. With 12 followers or fewer it searches for a lost player for 18 seconds and gives up on a gate after 2 minutes; with 30 it takes 45 seconds and 5 minutes, with 60 or more 90 seconds and 10 minutes. It also sees and hears farther, and more often walks to a player's part of the block. Thinned out, it loses all that again.
  - Near a player the followers are real zombies. The leader waits only until about 20 of them are close, or on a new floor until nobody comes up the stairs any more, so a big horde loses its slow ones. Far from players the horde is only a number that takes zombies from the corridors it passes and leaves some there. At about 30 it loses as many as it finds, so it needs no fixed limit, and the block never gets more zombies.
  - Hordes walk the part of the block within 8 crossings of a player (`RANGE`), and move on with him. One that he has left far behind breaks up, and another sets out nearer.
  - Sandbox options, page Khrusch: how many hordes walk at a time (5), about how big they get (30), and when the first one sets out (after 24 hours).
  - In a `-debug` game, `ProjectKhruschHorde()` in the Lua console logs where they are, and `ProjectKhruschHorde(x, y, z, 15)` brings one to the corridor nearest to a square.
- `ProjectKhrusch_Locks.lua`: locked flats and wings, and the keys to them.
  - The game lets people through any door from inside the same building, locked or not. Only a door whose tile has the property `forceLocked`, like vanilla's prison bars, needs its key from both sides. So our flat doors and gates have it (`WITH_LOCKS` in `tile_props.py`), and this script says which of them are locked when they first load. It must do so for every door with that property, because the game itself has locked some by chance.
  - Half of the flats are locked, and 15 percent of the corridors, at both ends. Which ones follows from the door's number and a number that the world gets when it begins, so both gates agree. Sandbox options: both shares. A change counts for places nobody has been to yet.
  - Every flat and every floor of a wing has a key of its own. "ХРУЩ 375-6, 05Б" opens the flat with 05Б on the wall in the wing between ХРУЩ 375 and 376; "ХРУЩ 375-6, Б (gates)" opens both gates of that corridor. Even numbers are on the side whose wall we don't see.
  - Zombies carry them: whoever dies in a corridor, a flat or a stair hall may have the key to a locked door nearby that nobody has had yet. The fewer zombies the world has, the more of them have one (31 percent with the Apocalypse preset, 60 at most), so it comes to one to three keys in each corridor. In a prison they have the key to its cells, the guards always.
  - The game also puts keys in drawers, on key rings and in pockets. It cuts them for the building and names them after some room in it ("Movie Theatre"), so here they become keys to locked doors nearby too, or just "Key" if none is left.
  - A new character's flat and the gates of his corridor are open, and he has a key marked "(home)", which also tells where he lives.
  - 12 percent of the corridors without a lock have a steel bar across one of their gates (sandbox option).
  - A server starts without the texts of mods, so the script loads them before it writes the first label. Not tried in multiplayer yet.
- `client/ProjectKhrusch_Bars.lua`: bars that lie across a gate on one of its sides. From there it opens and the bar falls off, from the other side it stays shut. The right-click menu lays one across or takes it off.
- `client/ProjectKhrusch_Crowbar.lua`: "Force the lock" in the menu of a locked door, for somebody with a crowbar. It takes some 20 seconds, less for strong people, and one hears it 22 squares away.
- `client/ProjectKhrusch_Edges.lua`: on the map that ends, connects the stair halls on opposite sides of the block.
- `ProjectKhrusch_Creep.lua`: what creeps into corridors where the block gets strange, and goes away again where people live. It puts pictures on walls and floors and takes them off, a piece of 8 × 8 squares at a time, and only where nobody looks. Sandbox options: the share of strange places at the start and at the peak, and the peak day.
- `client/ProjectKhrusch_Yards.lua`: the fog in the yards, what it does to people, and the mannequin that hunts there. Sandbox option: Deadly yards.
- `ProjectKhrusch_Mannequins.lua` and `ProjectKhrusch_Dummies.lua`: what mannequins do, and how the script finds them. They move only while nobody sees them. Most sleep; the others turn to the player, or come closer where it is strange. The stranger a place gets, the more of them wake up. A touch makes him feel bad, worse the stranger the place is, and they shatter into a heap of plaster with their clothes in it. Blunt weapons break them. Single player only so far. Sandbox option: whether a touch in the strangest places kills.
- `ProjectKhrusch_Doubles.lua`: a mannequin that takes somebody away, or kills him, stands there in his clothes afterwards, with his backpack or with all he had, and leads a horde (`DECISIONS.md`, 059). So does one of whoever dies in the block of anything else, in the same world or in the next one that is begun. At most three walk at a time, and none can be hurt while its horde is with it. Broken, it gives everything back.
- `client/ProjectKhrusch_Flicker.lua`: in and beside parts with strange floors, red lamps flicker now and then, and in the stranger ones they go out for some seconds.
- `client/ProjectKhrusch_Fumes.lua`: the fumes of a generator that runs indoors fill the floor of its hall or wing, and not the whole block.
- `client/ProjectKhrusch_Air.lua`: what the player feels where cold or heat has crept in, and the warmth from a power plant.
- Power plants (`DECISIONS.md`, 078):
  - `ProjectKhrusch_Power.lua`: what is broken and what works, the fuel, which parts of the block have power, and the noise. It keeps that in the world's mod data.
  - `client/ProjectKhrusch_Plant.lua`: the right-click menus of the pump, the turbines, the relay room, the boilers and the log, and of the machines elsewhere that have the parts. Where each machine of a plant stands is a list at the top, in the squares of `Tools/khrusch_power.py`.
  - `client/ProjectKhrusch_Board.lua`: the control board, a window with a lamp for every stair hall around.
  - `client/ProjectKhrusch_Hum.lua`: the light of the fire in front of the boilers, and what one hears.
- `ProjectKhrusch_Things.lua`: the things that go out with the rubbish (`DECISIONS.md`, 079).
- `ProjectKhrusch_Lamps.lua`: notes which lamps are on, because the game forgets it with every loading (`DECISIONS.md`, 081).
- `ProjectKhrusch_Nights.lua`: where mannequins stand when a player has slept (`DECISIONS.md`, 082).
- `client/ProjectKhrusch_Curse.lua`: what such a touch can do to the eyes: everything goes dim but for a small circle, which opens again over three minutes. The fog in the yards uses the same circle.
- `client/ProjectKhrusch_TestWindow.lua`: the window "Khrusch: go to...", only with the sandbox option Test window. It jumps to every kind of place, and has boxes and buttons for God mode, invisibility, ordinary stairs, open doors, harmless yards, gear, lamps, zombies, a power cut, a power plant that runs, the four tiers of a touch, a double with its horde, whatever can creep into a corridor, and the time. It also says how strange and how calm the place is.
- `client/ProjectKhrusch_Tell.lua`: a window with a few words: this world is too old, or this map is for one player. And the one for papers, such as the duty roster.
- `ProjectKhrusch_Cells.lua`: unlocks two thirds of the prison's barred doors, and leaves some of them open. The others need the cell key.
- `shared/ProjectKhrusch_Crowds.lua`: what the zombies of a place wore: the map's `objects.lua` lays a zone over every floor of it, and over a few kinds of strange and ruined floors.
- `ProjectKhrusch_Loot.lua`: what flats hold. Halls (`khruschhall`) have coats, shoes and small things by the door; rooms (`khruschroom`) have clothes, linen, books, tapes and dishes. Vanilla's own `hall` is a utility closet full of tools and scrap. Rooms of places have vanilla's names (`daycare`, `pharmacy`, `policelocker`), so vanilla fills them; this adds cloakrooms and greenhouses, and what is in the desks of classrooms, where vanilla's list is empty. Better flats, the stores of civil defense (gas masks, protective clothing, food, rescue tools, riot gear) and those of the survivors (mostly empty tins) have lists of their own. It also hangs suits instead of vanilla's dresses on the clothes rails of civil defense.
  - The game rolls for every item of a container's list, a few times over: 877 rolls for a wardrobe, 1,270 for a rubbish bin, and 3,378 for each bag in it. With 24 containers in every 8 × 8 squares, that was the biggest part of the stutter in new corridors. So when a world of this map starts, the script cuts the long lists of flats and common rooms into parts of about 60 items, after all mods have added theirs. A container draws from one part, once, with the chances as much higher: 38 rolls instead of 237, and the same loot on average.
- `ProjectKhrusch_Weather.lua`: weather isn't stored in the map; the game simulates it while you play. In the Khrusch world only, this pins the fog and the cloud cover, keeps rain and snow at zero and stops each weather period as it starts. The fog is 0.7 of the thickest on the roof, 0.35 on farms, and as thick as can be in the other yards, where it has a colour of its own.

On the map that ends, the block is more than a thousand buildings for the game: each crossing with the wings to its west and north; the factory with all that touches it (`part` in `khrusch_block.py`). Their size and borders matter, and so does the number of rooms on the whole map:

- The game makes all rooms of a building once somebody comes near one of them, and keeps them until it is closed, about 2.6 KB each. With one building in each cell, up to 10,800 rooms, 200 squares of new corridors had 63 to 73 frames of over 50 milliseconds, and with small buildings 26 to 42.
- When it has loaded a chunk of 8 × 8 squares, it asks for the buildings one square to the west and north of it too. If its loading thread is making one of those at that moment, the main thread finds a room without a building, and the world ends in the main menu ("building" is null at `RandomizedBuildingBase.ChunkLoaded`). That happened once in about 40 long jumps, when each wing and each crossing was a building (Dec 24). So buildings may only meet inside a chunk. The west and north sides of a crossing are chunk borders, so the wings there belong to it; `check_map.py` tests the rule.
- The game hides the upper floors only of the building you are in. So when you look out of a window, the wing across the courtyard has all of its floors.
- Each time a row of chunks unloads, every 8 squares on the way, the game writes a list of all rooms of the map, and everything else waits. That is the one cost that grows with the map; the rest depends on what is loaded around the player. Vanilla's whole map has 91,000 rooms. With four rooms in a flat ours had 758,000, and each list took about 95 milliseconds on the test laptop. With two (`part_of`) it has 405,000, and a list takes 45 to 60. Loading the next pieces of the map takes about eight times as long, though (`DECISIONS.md`, 036).

## Tile images for TileZed

- TileZed draws red question marks when it has no tile images. It looks for them in `Tools/Tiles/2x`, next to its own folder.
- Run `python Tools/make_tilesheets.py <Zomboid>/Tools/Tiles --all` to export every B42 tileset from the game's texture packs (about 270 MB). Sheets already there are skipped.

## Tools

- `kit.py`: every tile, room type and furniture piece. Restyle here.
- `khrusch_gen.py`: the templates, flat stories, and `Place`, which moves, mirrors and turns a template.
- `khrusch_factory.py`: the factory module: a courtyard as a hall open to the roof, its four wings with rooms, galleries and offices. Run it to check the module and draw `Previews/factory_*.png`.
- `khrusch_sewing.py`: the sewing factory, in the same outline. `python Tools/draw_place.py sewing out.png` checks and draws it (`Previews/sewing_floor_*.png`). `WORKS` in `khrusch_block.py` lists all kinds of factory.
- `khrusch_food.py`: the food plant, in the same outline (`python Tools/draw_place.py "food complex" out.png`). It takes its bread floors and its wings from `khrusch_bakery.py`, a bakery on six floors that the block doesn't use.
- `khrusch_pool.py`: the swimming pool, in the same outline (`python Tools/draw_place.py pool out.png`).
- `khrusch_water.py`: the water station, in the same outline (`python Tools/draw_place.py "water station" out.png`).
- `khrusch_radio.py`, `khrusch_printing.py`: the radio plant and the printing house, in the same outline (`python Tools/draw_place.py "radio plant" out.png`, `"printing house"`).
- `khrusch_hall.py`: what buildings of that outline share: their wings from a list of rooms, stairs, railings. New ones should use it.
- `tile_pieces.py`: makes a tileset and its furniture from a list of 3D models. New modules with machines should use it.
- `khrusch_block.py`: the block: `Block` plans crossings, wings and their names, services, stories, places and spawn points for the whole map; `build_cell` builds what stands in one cell.
- `khrusch_places.py`: floors and wings that are not flats: which rooms they have, and the ones laid out in their own way (market, gym, assembly hall, cells). `khrusch_rooms.py` furnishes about 130 kinds of room, with the furniture of `kit_places.py`.
- `khrusch_rich.py`: the floor of better flats.
- `khrusch_odd.py`: the floors that are strange or in ruins, one function each (`KINDS`).
- `khrusch_power.py`: the power plant. `test_plant.py` checks its layout.
- `khrusch_farm.py`: a farm in a courtyard. `KINDS` says what each kind has on its four plots. The game turns its tiles into real crops, troughs and hutches when they first load; the animals come from `Ranch` zones in `objects.lua`.
- `draw_place.py`: checks and draws one place or strange floor without building the map (`python Tools/draw_place.py market market.png`).
- `world_map.py`: writes the in-game map and the file with the names on it, `MapLabel.json`. `start_map.py`: the picture for the start screen, and `Previews/map_places.png`.
- `switches.py`: puts a room's light switch on a wall we see, near the door and not behind furniture (tested with the real sprites). `test_switches.py --out DIR` measures all of them in half a minute (`DECISIONS.md`, 075).
- `lotgen.py`: turns a building that covers a cell into the game's map files, as the TIS tools would (tile order, B42 ceilings, rooms, buildings, room objects, chunkdata).
- `build_tiles.py` and `tile_*.py`: our own tiles (see above); with `--reuse-tiles`, `build_map.py` keeps them while nothing they depend on has changed (`tile_cache.py`); `tilepack.py` reads and writes `.tiles` files and builds `.pack` files.
- `lotfile.py`: reads and writes `.lotheader`, `.lotpack` and `chunkdata` (Build 42 formats; round-trips vanilla cells byte for byte).
- `build_map.py`: builds the map cell by cell, several at once, with its `map.info`, spawn files and previews.
- `Stage-Release.ps1`: copies the built mod into `Zomboid\mods`.
- `server/`: the Linux dedicated server in Claude's device shell. With nobody connected it loads no squares, but it does read the headers and run the server Lua, so it can check rooms, buildings, zones and outfits (`check_rooms.py`) and let the hordes walk for hours (`test_hordes.lua`).
- `lab/`: tests in the running game, started from outside it. `KhruschLab.lua` goes into a test copy of the mod; `run.sh` sends it a test: `start.lua` (from the main menu into a new world of the block), `runs.lua` (does it stutter while new corridors load?), `memory.lua`, `keys.lua` (does every key fit?), `loot.lua` (what do containers hold, and what do they cost?), `look.lua` (pictures of places), `dummies.lua` (pictures of mannequins, which `cut_dummies.py` makes tiles of), `edges.lua` (the way across the block's edge), `endless.lua` with `endless_walk.lua` and `endless_chase.lua` (the first try at a block that never ends). `land/` has the tests for the block that never ends as it is now. `KhruschTest.bat` starts the game without Steam. `profile.py` reads what Java's profiler recorded during `runs.lua`, `corridors.py` compares first visits with later ones.
- `make_siren.py`: synthesizes the siren (needs numpy and ffmpeg). Its result is in git.
- `make_pictures.py`: draws the icons of our items and the lamps of the control board. Its results are in git.
- `tbx.py`: the `.tbx` model, writer and reader.
- `layout.py`: BuildingEd's rules for walls, doors, windows, stairs and grime, used by the checks and previews.
- `check.py`: the checks.
  - Doors and windows sit on walls.
  - Furniture doesn't overlap, block doors or stand on holes.
  - Every free square is reachable on foot from the stair hall, up and down the stairs.
- `check_map.py`: the same checks for the whole block as it goes into the map, cell by cell, and that the corridors hordes take lead straight from crossing to crossing, characters start on free squares, and buildings meet where they may. It takes about 45 minutes; `--cells 4,4` checks one cell.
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
- The TIS tools make one building of all rooms that touch, so of the whole block. `lotgen` cuts it between rooms of different parts (`part=`).
- A building that goes on over a cell border is listed in the header of the cell with its north-west corner, with rects that run past that cell to the east and south; its squares in the other cells have room index -1. Vanilla does the same. `build_map.py` moves those rooms once all cells are built (`add_rooms`).
- What limits the size of the block is the list of all rooms that the game keeps writing (see Scripts), long before its memory runs out: 33 × 33 courtyards with four rooms in each flat took 2.1 GB of the 3 GB that it may have, and vanilla's Knox County takes 1.6 (Dec 24, 42.23).
- The in-game map is `worldmap.xml.bin`. The game only looks whether `worldmap.xml` is there; 42.23 can't read that one. Without `spawnSelectImagePyramid.zip`, the start screen draws this map itself and ends in an error box.
- Loading time grows with the number of rooms in a building. One building over all cells is possible, with rects that run on into other cells, as in vanilla; but then a new area took 11 seconds to load instead of 2 (Dec 23, 42.23).
