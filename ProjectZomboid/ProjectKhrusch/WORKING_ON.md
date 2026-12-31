# What is being worked on

Last changed: December 30, 2026. When something here is finished, it moves to `DECISIONS.md` and `README.md`.

## 1. Version 0.4 (goes out on December 30)

New in it: gates of plain steel, some with a bar that opens from one side (044); a crowbar forces locks; fewer and simpler words, names in the middle of two squares, places named only outside (045); three factories, sewing factories and power plants around home, and more farms; two new strange floors (048) and painted windows (046); mannequins that shatter into plaster, three tiers of what their touch does, and a curse on the eyes (047); toilet stalls, a fuller school; a test window (049). It needs a new world.

## 2. Next, in this order

1. **Style pass:** look at every kind of place in pictures, the way Pavel looked at the school: big empty rooms, furniture that blocks other furniture, things without privacy, too many words.
2. **Loot:** find every container that is always empty because the game's own list for such a room has nothing in it. The desks of classrooms were like that.
3. **Speed:** a long walk with version 0.4, looking for single frames that take longer than 0.2 s. Pavel had a stutter of one to one and a half seconds in 0.3; the log lines of 035 may have been the cause.
4. **Rats:** a strange floor full of them.
5. **Plaster growth:** see `IDEAS.md`.
6. **More whole-block buildings:** a swimming pool (Claude), a bakery (`TASK_BAKERY.md`, for a second developer).
7. **Zones** for clothes stay on the game's list when a cell is forgotten. Harmless so far, but the list grows.

## 3. Mannequins (can be done in parallel)

`IDEAS.md` has the design. They turn, come closer and shatter, and a touch has three tiers. The biggest step left: when a mannequin kills you, one in your clothes leads a horde, at most three of them at a time (`TASK_MANNEQUINS.md`).

Other jobs for a second developer: `TASK_BAKERY.md` (a third kind of factory, doesn't need the game) and `TASK_LAMPS.md` (red lamps that flicker).

## 4. The map without the endless block

`build_map.py` without `--endless` still makes a finite block. It keeps three problems that the endless one doesn't have: roofs that cover the stair hall next door (038), names for wings (028), and edges (009).
