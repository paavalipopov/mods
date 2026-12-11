"""Tally where each item spawns as loot, from the vanilla distribution Lua files.

Output spawns.json: {item: {"weight": total chance, "lists": {list name: chance}}}.
A list name is the nearest enclosing `Name = {` table header.
"""
import collections
import glob
import json
import os
import re

HERE = os.path.dirname(__file__)
FILES = glob.glob(os.path.join(HERE, "data", "pz", "lua_items", "*Distribution*.lua"))
FILES += glob.glob(os.path.join(HERE, "data", "pz", "vehicle_lua", "*.lua"))

HEADER = re.compile(r"^\s*\[?\"?([A-Za-z_][\w]*)\"?\]?\s*=\s*\{")
PAIR = re.compile(r"\"((?:Base\.)?[A-Za-z0-9_]+)\"\s*,\s*([0-9.]+)")
SKIP_HEADERS = {"items", "junk", "procList", "bags", "dontSpawnAmmo"}


def main():
    spawns = collections.defaultdict(lambda: {"weight": 0.0, "lists": collections.Counter()})
    for path in FILES:
        current = os.path.basename(path)
        for line in open(path, encoding="utf-8", errors="ignore"):
            code = line.split("--")[0]
            h = HEADER.match(code)
            if h and h.group(1) not in SKIP_HEADERS:
                current = h.group(1)
            for name, chance in PAIR.findall(code):
                name = name.replace("Base.", "")
                spawns[name]["weight"] += float(chance)
                spawns[name]["lists"][current] += float(chance)
    out = {k: {"weight": round(v["weight"], 2), "lists": dict(v["lists"])} for k, v in spawns.items()}
    json.dump(out, open(os.path.join(HERE, "spawns.json"), "w"), indent=1)
    print(len(out), "items with loot entries from", len(FILES), "files")


if __name__ == "__main__":
    main()
