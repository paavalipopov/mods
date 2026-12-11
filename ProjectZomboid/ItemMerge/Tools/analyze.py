"""Group near-duplicate B42 items per BetterSorting category and classify each group.

Inputs: items.json, spawns.json and the raw data under data/pz.
Output: groups.json, one entry per group with members, differences,
loot share, references and a suggested verdict.
"""
import collections
import glob
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
PZ = os.path.join(HERE, "data", "pz")
BS = os.path.join(PZ, "bettersort", "42", "media", "lua", "shared")

# Fields that only change looks, sounds or text, never behaviour.
COSMETIC_KEYS = re.compile(
    r"^(DisplayName|DisplayCategory|Icon\w*|IconsForTexture|\w*Model\w*|ClothingItem\w*|"
    r"\w*Sounds?|Tooltip|Color(Red|Green|Blue)|Texture\w*|WeaponSprite|PhysicsObject|"
    r"ReplaceInPrimaryHand|ReplaceInSecondHand|ReplaceInBothHands|VisualAid|BloodLocation|"
    r"Tags|EvolvedRecipeName|ResearchableRecipes|Translation\w*|StaticModelsByIndex|"
    r"WorldStaticModelsByIndex|ModelWeaponPart|PrimaryAnimMask|SecondaryAnimMask|RunAnim|"
    r"IdleAnim|ClothingItemExtra|ClothingItemExtraOption|ClothingExtraSubmenu|"
    r"SwingAnim|HitFloorSound|ImpactSound|DoorHitSound|EatType|CustomContextMenu|"
    r"FillFromDispenserSound|FillFromLakeSound|FillFromTapSound|FillFromToiletSound)$"
)


# ---------- BetterSorting categories ----------

def load_bs_lists():
    """Explicit BetterSorting lists: item -> category (later lists win)."""
    mapping = {}
    text = ""
    for path in sorted(glob.glob(os.path.join(BS, "*.lua"))):
        text += open(path, encoding="utf-8", errors="ignore").read() + "\n"
    # Drop commented-out blocks and line comments before matching.
    text = re.sub(r"--\[\[.*?\]\]", "", text, flags=re.S)
    text = re.sub(r"--[^\n]*", "", text)
    for m in re.finditer(r'category\s*=\s*"(\w+)"\s*,\s*items\s*=\s*\{(.*?)\}', text, re.S):
        cat = m.group(1)
        for name in re.findall(r'"Base\.(\w+)"', m.group(2)):
            mapping[name] = cat
    return mapping


def load_bs_clothing():
    text = open(os.path.join(BS, "ModSupport", "ModCORE.lua"), encoding="utf-8", errors="ignore").read()
    return dict(re.findall(r'\["([\w:]+)"\]\s*=\s*"(\w+)"', text))


def bs_category(item, explicit, clothing):
    """Mirror BSdynamicCats, then let explicit lists override."""
    f = item["fields"]
    base = f.get("DisplayCategory", "")
    slot = f.get("BodyLocation") or f.get("CanBeEquipped")
    cat = base
    if base in ("ZedDmg", "Wound", "Bandage"):
        cat = "TEST"
    elif slot and slot.lower() in clothing:
        cat = clothing[slot.lower()]
    elif f.get("TeachedRecipes") or f.get("LearnedRecipes"):
        if base != "Gardening":
            cat = "LitR"
    elif base == "VehicleMaintenance":
        cat = "Mech"
    elif base in ("Ammo", "WeaponPart"):
        cat = "WepAmmoMag" if f.get("MaxAmmo") else ("WepAmmo" if base == "Ammo" else "WepPart")
    elif "Weapon" in base and "Tool" not in base and f.get("ItemType") == "base:weapon":
        if f.get("Ranged", "").lower() == "true":
            cat = "WepFire"
        else:
            cats = f.get("Categories", "").lower()
            cat = "WepMelee"
            for key, value in (("axe", "WepMAxe"), ("smallblunt", "WepMBluntS"), ("blunt", "WepMBluntL"),
                               ("longblade", "WepMBladeL"), ("smallblade", "WepMBladeS"), ("spear", "WepMSpear")):
                # SMALL_BLUNT must be checked before BLUNT is matched inside it.
                if key == "blunt" and "smallblunt" in cats and "base:blunt" not in cats:
                    continue
                if key in cats:
                    cat = value
                    break
    elif base in ("Deck", "GameBoard", "GamePiece", "GameBox", "Die"):
        cat = "MediaG"
    elif base in ("Appearance", "MaleBody"):
        cat = "AppearC"
    return explicit.get(item["name"], cat)


def load_bs_labels():
    labels = json.load(open(os.path.join(BS, "Translate", "EN", "IG_UI.json"), encoding="utf-8-sig"))
    vanilla = json.load(open(os.path.join(PZ, "translate", "IG_UI.json"), encoding="utf-8-sig"))
    out = {k.replace("IGUI_ItemCat_", ""): v for k, v in vanilla.items() if k.startswith("IGUI_ItemCat_")}
    out.update({k.replace("IGUI_ItemCat_", ""): v for k, v in labels.items() if k.startswith("IGUI_ItemCat_")})
    return out


# ---------- References ----------

# Each recipe input line as the set of items it accepts, filled by load_references.
RECIPE_INPUT_LINES = []

SPAWN_LIST_PATHS = re.compile(
    r"^(shared/Foraging|server/RandomizedWorldContent|shared/Definitions|shared/VehicleZoneDefinition"
    r"|client/DebugUIs|client/Tests|shared/StashDescriptions)")


def norm_tag(tag):
    """Lua ItemTag names use underscores (RED_PEN); script tags do not (redpen)."""
    return tag.strip().lower().replace("_", "")


def load_references():
    """Count where items are named directly and where tags are required."""
    RECIPE_INPUT_LINES.clear()
    by_item = collections.defaultdict(collections.Counter)
    by_tag = collections.defaultdict(collections.Counter)
    sources = glob.glob(os.path.join(PZ, "recipes", "*.txt"))
    sources += glob.glob(os.path.join(PZ, "entities", "**", "*.txt"), recursive=True)
    sources += [os.path.join(PZ, "fixing.txt"), os.path.join(PZ, "evolvedrecipes.txt")]
    sources += glob.glob(os.path.join(PZ, "vehicles", "**", "*.txt"), recursive=True)
    mapped = collections.defaultdict(set)
    for path in sources:
        kind = "vehicle" if "/vehicles/" in path else ("fixing" if "fixing" in path else "recipe")
        block = None
        for line in open(path, encoding="utf-8", errors="ignore"):
            stripped = line.strip()
            if stripped in ("inputs", "outputs"):
                block = stripped
            mapper = re.match(r"^\s*Base\.\w+\s*=\s*(.+?),?\s*$", line)
            if mapper and kind == "recipe":
                # Right-hand side items decide which output a recipe gives.
                target = re.match(r"^\s*Base\.(\w+)", line).group(1)
                for source in re.findall(r"Base\.(\w+)", mapper.group(1)):
                    mapped[source].add(target)
                continue
            label = kind
            if kind == "recipe" and block:
                label = "recipe " + ("input" if block == "inputs" else "output")
            names = re.findall(r"Base\.(\w+)", line)
            for name in names:
                by_item[name][label] += 1
            if label == "recipe input" and names:
                RECIPE_INPUT_LINES.append(frozenset(names))
            for group in re.findall(r"tags\[([^\]]+)\]", line):
                for tag in group.split(";"):
                    by_tag[norm_tag(tag)][kind] += 1
    for line in open(os.path.join(PZ, "lua_item_refs.tsv"), encoding="utf-8"):
        ref, path = line.rstrip("\n").split("\t")
        # Lists that only spawn items are not behaviour that depends on the item.
        kind = "spawnlist" if SPAWN_LIST_PATHS.match(path) else "lua"
        by_item[ref.strip('"').replace("Base.", "")][kind] += 1
    for line in open(os.path.join(PZ, "lua_tag_refs.txt"), encoding="utf-8"):
        count, tag = line.split()
        by_tag[norm_tag("base:" + tag.replace("ItemTag.", ""))]["lua"] += int(count)
    return by_item, by_tag, mapped


# ---------- Grouping ----------

def is_hidden(fields):
    """Hidden items (makeup, wound and stubble layers) never show in inventories."""
    return any(k.lower() == "hidden" and str(v).lower() == "true" for k, v in fields.items())


def head_noun(display):
    """'Pen - Black' -> 'pen'; 'Claw Hammer' -> 'hammer'."""
    name = display.split(" - ")[0] if " - " in display else display
    name = re.sub(r"\(.*?\)", "", name).strip()
    words = re.findall(r"[A-Za-z']+", name)
    if not words:
        return display.lower()
    word = words[-1].lower()
    for suffix, repl in (("ies", "y"), ("ches", "ch"), ("shes", "sh"), ("ses", "s"), ("s", "")):
        if len(word) > 4 and word.endswith(suffix) and not word.endswith("ss"):
            word = word[: -len(suffix)] + repl
            break
    return word


def functional(item):
    sig = {k: v for k, v in item["fields"].items() if not COSMETIC_KEYS.match(k)}
    sig.update({"C." + k: v for k, v in item["components"].items() if "Sound" not in k})
    return sig


def tags_of(item):
    return {t.strip().lower() for t in item["fields"].get("Tags", "").split(";") if t.strip()}


# Fields that are bookkeeping, not gameplay, when comparing near-duplicates.
MINOR_KEYS = {"onbreak", "researchablerecipes", "weaponspritesbyindex", "metalvalue", "staticmodelsbyindex"}
NUMERIC_TOLERANCE = 0.35
# IDs, enums and levels must match exactly, never within a tolerance.
EXACT_KEYS = re.compile(r"(Type|Level|Lvl|Skill|Trained|Pages|Capacity)$", re.I)


def significant_diffs(a, b):
    """Field names where two functional signatures differ meaningfully."""
    out = []
    for k in set(a) | set(b):
        if k.lower() in MINOR_KEYS or k.startswith("ReplaceOn"):
            continue
        va, vb = a.get(k), b.get(k)
        if va == vb:
            continue
        if EXACT_KEYS.search(k):
            out.append(k)
            continue
        try:
            fa, fb = float(va), float(vb)
            top = max(abs(fa), abs(fb))
            if top == 0 or abs(fa - fb) / top <= NUMERIC_TOLERANCE:
                continue
        except (TypeError, ValueError):
            pass
        out.append(k)
    return out


def significant_diffs_any(sigs):
    return any(significant_diffs(sigs[0], s) for s in sigs[1:])


# Words in a display name that mark a quality tier, never to be merged across.
TIER_WORDS = {"old", "regular", "normal", "standard", "performance", "modern", "heavy-duty",
              "sport", "crude", "improvised", "makeshift", "simple", "primitive", "scrap",
              "rusty", "broken", "cheap", "premium", "military-grade", "reinforced",
              "prescription", "cosmetic", "reading", "novelty",
              # Processing states: recipes turn one into the other, so they never merge.
              "untreated", "unfired", "parts", "partial", "unfinished", "raw", "wet", "dry",
              "dried", "cooked", "burnt", "burned", "rotten", "stale", "opened", "sealed",
              "empty", "full", "dirty", "bloody", "torn", "ripped", "damaged", "blank"}


def tier_of(display):
    words = set(re.findall(r"[a-z-]+", display.lower()))
    return frozenset(words & TIER_WORDS)


def outputs_differ(oa, ob, items):
    """True when two mapper sources lead to functionally different results."""
    if not oa or not ob:
        return False
    a, b = items.get(oa[0]), items.get(ob[0])
    if not a or not b:
        return oa[0] != ob[0]
    # Only exact fields (skill, type, level) make a mapped result really different.
    fa, fb = functional(a), functional(b)
    return any(EXACT_KEYS.search(k) for k in significant_diffs(fa, fb))


def clusters(sigs, outputs, items, tiers):
    """Single-linkage sets of members with no significant differences."""
    parent = list(range(len(sigs)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(len(sigs)):
        for j in range(i + 1, len(sigs)):
            if tiers[i] != tiers[j]:
                continue
            if not significant_diffs(sigs[i], sigs[j]) and not outputs_differ(outputs[i], outputs[j], items):
                parent[find(i)] = find(j)
    sets = collections.defaultdict(list)
    for i in range(len(sigs)):
        sets[find(i)].append(i)
    return sorted(sets.values(), key=lambda s: (-len(s), s))


def main():
    items = json.load(open(os.path.join(HERE, "items.json")))
    spawns = json.load(open(os.path.join(HERE, "spawns.json")))
    explicit, clothing, labels = load_bs_lists(), load_bs_clothing(), load_bs_labels()
    by_item, by_tag, mapped = load_references()

    groups = collections.defaultdict(list)
    skipped = collections.Counter()
    for name, item in items.items():
        item["name"] = name
        f = item["fields"]
        if f.get("ItemType") in ("base:moveable", "base:animal"):
            skipped["moveable/animal"] += 1
            continue
        if is_hidden(f):
            skipped["hidden"] += 1
            continue
        cat = bs_category(item, explicit, clothing)
        if cat == "TEST":
            skipped["debug/test"] += 1
            continue
        item["category"] = cat
        groups[(cat, head_noun(item["display"]))].append(item)

    out = []
    for (cat, noun), members in groups.items():
        if len(members) < 2:
            continue
        sigs = [functional(m) for m in members]
        outputs = [sorted(mapped.get(m["name"], ())) for m in members]
        keys = sorted(set().union(*sigs))
        diffs = {}
        for k in keys:
            values = [s.get(k, "-") for s in sigs]
            if len(set(values)) > 1:
                diffs[k] = values
        tag_sets = [tags_of(m) for m in members]
        common = set.intersection(*tag_sets) if tag_sets else set()
        unique_tags = [sorted(t - common) for t in tag_sets]
        tags_differ = any(unique_tags)

        loot = [spawns.get(m["name"], {}).get("weight", 0.0) for m in members]
        refs = []
        for m, t in zip(members, tag_sets):
            named = sum(by_item.get(m["name"], {}).values())
            tag_needed = sorted(tag for tag in t if sum(by_tag.get(norm_tag(tag), {}).values()) > 0)
            named_by = dict(by_item.get(m["name"], {}))
            base = re.sub(r"\d+$", "", m["name"])
            if base != m["name"] and by_item.get(base, {}).get("vehicle"):
                named_by["vehicle"] = named_by.get("vehicle", 0) + by_item[base]["vehicle"]
            refs.append({"named": named, "named_by": named_by, "required_tags": tag_needed,
                         "maps_to": sorted(mapped.get(m["name"], ()))})

        # Vehicle scripts name a part's slot without its vehicle-class number.
        slots = []
        for m in members:
            base = re.sub(r"\d+$", "", m["name"])
            slots.append(base if by_item.get(base, {}).get("vehicle") else None)
        tiers = [(tier_of(m["display"]), slot) for m, slot in zip(members, slots)]
        sets = clusters(sigs, outputs, items, tiers)
        mergeable = [s for s in sets if len(s) > 1]
        if len(sets) == 1:
            if not diffs and not tags_differ:
                verdict = "Merge: looks only"
            elif not significant_diffs_any(sigs) and not tags_differ:
                verdict = "Merge: minor stat differences"
            else:
                verdict = "Merge: near-identical, tags differ" if tags_differ else "Merge: minor stat differences"
        elif mergeable:
            verdict = "Partial: %d interchangeable set(s)" % len(mergeable)
        else:
            verdict = "Keep: distinct tiers/variants"

        out.append({
            "category": cat,
            "category_label": labels.get(cat, cat),
            "group": noun,
            "verdict": verdict,
            "members": [{
                "id": m["name"],
                "display": m["display"],
                "loot": round(l, 1),
                "unique_tags": u,
                **r,
            } for m, l, u, r in zip(members, loot, unique_tags, refs)],
            "common_tags": sorted(common),
            "diffs": diffs,
            "sets": [[members[i]["name"] for i in s] for s in sets],
        })

    out.sort(key=lambda g: (g["category_label"], g["group"]))
    json.dump(out, open(os.path.join(HERE, "groups.json"), "w"), indent=1)
    print("groups:", len(out), "skipped:", dict(skipped))
    print(collections.Counter(g["verdict"] for g in out))


if __name__ == "__main__":
    main()
