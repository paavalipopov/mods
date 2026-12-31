# Task: a bakery

**Done.** Pavel and the second developer made a food plant out of it (`Tools/khrusch_food.py`), and Claude connected that to the block on December 31. The bakery itself isn't on the map, but the plant takes its wings and its bread floors from it.

A job of its own for a second developer, on the branch `bakery` from `main`. It doesn't need the game: the tools check it and draw it. Last changed: December 30, 2026.

The endless block has two kinds of factory: the one with machines, and the sewing factory, which was the first job of this kind. The third is a bread factory (ХЛЕБОЗАВОД).

## Read first

1. `AGENTS.md`, and `DECISIONS.md` 011, 012, 013, 020, 030, 037 and 043.
2. `TASK_SEWING_FACTORY.md`: the same kind of job, with its results and with what was changed afterwards.
3. `Tools/khrusch_sewing.py` and `Tools/tile_sewing.py`: do yours the same way.

## Files

- **Yours:** `Tools/khrusch_bakery.py`, and `Tools/tile_bakery.py` for tiles of your own (tileset 41, `khrusch_bakery_01`). Furniture that only you need is defined there.
- **A few lines** in `Tools/draw_place.py` to draw it, and in `Tools/build_tiles.py` for the tiles.
- **Hands off:** everything else in `Tools/`, and all Lua. Write down what you would need there.
- Small commits, subjects of five words or fewer. Push the branch; Claude reviews it, connects it to the block and tests it in the game.

## What

One courtyard of 49 × 49 squares and its four wings of 49 × 15, all of it factory, on 6 floors. The function has the signature of `khrusch_sewing.factory`.

In the sewing factory all floors are alike. Here every floor is different, because the bread goes down through the building, as in the old Moscow bakeries where flour came in at the top and loaves left at the bottom:

| Floor | What happens there |
| --- | --- |
| Е (6) | flour: sacks on pallets, sieves, big hoppers |
| Д (5) | dough: rows of mixers with round steel bowls on wheels |
| Г (4) | the dough rests: bowls in rows, warm and empty of people |
| В (3) | cutting and shaping: tables, dividers, conveyors, cabinets on wheels |
| Б (2) | ovens: a few very long tunnel ovens side by side, with belts in and out |
| А (1) | bread: racks with trays, packing, dispatch with gates to the yard |

- Chutes and pipes go from floor to floor at the same squares, so one can follow the way of the flour from above. If it works with the checks, leave one hole with railings in the middle of floors 2 to 6 to look down through (`khrusch_factory.py` and the stair halls have railings).
- Around the hall, in the wings: a laboratory, changing rooms, showers, a canteen, first aid, offices, stores for yeast, salt and sugar, a workshop.
- An ordinary Soviet factory that worked until a short while ago. White tiles in the lower part of the walls, steel, concrete floors, flour dust in place of dirt. Nothing supernatural.
- Room names that `media/lua/server/Items/Distributions.lua` knows, so the game finds loot for them (flour, bread, yeast, tools). List the ones you use.

## What we learned from the sewing factory

- Doors to the four stair halls on **every** floor, and a corridor in each wing that leads straight through. Hordes need it, and nobody should run into a dead end.
- The middle of the hall was pitch black. Put `kit.COLUMN_LAMP` along the aisles and where they cross, about 11 squares apart.
- Two or three landmarks on each floor, so one knows where one is without reading a sign.
- **Few words on the walls.** Pavel wants fewer labels, and simple ones that workers would use themselves, not the language of regulations. Propose six at the most, here, before they become tiles.

## Rules

- The same seed always gives the same factory.
- `check.check` and `check.halves` find nothing.
- Light switches beside doors, where one sees them (`switches.py`).
- About as much furniture as in the sewing factory, not more: it runs at 27 ms a frame on the test laptop.

## Done when

`python Tools/draw_place.py bakery out.png` says "0 problems", and a picture of every floor is in `Previews/`.

## Results

### Floors and landmarks

Follow the four chutes around the 3 × 3 opening. Steel rails enclose it on the five upper floors.
All four corridors connect to the crossings on every floor. Red lamps mark the aisle junctions.

| Floor | What to look for | Preview |
| --- | --- | --- |
| Е · 6 | Flour sacks with red bands, screens and high hoppers | [Flour](Previews/bakery_floor_6.png) |
| Д · 5 | Mixers, spare bowls on wheels and flour tracks | [Mixing](Previews/bakery_floor_5.png) |
| Г · 4 | Resting batches, cloth covers and gaps where bowls have left the line | [Resting](Previews/bakery_floor_4.png) |
| В · 3 | Dividers, shaping benches with dough and rolling pins, proofing cabinets | [Shaping](Previews/bakery_floor_3.png) |
| Б · 2 | Four tunnel ovens with flues, feed belts and fire carts | [Ovens](Previews/bakery_floor_2.png) |
| А · 1 | Loaded and empty bread trolleys, wrapping benches and two dispatch gates | [Packing](Previews/bakery_floor_1.png) |

### Rooms and loot

I checked the room and container names against Build 42.23.0. Loot is random. The custom machines,
sacks, tea sets and bread trays are scenery. The game fills the vanilla containers.

| Room names | Furniture and purpose |
| --- | --- |
| `bakerykitchen` | Steel counters and shelves for baking supplies. The baking and storage lists include flour, sugar and yeast. The yeast room has refrigeration. |
| `bakery` | Four glass cases in dispatch use `displaycasebakery`, which can roll bread or other baked goods. Scales and pallets flank the route to the yard. |
| `laboratory`, `medical` | Sample benches, microscopes, a sink and batch records in the lab. Separate first aid rooms have treatment couches and medical storage. |
| `carpentryworkshop`, `toolstore`, `janitor` | Maintenance benches, tool cabinets, spares and cleaning supplies. |
| `changeroom`, `bathroom`, `laundry` | Lockers, benches, showers, toilets and workwear laundry. |
| `cafeteria`, `cafeteriakitchen`, `breakroom` | Tables, kitchen equipment and staff areas with tea, seating and water. |
| `office`, `officestorage` | Desks, telephones, typewriters, filing cabinets and an archive. |
| `hall`, `empty`, `stairwell` | Through routes and openings. No loot depends on the stairwell name. |

### Switches

If the door wall faces away, the door sits beside a visible return wall. Furniture placement reserves
the approach. A dark plate frames the original light switch. The plate has no interaction of its own.

### Proposed words

ХЛЕБОЗАВОД · МУКА · ЗАМЕС · РАЗДЕЛКА · ПЕЧИ · ЭКСПЕДИЦИЯ

### Checks and handoff

Base `fc891b0`, seed `khrusch`, six floors. Set `KHRUSCH_MEDIA` to the matching B42 media folder.
Run `python Tools/build_tiles.py`, then `python Tools/draw_place.py bakery out.png`.
Use `--levels 5` for just the flour floor. The bakery uses tileset 41, `khrusch_bakery_01`.

- The six-floor preview reached 32,681 squares with zero layout or furniture-piece errors.
  The 3 × 3 block reached 155,716 squares with zero layout, spawn, partition or horde-route errors.
- The same seed produced identical building XML. Two more seeds passed the layout check.
- All 234 bakery switches faced north or west. No switch square had solid furniture.
  The cover test measured zero obstruction. The nearest door was one or two grid steps away.
- Excluding the four crossings, the bakery had 4,723 furniture placements versus 5,033 in the
  sewing factory. Every floor also used fewer furniture tiles than its sewing counterpart.

**Open for integration.** Register `khrusch_bakery.factory` in `WORKS` and choose its district share.
Provide the `to bakery` direction sign before enabling it. I used the existing factory arrow in
memory for the 3 × 3 test. No map registry, sign file or Lua changes are included.

In the game, check that the plates sit behind the switches and that a player can operate them.
Check light coverage with the power off, loot, the view down the opening, oven depth and frame time.
The chutes show the production route. They do not transport items.
