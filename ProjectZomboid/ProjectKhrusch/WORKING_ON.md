# What is being worked on

Last changed: December 30, 2026. When something here is finished, it moves to `DECISIONS.md` and `README.md`.

## 1. The block that never ends (first version is out)

You can walk on in any direction for as long as you like. `DECISIONS.md` says how it works (035), how big the set of parts is (041), how it gets stranger (042) and how names are painted (039). Version 0.2 from December 30 has it. It needs a new world.

Tested on the laptop: 1,500 squares in one direction without an error, saving and loading, a new character after death, hordes, locks and keys, clothes, crops, mannequins, the in-game map.

Next steps:

1. **Memory:** about 150 MB more for every 1,000 squares, until the game is closed. Find out how much of that is the game's own, as on any map, and what the script could let go.
2. **Waiting:** at 5.5 squares a second, whoever runs through places that are new in this world is held for a moment now and then. Most of the time goes into reading a piece of the box for the first time (9 ms) and into memory (12 ms).
3. **Farms:** often only one of the two herds appears. Both zones are there.
4. **More kinds of factory:** there are two now, the one in the middle and a sewing factory. A bakery could be next.
5. **Zones** for clothes and animals stay on the game's list when a cell is forgotten. Harmless so far, but the list grows.

## 2. Mannequins (can be done in parallel)

`IDEAS.md` has the design: one rule, four tiers, what gives a strange place away, and a mannequin in your clothes that leads a horde. The first version is in the mod: they turn, they come closer, they shatter. `TASK_MANNEQUINS.md` has the results and the next steps. The most important one: about three awake at a time.

Another job for a second developer: `TASK_LAMPS.md` (red lamps that flicker). The sewing factory is done; its texts for the walls wait for Pavel's review (`TASK_SEWING_FACTORY.md`).

## 3. Light switches

Of about 33,000 rooms, 200 have their switch two squares or more farther from the door than necessary, because furniture stands at the nearest wall. Most of them are store rooms, 147 are living rooms.

## 4. The map without the endless block

`build_map.py` without `--endless` still makes a finite block. It keeps three problems that the endless one doesn't have: roofs that cover the stair hall next door (038), names for wings (028), and edges (009).
