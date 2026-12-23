"""Phase 1: write the generic-kit templates, check them and draw previews.

    python build_phase1.py            # writes ../Templates/*.tbx and ../Previews/*.png
    python build_phase1.py --no-previews

Needs Python 3.9+ and Pillow (previews only). See paths.py for the game data it reads.
"""
import os
import sys

import khrusch_gen as G
from check import check
from layout import layout_floor
from tbx import read

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.join(HERE, "..", "Templates")
PREVIEWS = os.path.join(HERE, "..", "Previews")


def buildings():
    yield "flat_7x6", G.build_flat(), "Flat: hall"
    yield "stair_core_3f", G.build_stair_core(3), "Stair hall"
    yield "laundry_5x5", G.build_service("laundry"), None
    yield "rubbish_5x5", G.build_service("rubbish"), None
    yield "rubbish_ground_5x5", G.build_service("rubbish", level=0), None
    yield "crossing_wing_3f", G.build_crossing_and_wing(3), "Stair hall"


def same_layout(a, b):
    """Compare the layout of the model with the file read back; return the first difference.
    Without the wear, which depends on the signs, and those aren't in the file."""
    for lv in range(len(a.floors)):
        la, lb = layout_floor(a, lv, worn=False), layout_floor(b, lv, worn=False)
        for k in la:
            sa, sb = la[k], lb[k]
            wa = [(e.tiles.get(en) or en, en) for e, en in sa.walls]
            wb = [(e.tiles.get(en) or en, en) for e, en in sb.walls]
            if (wa, sa.floor, sa.door, sa.window, sa.furniture, sa.rugs, sa.floor_grime,
                    sa.wall_grime) != (wb, sb.floor, sb.door, sb.window, sb.furniture, sb.rugs,
                                       sb.floor_grime, sb.wall_grime):
                return f"floor {lv} square {k} differs after reading back"
    return None


def main():
    previews = "--no-previews" not in sys.argv
    os.makedirs(TEMPLATES, exist_ok=True)

    # Write each template, then check it and its read-back copy
    failed = False
    built = []
    for name, b, start in buildings():
        path = os.path.join(TEMPLATES, name + ".tbx")
        b.write(path)
        problems, reach = check(b, start_room=start or "")
        diff = same_layout(b, read(path))
        if diff:
            problems.append(diff)
        status = "ok" if not problems else f"{len(problems)} problem(s)"
        print(f"{name:20s} {b.w}x{b.h}, {len(b.floors)} floor(s), {len(b.rooms())} rooms: {status}")
        for p in problems:
            print("   ", p)
        failed |= bool(problems)
        built.append((name, b))

    # Draw the previews
    if previews:
        import previews as P
        os.makedirs(PREVIEWS, exist_ok=True)
        for name, b in built:
            for out in P.preview(name, b, PREVIEWS):
                print("  preview", os.path.relpath(out, HERE))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
