"""Summarize the optional runs.lua baseline. Distance estimates use LAB.put at 5 squares/s."""
from collections import defaultdict
from pathlib import Path
from statistics import median
import argparse
import re


def read(log):
    runs = defaultdict(list)
    starts, totals, ends, counts = {}, {}, {}, {}
    for line in Path(log).read_text(encoding="utf8", errors="replace").splitlines():
        if "KHRUSCHLAB: " not in line:
            continue
        text = line.split("KHRUSCHLAB: ", 1)[1]
        m = re.match(r"clock run (\d+) (begins|ends) (\d+)", text)
        if m:
            (starts if m[2] == "begins" else ends)[int(m[1])] = int(m[3])
        m = re.match(r"run (\d+) total squares (\d+) startX (\d+)", text)
        if m:
            totals[int(m[1])] = int(m[2]), int(m[3])
        m = re.match(r"run (\d+): (\d+) frames", text)
        if m:
            counts[int(m[1])] = int(m[2])
        m = re.match(r"frames run (\d+) (.+)", text)
        if m:
            runs[int(m[1])].extend(tuple(map(int, item.split("/"))) for item in m[2].split())
    if set(runs) != set(range(1, 9)):
        raise ValueError("expected eight routes")
    for k, frames in sorted(runs.items()):
        squares, x = totals[k]
        elapsed = sum(ms for ms, _ in frames)
        # The begin marker is logged before the stopwatch starts.
        if len(frames) != counts[k] or sum(n for _, n in frames) != squares or not 0 <= ends[k]-starts[k]-elapsed <= 250:
            raise ValueError(f"incomplete run {k}")
        yield k, frames, x, ends[k]-elapsed


def summary(frames):
    ms = [t for t, _ in frames]
    return [len(ms), median(ms), max(ms), *(sum(t > limit for t in ms) for limit in (50,100,200)),
            sum(n for _,n in frames)]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("console")
    args = ap.parse_args()
    groups = defaultdict(list)
    print("run frames median worst >50 >100 >200 loaded")
    for k, frames, x, start in read(args.console):
        print(k, *summary(frames))
        groups["fresh" if k <= 4 else "repeat"].extend(frames)
        # A delayed frame belongs to the last requested position, before the stall.
        elapsed = 0
        phase = [0] * 8
        for ms, loaded in frames:
            pos = int(x + 0.5 + elapsed / 200)
            if ms > 50:
                phase[pos % 8] += 1
            elapsed += ms
        print("  >50 ms by estimated x modulo 8", phase)
    for label, frames in groups.items():
        print(label, *summary(frames))


if __name__ == "__main__":
    main()
