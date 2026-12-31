# What is being worked on

Last changed: December 31, 2026. When something here is finished, it moves to `DECISIONS.md` and `README.md`.

## 1. Version 0.6 (December 31)

- **A bug:** the printer and the game could read a piece of the world at the same time, and then there were holes in the block (058). Pavel's log from version 0.3 showed it; 0.5 has it too.
- **Doubles:** a mannequin in your clothes leads a horde (059).
- **Mannequins** come all the way (060), and the strangest places have nothing else (061).
- **Ice and steam** on cold and hot floors (062), drawn by the second developer.

Worlds of 0.5 go on in it. Pavel tests it, and what he finds comes first.

## 2. Next, in this order

1. **A food plant** (branch `food-complex`, by the second developer): six floors with flour, bread, milk, meat, sausages and dispatch. Claude checks it, connects it to the block and tries it in the game.
2. **Strangeness** (042), asked by Pavel on December 31. Nothing is decided yet:
   - Time does work, but slowly. Of the 484 places at home, 29 are strange if somebody comes on the first day, 54 after a month, 101 after three, and 124 after six. More than that can't be, because only 155 of them are ordinary ones. With days of one hour, a month is 30 hours of play.
   - A place that somebody has seen doesn't get any stranger.
   - Beyond home, strange places stand in lines. No clinic, school or the like may stand at the rim of a district of 11 × 11, so all ordinary parts are there, and only those can be strange: 57 to 78 percent of the rim, 5 to 7 percent of the inside.
3. **Mannequins at night:** in a room where a player sleeps, zombies could become mannequins, and mannequins zombies.
4. **Bullets, fire and explosions** against mannequins (`TASK_MANNEQUINS.md`, step 3).
5. **One frame of about a second** when the first crawling zombie appears: the game reads its movements then, some 125 small files. Perhaps that can happen behind the loading screen, as with the animals (055).
6. **Hordes** that look for a way take up to 0.18 seconds for it.
7. **Zones** for clothes stay on the game's list when a cell is forgotten. Harmless so far, but the list grows.

`TOPICS.md` has open design questions that Pavel wants to talk over.

## 3. The map without the endless block

`build_map.py` without `--endless` still makes a finite block. It keeps three problems that the endless one doesn't have: roofs that cover the stair hall next door (038), names for wings (028), and edges (009).
