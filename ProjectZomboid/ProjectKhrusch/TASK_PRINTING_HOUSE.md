# Task: a printing house

**Done and merged on December 31.** Claude connected it to the block: two near home, the sign ТИПОГРАФИЯ, outfits, about 20 zombies on each floor of the workshops, and nine mannequins on the places that were kept free.

A job of its own for a second developer (Codex), on the branch `printing-house` from `main`. Begin when `TASK_RADIO_PLANT.md` is merged. Last changed: December 31, 2026.

It is complex 2 of `INDUSTRIAL_COURTYARDS.md` (paper, print, furniture, toys), with a floor plan that isn't symmetric: a tall press hall on one side, workshops stacked on the other.

Everything in `TASK_RADIO_PLANT.md` holds here too: what to read, whose files are whose, what the game wants, and when it is done. What differs:

- **Files:** `Tools/khrusch_printing.py`, `Tools/tile_printing.py` (tileset 61, `khrusch_printing_01`), `"printing house"` in `Tools/draw_place.py`.
- **The press hall** has columns 0 to 23 of the middle and is open from А up to the roof. Rotary presses two floors high stand in it, rolls of paper in front of them, and above it runs a crane (`tile_power.py` has one). One bridge crosses it on Г, another one on Е, at another place.
- **The workshops** have columns 24 to 48, a full floor on each level, with windows to the presses. From Е down to А: paper stores, typesetting with cases of type, binding, woodwork and upholstery, toys and mannequins for shop windows, a showroom with a furnished flat, and dispatch.
- **The furnished flat** in the showroom looks like an ordinary one from the block, but stands in the middle of a hall and has only two walls. That is the landmark of its floor.
- **Mannequins:** leave the places for them free and list the squares. Claude puts them in, because scripts move them.
- Newspapers, posters and book covers in pictures: no readable text, and nothing from real papers.

## Results

The press hall takes columns 0–23. The workshops take 24–48. The [press close-up](Previews/printing_presses.png) shows both levels. The upper rollers occupy a 4 × 2 steel deck inside each machine. The low reel needs no deck above it. The hall remains open around the presses.

| Floor | Landmark |
|---|---|
| [А](Previews/printing_floor_1.png) | Eight rotary presses, paper rolls, dispatch and the [two-wall apartment](Previews/printing_flat.png) |
| [Б](Previews/printing_floor_2.png) | Upper rollers, toy car benches and a reserved display area |
| [В](Previews/printing_floor_3.png) | Saws and joinery to the west of the workshop aisle, upholstery to the east |
| [Г](Previews/printing_floor_4.png) | Binding presses, book stacks and a bridge centred on row 9 |
| [Д](Previews/printing_floor_5.png) | Type cases, records desks and the [overhead crane](Previews/printing_crane.png) |
| [Е](Previews/printing_floor_6.png) | Paper rolls and a bridge centred on row 37 |

Use `khrusch_printing.house` and `START = (20, 23, 0)`. Tileset 61 is `khrusch_printing_01`. For Claude, `MANNEQUINS` reserves the nine combinations of x = 28, 31, 34 and y = 32, 36, 40 on Б (z = 1), relative to the courtyard origin. Add hx and hy once. All nine squares were checked for furniture. No mannequin scripts were changed.

**Loot and rooms.** Vanilla names include bookstore, carpentryworkshop, furniturestore, toystore, tailoringworkshop, toolstore, electronicsstorage, metalfabrication, factorystorage, storage, office, officestorage, bathroom, breakroom, cafeteria, cafeteriakitchen, changeroom, grocerystorage, hall, janitor and lobby. Existing Lua covers khruschworkclothes. Empty space, hallway and stairwell need no new loot. If typesetting needs specialist stock, consider khruschtypesetting for paper, ink and metal type. Currently it uses officestorage.

**Suggested signs.** Типография, Печать, Набор, Переплёт, Столярная, Экспедиция. The models use no printed text.

**Verification.** Built the texture pack and ran `python Tools/draw_place.py "printing house" out.png` from the project root or equivalent from Tools. The default six-floor render and tile conversion each reported zero problems. Seeds `khrusch`, `north` and `south` passed building, route and furniture checks. Repeating the default seed produced identical building XML. The camera-side visibility check found no switch over its obstruction limit. The new central switches have free standing space. The shared wing generator sometimes places a visible switch over low furniture or several squares from a door. Verify reach from the adjacent square in game.

**Integration still open.** Claude handles the block registry, signs, spawn weights, loot and zombie integration. No installed game files, Lua or shared room generators changed. No live playtest.

**Merge order.** This branch includes radio-plant at 192ea8d. Merge radio-plant first and compare printing-house against it. Both custom sets packed together with IDs 60 and 61. The full standalone renders were made before combining the registrations. A second printing-house run with both registrations passed.
