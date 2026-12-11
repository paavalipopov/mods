# Item Merge and Hide

Project Zomboid Build 42 mod that merges item variants that do the same job, removes clutter from loot and lets each player hide groups of items in loot windows. Built from game 42.22.2 scripts.

## Layout

- `ItemMerge/` is the mod folder (`42.0/`), as the game loads it from `Zomboid\mods`. `Tools/gen_mod.py` generates `42.0/media/lua/shared/ItemMerge/ItemMergeData.lua`, `42.0/media/lua/shared/Translate/EN/ItemName.json` and `42.0/media/scripts/generated/`; change them through the review sheet, not by hand.
- `Tools/` builds the mod from the review sheet's Changes tab and runs the Linux test server; its `README.md` has the steps. `TESTING.md` lists the in-game checks.

## Main PC

- The game loads a clean release copy from `C:\Users\paava\Zomboid\mods\ItemMerge`. `Tools\Stage-Release.ps1` refreshes it; from Claude's shell, with the game closed and delete permission on the Zomboid folder, `rsync -a --delete ItemMerge/ ~/mnt/Zomboid/mods/ItemMerge/` does the same.
- Friends unpack a zip of that folder into their `Zomboid\mods`. The hosting preset has `DoLuaChecksum=true`, so their copy has to match the host's file for file: every change needs a new zip, and when a change removes files they delete their old folder first.
- The test server runs in Claude's device shell: `bash Tools/server/setup.sh` once per session, then `bash Tools/server/start.sh <log name>`.

## Multiplayer

- Merged-away items are stopped where the game allows it as the world loads (`ItemMerge.spawnType`): loot tables, zombies' attached weapons, story clutter and foraging.
- Items are converted only where no other player can be seeing them yet: containers when first filled or when their area loads (server), and a player's own inventory (server, on request).
- Corpses are never converted. Their clothes come from zombie outfits, which the game ties to their own item types, and clients already have them; converting them showed players copies they couldn't take.
