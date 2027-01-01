"""Measure the switches in a real block, including those placed by hand.

python test_switches.py --out .cache/before
python test_switches.py --out .cache/after --check --repeat
"""
import argparse
import csv
import gc
import hashlib
import pickle
import time
import multiprocessing
from collections import Counter, defaultdict
from itertools import chain
from pathlib import Path

import check
import check_map
import khrusch_block as KB
import kit
import switches


def doors(f):
    """Index by room and by square. The two sides of a door have different inside squares."""
    index = defaultdict(list)
    for o in f.objects:
        if o.kind == "door":
            x, y = o.x, o.y
            index[x, y].append(o.dir)
            index[x-(o.dir == "W"), y-(o.dir == "N")].append("S" if o.dir == "N" else "E")
    return index


def nearest(f, index, x, y):
    # A room template can be shared by hundreds of flats. Search its connected footprint.
    room = f.room_at(x, y)
    if room is None:
        raise ValueError(f"switch outside any room at {x}, {y}")
    todo, seen = [(x, y)], {(x, y)}
    choices = []
    for a, b in todo:
        for side in index.get((a, b), ()):
            choices.append((abs(x-a) + abs(y-b), a, b, side))
        for point in ((a-1, b), (a+1, b), (a, b-1), (a, b+1)):
            if point not in seen and f.room_at(*point) is room:
                seen.add(point)
                todo.append(point)
    return min(choices, default=(-1, x, y, "-"))


FIELDS = "cell_x cell_y level x y room loot wall distance door dx dy furniture coverage end".split()


def measure(b, cx, cy):
    for z, f in enumerate(b.floors):
        index = doors(f)
        for o in f.objects:
            if o.kind != "furniture" or o.ftiles != kit.LIGHT_SWITCH:
                continue
            x, y, wall = o.x, o.y, o.orient
            room = f.room_at(x, y)
            d, a, c, side = nearest(f, index, x, y)
            items = sorted({t.ftiles.label for t, _ in f.pieces[x, y] if t.ftiles.layer == "Furniture"})
            yield (cx, cy, z, x, y, room.name, room.internal, wall, d, side, x-a, y-c,
                   "|".join(items), switches.hidden(f, x, y, wall), int(switches.at_end(f, x, y, wall)))


def fingerprint(b):
    """Compare the full in-memory plan, including wall paint omitted from BuildingEd XML."""
    return hashlib.sha256(pickle.dumps(b, protocol=5)).digest()


def build(job):
    # Cell graphs contain many cycles. Collect them between cells, not during flood-fill.
    gc.collect()
    gc.disable()
    try:
        return audit(job)
    finally:
        gc.enable()
        gc.collect()


def audit(job):
    start = time.monotonic()
    plan, cx, cy, starts, args = job
    b = KB.build_cell(plan, cx, cy)
    path = args.out / f"{cx}-{cy}.csv"
    with path.open("w", newline="", encoding="utf8") as file:
        writer = csv.writer(file)
        writer.writerow(FIELDS)
        writer.writerows(measure(b, cx, cy))
    problems, reached = [], 0
    if args.repeat:
        digest = fingerprint(b)
        del b
        gc.collect()
        b = KB.build_cell(plan, cx, cy)
        if digest != fingerprint(b):
            problems.append("second build differs")
    if args.check and any(f.objects for f in b.floors):
        layouts = []
        errors, reached = check.check(b, ground=True, lays=layouts, starts=starts)
        problems.extend(errors)
        problems.extend(check_map.ways(b, layouts, plan.origin))
    return cx, cy, reached, problems, round(time.monotonic()-start, 1)


def summary(folder):
    stats = defaultdict(Counter)
    for file in sorted(folder.glob("*.csv")):
        with file.open(encoding="utf8") as src:
            for r in csv.DictReader(src):
                d = int(r["distance"])
                for key in ("ALL", r["loot"]):
                    c = stats[key]
                    c["count"] += 1
                    c["near"] += 0 <= d <= 2
                    c["far"] += d > 2
                    c["no door"] += d < 0
                    c["furniture"] += bool(r["furniture"])
                    c["hidden"] += float(r["coverage"]) > switches.HIDDEN
                    c["end"] += int(r["end"])
    print("room count near far no-door furniture hidden end")
    for key in sorted(stats, key=lambda k: -stats[k]["count"]):
        c = stats[key]
        print(key, *(c[k] for k in ("count", "near", "far", "no door", "furniture", "hidden", "end")))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--repeat", action="store_true")
    parser.add_argument("--summary", action="store_true")
    args = parser.parse_args()
    if args.summary:
        summary(args.out)
        return
    args.out.mkdir(parents=True, exist_ok=True)
    plan = KB.standard(23, seed="khrusch", endless=True)
    starts = defaultdict(list)
    for x, y, z in chain(plan.spawns(), *plan.starts().values()):
        if z < plan.floors:
            starts[x // KB.CELL, y // KB.CELL].append((x % KB.CELL, y % KB.CELL, z))
    jobs = [(plan, x, y, starts[x, y], args) for x, y in plan.cells()]
    if plan.plants:
        import tile_power
        tile_power._kept("index")
    total, bad = 0, 0
    with multiprocessing.Pool(args.jobs) as pool:
        for x, y, count, errors, seconds in pool.imap_unordered(build, jobs):
            print(x, y, count, len(errors), errors[:3], seconds, flush=True)
            total += count
            bad += len(errors)
    print("Reached", total, "problems", bad)
    summary(args.out)
    if bad:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
