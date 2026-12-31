# What is being worked on

Last changed: December 31, 2026. When something here is finished, it moves to `DECISIONS.md` and `README.md`.

## 1. Version 0.5 (goes out on the morning of December 31)

New in it: a style pass over every kind of place (counters across from the door, desks one can sit at, screens and curtains, fuller halls, at most two words in a corridor); loot in the containers that were always empty (053); a swimming pool (043), three of them around home; three new strange floors: rats (050), plaster that grows (051), a table laid for forty; marks on the floor that hint at strange floors (052); red lamps that flicker near strange floors (056); no more freeze when a farm comes near (055). It needs a new world.

## 2. Next, in this order

1. **Pavel's stutter** of one to one and a half seconds: most likely the first animals of a farm (055), which are read behind the loading screen now. Ask whether it is gone.
2. **Mannequins:** the tier where one in your clothes leads a horde (below).
3. **A bakery** (`TASK_BAKERY.md`, for a second developer).
4. **Hot and cold floors** as another effect of strangeness.
5. **Zones** for clothes stay on the game's list when a cell is forgotten. Harmless so far, but the list grows.

## 3. Mannequins (can be done in parallel)

`IDEAS.md` has the design. They turn, come closer and shatter, and a touch has three tiers. The biggest step left: when a mannequin kills you, one in your clothes leads a horde, at most three of them at a time (`TASK_MANNEQUINS.md`).

Another job for a second developer: `TASK_BAKERY.md` (a third kind of factory, doesn't need the game).

## 4. The map without the endless block

`build_map.py` without `--endless` still makes a finite block. It keeps three problems that the endless one doesn't have: roofs that cover the stair hall next door (038), names for wings (028), and edges (009).
