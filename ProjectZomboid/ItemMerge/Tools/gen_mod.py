"""Generate the Item Merge mod's data files from the reviewed decisions.

Input: changes.json (export_changes.py, from the review sheet's Changes tab), and the
vanilla scripts and item names under data/pz. Outputs under the mod folder given as argv[1].
"""
import collections
import glob
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PZ = os.path.join(HERE, "data", "pz")
MOD = sys.argv[1]

decisions = json.load(open(os.path.join(HERE, "changes.json")))
items = json.load(open(os.path.join(HERE, "items.json")))

MERGE = {away: m["keep"] for m in decisions["merge"] for away in m["away"]}
# A kept item that is itself merged away hands its items on (champagne -> wine glass -> drinking glass).
for away in MERGE:
    seen = {away}
    while MERGE[away] in MERGE:
        if MERGE[away] in seen:
            raise SystemExit("merge loop at %s" % away)
        seen.add(MERGE[away])
        MERGE[away] = MERGE[MERGE[away]]
# Kept item -> its merged-away items, sorted, so the order of the sheet's rows never changes the output.
MERGED_INTO = collections.defaultdict(list)
for away in sorted(MERGE):
    MERGED_INTO[MERGE[away]].append(away)

# ---------- Hide groups and removals ----------

FILTER_ORDER = ("Jewelry", "Underwear", "Cosmetics", "Novelty", "Keepsakes", "Clutter")
groups = collections.defaultdict(list)
for key, listed in decisions["hide"].items():
    groups[key].extend(listed)
removed = list(decisions["remove"])
groups["Clutter"].extend(removed)


def move_to_group(item_id, key):
    """An item sits in one filter group only."""
    for other in FILTER_ORDER:
        if item_id in groups[other]:
            groups[other].remove(item_id)
    groups[key].append(item_id)


# Merged-away items follow their kept item: they would spawn as it, so they stop spawning
# with it, and copies not converted yet hide with it.
propagated = []
removed_set = set(removed)
for away, kept in sorted(MERGE.items()):
    if kept in removed_set and away not in removed_set:
        removed.append(away)
        removed_set.add(away)
        move_to_group(away, "Clutter")
        propagated.append("%s removed with %s" % (away, kept))
        continue
    kept_group = next((key for key in FILTER_ORDER if kept in groups[key]), None)
    away_group = next((key for key in FILTER_ORDER if away in groups[key]), None)
    if kept_group and not away_group:
        groups[kept_group].append(away)
        propagated.append("%s hidden with %s (%s)" % (away, kept, kept_group))

# ---------- Tag unions ----------

# Tags that describe what an item is made of or how it spawns, not what it can do.
# Spawn-behaviour tags (what a bag spawns filled with) stay with their own item too, and so do
# tags that take something away: unreadable paper, and naming a found item after its zombie.
MATERIAL_TAG = re.compile(r"^base:(smeltable|hasmetal|.*scrap|scrap|ismemento|ignorezombiedensity|crude"
                          r"|isfirefuel|isfiretinder|repairwith|ripclothing|canbedyed|forge_"
                          r"|spawnfullunlesslaundry|neverempty|alwayshasstuff|bagsfillexception|firearmloot|new$"
                          r"|uninteresting$|applyownername$)")


def tag_list(item_id):
    return [t.strip() for t in items[item_id]["fields"].get("Tags", "").split(";") if t.strip()]


tag_changes = {}
for kept, aways in MERGED_INTO.items():
    own = tag_list(kept)
    extra = []
    for away in aways:
        for tag in tag_list(away):
            if tag not in own and tag not in extra and not MATERIAL_TAG.match(tag):
                extra.append(tag)
    if extra:
        tag_changes[kept] = own + extra

# ---------- Cooking uses ----------

# The kept food takes every evolved recipe (cooking use) of the food merged into it that it lacks.
def evolved(item_id):
    return [part.strip() for part in items[item_id]["fields"].get("EvolvedRecipe", "").split(";") if part.strip()]


evolved_changes, evolved_added = {}, {}
for kept, aways in MERGED_INTO.items():
    own = evolved(kept)
    known = {part.split(":")[0].strip().lower() for part in own}
    extra = []
    for away in aways:
        for part in evolved(away):
            key = part.split(":")[0].strip().lower()
            if key not in known:
                known.add(key)
                extra.append(part)
    if extra:
        evolved_changes[kept] = own + extra
        evolved_added[kept] = [part.split(":")[0] for part in extra]

# ---------- Fluids ----------

# A container that picks a random fluid from a list stops picking one that merges into another
# fluid on the same list (water bottles: seltzer -> water).
WATER = {away: w["keep"] for w in decisions["water"] for away in w["away"]}


def fix_fluids(block, changes):
    def fix(m):
        listed = re.findall(r"\bfluid\s*=\s*(\w+)\s*:", m.group(2))
        drop = [f for f in listed if f in WATER and WATER[f] in listed]
        if not drop:
            return m.group(0)
        changes.append("fluids -" + ",".join(drop))
        lines = [line for line in m.group(2).split("\n")
                 if not re.match(r"\s*fluid\s*=\s*(%s)\s*:" % "|".join(drop), line)]
        return m.group(1) + "\n".join(lines) + m.group(3)
    return re.sub(r"(\bFluids\s*\{)(.*?)(\})", fix, block, flags=re.S)


# ---------- Script blocks ----------


def blocks(text, keyword):
    """Yield (name, start, end) for each `keyword Name { ... }` block, braces matched."""
    for match in re.finditer(r"^[ \t]*%s[ \t]+(\w+)\s*\{" % keyword, text, re.M):
        depth, i = 0, match.end() - 1
        while i < len(text):
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        yield match.group(1), match.start(), i + 1


item_sources, item_spans = {}, {}
for path in glob.glob(os.path.join(PZ, "items", "*.txt")):
    text = open(path, encoding="utf-8").read()
    for name, start, end in blocks(text, "item"):
        item_sources[name] = text[start:end]
        item_spans[name] = (path, start, end)

# Patched blocks per vanilla script file: {path: [(start, end, new_block)]}. The game merges a
# second definition with the same name into the first (a recipe would get its inputs twice),
# so the mod ships whole patched copies of these files at the game's own paths instead.
file_patches = collections.defaultdict(list)

# Fields naming the item something turns into when used, emptied, put out, cooked or rotten.
REPLACE_FIELD = re.compile(r"^(\s*)(ReplaceOn(?:Use|Deplete|Extinguish|Cooked|Rotten))(\s*=\s*)(Base\.)?(\w+)(.*)$", re.M)


def replace_to_kept(block, changes):
    """Point ReplaceOn... fields at the kept item, so nothing turns into a merged-away item."""
    def fix(m):
        kept = MERGE.get(m.group(5))
        if not kept:
            return m.group(0)
        changes.append("%s %s->%s" % (m.group(2), m.group(5), kept))
        return "%s%s%s%s%s%s" % (m.group(1), m.group(2), m.group(3), m.group(4) or "", kept, m.group(6))
    return REPLACE_FIELD.sub(fix, block)


item_overrides, item_log = [], []
for name in sorted(set(tag_changes) | set(evolved_changes) | {i for i in item_sources if i not in MERGE}):
    block = item_sources[name]
    changes = []
    if name in evolved_changes:
        line = "EvolvedRecipe = %s," % ";".join(evolved_changes[name])
        if re.search(r"^\s*EvolvedRecipe\s*=", block, re.M):
            block = re.sub(r"^(\s*)EvolvedRecipe\s*=.*$", lambda m: m.group(1) + line, block, count=1, flags=re.M)
        else:
            block = re.sub(r"\{", "{\n        %s" % line, block, count=1)
        changes.append("evolved recipes +" + ",".join(evolved_added[name]))
    block = fix_fluids(block, changes)
    if name in tag_changes:
        line = "Tags = %s," % ";".join(tag_changes[name])
        if re.search(r"^\s*Tags\s*=", block, re.M):
            block = re.sub(r"^(\s*)Tags\s*=.*$", lambda m: m.group(1) + line, block, count=1, flags=re.M)
        else:
            block = re.sub(r"\{", "{\n        %s" % line, block, count=1)
        changes.append("tags")
    block = replace_to_kept(block, changes)
    if changes:
        item_overrides.append(block)
        path, start, end = item_spans[name]
        file_patches[path].append((start, end, block))
        item_log.append("%s: %s" % (name, "; ".join(changes)))

# ---------- Recipes ----------


def full(item_id):
    return "Base." + item_id


recipe_overrides, recipe_log = [], []
recipe_files = glob.glob(os.path.join(PZ, "recipes", "*.txt"))
# Every entity file: pottery keeps its recipes in "cratRecipes", workstations in their own files.
recipe_files += glob.glob(os.path.join(PZ, "entities", "**", "*.txt"), recursive=True)
for path in sorted(recipe_files):
    text = open(path, encoding="utf-8").read()
    for name, start, end in blocks(text, "craftRecipe"):
        original = text[start:end]
        block = original
        changes = []

        # Inputs: a bracket list naming a merged-away item also accepts its kept item.
        # Entries with a count (2:Base.X) are left alone: those lists are by-name material
        # (smelting) inputs, and adding the kept item there would make it a new metal source.
        def fix_input(match):
            names = match.group(2).split(";")
            added = []
            for n in names:
                kept = MERGE.get(n.replace("Base.", ""))
                if kept and full(kept) not in names and full(kept) not in added:
                    added.append(full(kept))
            if added:
                changes.append("input +" + ",".join(added))
            return match.group(1) + "[" + ";".join(names + added) + "]"

        inputs = re.search(r"\binputs\s*\{(.*?)\n\s*\}", block, re.S)
        if inputs:
            # Item lists only: a fluid list ("-fluid 0.1 [Vodka;Whiskey]") names fluids, some of which
            # share an id with a bottle item, and tags[], flags[] and mappers[] name no items.
            new_inputs = re.sub(r"(\bitem\s+[\d.]+\s+)\[([^\]]+)\]", fix_input, inputs.group(1))
            block = block[:inputs.start(1)] + new_inputs + block[inputs.end(1):]

        # Outputs and mapper results: produce the kept item instead.
        def fix_output(match):
            kept = MERGE.get(match.group(1))
            if not kept:
                return match.group(0)
            changes.append("output %s->%s" % (match.group(1), kept))
            return full(kept)

        outputs = re.search(r"\boutputs\s*\{(.*?)\n\s*\}", block, re.S)
        if outputs:
            new_outputs = re.sub(r"Base\.(\w+)", fix_output, outputs.group(1))
            block = block[:outputs.start(1)] + new_outputs + block[outputs.end(1):]

        for mapper_name, ms, me in list(blocks(block, "itemMapper")):
            mapper = block[ms:me]
            lines = mapper.split("\n")
            sources = set(re.findall(r"=\s*Base\.(\w+)", mapper))
            new_lines = []
            for line in lines:
                default = re.match(r"^(\s*default\s*=\s*)Base\.(\w+)(.*)$", line)
                if default and default.group(2) in MERGE:
                    # The result when no listed input matches.
                    changes.append("mapper default %s->%s" % (default.group(2), MERGE[default.group(2)]))
                    new_lines.append("%sBase.%s%s" % (default.group(1), MERGE[default.group(2)], default.group(3)))
                    continue
                m = re.match(r"^(\s*)Base\.(\w+)(\s*=\s*)Base\.(\w+)(.*)$", line)
                if not m:
                    new_lines.append(line)
                    continue
                indent, target, eq, source, rest = m.groups()
                if target in MERGE:
                    changes.append("mapper output %s->%s" % (target, MERGE[target]))
                    target = MERGE[target]
                new_lines.append("%sBase.%s%sBase.%s%s" % (indent, target, eq, source, rest))
                kept = MERGE.get(source)
                if kept and kept not in sources:
                    # The input now accepts the kept item; give it the same result.
                    sources.add(kept)
                    changes.append("mapper +%s" % kept)
                    new_lines.append("%sBase.%s%sBase.%s%s" % (indent, target, eq, kept, rest))
            block = block[:ms] + "\n".join(new_lines) + block[me:]

        if block != original:
            recipe_overrides.append(block)
            file_patches[path].append((start, end, block))
            recipe_log.append("%s (%s): %s" % (name, os.path.relpath(path, PZ), "; ".join(changes)))

# ---------- Write ----------


def lua_list(values, indent="    "):
    return "{\n" + "".join('%s    "Base.%s",\n' % (indent, v) for v in sorted(set(values))) + indent + "}"


version = open(os.path.join(PZ, "VERSION.txt")).read().split()[0]
data = ["-- Generated by ProjectZomboid/ItemMerge/Tools/gen_mod.py from the review sheet. Do not edit by hand.",
        "ItemMerge = ItemMerge or {}", "",
        "-- Game build the patched script files under media/scripts/generated were copied from.",
        'ItemMerge.BuiltFor = "%s"' % version, "",
        "-- Merged-away item -> kept item.",
        "ItemMerge.Merge = {"]
data += ['    ["Base.%s"] = "Base.%s",' % (away, MERGE[away]) for away in sorted(MERGE)]
# Bags fill with themed contents by their own type, so they spawn as themselves
# and are converted afterwards with their contents.
spawn_as_is = [away for away in MERGE if items[away]["fields"].get("ItemType") == "base:container"]
data += ["}", "", "-- Merged-away bags that still spawn as themselves; conversion keeps their contents.",
         "ItemMerge.SpawnAsIs = " + lua_list(spawn_as_is, "")]
data += ["", "-- Stops spawning as loot while the Remove clutter sandbox option is on.", "ItemMerge.Removed = " + lua_list(removed, ""), "",
         "-- Filter groups: left out of loot windows while the player's switch for the group is on.",
         "ItemMerge.Filters = {"]
for key in FILTER_ORDER:
    data.append("    %s = %s," % (key, lua_list(groups[key])))
data.append("}")

lua_dir = os.path.join(MOD, "media", "lua", "shared", "ItemMerge")
os.makedirs(lua_dir, exist_ok=True)
open(os.path.join(lua_dir, "ItemMergeData.lua"), "w").write("\n".join(data) + "\n")

# Kept items still named after one of their variants get a plain name. Each mod's Translate
# files are merged into the game's key by key, so this file lists only the renamed items.
game_names = json.load(open(os.path.join(PZ, "translate", "ItemName.json"), encoding="utf-8"))
renames = {}
for item_id, name in sorted(decisions["rename"].items()):
    if "Base." + item_id not in game_names:
        raise SystemExit("the game has no name for %s" % item_id)
    if item_id in MERGE:
        raise SystemExit("%s is merged away; rename its kept item instead" % item_id)
    renames["Base." + item_id] = name
translate_dir = os.path.join(MOD, "media", "lua", "shared", "Translate", "EN")
os.makedirs(translate_dir, exist_ok=True)
with open(os.path.join(translate_dir, "ItemName.json"), "w", encoding="utf-8", newline="\n") as f:
    f.write(json.dumps(renames, indent=4, ensure_ascii=False) + "\n")

# Patched copies of the game's script files, at the paths the game loads them from.
generated = os.path.join(MOD, "media", "scripts", "generated")
shutil.rmtree(generated, ignore_errors=True)
for path, patches in sorted(file_patches.items()):
    text = open(path, encoding="utf-8").read()
    newline = "\r\n" if "\r\n" in text else "\n"
    for start, end, block in sorted(patches, reverse=True):
        text = text[:start] + block.replace("\r\n", "\n").replace("\n", newline) + text[end:]
    rel = os.path.relpath(path, PZ)
    header = ("/* Item Merge and Hide: the game's %s from %s with merged items patched in. Generated by "
              "ProjectZomboid/ItemMerge/Tools/gen_mod.py; rebuild after every game update. */%s" % (rel.replace(os.sep, "/"), version, newline))
    out = os.path.join(generated, rel)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="") as f:
        f.write(header + text)
open(os.path.join(HERE, "recipe_changes.txt"), "w").write("\n".join(recipe_log) + "\n")
open(os.path.join(HERE, "item_changes.txt"), "w").write("\n".join(item_log) + "\n")

print("follow their kept item:", *propagated, sep="\n    ")
print("renamed:", len(renames))
print("bags converted after spawning:", len(spawn_as_is))
print("merged away:", len(MERGE), "removed:", len(removed),
      "filters:", {k: len(groups[k]) for k in FILTER_ORDER})
print("item overrides:", len(item_overrides), "recipe overrides:", len(recipe_overrides),
      "in", len(file_patches), "patched game files")
