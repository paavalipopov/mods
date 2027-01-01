# What is being worked on

Last changed: January 1, 2027. When something here is finished, it moves to `DECISIONS.md` and `README.md`.

**Now:** version 0.13 with the new flats (Pavel, January 1). All of it is pushed. Pavel takes a break now. To go on, begin here:

1. Ask him how 0.13 plays. `TESTING.md` ends with what to look at.
2. Look for new branches by Codex (section 3).
3. Ask for his word on strangeness by hand: `IDEAS.md` has the numbers and two questions. Until then, nothing else is built.

The map isn't in Git, because it is generated. `README.md` says how to build it.

## 1. Version 0.13 (January 1)

Worlds from version 0.9 on go on with it, because the rooms are the same. Nothing of this works in multiplayer yet.

- **Sixteen kinds of flats** that show who lived there (084, by Codex). Not seen in the game yet, only checked without it.
- From 0.12, also of January 1: **strange places** and lit lamps are spread without a pattern now (083). In worlds that go on, other places are strange than before.
- From 0.11: **the freeze is gone:** the game stood still for some seconds whenever a zombie broke a door (080).
- **Lamps** stay as somebody left them, also after loading (081).
- **Mannequins** come while you sleep, and more of them are awake at night (082).
- From 0.10: **power plants** can run again (078), and **strange things** go out with the rubbish (079).

Open questions:

- Is the way to a running power plant too long or too short? Does the coal last too long?
- Is a yard too deadly, or not deadly enough? Is there anything in a yard that is worth the risk? An abandoned farm is a first try.
- Does the block get strange too fast now?
- How often should a horde break into a home that keeps quiet? In a model it is every third time that one tries its gate. In a test of four and a half days, the gate of her own corridor was hit once (`TOPICS.md`, 2).
- Food stays as it is for now (Pavel, January 1). One wing feeds one person for a month.

## 2. Known faults

1. **The coupling is close.** Every lathe has one, and a power plant has 25 lathes in its own workshops. So nobody needs to go to a factory for it, as 078 wants. It stays like that for now: Pavel wants to see in the game first how it plays (January 1).

## 3. Next, in this order

1. **Ideas** that wait for Pavel's word. `IDEAS.md` has all of them. The next ones to decide: strangeness by hand, with the numbers proposed there; a source of strangeness that one switches off, a wire with a bell, something in the yards that is worth the risk, multiplayer.
2. **Two jobs for Codex:** `TASK_HALL_SWITCHES.md` (branch `hall-switches`) and `TASK_POOR_FLATS.md` (branch `poor-flats`). Both keep the rooms as they are. When they are there: merge, connect the poor flats like the others (`self.lives` in `khrusch_block.py`), build, check that the map's number in `ProjectKhrusch_Layout.lua` is still 3186499976, and send a new version.
3. **Zones** for clothes stay on the game's list when a cell is forgotten. Harmless so far, but the list grows.

`TOPICS.md` has open design questions that Pavel wants to talk over.

## 4. The map without the endless block

`build_map.py` without `--endless` still makes a finite block. It keeps three problems that the endless one doesn't have: roofs that cover the stair hall next door (038), names for wings (028), and edges (009). Strangeness and yards (063 to 067) only work in the endless one.
