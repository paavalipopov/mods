# Task: a bakery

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

Write here which rooms you used, what you checked, which words you propose, and what is open.
