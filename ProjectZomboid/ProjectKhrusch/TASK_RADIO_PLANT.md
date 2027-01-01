# Task: a radio plant around a tower

**Done and merged on December 31.** Claude connected it to the block: two near home, the sign РАДИОЗАВОД, outfits, and about 20 zombies in the assembly hall.

A job of its own for a second developer (Codex), on the branch `radio-plant` from `main`. It doesn't need the game: the tools check it and draw it. Last changed: December 31, 2026.

It is complex 3 of `INDUSTRIAL_COURTYARDS.md` (radios, televisions, appliances), with the floor plan that no other building has yet: a tower in the middle of an open hall. When it is done and merged, `TASK_PRINTING_HOUSE.md` is the next one.

## Read first

1. `AGENTS.md`, `DECISIONS.md` 011, 012, 013, 020, 030, 037 and 043, and the answers at the end of `INDUSTRIAL_COURTYARDS.md`.
2. `Tools/khrusch_water.py` and `Tools/tile_water.py`: the newest building of this kind. Do yours the same way.
3. `Tools/khrusch_hall.py`: what all such buildings share. `wing()` draws the four wings from a list of rooms, `cores()` the stairs, `fences()` the railings, `alone()` makes one building to check and to draw. Use it, don't copy it.
4. `Tools/tile_pieces.py`: how a list of 3D models becomes a tileset.

## Files

- **Yours:** `Tools/khrusch_radio.py`, and `Tools/tile_radio.py` for machines of your own (tileset 60, `khrusch_radio_01`).
- **A few lines** in `Tools/draw_place.py` to draw it, and in `Tools/build_tiles.py` for the tiles.
- **Hands off:** everything else in `Tools/`, and all Lua. Write down what you would need there. Claude connects it to the block: signs, loot, zombies, how often it comes.
- Small commits, subjects of five words or fewer. Push the branch, and push early: Claude can look at a first floor plan and pictures of it.

## What

One courtyard of 49 × 49 squares and its four wings of 49 × 15, on 6 floors, with the signature `plant(b, hx, hy, floors, seed, names)` and a `START`, as in `khrusch_water.py`.

~~~text
А: one big floor        Б to Е: a tower in an open hall

#################       #################
#               #       #       =       #
#  assembly     #       #    #######    #      # wall or floor of the tower
#     ####      #       #====#     #====#      = bridge, 3 squares wide
#     ####      #       #    #     #    #
#  dispatch     #       #    #######    #
#               #       #       =       #
#################       #################
~~~

- **А:** a full floor: the last assembly, packing, dispatch. The foot of the tower stands in its middle.
- **The tower** is 17 × 17 squares (columns and rows 16 to 32), has stairs of its own and one trade on each floor, for example Б coils and transformers, В circuit boards, Г tubes and picture tubes, Д televisions on test, Е the control room and the antenna room with windows to all sides.
- **Around it** the hall is open from Б up to the roof. From a bridge one sees the assembly lines on А.
- **Bridges** lead from the wings to the tower, on each floor from other sides: two on a floor, never four. So one sees where one wants to go and has to find the way. Doors of a `lobby` in the near row of a wing are in its third column.
- **The wings** hold what belongs to such a plant: parts stores, a laboratory, repair benches, a showroom with radios and televisions, offices, a canteen, changing rooms. `khrusch_rooms.KINDS` has about 130 kinds of room. Use those first.
- Landmarks: one can tell each floor of the tower from the others by what stands there.
- An ordinary Soviet plant that worked until a short while ago. Nothing strange in it. Strange things come from scripts later.

## What the game wants

- It hides all floors above the player. From a bridge he sees the hall below, from the hall he never sees a bridge.
- Stairs climb to the north or to the west only.
- We only see walls to the north and to the west. What hangs on a wall or has a front must be visible from the south-east. Nothing stands with its back to us for no reason.
- Light switches beside doors, on walls we see (`switches.place_in`), and never behind furniture.
- `kit.COLUMN_LAMP` along the ways, about 11 squares apart, and lamps on the walls between the windows.
- Few words: no texts on the walls. Propose six short ones at the most here, for Pavel.
- Room names that `Distributions.lua` knows give loot (`electronicsstorage`, `electronicstore`, `factorystorage`, `metalfabrication`, `laboratory`, ...). List the ones you use. Where vanilla has nothing that fits, propose a name of our own (`khrusch...`) and what it should hold.

## Done when

- `python Tools/draw_place.py "radio plant" out.png` says "0 problems", the same seed gives the same building, and two more seeds pass too.
- A picture of every floor is in `Previews/`.
- Below, under "Results": floors and landmarks, rooms and loot, proposed words, what you checked, what is open.

## Results

Built against main 01fb863. The [bridge cutaway](Previews/radio_bridge.png) shows how assembly remains visible below the tower. Floor links show one level at a time.

| Floor | Work | Approaches |
|---|---|---|
| [А](Previews/radio_floor_1.png) | Assembly belts, receiver benches, packing and dispatch | Four doors |
| [Б](Previews/radio_floor_2.png) | Copper coil winders | North and west |
| [В](Previews/radio_floor_3.png) | Circuit boards and soldering lamps | West and east |
| [Г](Previews/radio_floor_4.png) | Picture tubes | North and south |
| [Д](Previews/radio_floor_5.png) | TV testing | West and south |
| [Е](Previews/radio_floor_6.png) | Transmitter racks, tape cabinets and a separate [aerial room](Previews/radio_antenna.png) | North and east |

The internal stair rises in the southwest part of the 17 × 17 tower. Each upper floor has two three-square bridges. Use `khrusch_radio.plant` and `START = (23, 13, 0)`. Tileset 60 is `khrusch_radio_01`.

**Loot and rooms.** Vanilla names include electronicsstorage, electronicstore, metalfabrication, laboratory, factorystorage, storage, office, officestorage, bathroom, breakroom, cafeteria, cafeteriakitchen, changeroom, grocerystorage, hall, janitor and lobby. Existing Lua covers khruschradio and khruschworkclothes. Empty space, hallway and stairwell need no new loot. Custom equipment is static scenery. No new loot keys required.

**Suggested signs.** Радиозавод, Сборка, Намотка, Монтаж, Испытания, Аппаратная. No lettering on the models.

**Verification.** Built the texture pack and ran `python Tools/draw_place.py "radio plant" out.png` from the project root or equivalent from Tools. The default six-floor render and tile conversion each reported zero problems. Seeds `khrusch`, `north` and `south` passed building, route and furniture checks. Repeating the default seed produced identical building XML. The camera-side visibility check found no switch over its obstruction limit. The new central switches have free standing space. The shared wing generator sometimes places a visible switch over low furniture or several squares from a door. Verify reach from the adjacent square in game.

**Integration still open.** Claude handles the block registry, signs, spawn weights, loot and zombie integration. No installed game files, Lua or shared room generators changed. No live playtest.
