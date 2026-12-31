# What is being worked on

Last changed: December 31, 2026. When something here is finished, it moves to `DECISIONS.md` and `README.md`.

## 1. Version 0.7 (December 31)

It needs a new world. Pavel tests it, and what he finds comes first.

- **Strangeness** grows on a curve (063), creeps into places that somebody has seen (064), and stays away where people live (065).
- **Yards** are deadly (067): a fog that burns, makes ill and moves people, and a mannequin that hunts in it.
- **Hordes** try several gates before they break one (066), and find their way without a pause.
- **The food plant** by the second developer is in the block.
- **Zombies that crawl** don't stop the game any more when the first one comes (055).

Open questions about it:

- Is a yard too deadly, or not deadly enough? Is there anything in a yard that is worth the risk?
- Does the block get strange too fast now?
- How often should a horde break into a home that keeps quiet? In a model it is every third time that one tries its gate.

## 2. Next, in this order

1. **Mannequins at night:** in a room where a player sleeps, zombies could become mannequins, and mannequins zombies.
2. **Bullets, fire and explosions** against mannequins (`TASK_MANNEQUINS.md`, step 3).
3. **Survival ideas** that wait for Pavel's word (`KHRUSCH_SURVIVAL.md`): a wire with a bell that warns at home, and power for some parts of the block from the power plant.
4. **Zones** for clothes stay on the game's list when a cell is forgotten. Harmless so far, but the list grows.

`TOPICS.md` has open design questions that Pavel wants to talk over.

## 3. The map without the endless block

`build_map.py` without `--endless` still makes a finite block. It keeps three problems that the endless one doesn't have: roofs that cover the stair hall next door (038), names for wings (028), and edges (009). Strangeness and yards (063 to 067) only work in the endless one.
