# Task: a sewing factory

A job of its own for a second developer, on the branch `sewing-factory`. It doesn't need the game: the tools check it and draw it. Last changed: December 30, 2026.

**Done and merged on December 30.** Claude connected it to the block and changed three things:

- Doors to the stair halls on all six floors, not only on two. Each floor has a corridor that leads straight through, so nobody runs into a dead end, and hordes can pass.
- Three mannequins in each sample room.
- Outfits and fewer zombies: about 24 in each hall, mostly women.

The texts for the walls still wait for Pavel's review. Only the name ШВЕЙНАЯ ФАБРИКА is in use, on maps and on notices in corridors nearby.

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

The six floors use the same two stair cores and 16 crossing doors as the original
factory. Each hall has 192 sewing machines, eight long cutting tables made from
steel benches, 24 ironing boards and two clear cross aisles. The inner sides of
the wings hold workbenches, racks and shelves. The outer rooms vary by floor.

| Floors | Main use | Preview |
| --- | --- | --- |
| 1 | Receiving, dispatch, samples and canteen | [Ground](Previews/sewing_floor_1.png) |
| 2, 3, 5, 6 | Production, pattern making and storage | [Production](Previews/sewing_floor_2.png) |
| 4 | Administration, archive, samples and canteen | [Offices](Previews/sewing_floor_4.png) |

### Loot

The following room names occur in Build 42.23.0 `Distributions.lua`.

| Space | Room name |
| --- | --- |
| Sewing, cutting and pressing | `tailoringworkshop` |
| Fabric store and sample room | `tailoringstore` |
| Finished goods and dispatch | `clothingstore` |
| Patterns, offices and archive | `office`, `officestorage` |
| Changing rooms and showers | `changeroom`, `bathroom` |
| Meals and breaks | `cafeteria`, `cafeteriakitchen`, `breakroom` |
| First aid and corridors | `medical`, `hall` |

Metal lockers beside the sewing lines match the `TailoringTools` tile filter.
The stores use `metal_shelves` and `clothingrack` containers. The existing open
stair wells keep their non-loot name `stairwell`. The preview includes the
standard crossings, which have their own rooms.

### Proposed wall signs for Pavel

- ШВЕЙНАЯ ФАБРИКА
- ШВЕЙНЫЙ ЦЕХ · РАСКРОЙНЫЙ УЧАСТОК · ГЛАДИЛЬНЫЙ УЧАСТОК
- СКЛАД ТКАНЕЙ · ЛЕКАЛЬНАЯ · СКЛАД ГОТОВОЙ ПРОДУКЦИИ · ЭКСПЕДИЦИЯ
- ЗАЛ ОБРАЗЦОВ · РАЗДЕВАЛКА · СТОЛОВАЯ · МЕДПУНКТ · ДИРЕКЦИЯ
- ПРОХОД НЕ ЗАГРОМОЖДАТЬ · УХОДЯ, ВЫКЛЮЧИ УТЮГ

### Verification and integration

Based on `f3a6d26`. Set `KHRUSCH_MEDIA` to the Build 42 media directory.
Build the tiles before drawing so the checker can read the new solid objects.

```
python Tools/build_tiles.py
python Tools/draw_place.py sewing out.png
```

The six-floor preview reported 0 problems. The checker reached 32,692 squares
in the default fixture. The furniture check found no incomplete pieces. All
172 factory switches passed the visibility threshold. Repeated builds with the
same seed produced identical building XML. Two other seeds and named wings
also passed the layout check.

**Open.** Connect `khrusch_sewing.factory` to the block generator in place of
`khrusch_factory.factory` for selected courtyards. Keep tileset 40 reserved for
`khrusch_sewing_01` and rebuild the pack and depth maps. The signs await review.
Verify loot and sprite depth in the game after integration.
