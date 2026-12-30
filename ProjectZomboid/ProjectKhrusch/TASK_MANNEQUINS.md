# Task: mannequins that move while nobody looks

A job of its own for a second developer (Codex on Pavel's main PC). Claude builds the endless block meanwhile. Last changed: December 30, 2026.

## Read first

1. `AGENTS.md`: rules for editing, testing and Git.
2. `IDEAS.md`, "Mannequins": the design that Pavel agreed to. Don't change it, but note what turns out not to work.
3. `ProjectKhrusch/42.0/media/lua/server/ProjectKhrusch_Dummies.lua`: the dummies that turn to the player today. They are tiles (`DECISIONS.md`, 021).

## Files

- **Yours:** new files called `ProjectKhrusch_Mannequins.lua` in `42.0/media/lua/client`, `server` or `shared`, and `ProjectKhrusch_Dummies.lua`.
- **Hands off:** all other scripts and all of `Tools/`. Claude is rewriting them for the endless block, so changes there would clash. If you need something from them, write it down under "Open" below.
- Branch `mannequins`. Small commits, subjects of five words or fewer. Push the branch; Claude reviews it and merges it into `main`.

## Step 1: which body?

Try both in the running game, single player, and write down what you measured:

- **A. A tile**, like today's dummies, that a script moves from square to square while nobody sees it. No sound, no walking, no AI to fight against. Open: how it takes a blow (an `IsoThumpable`?), whether bullets and fire reach it.
- **B. A zombie** with the skin of a mannequin (the last paragraph in `IDEAS.md`, "Mannequins", says how). Weapons work by themselves. Open: a frozen pose, silence, no attacks, and no damage from blades.

Decide by these questions: does it ever move or animate while somebody sees it? Is it silent? Does it get stuck at closed doors, on stairs, behind furniture? What do 5, 15 and 30 awake ones cost, in milliseconds per frame?

`square:isCouldSee(player)` is what the dummies use for "somebody sees it". Check that it is right in the dark, through windows and with a corner in between.

## Step 2: a small version that can be played

- **Sleeping** ones never turn. **Awake** ones face the player every time he looks back.
- In ordinary places a few are awake, and turning is all they do.
- In strange places 1 in 10 is awake and follows while nobody looks. A touch gives a random mix of panic, nausea and tiredness (tier 1). Then it shatters into a pile that can be searched for its clothes.
- They don't open doors. They wait behind them, and wander off after a while.
- Blunt weapons work and are loud, blades do nothing.
- Every mannequin has an owner, the nearest player for now, and only he freezes it by looking. That is for multiplayer later.
- How strange a place is comes from one function, `strangeness(x, y, z)` with 0 to 1, in your own file. For now: 1 on the floors with the zone `KhruschDummies` in the map's `objects.lua`, else 0. Claude will connect the real one.
- Use the dummies that the map already has. Don't add any to the map.

Not yet: tiers 2 to 4, the leader of a horde, flickering lamps.

## Testing

- The map isn't in Git. Use a copy of the mod that Pavel has installed, `Zomboid\mods\ProjectKhrusch`, with your scripts in it, and a profile of your own (`-cachedir=...`). Leave his mod folder and his saves alone.
- `Tools/lab/KhruschLab.lua` and `run.sh` send Lua to the running game. The comments at the top of these files explain them.
- Starting points for tests: "Strange: dummies" and "Strange: a dummy in a flat" on the start screen.

## Results

Write here what you found, with numbers and the version of the game, and what is open.
