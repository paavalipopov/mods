# What is being worked on

Last changed: December 30, 2026. When something here is finished, it moves to `DECISIONS.md` and `README.md`.

## 1. The block that never ends (being built)

- **Goal:** you can walk on in any direction for as long as you like. The game only ever holds what is near you.
- **How:** the map files become a set of parts. One part is a stair hall, the wing to its east, the one to its south and the courtyard between them, 64 × 64 squares. All parts have their doors in the same places, so any part fits next to any other. A script writes copies of them into the save, a few rows of 8 × 8 squares ahead of you, and the game loads them like any other place. `DECISIONS.md`, 035, has the method and its traps.
- **Which part goes where:** by chance, but special places come at fixed rates, like dealt cards (`Plan.lua`).
- **Works in the test game:** a new character starts in a printed copy far away from the map files' original. 2,400 squares in one direction at 7 squares a second, the pace of a sprint: no crash, and every square has the right room. Saving, loading and a new character after death work.

Next steps:

1. Memory: about 25 MB more for every 400 squares.
2. Paint names from single letters and digits (see 3).
3. Teach the other scripts the new land: stairs, locks, hordes, siren, zombies, the in-game map, a new character after death.
4. Build the full set of parts, about 20 × 20, with the factory and the power plants in it.
5. A release. It needs a new world.

The scripts so far are in `Tools/lab/land/`.

## 2. Roofs and upper floors cover the stair hall next door (solved in the endless block)

- **What you see:** you stand in a corridor on the top floor, and the roof still covers the stair hall at its end. On lower floors the hall looks black, even through an open door. A zombie in there is invisible.
- **Where:** at the doors from a stair hall to its east and south wings, on every floor. It has nothing to do with where you start.
- **Why:** the game only hides what is above you in the building you are in. Each stair hall is one building with its west and north wings (`DECISIONS.md`, 014). The east and south wings belong to the next building.
- **Solved:** in the endless block all halls and wings belong to one building. `DECISIONS.md`, 038, says how. The map without the endless block keeps the problem.

## 3. Names for stair halls only (decided, not built)

- Only stair halls have a name: four letters for north to south and a number for west to east, such as ХРФЦ 175. Both go up by one per courtyard.
- A sign in a corridor shows only the part that changes. Going east to west: "← 175" at one end, "176 →" at the other. Going north to south: "ХРФЦ →" and "← ХРФЧ".
- A flat's address is the pair of stair halls around its wing: ХРФЦ 175–176, floor Е, flat 7. Keys use it too.
- The parts have no names in them. The script paints them when it puts a part in place.

## 4. The block gets stranger (proposed)

- The later a part is chosen, and the farther it is from the factory in the middle of the start region, the more likely it is a strange one. What was written into the save stays as it is. So whoever stays at home for months and then sets out finds a stranger block.
- The set needs parts with one strange floor, with several, and with nothing else.
- Proposed numbers: 1 in 40 courtyards at the start near the factory, 5 percentage points more for every month and for every 10 courtyards of distance, up to half of them.
- From outside, strange parts look like ordinary ones, so the in-game map and the signs stay right.

## 5. Mannequins (can be done in parallel)

`IDEAS.md` has the design: one rule, four tiers, what gives a strange place away, and a mannequin in your clothes that leads a horde. The first version is in the mod: they turn, they come closer, they shatter. `TASK_MANNEQUINS.md` has the results and the next steps.

Other jobs for a second developer: `TASK_SEWING_FACTORY.md` (a second kind of factory, no game needed) and `TASK_LAMPS.md` (red lamps that flicker).

## 6. Courtyards (next)

- Most of them are grass with two paths. Most get a playground, laundry, benches, trees and so on, like the strange floor with a courtyard inside. Some stay empty.

## 7. Checks still to run

- `check_map.py` for the whole map, for places that nobody can reach. The 7 × 7 map and the eight cells around the power plants passed.
