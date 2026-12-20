# Mods

Game mods published as Dog, one folder per game. This repository is public and has no workflow.

## Layout

- `RimWorld/Deterrence`: the Deterrence mod and its tools. Its own `CLAUDE.md` describes the mod, the build and the test machine.
- `ProjectZomboid/ItemMerge`: the Item Merge and Hide mod and its tools. Its own `CLAUDE.md` describes the mod, the build and the test server.
- `ProjectZomboid/ProjectKhrusch`: the ProjectKhrusch map mod, its BuildingEd templates and the generator. Its own `CLAUDE.md` describes the build and the project notes.
- `Minecraft/IndustrialRecrafted`: a fork of Industrial Recrafted, a remake of classic IndustrialCraft 2 for NeoForge 1.21.1. Its notes are in the section below, not inside the subtree.
- `KerbalSpaceProgram/ZZZ_PavelPatches`: personal ModuleManager patches for KSP. Its own `CLAUDE.md` describes the patches and the game install.

## Deterrence's build repository

- `RimWorld/Deterrence` is a git subtree of `paavalipopov/deterrence`. That repository keeps the self-hosted build workflow, which runs on pushes to its `next-version` branch.
- Remotes: `origin` is this repository; `deterrence` is `https://github.com/paavalipopov/deterrence`.
- After committing Deterrence changes here:
    1. `git subtree push --prefix=RimWorld/Deterrence deterrence next-version` sends them and starts the build.
    2. When the build commits **Rebuild assembly**, `git subtree pull --prefix=RimWorld/Deterrence deterrence next-version -m "Merge rebuilt assembly"` brings it back. A failed build commits nothing; its log is on the Actions tab of `paavalipopov/deterrence`.
    3. `git push origin main`.
- If `paavalipopov/deterrence` has commits this folder lacks, do step 2 before step 1, or the push is refused.
- Never use `--squash`. The import commit's `git-subtree-*` lines let `subtree push` continue that repository's history; keep them.

## Industrial Recrafted's upstream

- `Minecraft/IndustrialRecrafted` is a git subtree of `Industrial-Reforged/industrial-recrafted` (MIT, branch `master`), imported with its full history.
- Remote: `indrec-upstream` is `https://github.com/Industrial-Reforged/industrial-recrafted`.
- Upstream changes: `git subtree pull --prefix=Minecraft/IndustrialRecrafted indrec-upstream master -m "Merge upstream Industrial Recrafted"`, then `git push origin main`.
- Our own files for it (notes, test scripts) go in `Minecraft/`, outside the subtree, so they never reach a pull request upstream. A pull request needs a fork on GitHub, added as a remote for `git subtree push`; there is none yet.
- `Minecraft/IndustrialRecrafted-changes.md` lists every change from upstream, one section per change that could be its own pull request. Add each change to the fork there.
- Its `.github/workflows/build-and-release.yml` doesn't run here: GitHub only runs workflows at a repository's root.
- Never use `--squash`; keep the import commit's `git-subtree-*` lines and upstream's `LICENSE`.
- The fork's `mod_version` in `gradle.properties` ends in `-fork.N` so its jars can't be mistaken for upstream's; keep the suffix when merging upstream changes.
- Releases: `Minecraft/Releases/IndustrialRecrafted/` holds the published jar and `latest.json`, which name the version that the players' Prism instances and the Research Lab 191 server install before each start with `update-fork.ps1`, also kept there. GitHub releases can't be made from Claude's sessions, so the jar lives in the repository. Its README gives the release steps; push a release only when the user says the server is about to restart.

## Minecraft test environment

- Claude's cloud workspace can't reach the Minecraft and Maven download sites, so the PC downloads for it.
- `Minecraft/Tools/cache/prepare.sh`, run in WSL on the PC, builds a copy of Industrial Recrafted with a Gradle home of its own and packs that home into parts in `C:\Users\paava\mc-gradle-linux`. Rerun it when the mod's dependencies change.
- In a session: ask for read access to that folder, stage its parts (at most 500 MB per call), then run `bash Minecraft/Tools/cache/unpack.sh /mnt/user-data/uploads/mc-gradle-linux`.
- Then, in `Minecraft/IndustrialRecrafted`, run `gradle --offline -Porg.gradle.java.installations.paths=/usr/lib/jvm/java-21-openjdk-amd64` with `build`, `runData` or `runGameTestServer`. Gradle 8.14.3 is in `/opt/gradle`; stop its daemon with `gradle --stop` when done.
- Development runs set `SharedConstants.IS_RUNNING_IN_IDE`. That makes Transport-Lib 1.1.0 register a client-only debug renderer, so `runServer` and `runGameTestServer` crash on it; release servers don't take that path. For those runs, build the fixed jar with `bash Minecraft/Tools/transport-lib-fix/build.sh <jar>` and add `--init-script ../Tools/transport-lib-fix/fix.gradle -PtransportLibJar=<jar>`.
- The same flag makes development servers accept Mojang's EULA by themselves, so they need no `eula.txt`.
- To test a data pack, copy it into `run/world/datapacks` before the world's first start, set `level-seed` in `run/server.properties`, and compare with a world made without it. `python3 Minecraft/Tools/count_blocks.py <dimension folder> <block id>...` counts blocks in its generated chunks.
- `python3 Minecraft/Tools/inhabited_report.py <dimension folder> [map.png]` reads a world without changing it: it counts chunks by how long players have been near them and maps them, to find chunks worth deleting so they generate again.
- Gradle doesn't pass console input to `runServer`. For commands, set `enable-rcon=true` and an `rcon.password` in `run/server.properties`, run `python3 ../Tools/rcon.py '<command>'...` from `Minecraft/IndustrialRecrafted`, and undo the settings afterwards.
- With nobody online, block entities stop 15 seconds after start unless a chunk is force-loaded (`forceload add`), and random ticks (crop growth, crossbreeding) don't run at all.
- GameTests live in `Minecraft/Tools/gametests`, outside the subtree and its jars. Add `--init-script ../Tools/gametests/gametests.gradle` to a `runGameTestServer` run (with the Transport-Lib fix); `make_template.py` writes the empty structures they build in. Tests that depend on the time of day run in batches of their own, since the time is shared. The wrench test needs Pipez: add `-PpipezJar=<Pipez jar>`, or it passes without checking anything.

## Git

- One branch: `main`.
- When asked for a change, make the commits and push them yourself: split by purpose, explicit paths, messages of five words or fewer with no body or trailers. Never force-push or rewrite pushed history.

## Main PC

- The checkout is `C:\Users\paava\mods`. Claude's shell there can fetch from GitHub but can't push, so Claude pushes from a clone in its own session, then runs `git pull --ff-only` in the checkout. Git deletes its own lock files, so ask for delete permission on the folder first.
- The game's `Mods\Deterrence` holds a clean release copy, not a development link. `RimWorld\Deterrence\Deterrence\Tools\Stage-Release.ps1` refreshes it.
- The game's `Zomboid\mods\ItemMerge` holds a clean release copy of Item Merge. `ProjectZomboid\ItemMerge\Tools\Stage-Release.ps1` refreshes it.
- KSP's `GameData\ZZZ_PavelPatches` is a junction to `KerbalSpaceProgram\ZZZ_PavelPatches`, so the game loads the checkout directly.
