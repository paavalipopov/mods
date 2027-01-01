# Task: light switches in stair halls, at entrances and on the roof

A job for Codex, on the branch `hall-switches` from `main`. It finishes `TASK_SWITCHES.md` and doesn't need the game. Last changed: January 1, 2027.

Pavel has noticed it three times: in stair halls, at the two entrances on the ground floor and at the door to the roof, the switch is far from the door or at the very edge of a wall. The last report counts 7,641 of 14,400 switches in stair halls farther than two squares from a door, 576 of them at the roof.

## What

Whoever comes into a stair hall finds a switch within two squares of the door that he came through: at each of the four gates, at the passages on the ground floor, and at the door to the roof.

- On a wall that we see (north or west), in the middle of it and not at its edge, and not behind anything.
- All switches of a room work together, so you can add some instead of moving them.
- Names of halls, names of places beside the gates, notices and red lamps hang there too. Nothing may overlap.

## Rules

- **Rooms stay as they are,** with the same names and squares. Otherwise worlds that people play now can't go on.
- Work in `Tools/khrusch_gen.py` and `Tools/switches.py`. In `khrusch_block.py`, touch only entrances and the booths on the roof: Claude works on the flats there.

## Done when

- `test_switches.py` counts at least 95 percent of the doors of stair halls with a switch within two squares, and none hidden.
- `check_map.py` passes for `--courts 7`.
- "Results" below has the numbers before and after, and a picture of one hall with every door.
