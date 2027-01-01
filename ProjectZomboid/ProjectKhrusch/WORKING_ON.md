# What is being worked on

Last changed: January 1, 2027. When something here is finished, it moves to `DECISIONS.md` and `README.md`.

## 1. Version 0.10 (January 1)

Worlds of version 0.9 go on with it, because only scripts are new. Nothing of this works in multiplayer yet.

- **Power plants** can run again and give stair halls power, light and warmth (078).
- **Strange things** go out with the rubbish, and then a corridor is normal again (079).
- **English names** everywhere but on walls, signs, keys and the in-game map (Pavel, January 1). Only the title of the duty roster was left.

Open questions:

- Is the way to a running power plant too long or too short? Does the coal last too long?
- Is a yard too deadly, or not deadly enough? Is there anything in a yard that is worth the risk? An abandoned farm is a first try.
- Does the block get strange too fast now?
- How often should a horde break into a home that keeps quiet? In a model it is every third time that one tries its gate. In a test of four and a half days, the gate of her own corridor was hit once (`TOPICS.md`, 2).
- Food stays as it is for now (Pavel, January 1). One wing feeds one person for a month.

## 2. Next, in this order

1. **Mannequins at night:** in a room where a player sleeps, zombies could become mannequins, and mannequins zombies.
2. **Bullets, fire and explosions** against mannequins (`TASK_MANNEQUINS.md`, step 3).
3. **Ideas** that wait for Pavel's word: a source of strangeness for a whole area, which one finds and switches off (`INDUSTRIAL_COURTYARDS.md`), and a wire with a bell that warns at home (`KHRUSCH_SURVIVAL.md`).
4. **Zones** for clothes stay on the game's list when a cell is forgotten. Harmless so far, but the list grows.

`TOPICS.md` has open design questions that Pavel wants to talk over.

## 3. The map without the endless block

`build_map.py` without `--endless` still makes a finite block. It keeps three problems that the endless one doesn't have: roofs that cover the stair hall next door (038), names for wings (028), and edges (009). Strangeness and yards (063 to 067) only work in the endless one.
