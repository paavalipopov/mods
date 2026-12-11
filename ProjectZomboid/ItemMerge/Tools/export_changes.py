"""Read the Changes tab and write the decisions gen_mod.py applies.

Usage: python3 export_changes.py ROWS [ROWS ...]
Each ROWS file is either a JSON list of the tab's rows (restructure/changes_rows.json) or a saved
readCells answer for part of the Changes tab; parts are joined in row order. Columns: Action,
Kept item / group / new name, Items, Why, Category, Loot weight, Note. Items are
"Display Name (Id)" joined with "; "; only the id in brackets counts. Output: changes.json.

Row order does not matter: every item may be merged away once and hidden or removed once,
and a kept item that is itself merged away passes its items on.
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ID = re.compile(r"\(([A-Za-z0-9_\-.]+)\)$")
GROUPS = ("Jewelry", "Underwear", "Cosmetics", "Novelty", "Keepsakes")


def last_id(cell):
    match = ID.search(str(cell or "").strip())
    return match.group(1) if match else None


def ids(cell):
    return [last_id(part) for part in str(cell or "").split("; ") if last_id(part)]


def read_rows(path):
    data = json.load(open(path))
    if data and isinstance(data[0], dict) and "text" in data[0]:
        text = next(b["text"] for b in data if b.get("type") == "text" and b["text"].lstrip().startswith("{"))
        value = json.loads(text)["value"]

        def plain(cell):
            if isinstance(cell, dict):
                return plain(cell.get("value", cell.get("number", cell.get("markdown"))))
            return cell
        return [(int(n), [plain(c) for c in row]) for n, row in value["rows"].items()]
    return list(enumerate(data, start=1))


rows = []
for path in sys.argv[1:]:
    rows += read_rows(path)
rows = [row for _, row in sorted(rows, key=lambda nr: nr[0])]
items = json.load(open(os.path.join(HERE, "items.json")))
fluids = set()
for script in glob.glob(os.path.join(HERE, "data", "pz", "items", "*.txt")):
    fluids.update(re.findall(r"\bfluid\s*=\s*(\w+)\s*:", open(script, encoding="utf-8").read()))

problems = []
decisions = {"merge": [], "remove": [], "hide": {g: [] for g in GROUPS}, "rename": {}, "water": []}
merged_by, filtered_by = {}, {}
for n, row in enumerate(rows, start=1):
    row = (list(row) + [None] * 7)[:7]
    action, target, listed = row[0], row[1], row[2]
    if n == 1 and action == "Action" or not action:
        continue
    listed_ids = ids(listed)
    where = "row %d" % n
    if action in ("Merge", "Remove", "Hide", "Rename") and not listed_ids:
        problems.append("%s: no item ids in Items" % where)
    if action == "Merge":
        keep = last_id(target)
        for i in [keep] + listed_ids:
            if i not in items:
                problems.append("%s: unknown item %s" % (where, i))
        for away in listed_ids:
            if away == keep:
                problems.append("%s: %s is merged into itself" % (where, away))
            if away in merged_by:
                problems.append("%s: %s is already merged on %s" % (where, away, merged_by[away]))
            merged_by[away] = where
        decisions["merge"].append({"keep": keep, "away": listed_ids})
    elif action in ("Remove", "Hide"):
        group = "Clutter" if action == "Remove" else str(target or "").strip()
        if action == "Hide" and group not in GROUPS:
            problems.append("%s: Hide needs one of %s in column B" % (where, ", ".join(GROUPS)))
            continue
        for i in listed_ids:
            if i not in items:
                problems.append("%s: unknown item %s" % (where, i))
            if i in filtered_by:
                problems.append("%s: %s is already hidden or removed on %s" % (where, i, filtered_by[i]))
            filtered_by[i] = where
        (decisions["remove"] if action == "Remove" else decisions["hide"][group]).extend(listed_ids)
    elif action == "Rename":
        new_name = str(target or "").strip()
        if not new_name:
            problems.append("%s: Rename needs the new name in column B" % where)
        for i in listed_ids:
            if i not in items:
                problems.append("%s: unknown item %s" % (where, i))
            decisions["rename"][i] = new_name
    elif action == "Water":
        keep = last_id(target)
        for fluid in [keep] + ids(listed):
            if fluid not in fluids:
                problems.append("%s: no item script holds the fluid %s" % (where, fluid))
        decisions["water"].append({"keep": keep, "away": ids(listed)})
    elif action not in ("Keep", "Review"):
        problems.append("%s: unknown action %r" % (where, action))

kept_of = {away: m["keep"] for m in decisions["merge"] for away in m["away"]}
for away in kept_of:
    seen, at = [away], away
    while kept_of.get(at) in kept_of:
        at = kept_of[at]
        if at in seen:
            problems.append("merge loop: %s" % " -> ".join(seen + [at]))
            break
        seen.append(at)
if problems:
    raise SystemExit("Changes tab problems:\n  " + "\n  ".join(problems))
json.dump(decisions, open(os.path.join(HERE, "changes.json"), "w"), indent=1)
print("merges:", len(decisions["merge"]), "away:", len(merged_by), "removed:", len(decisions["remove"]),
      "hidden:", {g: len(v) for g, v in decisions["hide"].items()}, "renamed:", len(decisions["rename"]),
      "water:", decisions["water"])
