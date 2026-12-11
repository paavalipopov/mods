# Mods

Game mods published as Dog, one folder per game. This repository is public and has no workflow.

## Layout

- `RimWorld/Deterrence`: the Deterrence mod and its tools. Its own `CLAUDE.md` describes the mod, the build and the test machine.
- `ProjectZomboid/ItemMerge`: the Item Merge and Hide mod and its tools. Its own `CLAUDE.md` describes the mod, the build and the test server.

## Deterrence's build repository

- `RimWorld/Deterrence` is a git subtree of `paavalipopov/deterrence`. That repository keeps the self-hosted build workflow, which runs on pushes to its `next-version` branch.
- Remotes: `origin` is this repository; `deterrence` is `https://github.com/paavalipopov/deterrence`.
- After committing Deterrence changes here:
    1. `git subtree push --prefix=RimWorld/Deterrence deterrence next-version` sends them and starts the build.
    2. When the build commits **Rebuild assembly**, `git subtree pull --prefix=RimWorld/Deterrence deterrence next-version -m "Merge rebuilt assembly"` brings it back. A failed build commits nothing; its log is on the Actions tab of `paavalipopov/deterrence`.
    3. `git push origin main`.
- If `paavalipopov/deterrence` has commits this folder lacks, do step 2 before step 1, or the push is refused.
- Never use `--squash`. The import commit's `git-subtree-*` lines let `subtree push` continue that repository's history; keep them.

## Git

- One branch: `main`.
- When asked for a change, make the commits and push them yourself: split by purpose, explicit paths, messages of five words or fewer with no body or trailers. Never force-push or rewrite pushed history.

## Main PC

- The checkout is `C:\Users\paava\mods`. Claude's shell there can fetch from GitHub but can't push, so Claude pushes from a clone in its own session, then runs `git pull --ff-only` in the checkout. Git deletes its own lock files, so ask for delete permission on the folder first.
- The game's `Mods\Deterrence` holds a clean release copy, not a development link. `RimWorld\Deterrence\Deterrence\Tools\Stage-Release.ps1` refreshes it.
- The game's `Zomboid\mods\ItemMerge` holds a clean release copy of Item Merge. `ProjectZomboid\ItemMerge\Tools\Stage-Release.ps1` refreshes it.
