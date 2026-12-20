# ProjectKhrusch

Project Zomboid Build 42 map mod set inside one endless khrushchyovka megastructure. `README.md` describes the folders, tools and template rules; `IDEAS.md` is Pavel's design document.

## Working on it

- Python 3.9+ and Pillow. `python Tools/build_phase1.py` rebuilds the templates in `Templates/`, checks them and redraws `Previews/`; the build is deterministic, so unchanged rules give byte-identical files.
- Game data comes from a copy of the game's media folder (`paths.py` lists where it looks). In Claude's device shell that copy is at `~/mnt/Zomboid/Workshop/MyMod/modding_docs/pz_media_src`; in the cloud workspace, stage what a step needs and point `KHRUSCH_MEDIA` at it.
- TileZed on the main PC is the B41 build in `C:\Users\paava\Zomboid\Tools`. Its tile images come from `Tools/make_tilesheets.py` (already exported to `Zomboid\Tools\Tiles`).
- The claude.ai project "PZ modding" keeps the longer research notes: `claude/khrusch-map-pipeline.md` (formats, tools, constraints) and `claude/khrusch-roadmap.md` (phases and decisions).

## Git

- Follow the repository's rules in the root `CLAUDE.md`: commits split by purpose, explicit paths, short messages, push from Claude's clone, then `git pull --ff-only` in `C:\Users\paava\mods`.
- Never commit `Tools/.cache/`, `__pycache__/` or BuildingEd's `.pzeditor/` thumbnail folders.
