"""What the game's main thread does while runs.lua walks: reads a recording of Java's own profiler (JFR).

    python3 profile.py khrusch.jfr console.txt                  # how much of the time each kind of work takes
    python3 profile.py khrusch.jfr console.txt --below KEY      # what happens below frames with KEY in their name

To make a recording, start the game with
    -XX:StartFlightRecording=settings=profile,filename=C:\\Users\\...\\khrusch.jfr,dumponexit=true,maxsize=250m
(KhruschTest.bat: put that line into khrusch_options.txt) and send it runs.lua with CLOSE. It says in console.txt
when each run begins and ends. Needs the jfr tool of a JDK. --clock: JFR takes the speed in a processor's name for
that of its clock; on the test laptop its time runs 1.125 times too fast."""
import argparse
import collections
import datetime
import re
import subprocess

# The first of these whose words are all in the stack
KINDS = [("the list of all rooms", ["IsoMetaGrid.savePart"]),
         ("loot: OnFillContainer", ["ItemPickerJava.fillContainer", "LuaEventManager.triggerEvent"]),
         ("loot", ["ItemPickerJava.fillContainer"]),
         ("chunks: squares", ["IsoChunk.loadInMainThread"]),
         ("chunks: the rest", ["IsoChunkMap.update"]),
         ("chunks: unloading", ["removeFromWorld"]),
         ("new zombies", ["VirtualZombieManager.createRealZombieAlways"]),
         ("scripts", ["LuaEventManager.triggerEvent"]),
         ("drawing", ["GameWindow.renderInternal"]),
         ("zombies", ["IsoZombie"]),
         ("windows and buttons", ["UIManager"]),
         ("light", ["LightingThread"]),
         ("everything else", [])]


def seconds(line):
    h, m, s, year, month, day = re.search(r"= (\d+):(\d+):([\d.]+) \((\d+)-(\d+)-(\d+)\)", line).groups()
    t = datetime.datetime(int(year), int(month), int(day), int(h), int(m), int(float(s)))
    return t.timestamp() + float(s) % 1


def samples(path, thread):
    """(time, stack from the top frame down) of each sample of a thread"""
    out = subprocess.Popen(["jfr", "print", "--events", "jdk.ExecutionSample,jdk.NativeMethodSample",
                            "--stack-depth", "64", path], stdout=subprocess.PIPE, text=True, errors="replace")
    t = who = stack = None
    for line in out.stdout:
        x = line.strip()
        if x.startswith("startTime"):
            t = seconds(x)
        elif x.startswith("sampledThread"):
            who = re.search(r'"([^"]*)"', x)[1]
        elif x == "stackTrace = [":
            stack = []
        elif stack is not None and x == "]":
            if who == thread:
                yield t, stack
            stack = None
        elif stack is not None and x != "...":
            stack.append(re.sub(r"\(.*|\s+line:.*", "", x).replace("zombie.", ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("recording")
    ap.add_argument("console")
    ap.add_argument("--below", metavar="KEY")
    ap.add_argument("--depth", type=int, default=8)
    ap.add_argument("--cut", type=float, default=0.3, help="leave out what takes less, in percent")
    ap.add_argument("--clock", type=float, default=1.0)
    ap.add_argument("--utc", type=float, default=0, help="hours from this machine's time zone to the game's")
    a = ap.parse_args()

    marks = collections.OrderedDict()
    for line in open(a.console, encoding="utf8", errors="replace"):
        m = re.search(r"KHRUSCHLAB: clock (.+) (begins|ends) (\d+)", line)
        if m:
            marks.setdefault(m[1], {})[m[2]] = int(m[3]) / 1000
    info = subprocess.run(["jfr", "print", "--events", "jdk.ActiveRecording", a.recording], capture_output=True,
                          text=True).stdout
    start = seconds(next(x for x in info.splitlines() if "recordingStart" in x))
    stacks = collections.defaultdict(list)
    for t, stack in samples(a.recording, "MainThread"):
        t = start + (t - start) / a.clock - a.utc * 3600
        for name, m in marks.items():
            if m.get("begins", 1e18) <= t <= m.get("ends", 0):
                stacks[name].append(stack)
    everything = [s for run in stacks.values() for s in run]
    print(", ".join(f"{name}: {len(s)} samples" for name, s in stacks.items()))
    if not everything:
        raise SystemExit("no samples in the runs: is --utc right, and --clock?")

    if a.below:
        tree, found = {}, 0
        for stack in everything:
            way = stack[::-1]
            at = next((i for i, f in enumerate(way) if a.below in f), None)
            if at is not None:
                found += 1
                node = tree
                for f in way[at:at + a.depth]:
                    node = node.setdefault(f, [0, {}])
                    node[0] += 1
                    node = node[1]
        print(f"{found / len(everything) * 100:.1f}% of the time")

        def show(node, depth):
            for f, (n, below) in sorted(node.items(), key=lambda kv: -kv[1][0]):
                if n / len(everything) * 100 >= a.cut:
                    print(f"{'  ' * depth}{n / len(everything) * 100:5.1f}% {f}")
                    show(below, depth + 1)
        show(tree, 0)
        return
    names = list(stacks)
    count = {name: collections.Counter(next(k for k, words in KINDS if all(any(w in f for f in s) for w in words))
                                       for s in stacks[name]) for name in names}
    print(f"{'percent of the time':26s}" + "".join(f"{n[:16]:>18s}" for n in names))
    for kind, _ in KINDS:
        print(f"{kind:26s}" + "".join(f"{count[n][kind] / len(stacks[n]) * 100:18.1f}" for n in names))


if __name__ == "__main__":
    main()
