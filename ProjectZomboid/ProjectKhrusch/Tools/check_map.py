"""Check the block as it goes into the map, cell by cell: python check_map.py [--courts 33] [--cells 0,0 1,2]

Builds every cell like build_map.py, but writes nothing. Every free square of every room and every
courtyard must be reachable on foot from a stair hall of the same cell, and furniture must not overlap,
block a door or be half of a bigger piece (check.py). The middle of every corridor that hordes take must lead
from crossing to crossing, the squares where characters start must be free, and buildings may only meet where the
game bears it (Block.part)."""
import argparse
import multiprocessing
import os
import time
from collections import defaultdict
from itertools import chain

import khrusch_block as KB
import khrusch_farm
import kit
import kit_places
from check import check, edge_open, halves


def ways(b, lays, origin):
    """Where the leader of a horde can't walk. ProjectKhrusch_Hordes.lua takes every wing with a room called
    "hall" at its 40th square for a corridor, and goes along its middle."""
    out, M, C = [], KB.MODULE, KB.CROSS
    for lv in range(len(b.floors)):
        for y0 in range(origin[1] % M, b.h - C + 1, M):
            for x0 in range(origin[0] % M, b.w - C + 1, M):
                for dx, dy in ((1, 0), (0, 1)):
                    if x0 + dx * M > b.w or y0 + dy * M > b.h:
                        continue
                    line = [(x0 + (k if dx else 7), y0 + (k if dy else 7)) for k in range(C - 1, M)]
                    room = b.floors[lv].room_at(*line[41 - C])
                    if room is None or room.internal != "hall":
                        continue
                    for x, y in line[1:]:
                        s = lays[lv][x, y]
                        if s.floor is None or not edge_open(s, "W" if dx else "N"):
                            out.append(f"floor {lv}: a horde can't pass {x},{y} in {room.name}")
    return out


def one(job):
    plan, cx, cy, starts = job
    t0 = time.time()
    b, lays = KB.build_cell(plan, cx, cy), []
    if not any(f.objects for f in b.floors):
        return cx, cy, [], 0, 0
    problems, reached = check(b, ground=True, lays=lays, starts=starts)
    return cx, cy, problems + ways(b, lays, plan.origin), reached, time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--courts", type=int, default=KB.COURTS)
    ap.add_argument("--floors", type=int, default=6)
    ap.add_argument("--seed", default="khrusch")
    ap.add_argument("--no-factory", action="store_true", help="match build_map.py --no-factory")
    ap.add_argument("--endless", action="store_true", help="match build_map.py --endless")
    ap.add_argument("--cells", nargs="*", help="only these, as x,y")
    ap.add_argument('--jobs', type=int, default=min(4, os.cpu_count() or 1))
    a = ap.parse_args()
    plan = KB.standard(a.courts, a.floors, a.seed, factory=not a.no_factory, endless=a.endless)
    cells = [tuple(map(int, c.split(","))) for c in a.cells] if a.cells else plan.cells()
    starts = defaultdict(list)                  # by cell. Not on the roof, which has no rooms
    for x, y, lv in chain(plan.spawns(), *plan.starts().values()):
        if lv < plan.floors:
            starts[x // KB.CELL, y // KB.CELL].append((x % KB.CELL, y % KB.CELL, lv))
    for p in halves([kit, kit_places, khrusch_farm]):
        print("half a piece of furniture:", p)
    total, bad = 0, len(plan.parting())
    if bad:
        print(f"{bad} chunks begin where one building ends and the next one starts, e.g. {plan.parting()[:3]}")
    # Pool workers cannot start the tile renderer.
    if plan.plants:
        import tile_power
        tile_power._kept('index')
    with multiprocessing.Pool(min(a.jobs, len(cells))) as pool:
        for cx, cy, problems, reached, seconds in pool.imap(one, [(plan, *c, starts[c]) for c in cells]):
            print(f"cell {cx},{cy}: {reached} squares reached, {len(problems)} problems ({seconds:.0f}s)",
                  flush=True)
            for p in problems[:12]:
                print("   ", p)
            total, bad = total + reached, bad + len(problems)
    print(f"{total} squares reached, {bad} problems")


if __name__ == "__main__":
    main()
