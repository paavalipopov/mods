# ProjectKhrusch

## Resume here

Read WORKING_ON.md first: it says what is being worked on, how far it is and what comes next. Then HOW_IT_WORKS.md, AGENTS.md, DECISIONS.md and TESTING.md, the branch, the status and the last commits.

- `HOW_IT_WORKS.md` says how the mod plays, with all rules and numbers. Whoever changes one in a script changes it there in the same push.
- `IDEAS.md` begins with a list of every idea and what became of it. Write each new idea of Pavel's into it on the same day, also when he only says it in passing, with the date. When one is built or dropped, move its line. He dictates many ideas at once and doesn't follow everything that is built, so tell him in the reply which ones are only written down (Pavel, January 1).
- `DECISIONS.md` says why things are the way they are. Look there before changing anything big, and add an entry for every new decision and for every test that rules something out, with what was measured.
- The building never ends since Dec 30 (035, 041). Read 035 before touching `ProjectKhrusch_Printer.lua`; it has the method and its traps.
- The map of version 0.13 (build 28) passed `check_map.py` on Jan 1: all 49 cells, 6.8 million squares, no problem. It has the same rooms as the one of versions 0.9 to 0.12 (`version = 3186499976` in `ProjectKhrusch_Layout.lua`), so worlds from 0.9 on go on with it. Keep that number if you can. Pavel shares it with friends, so a new map is worth it only when scripts can't do it.
- Power plants (078) and things for the rubbish room (079) are scripts. Power comes from places that the scripts note in the loaded pieces, and the game drops them at each load: read 078 before touching `ProjectKhrusch_Power.lua`.
- For the game the whole block is one building. Keep both of its rooms near the player (080), or the game stands still for seconds whenever a zombie breaks a door.
- Not tried in multiplayer: stairs, locks, hordes, the script that places zombies, dummies, edges, power plants, lamps, nights.
- Keep normal saves, the two rooms per flat, and everything in places where somebody lives.

Project Zomboid Build 42 map mod set inside one endless khrushchyovka megastructure. `README.md` describes the folders, tools and template rules, and says which document holds what.

## Working on it

- Python 3.9+ and Pillow. `python Tools/build_phase1.py` rebuilds the templates in `Templates/`, checks them and redraws `Previews/`; the build is deterministic, so unchanged rules give byte-identical files.
- Game data comes from a copy of the game's media folder (`paths.py` lists where it looks). Item Merge keeps it, in the PC checkout at `~/mnt/mods/ProjectZomboid/ItemMerge/Tools/pz_media_src` (refreshed with Item Merge's `update_pz_media.cmd`); in the cloud workspace, stage what a step needs and point `KHRUSCH_MEDIA` at it.
- TileZed on the main PC is the B41 build in `C:\Users\paava\Zomboid\Tools`. Its tile images come from `Tools/make_tilesheets.py` (already exported to `Zomboid\Tools\Tiles`).
- `Tools/build_tiles.py` draws our own tilesets (README lists them) from vanilla sprites and writes `ProjectKhrusch/42.0/media/texturepacks/ProjectKhrusch.pack` and `ProjectKhrusch/42.0/media/ProjectKhrusch.tiles` (both ignored by git). `mod.info` loads them with `pack=ProjectKhrusch` and `tiledef=ProjectKhrusch 2786`; the number must stay unique among the mods a player runs. `build_map.py` runs it first.
- `python Tools/build_map.py --courts 23 --endless` builds the map into `ProjectKhrusch/common/media/maps/ProjectKhrusch/` (ignored by git; it must stay in `common/`, see README). All 49 cells take 8 minutes in the cloud workspace, so run it in the background; the device shell (in the PC checkout, `~/mnt/mods/ProjectZomboid/ProjectKhrusch`) stops a command after 3 minutes, so build in the cloud and send the result. `--courts 3` builds one cell for a quick look, `--courts 7` nine cells with every kind of floor (2 minutes, 22 MB); `python Tools/draw_place.py` checks and draws one place in a few seconds.
- After changes to the generator, run `python Tools/check_map.py` too (`--courts 23 --endless`, all cells: about 40 minutes, in the background; `--cells` takes some of them): it walks every square and the corridors that hordes take.
- The game loads a release copy from `C:\Users\paava\Zomboid\mods\ProjectKhrusch`. `Tools\Stage-Release.ps1` refreshes it; from Claude's device shell, with the game closed and delete permission on the Zomboid folder, `rsync -a --delete --exclude .gitignore --exclude build_info.json ProjectKhrusch/ ~/mnt/Zomboid/mods/ProjectKhrusch/` does the same.
- The test server (`bash Tools/server/setup.sh`, then `bash Tools/server/start.sh <log name>`, as for Item Merge) starts in about 25 seconds. With nobody connected it loads no squares, so looks can only be checked in the game. But it reads all headers and runs the server Lua: set `TEST_LUA` to a test script, such as the one `Tools/server/check_rooms.py` writes or `Tools/server/test_hordes.lua`, and read its lines in `~/pzrun/<log name>.log`. `lotfile.py` round-trips vanilla cells byte for byte, which is what pins the formats down.
- Tests in the running game: `Tools/lab/` (see `KhruschLab.lua`). Copy `KhruschLab.lua` into the installed mod's `42.0/media/lua/client/`, start a world, then `bash Tools/lab/run.sh ~/mnt/Zomboid Tools/lab/keys.lua`. Set `focusloss=false` in `Zomboid\options.ini` for that, or the game pauses in the background. Put both back afterwards. Never leave a test character unguarded (`LAB.safe(true)`).
- Pavel's test laptop (the project notes say where things are) starts the game with `Tools/lab/KhruschTest.bat`, from the game's folder and without Steam. In the main menu, send `start.lua`: it makes a new world of the block. Keep the game in front until you are in the world, or its picture stays frozen for the whole session. "Click to Start" wants the mouse button held for a second. The display sleeps after four or five minutes without input, and the picture and screenshots freeze with it: move the mouse before each test. Its speed varies by a factor of four from one quarter of an hour to the next, so compare only runs made right after each other.
- `Zomboid\Lua\khrusch_args.txt` gives the test game a folder of its own, such as `-cachedir=C:\Users\me\Zomboid\khrusch_tmp\lab1` (decision 004). Pass that folder to `run.sh` then.
- What makes it stutter: record with Java's profiler while `runs.lua` walks, and read it with `Tools/lab/profile.py`. The game's jar isn't decompiled for this; the profiler names the methods.
- The game empties `console.txt` now and then; `Zomboid\Logs` has the same lines with the time.
- `Tools/lab/kahlua/RunLua.java` runs scripts that only calculate, such as `ProjectKhrusch_Plan.lua`, in the game's own Lua without the game. `test_chance.lua` there checks the chance of places (083).
- `TESTING.md` lists the in-game checks; the user's `Zomboid\console.txt` holds the errors of the last game.
- The claude.ai project "PZ modding" keeps the longer research notes: `claude/khrusch-map-pipeline.md` (formats, tools, constraints), `claude/khrusch-roadmap.md` (phases and decisions), `claude/khrusch-factory-plan.md` and `claude/khrusch-hordes-plan.md`.

## Git

- One branch, `main`, as the repository's `CLAUDE.md` says. The recovery branch is part of it since Dec 30.
- Never commit `Tools/.cache/`, `__pycache__/` or BuildingEd's `.pzeditor/` thumbnail folders.
