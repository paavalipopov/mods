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
from tbx import FurnitureTiles

# Labels of small pieces that may stand on a table or a counter, and of what carries them
ON_TOP = {"sink", "table lamp", "TV", "cash register", "microscope", "army radio", "black telephone",
          "red telephone", "army crate on another", "typewriter", "leaves", "legs of swings",
          "number 1", "number 2", "number 3", "coal trolley", "bridge crane", "operating lamp",
          "chess board"}
CARRIES = {"counter", "steel counter", "glass counter", "bread case", "meat case", "table", "steel bench",
           "dark table", "desk", "office desk", "army crate", "tree", "swings", "boiler", "narrow track",
           "crane rail", "operating table"}
# May stand on a square without a floor, and in the open on upper floors
OVER_HOLES = {"railing", "steel column", "boiler", "bridge crane", "crane rail", "springboard"}
OUTSIDE = {"chimney", "cooling tower", "conveyor", "steam vent", "skylight, west", "skylight, middle",
           "skylight, east", *(f"letter {k}" for k in range(7))}
HALVED = {"single bed"}         # half of a double bed on purpose: it is cut along the middle and looks whole
_td = None


def solid(tile):
    global _td
    if _td is None:
        _td = TileDefs()
    p = _td.props(norm(tile)) or {}
    return "solid" in p or "solidtrans" in p


def halves(modules):
    """Furniture of these modules (kit.py...) that uses only some tiles of a bigger piece, or in the wrong places: a
    mattress once was two heads side by side. The game says which tiles belong together: SpriteGridPos."""
    td, whole, out = TileDefs(), {}, []

    def piece(tile):
        """-> (what the tile is part of, where in it), None if it stands alone"""
        p = td.props(norm(tile)) or {}
        if "SpriteGridPos" not in p:
            return None
        ts, n = norm(tile).rsplit("_", 1)
        at = tuple(int(v) for v in p["SpriteGridPos"].split(","))
        # The same piece in other colours has the same name, so its tiles are those with neighbouring numbers
        return (ts, p.get("GroupName"), p.get("CustomName"), p.get("Facing")), at, int(n)
    for ts, (_, _, tiles) in td.sets.items():
        for tile in tiles:
            found = piece(tile)
            if found:
                whole.setdefault(found[0], []).append((found[2], found[1]))
    items = {id(item): item for module in modules for value in vars(module).values()
             for item in (value.values() if isinstance(value, dict) else
                          value if isinstance(value, (list, tuple)) else [value])
             if isinstance(item, FurnitureTiles) and item.label not in HALVED}
    for item in items.values():
        for side, tiles in item.entries.items():
            pieces = {}
            for (x, y), tile in tiles.items():
                found = piece(tile)
                if found:
                    pieces.setdefault(found[0], []).append((found[2], found[1], (x - found[1][0], y - found[1][1])))
            for key, have in pieces.items():
                if len({off for _, _, off in have}) > 1:
                    out.append(f"{item.label} {side}: tiles in the wrong places")
                near = {at for n, at in whole[key] if min(abs(n - m) for m, _, _ in have) < 4}
                if near - {at for _, at, _ in have}:
                    out.append(f"{item.label} {side}: only {len(have)} of {len(near)} tiles")
    return out


def edge_open(square, side):
    """Can one walk (through a door if need be) between a laid out square and its neighbour on `side`, N or W?"""
    if square.wallN_furn if side == "N" else square.wallW_furn:       # a fence
        return False
    shut = ("North", "NorthWindow", "NorthWest") if side == "N" else ("West", "WestWindow", "NorthWest")
    return not any(enum in shut for _, enum in square.walls)


def check(b, start_room="Stair hall", ground=False, lays=None, starts=()):
    """-> (problems, squares reached). ground: what is not a room on floor 0 is open ground, where one can
    walk and where things stand (whole cells of the map: check_map.py). lays: gets the floors, laid out.
    starts: squares (x, y, level) where characters begin, which must be free and reachable too."""
    problems = []
    lays, f0 = [] if lays is None else lays, b.floors[0]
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
                    if ground and lv == 0 or o.ftiles.label in OUTSIDE:
                        continue
                    problems.append(f"floor {lv}: {o.ftiles.label} at {x},{y} is outside any room")
                    continue
                if lays[lv][x, y].floor is None and o.ftiles.label not in OVER_HOLES:
                    problems.append(f"floor {lv}: {o.ftiles.label} at {x},{y} stands on a hole")
                if o.ftiles.label == "railing":
                    continue                    # on an edge, it takes no room
                if (x, y) in used:
                    a, bb = used[x, y], o.ftiles.label
                    if not (bb in ON_TOP and a in CARRIES):
                        problems.append(f"floor {lv}: {a} and {bb} overlap at {x},{y}")
                used[x, y] = o.ftiles.label

    # Walk the building from the stair hall on floor 0
    def blocked(lv, x, y):
        s = lays[lv][x, y]
        if s.stairs is not None:
            return False
        return any(solid(t) for t in s.furniture) or s.floor is not None and solid(s.floor)      # water

    def floor_ok(lv, x, y):
        s = lays[lv].get((x, y))
        if s is None or x >= W or y >= H:
            return False
        return s.floor is not None or s.stairs is not None or (
            ground and lv == 0 and f0.grid[y][x] is None)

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
            if dx > 0 or dy > 0:
                ok = edge_open(lays[lv][nx, ny], "W" if dx else "N")
            else:
                ok = edge_open(lays[lv][x, y], "W" if dx else "N")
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
    problems += [f"floor {lv}: nobody can start at {x},{y}" for x, y, lv in starts if (lv, x, y) not in seen]
    return problems, len(seen)
