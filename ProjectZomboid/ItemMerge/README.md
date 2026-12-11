# Item Merge and Hide

A Project Zomboid Build 42 mod that cuts down near-duplicate items.

- **Merges item variants that do the same job.** 1,045 variants turn into the item kept in their place, in loot, recipes, foraging and story clutter.
- **Removes clutter** such as receipts and razors from loot.
- **Hides groups of items in loot windows**, for each player: jewelry, underwear, cosmetics, novelty clothing, keepsakes and clutter, switched in Mod Options. Any item type can also be marked Unwanted.

The merging and the clutter removal each have a switch on the Item Merge sandbox page.

It works in multiplayer. Variants that still turn up, such as zombies' clothes or items from an older save, become the kept item once a player carries them.

The mod includes patched copies of some of the game's script files, made from game version 42.22.2. They need rebuilding after a game update; `Tools/README.md` has the steps.

## Layout

- `ItemMerge/`: the mod folder, as the game loads it from `Zomboid\mods`.
- `Tools/`: the scripts that build the mod from the review sheet, and a test server.
- `TESTING.md`: the in-game checks.
