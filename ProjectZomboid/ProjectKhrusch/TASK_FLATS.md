# Task: flats that somebody lived in

A job of its own for a second developer (Codex), on the branch `flats` from `main`. It doesn't need the game: the tools check it and draw it. Last changed: December 31, 2026.

Most of the block is flats, about 72,000 near home, and a player sees more of them than of anything else. But there are only four ordinary kinds: normal, poor, empty and abandoned. A normal one gets a wardrobe, a sofa, a bed and a television by chance, so nobody can tell who lived there. This job gives the flats people.

## Read first

1. `AGENTS.md`, `DECISIONS.md` 002, 012, 020, 029, 030, 037 and 053.
2. `Tools/khrusch_gen.py`: `flat()` with its floor plan, `living_room()`, `kitchen()`, `hall()`, `poor_flat()`.
3. `Tools/khrusch_rich.py`: better flats, which shouldn't look the same.
4. `Tools/tile_pieces.py`, if you draw furniture of your own.

## Files

- **Yours:** `Tools/khrusch_lives.py`, and `Tools/tile_lives.py` for furniture of your own (tileset 63, `khrusch_lives_01`).
- **A few lines** in `Tools/khrusch_gen.py` (`flat()` calls your module), in `Tools/draw_place.py` (`"flats"` draws all kinds side by side, each with its name under it) and in `Tools/build_tiles.py`.
- **Hands off:** everything else. Claude decides how often each kind comes and connects the loot.
- Small commits, subjects of five words or fewer. Push early: Claude and Pavel can look at the first pictures.

## What

`LIVES = {name: (how often, function(p, rng))}`: sixteen kinds of flat on the same plan of 7 × 6 squares. Walls, doors, windows, the bathroom and the row of kitchen fittings stay as they are. Each function furnishes the living room, the kitchen and the hall.

Two sorts, about half each:

- **Who lived there.** For example a radio amateur, a seamstress who worked at home, somebody with far too many books, a family with small children, six people in one room, a music teacher, an angler, somebody who was ill for a long time, somebody with plants on every surface, a collector of old newspapers.
- **What happened there last.** For example packed suitcases by the door, a table laid for a birthday, all furniture pushed against the door, a mirror covered with a cloth, a room that was just being painted, tins and water for months, a bed in the kitchen and the living room locked.

These are only examples. Choose the sixteen that one recognises best from the door, in two seconds.

## What matters

- **One idea for each flat**, and one thing that carries it. Not more furniture than now (a normal flat has 15 to 20 pieces).
- `rng` varies details, so two flats of a kind aren't the same.
- Nothing strange and no violence: these are ordinary people. Strange things come from scripts.
- No readable text. Pictures, pages and labels are only marks.
- The square (2, 4) in the hall stays free, because characters start there, and so does the way to every room.
- We only see walls to the north and to the west, so a flat on the south side of a corridor is mirrored. Check each kind in all four positions (north and south side, wing along x and along y).
- No container may stay empty by mistake (053). List the kinds of container that you use and what should be in them, if it isn't what any flat has.

## Done when

- `python Tools/draw_place.py flats out.png` says "0 problems" for all sixteen in all four positions, and three seeds pass.
- `Previews/flats.png` shows them all.
- Below, under "Results": what each kind is and by what one recognises it, containers, own furniture, what is open.
