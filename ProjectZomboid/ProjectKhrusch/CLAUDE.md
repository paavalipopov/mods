# ProjectKhrusch

Project Zomboid Build 42 map mod set inside one endless khrushchyovka megastructure. `README.md` describes the folders, tools and template rules; `IDEAS.md` is Pavel's design document.

## Working on it

- Python 3.9+ and Pillow. `python Tools/build_phase1.py` rebuilds the templates in `Templates/`, checks them and redraws `Previews/`; the build is deterministic, so unchanged rules give byte-identical files.
- Game data comes from a copy of the game's media folder (`paths.py` lists where it looks). In Claude's device shell that copy is at `~/mnt/Zomboid/Workshop/MyMod/modding_docs/pz_media_src`; in the cloud workspace, stage what a step needs and point `KHRUSCH_MEDIA` at it.
- TileZed on the main PC is the B41 build in `C:\Users\paava\Zomboid\Tools`. Its tile images come from `Tools/make_tilesheets.py` (already exported to `Zomboid\Tools\Tiles`).
- `python Tools/build_map.py` builds the test map into `ProjectKhrusch/42.0/media/maps/ProjectKhrusch/` (ignored by git); it runs in seconds, in the cloud workspace or in the device shell (in the PC checkout, `~/mnt/mods/ProjectZomboid/ProjectKhrusch`).
- The game loads a release copy from `C:\Users\paava\Zomboid\mods\ProjectKhrusch`. `Tools\Stage-Release.ps1` refreshes it; from Claude's device shell, with the game closed and delete permission on the Zomboid folder, `rsync -a --delete --exclude .gitignore --exclude build_info.json ProjectKhrusch/ ~/mnt/Zomboid/mods/ProjectKhrusch/` does the same.
- The test server (`bash Tools/server/setup.sh`, then `bash Tools/server/start.sh <log name>`, as for Item Merge) loads the mod, but with nobody connected the server reads no map cells, so map files can only be checked in the game. `lotfile.py` round-trips vanilla cells byte for byte, which is what pins the formats down.
- `TESTING.md` lists the in-game checks; the user's `Zomboid\console.txt` holds the errors of the last game.
- The claude.ai project "PZ modding" keeps the longer research notes: `claude/khrusch-map-pipeline.md` (formats, tools, constraints) and `claude/khrusch-roadmap.md` (phases and decisions).

## Git

- Follow the repository's rules in the root `CLAUDE.md`: commits split by purpose, explicit paths, short messages, push from Claude's clone, then `git pull --ff-only` in `C:\Users\paava\mods`.
- Never commit `Tools/.cache/`, `__pycache__/` or BuildingEd's `.pzeditor/` thumbnail folders.
