"""List merges whose away and kept items are made of different metals (smelting or scrap tags)."""
import collections
import glob
import json
import os
import re

items = json.load(open("items.json"))
spawns = json.load(open("spawns.json"))
changes = json.load(open("changes.json"))
MERGE = {a: m["keep"] for m in changes["merge"] for a in m["away"]}
for a in MERGE:
    while MERGE[a] in MERGE:
        MERGE[a] = MERGE[MERGE[a]]


def metal(i):
    found = set()
    for t in items[i]["fields"].get("Tags", "").lower().split(";"):
        t = t.strip().replace("base:", "")
        if t.startswith("smeltablesteel") or t == "scraplargesteel":
            found.add("steel")
        elif t.startswith("smeltableiron"):
            found.add("iron")
        elif t.endswith("goldscrap"):
            found.add("gold")
        elif t.endswith("silverscrap"):
            found.add("silver")
        elif "copper" in t and "scrap" in t:
            found.add("copper")
        elif t.startswith("scrapaluminum"):
            found.add("aluminum")
    return "/".join(sorted(found)) or "-"


# Which items a recipe can produce (outputs and mapper targets).
produced = collections.defaultdict(set)
for path in glob.glob("data/pz/entities/**/*.txt", recursive=True) + glob.glob("data/pz/recipes/*.txt"):
    text = open(path, encoding="utf-8", errors="ignore").read()
    for m in re.finditer(r"craftRecipe\s+(\w+)\s*\{", text):
        body = text[m.end():m.end() + 6000]
        nxt = re.search(r"\n\s*craftRecipe\s", body)
        body = body[:nxt.start()] if nxt else body
        outs = re.search(r"\boutputs\s*\{(.*?)\n\s*\}", body, re.S)
        names = set(re.findall(r"Base\.(\w+)", outs.group(1))) if outs else set()
        names |= set(re.findall(r"^\s*Base\.(\w+)\s*=", body, re.M))
        for n in names:
            produced[n].add(m.group(1))

REPLACE = ("ReplaceOnUse", "ReplaceOnExtinguish", "ReplaceOnDeplete", "ReplaceOnCooked", "ReplaceOnRotten",
           "ReplaceOnUseOn", "ReplaceTypes")


def returns(i):
    out = []
    for k, v in items[i]["fields"].items():
        if k in REPLACE or k.lower().startswith("replace"):
            for n in re.findall(r"(?:Base\.)?([A-Za-z_][\w]*)", str(v)):
                if n in items:
                    out.append((k, n))
    return out


print("== direct metal changes ==")
for a, k in sorted(MERGE.items()):
    ma, mk = metal(a), metal(k)
    if ma != mk:
        print("%-28s %-12s -> %-26s %-8s loot=%6.1f made by: %s" % (
            a, ma, k, mk, spawns.get(a, {}).get("weight", 0), ",".join(sorted(produced.get(a, ())))[:70]))

print("\n== metal changes through what an item turns into (ReplaceOn...) ==")
for a, k in sorted(MERGE.items()):
    ra = {f: MERGE.get(n, n) for f, n in returns(a)}
    rk = {f: MERGE.get(n, n) for f, n in returns(k)}
    for f in set(ra) | set(rk):
        x, y = ra.get(f), rk.get(f)
        if x != y:
            print("%-28s %s: %s (%s) vs kept %s: %s (%s)" % (
                a, f, x, x and metal(x), k, y, y and metal(y)))

print("\n== item fields still pointing at merged-away items ==")
for i, x in sorted(items.items()):
    if i in MERGE:
        continue
    for f, n in returns(i):
        if n in MERGE:
            print("  %-30s %s = %s (merges into %s)" % (i, f, n, MERGE[n]))
