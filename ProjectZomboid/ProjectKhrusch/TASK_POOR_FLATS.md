# Task: poor and abandoned flats that tell something

A job for Codex, on the branch `poor-flats` from `main`. It follows on `TASK_FLATS.md`, whose sixteen flats are on the map now, and it doesn't need the game. Last changed: January 1, 2027.

Of 100 flats, 27 are poor and 8 are abandoned. All poor ones look alike (mattresses, boxes), and so do all abandoned ones (junk, grime). This job gives them eight faces.

## What

`HARD = {name: (how often, "poor" or "abandoned", function(p, rng))}` in `Tools/khrusch_lives.py`, next to `LIVES`: five poor and three abandoned kinds.

- **Poor,** for example: a night watchman who slept here by day, a family that sold its furniture piece by piece, somebody who repaired shoes at the window, a room heated with one stove, a student with a door for a desk.
- **Abandoned,** for example: left in the middle of a meal, searched by somebody, the flat below leaked through.

These are only examples. Take the ones that one recognises from the door, in two seconds.

## Rules

- One idea for each flat, and one thing that carries it. Poor flats have less in them than ordinary ones: 8 to 12 pieces.
- **Rooms, walls, doors, windows, bathroom and kitchen fittings stay as they are.** Otherwise worlds that people play now can't go on.
- The square (2, 4) in the hall stays free, and so does the way to every room.
- Nothing strange, no violence, no readable text.
- Walls and floors are dirty there (`dirty=True` in `kit.flat_rooms`). Draw them like that.
- New furniture only if it has to be, in `tile_lives.py` (tileset 63, after the tiles that are there).
- **Hands off** `khrusch_block.py`: Claude decides how often each kind comes and connects them.

## Done when

- `python Tools/draw_place.py flats out.png` shows them too and says "0 problems" in all positions, for three seeds.
- `Previews/poor_flats.png` shows all eight.
- "Results" below says what each kind is, how one recognises it, and which containers it has.
