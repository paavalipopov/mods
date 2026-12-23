# Item Merge tools

Scripts that build the "PZ item merge review" checklist of near-duplicate items, build the mod from
the review sheet's decisions, and run a test server. `Stage-Release.ps1` copies the mod into
`Zomboid\mods\ItemMerge` for the game.

## Inputs (under `data/pz/`)

`update_pz_media.cmd` mirrors the game's `media` folder into `pz_media_src/`, and
`python3 build_data.py pz_media_src` fills `data/pz/` from it. Both are game files, so git ignores them,
along with everything the scripts make from them.

- `items/`, `recipes/`, `entities/`, `vehicles/`, `fixing.txt`, `evolvedrecipes.txt`: copied from `pz_media_src/scripts/generated/`.
- `lua_items/`: `pz_media_src/lua/server/Items/*.lua` (loot tables).
- `vehicle_lua/`: `pz_media_src/lua/server/Vehicles/VehicleDistribution*.lua`.
- `translate/`: `ItemName.json` and `IG_UI.json` from `pz_media_src/lua/shared/Translate/EN/`.
- `bettersort/42/`: the BetterSorting mod folder (Workshop 2313387159).
- `lua_item_refs.tsv`: every `"Base.X"` string in vanilla Lua outside the loot tables, as `name<TAB>path`.
- `lua_tag_refs.txt`: `uniq -c` counts of `ItemTag.X` in vanilla Lua.

## Steps

1. `python3 parse_items.py`: item scripts to `items.json`.
2. `python3 parse_spawns.py`: loot tables to `spawns.json`.
3. `python3 analyze.py`: groups per BetterSorting category to `groups.json`.
4. `python3 build_rows.py`: checklist rows to `rows_merge.json` and `rows_distinct.json`.
5. `python3 write_xlsx.py`: the workbook `pz_item_merge_review.xlsx`.

## Rules the grouping uses

- Items group by BetterSorting category and the head noun of their English name.
- Cosmetic fields (icons, models, sounds, colors, tooltips) are ignored.
- Numeric stats within 35% count as the same, but type, level, skill, pages and capacity must match exactly.
- Names with different quality-tier words (old, regular, performance, crude, scrap, ...) never merge.
- Vehicle parts for different slots never merge.
- Recipe mapper sources merge only when their mapped outputs match in type, skill and level.

## Building the mod (since Dec 6, 2026)

The review sheet's Changes tab is the one list of decisions; Left alone and Read me are for reading.

1. Read the Changes tab in parts of about 240 rows (the sheet tool's `readCells`), save each answer,
   and run `python3 export_changes.py <part> <part>` to write `changes.json`. It checks every item id,
   that no item is merged away twice or hidden twice, and that no merges loop.
   `changes_rows.json` holds the tab's rows as of the last build.
2. `python3 gen_mod.py ../ItemMerge/42.0` writes `ItemMergeData.lua`, `Translate/EN/ItemName.json`
   and `media/scripts/generated/`. Row order doesn't change the output.
3. `python3 audit_materials.py` lists merges that change what an item smelts or scraps into.

The old five-tab sheet's inputs and the one-off scripts that turned them into the Changes and Left alone
tabs aren't in this repository.

## Test server (since Dec 6, 2026)

`server/` runs the Linux dedicated server in Claude's device shell, with the tutorial map and this mod.

- The server comes from `C:\Users\paava\pzserver-linux\server.tar`. It is the Linux server without
  Muldraugh, music and videos, about 2 GB, from game 42.22.2.
- `setup.sh` copies the installed game's Java, Lua and scripts over it, so tests run on the installed
  version. The Linux libraries stay at 42.22.2, which works while the game's native methods don't change.
- `bash server/setup.sh` unpacks it to `$HOME/pzserver` and writes the `itemmerge` profile to `$HOME/pzcache`.
  Run it once per session, since that disk is wiped when the session ends.
- `bash server/start.sh <log name>` copies the mod folder (`../ItemMerge`), starts the server, waits for
  `SERVER STARTED`, then sends `quit`. The log goes to `$HOME/pzrun/<log name>.log`.
- A run takes about 40 s: about 25 s to start and 10 s to save and quit.
- The shell stops every command after 180 s and doesn't keep processes between commands, so each test
  run has to start, check and stop the server in one command.
- These ERROR lines also appear without the mod, so ignore them:
  - BrokenFences missing ThumpSound
  - FluidContainerScript container names
  - Recipe Piano missing UiConfigScript
  - IsoPropertyType.lookupOrDefaultStr
- The 4 AdvancedAnimator `NoSuchFileException` lines are the game looking for AnimSets and actiongroups
  folders that this mod doesn't have.
