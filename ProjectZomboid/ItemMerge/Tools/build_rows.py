"""Turn groups.json into review rows for the merge checklist.

Writes rows_merge.json (one row per interchangeable set) and
rows_distinct.json (groups whose members all differ), plus summary counts.
"""
import collections
import importlib.util
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("analyze", os.path.join(HERE, "analyze.py"))
analyze = importlib.util.module_from_spec(spec)
spec.loader.exec_module(analyze)

items = json.load(open(os.path.join(HERE, "items.json")))
spawns = json.load(open(os.path.join(HERE, "spawns.json")))
groups = json.load(open(os.path.join(HERE, "groups.json")))
_, TAG_USES, _ = analyze.load_references()
_RECIPE_LINES = list(analyze.RECIPE_INPUT_LINES)

MAX_TEXT = 400


def label(item_id):
    return "%s (%s)" % (items[item_id]["display"], item_id)


def short_tag(tag):
    """Drop the module prefix; mark tags that recipes or vanilla code check with *."""
    used = sum(TAG_USES.get(analyze.norm_tag(tag), {}).values()) > 0
    return tag.replace("base:", "") + ("*" if used else "")


def fmt_values(values):
    """Show a numeric range, or the distinct values for text fields."""
    try:
        nums = sorted({float(v) for v in values if v != "-"})
        if nums and len(nums) == len({v for v in values if v != "-"}):
            lo, hi = nums[0], nums[-1]
            text = ("%g" % lo) if lo == hi else ("%g-%g" % (lo, hi))
            return text + (" / missing" if "-" in values else "")
    except ValueError:
        pass
    distinct = list(dict.fromkeys(values))
    return " / ".join(distinct[:4]) + (" ..." if len(distinct) > 4 else "")


def set_differences(ids):
    sigs = [analyze.functional(items[i]) for i in ids]
    parts = []
    for key in sorted(set().union(*sigs)):
        values = [s.get(key, "-") for s in sigs]
        if len(set(values)) > 1 and key.lower() not in analyze.MINOR_KEYS and not key.startswith("ReplaceOn"):
            parts.append("%s %s" % (key.replace("C.", ""), fmt_values(values)))
    tag_sets = [analyze.tags_of(items[i]) for i in ids]
    common = set.intersection(*tag_sets)
    tag_parts = []
    for i, t in zip(ids, tag_sets):
        extra = sorted(short_tag(x) for x in t - common)
        if extra:
            tag_parts.append("%s +%s" % (i, ",".join(extra)))
    text = "; ".join(parts) if parts else "no stat differences"
    if tag_parts:
        text += " | tags: " + "; ".join(tag_parts)
    return text[:MAX_TEXT]


def references(members_by_id, ids):
    parts = []
    for i in ids:
        m = members_by_id[i]
        by = m.get("named_by", {})
        bits = []
        code = by.get("lua", 0)
        rec = sum(v for k, v in by.items() if k.startswith("recipe"))
        if code:
            bits.append("code %d" % code)
        if rec:
            bits.append("recipes %d" % rec)
        if by.get("spawnlist"):
            bits.append("spawn lists %d" % by["spawnlist"])
        if by.get("vehicle"):
            bits.append("vehicles %d" % by["vehicle"])
        if by.get("fixing"):
            bits.append("repairs %d" % by["fixing"])
        if m.get("maps_to"):
            bits.append("maps to " + ",".join(m["maps_to"][:2]))
        if bits:
            parts.append("%s: %s" % (i, ", ".join(bits)))
    return ("; ".join(parts) or "none")[:MAX_TEXT]


def notes(ids):
    out = []
    names = " ".join(ids)
    if any(i.endswith("Forged") for i in ids):
        out.append("includes forged (crafted) versions")
    if any("ismemento" in analyze.tags_of(items[i]) for i in ids):
        out.append("includes memento/collectible versions")
    if any("Spiffo" in i for i in ids):
        out.append("includes Spiffo-branded version")
    if any(items[i]["fields"].get("ItemType") == "base:clothing" for i in ids):
        out.append("clothing: also changes zombie and character looks")
    return "; ".join(out)


def cautions(ids, members_by_id):
    """Reasons a merge could change gameplay, for the reviewer to weigh."""
    out = []
    tag_sets = [analyze.tags_of(items[i]) for i in ids]
    common = set.intersection(*tag_sets)
    used = sorted({short_tag(t) for s in tag_sets for t in s - common if short_tag(t).endswith("*")})
    if used:
        out.append("differing tags the game checks: " + ", ".join(t.rstrip("*") for t in used[:6]))
    target = keep_target(ids, members_by_id)
    away = set(ids) - {target}
    # A recipe input that takes a merged-away item but not the kept one would lose it.
    losing = sum(1 for line in _RECIPE_LINES if line & away and target not in line)
    if losing:
        out.append("%d recipe input(s) accept a merged-away item but not Keep as" % losing)
    coded = [i for i in ids if members_by_id[i].get("named_by", {}).get("lua")]
    if len(coded) >= 2:
        out.append("game code names %d of these" % len(coded))
    return "; ".join(out)


def keep_target(ids, members_by_id):
    """Prefer the most common loot item, then the one most used by code."""
    def score(i):
        m = members_by_id[i]
        return (m.get("loot", 0), m.get("named_by", {}).get("lua", 0), -len(i))
    return max(ids, key=score)


def cross_name_rows(covered):
    """Items in one category with identical function and tags but different names."""
    explicit, clothing = analyze.load_bs_lists(), analyze.load_bs_clothing()
    labels = analyze.load_bs_labels()
    by_item, _, _ = analyze.load_references()
    buckets = collections.defaultdict(list)
    for name, item in items.items():
        item["name"] = name
        f = item["fields"]
        if name in covered or f.get("ItemType") in ("base:moveable", "base:animal") or analyze.is_hidden(f):
            continue
        cat = analyze.bs_category(item, explicit, clothing)
        if cat == "TEST":
            continue
        sig = {k: v for k, v in analyze.functional(item).items()
               if k.lower() not in analyze.MINOR_KEYS and not k.startswith("ReplaceOn")}
        buckets[(cat, json.dumps(sig, sort_keys=True), tuple(sorted(analyze.tags_of(item))))].append(name)
    rows = []
    for (cat, _, _), ids in buckets.items():
        if len(ids) < 2 or len({analyze.head_noun(items[i]["display"]) for i in ids}) < 2:
            continue
        by_id = {i: {"id": i, "loot": spawns.get(i, {}).get("weight", 0.0),
                     "named_by": dict(by_item.get(i, {})), "maps_to": []} for i in ids}
        target = keep_target(ids, by_id)
        total = sum(m["loot"] for m in by_id.values())
        rows.append({
            "ids": ids,
            "category": labels.get(cat, cat),
            "group": analyze.head_noun(items[target]["display"]),
            "suggestion": "same stats, different item",
            "keep": label(target),
            "merge_away": "; ".join(label(i) for i in ids if i != target)[:MAX_TEXT],
            "count": len(ids),
            "differences": "only name and looks differ in the item scripts",
            "loot": round(total, 1),
            "keep_share": round(100.0 * by_id[target]["loot"] / total) if total else 0,
            "references": references(by_id, ids),
            "others": "",
            "notes": notes(ids),
            "caution": cautions(ids, by_id),
        })
    return rows


def main():
    merge_rows, distinct_rows = [], []
    for g in groups:
        by_id = {m["id"]: m for m in g["members"]}
        sets = [s for s in g["sets"] if len(s) > 1]
        singles = [s[0] for s in g["sets"] if len(s) == 1]
        if not sets:
            sigs = [analyze.functional(items[m["id"]]) for m in g["members"]]
            keys = [k for k, v in g["diffs"].items()
                    if k.lower() not in analyze.MINOR_KEYS and not k.startswith("ReplaceOn")]
            distinct_rows.append({
                "category": g["category_label"],
                "group": g["group"],
                "count": len(g["members"]),
                "members": "; ".join(label(m["id"]) for m in g["members"])[:MAX_TEXT],
                "differences": "; ".join("%s %s" % (k.replace("C.", ""), fmt_values(g["diffs"][k])) for k in keys[:6])[:MAX_TEXT],
                "loot": round(sum(m["loot"] for m in g["members"]), 1),
            })
            continue
        for s in sets:
            target = keep_target(s, by_id)
            others = [i for i in s if i != target]
            total = sum(by_id[i]["loot"] for i in s)
            share = (100.0 * by_id[target]["loot"] / total) if total else 0.0
            if len(g["sets"]) == 1:
                verdict = g["verdict"].replace("Merge: ", "")
            else:
                diffs_text = set_differences(s)
                verdict = "looks only" if diffs_text == "no stat differences" else "near-identical"
            merge_rows.append({
                "ids": s,
                "category": g["category_label"],
                "group": g["group"],
                "suggestion": verdict,
                "keep": label(target),
                "merge_away": "; ".join(label(i) for i in others)[:MAX_TEXT],
                "count": len(s),
                "differences": set_differences(s),
                "loot": round(total, 1),
                "keep_share": round(share),
                "references": references(by_id, s),
                "others": "; ".join(label(i) for i in singles)[:MAX_TEXT],
                "notes": notes(s),
                "caution": cautions(s, by_id),
            })
    merge_rows.extend(cross_name_rows({i for r in merge_rows for i in r["ids"]}))
    merge_rows.sort(key=lambda r: (r["category"], -r["loot"]))
    distinct_rows.sort(key=lambda r: (r["category"], -r["loot"]))
    json.dump(merge_rows, open(os.path.join(HERE, "rows_merge.json"), "w"), indent=1)
    json.dump(distinct_rows, open(os.path.join(HERE, "rows_distinct.json"), "w"), indent=1)
    print("merge rows:", len(merge_rows), "items covered:", sum(r["count"] for r in merge_rows))
    print("distinct rows:", len(distinct_rows))
    print(collections.Counter(r["suggestion"] for r in merge_rows))


if __name__ == "__main__":
    main()
