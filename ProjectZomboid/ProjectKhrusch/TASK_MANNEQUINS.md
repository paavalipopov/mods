# Task: mannequins that move while nobody looks

A job of its own for a second developer (Codex on Pavel's main PC). Claude builds the endless block meanwhile. Last changed: December 31, 2026.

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

## Step 3 (open, on a new branch `mannequins-2` from `main`)

Claude merged the first round on December 30 and changed two things: the game reports mannequins when they load (`MapObjects.OnLoadWithSprite`), so nothing searches for them, and in ordinary places 1 in 5 is awake. Same files as before.

1. Close what was open: a mannequin's state after saving, quitting and loading; blows with the mouse; clutter and stairs.
2. Bullets, fire and explosions: bullets work slowly (several hits), explosions and fire at once.
3. Tier 2, for places with a strangeness of 0.5 and more: a touch also makes sick, or breaks a bone in the hand or the arm that it touched.
4. A pile on the floor that can be searched in place of the bag, if the game has something that fits.

Not yet: tiers 3 and 4, and the leader of a horde.

## Step 4: the leader (tier 4 in `IDEAS.md`; nobody works on it yet)

Tried in the game on December 31 (42.23), so this much is known:

- **The body** is the game's own mannequin, not a tile and not a zombie: `IsoMannequin.new(getCell(), square, getSprite("location_shop_mall_01_65"))` (`_68` for a man), `setMannequinScriptName("FemaleWhite01")`, `setSquare`, `setDir`, `square:AddTileObject(it)`. It takes 15 ms to make.
- **It wears what the dead player wore:** put each item into `getContainer()` and call `wearItem(item, player)`. Backpack and hat show too, and the white face makes it look right.
- **It moves** like our tiles: `RemoveTileObject`, `setSquare`, `AddTileObject`, 1 ms, and it keeps its clothes and things.
- **It isn't darkened** where only red lamps burn: it stands there as bright as by day. Find out why, or keep it because it looks eerie.

Still to solve:

1. **His things** have to survive when nobody is near and the horde is only a number. A Lua table can't hold items for a save. So keep the object in memory and put it back onto a loaded square when the game saves (`OnSave`), or leave the body standing where it was last and let the horde come back to it.
2. **Its container** can be opened like any other one. The touch has to reach as far as a hand (two squares), or the container stays shut while it leads zombies.
3. **The horde:** `ProjectKhrusch_Hordes.lua` moves a point. While a player is near, the body goes where the point is, but only when he sees neither its square nor the next one.
4. **When does tier 4 happen?** By the design only in the strangest places. There is no such step yet: the three that exist are used up by tiers 1 to 3.

## Results

Keep the map tiles (decision 021). In Build 42.23.0 single player, I moved a tile from
(84,321,2) to (84,320,2) and back as the same object. Tiles have no idle animation,
footsteps or attacks. I also skinned 30 zombies, disabled movement and teeth and
cleared hair and blood. Their coordinates, facing and state held for 663 frames.
They remained in the idle state. I could not establish a still pose, silence or
immunity to blades. The tile needs an explicit weapon handler but gives us control
over movement and damage.

Tests used the installed map in a separate profile, with lab commands based on
f43cc1d. I loaded the new Lua into the running game and disabled the old handlers
for the gameplay checks. The player started near (103,327,2).

| Bodies | Tile ms/pass | Zombie ms/pass |
| ---: | ---: | ---: |
| 5 | 0.008 | 0.007 |
| 15 | 0.024 | 0.024 |
| 30 | 0.045 | 0.047 |

Each pass simulated one frame of the same visibility and eastward clearance checks.
These are means over 1,000 passes, excluding movement, AI, animation and rendering.
Separately, the live tile handler with 21 forced followers took 35 ms in 600 frames
(0.058 ms/frame, 6 ms peak), including discovery. This was before the final loot
and diagonal clearance changes.

- In a 21 by 21 area, isCouldSee returned 63 squares and isCanSee returned 42.
  Of the 63, 18 had light below 0.1. Behind the player, (97,327,2) gave true/false
  at zero light. After turning toward it, both returned true at 0.898.
  From (78,318,2), both saw through the window to (80,318,2) and rejected
  (80,319,2) around the corner. Use isCanSee for the nearest living local player
  on the floor. Check both ends of each step. A visible follower at (105,328,2)
  held tile 26 and its position for 100 forced updates.
- A hidden follower moved from (104,324,2) to (104,325,2). The closed door to
  (104,326,2) blocked touch, movement and a bat. After five seconds of simulated
  waiting the follower stepped back, then returned. It never opened the door.
- In reach, a kitchen knife left the tile intact. A bat removed it and left one
  container. Triggering OnWeaponSwingHitPoint with a bat also removed a sleeping
  tile. A separate touch raised panic by 35 and food sickness by 20 and left two
  items in the prototype container.

## Open

- I chose 1 in 40 for ordinary turners. Strange floors use 1 in 10. The first
  roll stays in object mod data. Verify persistence after a cold save and reload.
- The searchable pile uses a named cloth satchel. Clothes approximate the twelve
  sprite outfits. Colours and accessories can differ. Check sound volume and
  normal mouse swings in play. The handler emits a radius-30 noise for blunt hits.
- Steps stay on one floor and avoid stairs. Local movement can stall at furniture
  or return to the same door. Test clutter and stairs further. Check darkness
  without the player's light and compare low-light rendering with isCanSee.
- Network play, bullet damage, fire and explosions remain untested and have no
  dedicated handlers. Compare full engine frame times if revisiting zombies.
