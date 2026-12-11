"""Write the merge review workbook from rows_merge.json and rows_distinct.json."""
import json
import os

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font

HERE = os.path.dirname(os.path.abspath(__file__))
merge_rows = json.load(open(os.path.join(HERE, "rows_merge.json")))
distinct_rows = json.load(open(os.path.join(HERE, "rows_distinct.json")))

MERGE_COLUMNS = [
    ("Merge?", None, 9),
    ("Category", "category", 22),
    ("Keep as", "keep", 30),
    ("Merge away", "merge_away", 44),
    ("Suggestion", "suggestion", 18),
    ("Caution", "caution", 36),
    ("What differs", "differences", 50),
    ("Items", "count", 7),
    ("Loot weight", "loot", 11),
    ("Keep-as loot %", "keep_share", 12),
    ("Used by name", "references", 44),
    ("Rest of group (kept separate)", "others", 36),
    ("Notes", "notes", 30),
    ("Group", "group", 14),
]
DISTINCT_COLUMNS = [
    ("Simplify anyway?", None, 12),
    ("Category", "category", 22),
    ("Group", "group", 14),
    ("Items", "count", 7),
    ("Members", "members", 60),
    ("Main differences", "differences", 60),
    ("Loot weight", "loot", 11),
]
LEGEND = [
    ("How to read this workbook", ""),
    ("Source", "Project Zomboid 42.21 item scripts, recipes, vehicle scripts and loot tables; categories as BetterSorting assigns them."),
    ("Merge candidates", "One row per set of items that behave the same. Tick Merge? to fold 'Merge away' into 'Keep as'."),
    ("Distinct variants", "Groups whose members differ in stats or quality tier. Tick only if you want to simplify them anyway."),
    ("Suggestion: looks only", "Only name, icon, model, color or sound differ."),
    ("Suggestion: near-identical", "Stats differ by under 35% (weight, durability, crit) and no type or level differs."),
    ("Suggestion: tags differ", "Same stats, but the items carry different tags."),
    ("Suggestion: same stats, different item", "Different names with identical script stats; behaviour may still come from game code, see Caution."),
    ("Caution", "Reasons a merge could change gameplay: tags the game checks, recipes or code that name each item."),
    ("Tags marked *", "Tags that recipes or vanilla code check. Keep-as should get all of them when merged."),
    ("Loot weight", "Sum of the item's chances across all loot tables. Relative, not a percentage."),
    ("Keep-as loot %", "Share of the set's loot that the kept item already has."),
    ("Used by name", "code = vanilla Lua behaviour, spawn lists = foraging/story/outfit lists (covered by the sandbox removal list), recipes = craft recipes, vehicles = vehicle part slots, maps to = recipe output that depends on this exact item."),
    ("Not covered", "Furniture (moveables), animals, debug items and hidden items."),
]


def write_table(ws, columns, rows):
    ws.append([c[0] for c in columns])
    for row in rows:
        ws.append([False if key is None else row.get(key, "") for _, key, _ in columns])
    for i, (_, _, width) in enumerate(columns, start=1):
        ws.column_dimensions[ws.cell(row=1, column=i).column_letter].width = width
    for cell in ws[1]:
        cell.font = Font(bold=True)
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=isinstance(cell.value, str) and len(cell.value) > 40, vertical="top")
    ws.freeze_panes = "B2"


def main():
    wb = Workbook()
    ws = wb.active
    ws.title = "Merge candidates"
    write_table(ws, MERGE_COLUMNS, merge_rows)
    write_table(wb.create_sheet("Distinct variants"), DISTINCT_COLUMNS, distinct_rows)
    legend = wb.create_sheet("How to read")
    for label, text in LEGEND:
        legend.append([label, text])
    legend["A1"].font = Font(bold=True, size=12)
    legend.column_dimensions["A"].width = 34
    legend.column_dimensions["B"].width = 110
    out = os.path.join(HERE, "pz_item_merge_review.xlsx")
    wb.save(out)
    print(out, len(merge_rows), "merge rows,", len(distinct_rows), "distinct rows")


if __name__ == "__main__":
    main()
