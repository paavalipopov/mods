# Task: frost and steam

**Done.** Claude merged it on December 31 and connected it (now in `ProjectKhrusch_Creep.lua`; see `DECISIONS.md`, 062). The icicles hang five pixels lower now, because our walls end below the top of `on_wall`.

A job of its own for a second developer, on the branch `frost` from `main`. It doesn't need the game: it is pictures, drawn by a script. Last changed: December 31, 2026.

Near strange floors, some floors are freezing and some are far too hot (`DECISIONS.md`, 057). So far the player only says so and then feels it. Now one should see it as well.

## Read first

1. `AGENTS.md`, and `DECISIONS.md` 020, 029, 037 and 057.
2. `Tools/tile_growth.py`: plaster that grows out of walls and floors. Do yours the same way: heights lit from the upper left, strips of four squares that repeat, and an `index()` that says which tile is which.
3. `Tools/tile_chalk.py`: the puff of dust, a picture in several frames.

## Files

- **Yours:** `Tools/tile_frost.py` and `Tools/tile_steam.py`.
- **A few lines** in `Tools/build_tiles.py`, and the new tilesets in the table in `README.md`.
- **Hands off:** all other files in `Tools/`, and all Lua. Claude writes the script that puts the pictures into the world.
- Small commits, subjects of five words or fewer. Push the branch; Claude reviews it, connects it and tests it in the game.

## Cold

- **On walls:** white rime, in strips of four squares, for walls that face west and north: a thin one at the foot of the wall, a thick one that reaches halfway up, and one around a window and around a door.
- **On floors:** a thin sheet of ice with cracks, a pattern of 3 × 3 squares that repeats, and two frozen puddles.
- **Hanging down:** icicles for the upper edge of a wall, two kinds.

What is part of a wall needs a tileset without a depth map, or the game hides it behind the wall. So there are two tilesets: 52, `khrusch_frost_01`, for floors, and 53, `khrusch_frost_02`, for walls.

## Hot

- **Steam:** a jet from a pipe at the foot of a wall, facing west and north, in eight frames that run in a circle. Pale and half transparent.
- **On walls:** paint that has come off in blisters and strips, and streaks of water that ran down. Strips of four squares, as above.

Tilesets 54, `khrusch_steam_01`, for the steam, and 55, `khrusch_steam_02`, for walls.

## Rules

- The colours are those of the block: grey, pale, a little dirty. No blue ice as in a film.
- The same script always draws the same pictures.
- As few tiles as will do. A script puts them on at most 200 squares of a floor.

## Done when

`python Tools/build_tiles.py` runs, and there is one picture, `Previews/frost_and_steam.png`, with all of them on a piece of our corridor wall and floor. `Previews/custom_tiles.png`, which that script draws too, shows them alone.

## Results

Built 79 sprites. [Corridor preview](Previews/frost_and_steam.png) shows the west and north walls and both eight-frame cycles. [Tile sheet](Previews/custom_tiles.png) shows the individual sprites.

Both modules expose `index()`. Look up `(kind, q, side)` for a pair of tileset name and zero-based tile number. Use `None` for floors. Wall pairs put W first and N second.

| Tileset | Numbers | Use |
| --- | --- | --- |
| 52 · khrusch_frost_01 | 0–8, 9–10 | `ice` with q = (x % 3) + 3 × (y % 3), then `puddle` variants 0 and 1 |
| 53 · khrusch_frost_02 | 0–7, 8–15 | `thin` and `thick` with q = x % 4 on N, (−y) % 4 on W |
| 53 | 16–23, 24–27 | `door`, `window A`, `window B`, `window C` with q = 0, then `icicles` variants 0 and 1 |
| 54 · khrusch_steam_01 | 0–15 | `jet` with q = frame modulo 8. Advance by two tile numbers to keep the same facing. Each frame includes the pipe. |
| 55 · khrusch_steam_02 | 0–7, 8–15, 16–23 | `blisters`, `strips`, `streaks` in the same four-square order as rime |

**Checked on fc891b0.** Two independent renders matched byte for byte. All 79 sprites have visible pixels. The eight opening masks stayed transparent. Both jets have eight distinct frames and frame 8 matches frame 0. Only the ice and steam sets use depth maps.

**Open for Claude.** Connect the effects to hot and cold floors in Lua. Keep the 200-square limit. Use the matching rim instead of a solid strip at openings. Check the steam against characters and cutaway walls, choose a frame rate and confirm that the overlays clear on unload. No game session was used for these checks.
