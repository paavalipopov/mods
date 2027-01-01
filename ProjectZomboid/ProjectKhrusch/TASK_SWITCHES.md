# Task: light switches where one looks for them

**Done and merged on January 1.** The results are in `DECISIONS.md`, 075, and `Previews/switches.png` shows a floor before and after.

A small job for a second developer (Codex), on the branch `switches` from `main`. It doesn't need the game. Last changed: December 31, 2026.

Codex noticed in the radio plant that a switch sometimes hangs over low furniture, or several squares from the door. Pavel has found the same while playing: in a storage room, at the entrance to the roof, at the two entrances on А. In the dark one has to find a switch quickly.

## Files

- **Yours:** `Tools/switches.py`, and a new `Tools/test_switches.py`.
- **Small changes**, if it can't be solved there: the order in which a room is furnished (`Tools/khrusch_rooms.py`, `Tools/khrusch_places.py`), so that one square of wall beside the door stays free.
- **Hands off:** everything else, and the signature of `place()` and `place_in()`.

## What

1. **Measure first.** Build the plan of the whole block (`khrusch_block.standard(23, seed="khrusch", endless=True)`, cell by cell with `build_cell`) and list every room with its switch: how many squares from the nearest door, on which side of it, over furniture or not, how much of it is covered, at the very end of a wall or not. Write down the numbers, and which kinds of room are the worst.
2. **Then improve it.** A switch belongs beside the door, on the side where it opens, one or two squares away, on a wall we see (north or west), not at the very end of that wall, with nothing in front of it.
3. Where the wall with the door can't be seen, take the nearest wall that can.
4. **Measure again** with the same script.

## Done when

- At least 95 percent of all switches are within two squares of a door, none hangs over furniture, and none is covered by more than a quarter. If that can't be reached for some kind of room, say why.
- `check.check` finds nothing in the whole block, and the same seed still gives the same block.
- Below, under "Results": the two tables, before and after, and pictures of five bad places before and after.
