"""Checks on a generated building, using the BuildingEd layout rules in layout.py.

  - doors and windows must sit on walls
  - furniture must not overlap (except things meant to stack, like a sink on a counter)
  - furniture must stay inside its room and must not stand on a hole
  - solid furniture must not stand right in front of or behind a door
  - every free square with a floor must be reachable on foot from the stair hall on
    floor 0, up and down the stairs
"""
from collections import deque

from layout import layout_floor
from pzdata import TileDefs, norm

STACKS = {"counter", "sink"}     # labels allowed to share a square
OVER_HOLES = {"railing", "steel column"}     # may stand on a square without a floor
_td = None


def solid(tile):
    global _td
    if _td is None:
        _td = TileDefs()
    p = _td.props(norm(tile)) or {}
    return "solid" in p or "solidtrans" in p


def check(b, start_room="Stair hall"):
    problems = []
    lays = []
    for lv in range(len(b.floors)):
        lays.append(layout_floor(b, lv, problems))
    W, H = b.w, b.h

    # Check furniture placement and overlaps
    for lv, f in enumerate(b.floors):
        used = {}
        for o in f.objects:
            if o.kind != "furniture" or o.ftiles.layer != "Furniture":
                continue
            for (tx, ty) in o.ftiles.entries[o.orient]:
                x, y = o.x + tx, o.y + ty
                if not (0 <= x < W and 0 <= y < H) or f.grid[y][x] is None:
                    problems.append(f"floor {lv}: {o.ftiles.label} at {x},{y} is outside any room")
                    continue
                if lays[lv][x, y].floor is None and o.ftiles.label not in OVER_HOLES:
                    problems.append(f"floor {lv}: {o.ftiles.label} at {x},{y} stands on a hole")
                if o.ftiles.label == "railing":
                    continue                    # on an edge, it takes no room
                if (x, y) in used:
                    a, bb = used[x, y], o.ftiles.label
                    if not ({a, bb} <= STACKS):
                        problems.append(f"floor {lv}: {a} and {bb} overlap at {x},{y}")
                used[x, y] = o.ftiles.label

    # Walk the building from the stair hall on floor 0
    def blocked(lv, x, y):
        s = lays[lv][x, y]
        if s.stairs is not None:
            return False
        return any(solid(t) for t in s.furniture)

    def floor_ok(lv, x, y):
        s = lays[lv].get((x, y))
        return s is not None and (s.floor is not None or s.stairs is not None) and x < W and y < H

    def edge_open(lv, x, y, side):
        """Edge between (x, y) and its neighbour on `side` (N or W)."""
        s = lays[lv][x, y]
        for e, en in s.walls:
            if side == "N" and (en in ("North", "NorthWindow", "NorthWest")):
                return False
            if side == "W" and (en in ("West", "WestWindow", "NorthWest")):
                return False
        return True

    def neighbours(lv, x, y):
        s = lays[lv][x, y]
        st = s.stairs
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if not floor_ok(lv, nx, ny):
                continue
            # Move along stairs only in their own direction
            nst = lays[lv][nx, ny].stairs
            if st is not None or nst is not None:
                o = st or nst
                if (o.dir == "N" and dx != 0) or (o.dir == "W" and dy != 0):
                    continue
                # Skip the same-floor link past the top step (it is a floor up)
                if st is not None and ((st.dir == "N" and y == st.y + 1 and dy == -1) or
                                       (st.dir == "W" and x == st.x + 1 and dx == -1)):
                    continue
                if nst is not None and ((nst.dir == "N" and ny == nst.y + 1 and dy == 1) or
                                        (nst.dir == "W" and nx == nst.x + 1 and dx == 1)):
                    continue
            if dx == 1:
                ok = edge_open(lv, nx, ny, "W")
            elif dx == -1:
                ok = edge_open(lv, x, y, "W")
            elif dy == 1:
                ok = edge_open(lv, nx, ny, "N")
            else:
                ok = edge_open(lv, x, y, "N")
            if ok and not blocked(lv, nx, ny):
                yield lv, nx, ny
        # Step off the top of a flight onto the floor above
        if st is not None and lv + 1 < len(b.floors):
            if st.dir == "N" and y == st.y + 1:
                if floor_ok(lv + 1, x, y - 1):
                    yield lv + 1, x, y - 1
            if st.dir == "W" and x == st.x + 1:
                if floor_ok(lv + 1, x - 1, y):
                    yield lv + 1, x - 1, y
        # Come down a flight from the floor above
        if lv > 0:
            for o in b.floors[lv - 1].objects:
                if o.kind == "stairs" and o.dir == "N" and (o.x, o.y) == (x, y):
                    yield lv - 1, x, y + 1
                if o.kind == "stairs" and o.dir == "W" and (o.x, o.y) == (x, y):
                    yield lv - 1, x + 1, y

    # Keep both sides of every door free
    for lv, f in enumerate(b.floors):
        for o in f.objects:
            if o.kind != "door":
                continue
            other = (o.x, o.y - 1) if o.dir == "N" else (o.x - 1, o.y)
            for x, y in ((o.x, o.y), other):
                if 0 <= x < W and 0 <= y < H and blocked(lv, x, y):
                    problems.append(f"floor {lv}: furniture blocks the door at {o.x},{o.y} {o.dir}")

    start = None
    f0 = b.floors[0]
    for y in range(H):
        for x in range(W):
            r = f0.grid[y][x]
            if r is not None and r.name == start_room and not blocked(0, x, y):
                start = (0, x, y)
                break
        if start:
            break
    if start is None:
        # Start anywhere free in single-room templates
        for y in range(H):
            for x in range(W):
                if floor_ok(0, x, y) and not blocked(0, x, y):
                    start = (0, x, y)
                    break
            if start:
                break
    seen = {start}
    q = deque([start])
    while q:
        cur = q.popleft()
        for nb in neighbours(*cur):
            if nb not in seen:
                seen.add(nb)
                q.append(nb)
    unreachable = []
    for lv, f in enumerate(b.floors):
        for y in range(H):
            for x in range(W):
                if f.grid[y][x] is None or not floor_ok(lv, x, y) or blocked(lv, x, y):
                    continue
                if (lv, x, y) not in seen:
                    unreachable.append((lv, x, y, f.grid[y][x].name))
    if unreachable:
        by = {}
        for lv, x, y, n in unreachable:
            by.setdefault((lv, n), []).append((x, y))
        for (lv, n), pts in sorted(by.items()):
            problems.append(f"floor {lv}: {len(pts)} squares of {n} unreachable, e.g. {pts[:3]}")
    return problems, len(seen)
