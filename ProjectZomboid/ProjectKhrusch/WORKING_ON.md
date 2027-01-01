# What is being worked on

Last changed: January 1, 2027. When something here is finished, it moves to `DECISIONS.md` and `README.md`.

**Now:** nothing new is being built. Pavel wants to look at how everything works together first (January 1). `HOW_IT_WORKS.md` was written for that.

## 1. Version 0.11 (January 1)

Worlds of version 0.9 and 0.10 go on with it, because only scripts are new. Nothing of this works in multiplayer yet.

- **The freeze is gone:** the game stood still for some seconds whenever a zombie broke a door (080).
- **Lamps** stay as somebody left them, also after loading (081).
- **Mannequins** come while you sleep, and more of them are awake at night (082).
- From 0.10, also of January 1: **power plants** can run again (078), and **strange things** go out with the rubbish (079).

Open questions:

- Is the way to a running power plant too long or too short? Does the coal last too long?
- Is a yard too deadly, or not deadly enough? Is there anything in a yard that is worth the risk? An abandoned farm is a first try.
- Does the block get strange too fast now?
- How often should a horde break into a home that keeps quiet? In a model it is every third time that one tries its gate. In a test of four and a half days, the gate of her own corridor was hit once (`TOPICS.md`, 2).
- Food stays as it is for now (Pavel, January 1). One wing feeds one person for a month.

## 2. Faults found while writing `HOW_IT_WORKS.md` (January 1), not fixed yet

1. **Chance that isn't chance.** What `Plan.dice` gives for one place and for the next always differs by the same amount, and so does what it gives for two purposes. It shows in four ways:
   - Strange places lie in long rows from west to east, in every world.
   - The first strange floors are always the same few. In 200 worlds on day 1, only 4 of the 32 parts with several strange floors turned up, and 14 of the 45 with one.
   - Where nobody has touched a switch, the same two or three flats next to each other are lit on every floor of a wing.
   - Fifty courtyards from home, fewer than 1 place in 100 is one of the strangest (061). It should be 4.

   **Remedy, tried outside the game:** stir the numbers first, as `ProjectKhrusch_Locks.lua` does. Then places are scattered, every strange part turns up, and the shares stay what they are. It is for how strange a place is, for which strange part it gets, for the strangest places and for lamps. `deal` and what `ProjectKhrusch_Creep.lua` draws must keep the old numbers, or worlds that go on get half a factory, or ice that nobody takes off again. In those worlds, other places than before are strange afterwards.
2. **The coupling is too close.** Every lathe has one, and a power plant has 25 lathes in its own workshops. So nobody needs to go to a factory for it, as 078 wants. Remedy: lathes in a plant have none.

## 3. Next, in this order

1. **Ideas** that wait for Pavel's word. The last section of `HOW_IT_WORKS.md` lists them: strangeness that only goes down by hand, floors that change (both in `IDEAS.md`), a source of strangeness that one switches off, a wire with a bell, something in the yards that is worth the risk, multiplayer.
2. **Zones** for clothes stay on the game's list when a cell is forgotten. Harmless so far, but the list grows.

`TOPICS.md` has open design questions that Pavel wants to talk over.

## 4. The map without the endless block

`build_map.py` without `--endless` still makes a finite block. It keeps three problems that the endless one doesn't have: roofs that cover the stair hall next door (038), names for wings (028), and edges (009). Strangeness and yards (063 to 067) only work in the endless one.
