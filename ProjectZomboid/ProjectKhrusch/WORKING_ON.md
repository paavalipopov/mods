# What is being worked on

Last changed: January 1, 2027. When something here is finished, it moves to `DECISIONS.md` and `README.md`.

## 1. Version 0.9, for friends (January 1)

It needs a new world. Pavel wants friends to try it, each of them alone: nothing of this works in multiplayer yet.

- **New since 0.7:** the water station, the radio plant and the printing house (072, 073), six kinds of farm (071), and saved worlds that survive a restart and a crash (074).
- **For friends:** the test window is off, and the start screen offers five homes (076).
- **Light switches** hang beside the doors (075).
- **Zombies and hordes** grow in number with the sandbox's curve (077).

Open questions:

- Is a yard too deadly, or not deadly enough? Is there anything in a yard that is worth the risk? An abandoned farm is a first try.
- Does the block get strange too fast now?
- How often should a horde break into a home that keeps quiet? In a model it is every third time that one tries its gate. In a test of four and a half days, the gate of her own corridor was hit once (`TOPICS.md`, 2).
- Is there too much food in flats? One wing feeds one person for a month.
- Do friends need the names on the in-game map in English too?

## 2. Next, in this order

1. **Mannequins at night:** in a room where a player sleeps, zombies could become mannequins, and mannequins zombies.
2. **Bullets, fire and explosions** against mannequins (`TASK_MANNEQUINS.md`, step 3).
3. **Survival ideas** that wait for Pavel's word (`KHRUSCH_SURVIVAL.md`): a wire with a bell that warns at home, and power for some parts of the block from the power plant.
4. **Zones** for clothes stay on the game's list when a cell is forgotten. Harmless so far, but the list grows.

`TOPICS.md` has open design questions that Pavel wants to talk over.

## 3. The map without the endless block

`build_map.py` without `--endless` still makes a finite block. It keeps three problems that the endless one doesn't have: roofs that cover the stair hall next door (038), names for wings (028), and edges (009). Strangeness and yards (063 to 067) only work in the endless one.
