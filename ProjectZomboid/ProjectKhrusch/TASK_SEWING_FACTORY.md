# Task: a sewing factory

A job of its own for a second developer, on the branch `sewing-factory`. It doesn't need the game: the tools check it and draw it. Last changed: December 30, 2026.

The endless block will have several factories. So far they are all the same one. Pavel wants others: a sewing factory (ШВЕЙНАЯ ФАБРИКА), later a bakery.

## Read first

1. `AGENTS.md`, and `DECISIONS.md` 011, 012, 013, 020, 030 and 037.
2. `Tools/khrusch_factory.py`: the factory that exists. Yours has the same outline.
3. `Tools/draw_place.py` and `Tools/check.py`.

## Files

- **Yours:** `Tools/khrusch_sewing.py`, and `Tools/tile_sewing.py` if you draw tiles of your own. Furniture that only you need is defined there, with `kit._f` or `kit_places._item`.
- **A few lines** in `Tools/draw_place.py` to draw it, and in `Tools/build_tiles.py` if there are new tiles (tileset numbers from 40 on).
- **Hands off:** everything else in `Tools/`, and all Lua. Claude is changing those files. Write down what you would need there.
- Small commits, subjects of five words or fewer. Push the branch; Claude reviews it and puts it into the map.

## What

- One courtyard of 49 × 49 squares and its four wings of 49 × 15, all of it factory, on 6 floors. The function has the signature of `khrusch_factory.factory(b, hx, hy, floors, seed, names)`, and the doors to the four stair halls are in the same places.
- Not another hall that is open to the roof. Here floors lie on top of each other: sewing halls with rows and rows of machines, cutting tables, ironing. What makes it uneasy is that there are so many, all alike.
- Around them: fabric store, patterns, finished goods, a small showroom, changing rooms, canteen, first aid, offices.
- An ordinary Soviet factory that worked until a short while ago. Steel, concrete, oil paint, some dirt. Nothing supernatural.
- Room names that `media/lua/server/Items/Distributions.lua` knows, so the game finds loot for them (clothing, thread, needles, fabric). List the ones you use.
- Words on walls: short, plain, official Russian. List them here for Pavel to review before they become tiles.

## Rules

- The same seed always gives the same factory.
- `check.check` finds nothing: every free square can be reached, nothing blocks a door, nothing overlaps. `check.halves` finds nothing either: pieces that vanilla draws on several squares are complete.
- Light switches beside doors, where one sees them (`switches.py`).

## Done when

`python Tools/draw_place.py sewing out.png` says "0 problems", and a picture of each kind of floor is in `Previews/`.

## Results

Write here what you built, the room names, the words, and what is open.
