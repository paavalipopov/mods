# Task: light switches where one looks for them

**Done and merged on January 1.** The results are in `DECISIONS.md`, 075, and `Previews/switches.png` shows a floor before and after.

A small job for a second developer (Codex), on the branch `switches` from `main`. It doesn't need the game. Last changed: December 31, 2026.

Codex noticed in the radio plant that a switch sometimes hangs over low furniture, or several squares from the door. Pavel has found the same while playing: in a storage room, at the entrance to the roof, at the two entrances on А. In the dark one has to find a switch quickly.

## Files

- **Yours:** `Tools/switches.py`, and a new `Tools/test_switches.py`.
- **Small changes**, if it can't be solved there: the order in which a room is furnished (`Tools/khrusch_rooms.py`, `Tools/khrusch_places.py`), so that one square of wall beside the door stays free.
- **Hands off:** everything else, and the signature of `place()` and `place_in()`.

## What

1. **Measure first.** Build the plan of the whole block (`khrusch_block.standard(23, seed="khrusch", endless=True)`, cell by cell with `build_cell`) and list every room with its switch: how many squares from the nearest door, on which side of it, over furniture or not, how much of it is covered, at the very end of a wall or not. Write down the numbers, and which kinds of room are the worst.
2. **Then improve it.** A switch belongs beside the door, on the side where it opens, one or two squares away, on a wall we see (north or west), not at the very end of that wall, with nothing in front of it.
3. Where the wall with the door can't be seen, take the nearest wall that can.
4. **Measure again** with the same script.

## Done when

- At least 95 percent of all switches are within two squares of a door, none hangs over furniture, and none is covered by more than a quarter. If that can't be reached for some kind of room, say why.
- `check.check` finds nothing in the whole block, and the same seed still gives the same block.
- Below, under "Results": the two tables, before and after, and pictures of five bad places before and after.

## Results

The share within two squares rose from 85.69% to 95.61%. The number over furniture fell by 77,526. Neither obstruction target reached zero.

Run `python test_switches.py --out .cache/final --check --repeat --jobs 3` from Tools. The baseline used the same measurement code on 65084cb. All 49 cells passed the layout and route checks and repeated with the same seed. All 49 CSV files matched a separate measurement byte for byte.

Each row in the CSV gives the wall, relative door position, furniture and projected sprite coverage. Distance counts horizontal and vertical steps to the nearest inside door square in the connected room. Zero includes a switch on the return wall at the door. Two switches in each run have no door in that footprint and count only towards the total. Tables show selected groups plus the complete total. A bathroom switch can move into the same flat's hall when both share a circuit. The group counts then change.

### Before

| Room group | Count | Within two | Share | Farther | Over furniture | >25% hidden | Wall end |
|---|---:|---:|---:|---:|---:|---:|---:|
| All | 364,414 | 312,279 | 85.69% | 52,133 | 122,578 | 299 | 5,450 |
| khruschroom | 75,581 | 62,479 | 82.66% | 13,102 | 30,407 | 0 | 2,191 |
| kitchen | 74,347 | 59,072 | 79.45% | 15,275 | 28,223 | 0 | 0 |
| bathroom | 75,306 | 74,743 | 99.25% | 563 | 52,763 | 0 | 54 |
| khruschhall | 73,549 | 73,549 | 100.00% | 0 | 4,368 | 0 | 44 |
| hall | 25,183 | 18,328 | 72.78% | 6,855 | 19 | 29 | 0 |
| stairwell | 14,400 | 6,759 | 46.94% | 7,641 | 0 | 0 | 0 |
| storageunit | 4,090 | 3,292 | 80.49% | 798 | 798 | 0 | 1,032 |
| janitor | 3,648 | 2,675 | 73.33% | 973 | 14 | 0 | 888 |
| laundry | 3,560 | 1,884 | 52.92% | 1,676 | 1,730 | 0 | 3 |
| garbage | 3,456 | 1,770 | 51.22% | 1,686 | 1,686 | 0 | 0 |
| office | 933 | 505 | 54.13% | 428 | 111 | 0 | 38 |
| library | 128 | 76 | 59.38% | 52 | 86 | 68 | 0 |
| hallway | 325 | 241 | 74.15% | 84 | 81 | 54 | 24 |

### After

| Room group | Count | Within two | Share | Farther | Over furniture | >25% hidden | Wall end |
|---|---:|---:|---:|---:|---:|---:|---:|
| All | 364,414 | 348,414 | 95.61% | 15,998 | 45,052 | 149 | 95,840 |
| khruschroom | 75,721 | 75,721 | 100.00% | 0 | 23,292 | 0 | 19,201 |
| kitchen | 74,347 | 74,347 | 100.00% | 0 | 15,227 | 22 | 28,217 |
| bathroom | 42,780 | 42,762 | 99.96% | 18 | 4,422 | 0 | 15,889 |
| khruschhall | 105,935 | 105,935 | 100.00% | 0 | 167 | 0 | 21,596 |
| hall | 25,183 | 18,275 | 72.57% | 6,908 | 19 | 29 | 0 |
| stairwell | 14,400 | 6,759 | 46.94% | 7,641 | 0 | 0 | 0 |
| storageunit | 4,090 | 4,090 | 100.00% | 0 | 0 | 0 | 1,830 |
| janitor | 3,648 | 3,645 | 99.92% | 3 | 0 | 0 | 1,858 |
| laundry | 3,560 | 3,560 | 100.00% | 0 | 1,632 | 0 | 1,679 |
| garbage | 3,456 | 3,328 | 96.30% | 128 | 128 | 0 | 1,558 |
| office | 933 | 809 | 86.71% | 124 | 26 | 0 | 399 |
| library | 128 | 110 | 85.94% | 18 | 0 | 0 | 42 |
| hallway | 325 | 241 | 74.15% | 84 | 81 | 54 | 24 |

### Remaining limits

- Fixed placements bypass the selector. The stairwell group alone has 7,641 distant switches, including 576 at roof access. Revising entrance and roof templates requires changes outside this task. Long corridors also have few near walls.
- A clear wall near the door often ends at a corner. Prioritizing visibility and distance raised the wall-end count from 5,450 to 95,840. The plan gives the door position and wall but no hinge side.
- Furniture includes low objects. Sofas account for 16,658 overlaps and counters for 15,221. Fitted kitchens, bathrooms and laundry rooms often need a different layout to free a visible wall. The selector can remove a blocking shelf but keeps fixed appliances and beds.
- More than a quarter of the sprite remains covered in hallway (54), khruschsalon (44), hall (29) and kitchen (22). The selector cannot reserve space against all later furnishing or change every fixed placement. Coverage is a render estimate. Confirm interaction and darkness in game.

### Before and after

The circles mark the switches in matched Python renders.

![Storage](Previews/switch_storage.png)
![Library](Previews/switch_library.png)
![Kitchen](Previews/switch_kitchen.png)
![Bathroom](Previews/switch_bathroom.png)
![Hall](Previews/switch_hall.png)
