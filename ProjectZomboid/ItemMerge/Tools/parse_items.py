"""Parse Project Zomboid B42 item scripts into items.json.

Each item becomes {"file", "fields", "components", "display"}:
- fields hold top-level `Key = value` pairs,
- components hold nested blocks flattened as "Block.Key",
- display is the English name from ItemName.json.
"""
import glob
import json
import os
import re

DATA = os.path.join(os.path.dirname(__file__), "data", "pz")

ITEM_START = re.compile(r"^\s*item\s+(\w+)\s*$")
BLOCK_START = re.compile(r"^\s*(?:component\s+)?(\w+)\s*$")
KEY_VALUE = re.compile(r"^\s*([\w.]+)\s*=\s*(.*?),?\s*$")


def parse_file(path):
    items = {}
    lines = open(path, encoding="utf-8", errors="ignore").read().splitlines()
    i = 0
    while i < len(lines):
        m = ITEM_START.match(lines[i])
        if not m:
            i += 1
            continue
        name = m.group(1)
        fields, comps = {}, {}
        depth, block_stack = 0, []
        i += 1
        pending_block = None
        while i < len(lines):
            line = lines[i].split("/*")[0].strip()
            i += 1
            if line == "{":
                depth += 1
                if depth > 1:
                    block_stack.append(pending_block or "?")
                continue
            if line == "}":
                depth -= 1
                if block_stack:
                    block_stack.pop()
                if depth == 0:
                    break
                continue
            kv = KEY_VALUE.match(line)
            if kv:
                key, value = kv.group(1), kv.group(2).strip()
                if block_stack:
                    full = ".".join(block_stack) + "." + key
                    # Repeated keys such as fluid lists are joined in order.
                    comps[full] = comps[full] + ";" + value if full in comps else value
                else:
                    fields[key] = value
                continue
            bm = BLOCK_START.match(line)
            if bm:
                pending_block = bm.group(1)
        items[name] = {"file": os.path.basename(path), "fields": fields, "components": comps}
    return items


def main():
    names = json.load(open(os.path.join(DATA, "translate", "ItemName.json"), encoding="utf-8-sig"))
    items = {}
    for path in sorted(glob.glob(os.path.join(DATA, "items", "*.txt"))):
        for name, item in parse_file(path).items():
            item["display"] = names.get("Base." + name) or item["fields"].get("DisplayName") or name
            items[name] = item
    out = os.path.join(os.path.dirname(__file__), "items.json")
    json.dump(items, open(out, "w"), indent=1)
    print(len(items), "items ->", out)


if __name__ == "__main__":
    main()
