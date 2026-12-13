# Industrial Recrafted on vanilla ores

A data pack for Industrial Recrafted 1.1.0 (Minecraft 1.21.1, NeoForge) that needs no ore of its own except iridium, so it suits worlds that already exist.

## Changes

- Tin is crafted: 1 iron ingot + 1 gold ingot make 9 tin ingots, a tin block's worth.
- Copper replaces bronze in the wrench, the toolbox and the mixed metal ingot. The bronze recipes are off.
- Tin ore and uranium ore no longer generate. Iridium ore and rubber trees still do, in chunks generated after the mod was added.
- The tin blossom crop grows above a tin block instead of tin ore.
- Harvesting stick reed gives 2–3 sticky resin instead of stick reed, so rubber needs only a furnace. Cross-breeding sticks between two stick reeds grow more stick reed, besides the mod's sugar cane + wheat cross.
- Iridium and uranium also still come from UU-matter, as in the mod.
- With Pipez, its wrench can't be crafted and recipe viewers like JEI hide it: Industrial Recrafted's wrench does the same on pipes, since Pipez takes any item tagged `c:tools/wrench`. Pipez wrenches made earlier keep working.

## Install

1. Copy this folder into the world's `datapacks` folder (on a server, `world/datapacks`).
2. Restart the server or reopen the world. Ore generation and crops load only at startup; `/reload` covers recipes alone.
3. Check that `/datapack list` shows `file/indrec_vanilla_ores` as enabled.

Remove the folder and restart to undo it. Chunks generated while it was on keep their ores either way.
