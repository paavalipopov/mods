# Industrial Recrafted on vanilla ores

A data pack for Industrial Recrafted (Minecraft 1.21.1, NeoForge) that needs no ore of its own except iridium, so it suits worlds that already exist. It was tested with the mod's source from November 15, 2026, a few days older than the 1.1.0 release.

## Changes

- Tin is crafted: 1 iron ingot + 1 gold ingot make 4 tin ingots.
- Copper replaces bronze in the wrench, the toolbox and the mixed metal ingot. The bronze recipes are off.
- Tin ore and uranium ore no longer generate. Iridium ore and rubber trees still do, in chunks generated after the mod was added.
- The tin blossom crop grows above a tin block instead of tin ore.
- Harvesting stick reed gives 2–3 sticky resin instead of stick reed, so rubber needs only a furnace. Cross-breeding sticks between two stick reeds grow more stick reed, besides the mod's sugar cane + wheat cross.
- Iridium and uranium also still come from UU-matter, as in the mod.

## Install

1. Copy this folder into the world's `datapacks` folder (on a server, `world/datapacks`).
2. Restart the server or reopen the world. Ore generation and crops load only at startup; `/reload` covers recipes alone.
3. Check that `/datapack list` shows `file/indrec_vanilla_ores` as enabled.

Remove the folder and restart to undo it. Chunks generated while it was on keep their ores either way.
