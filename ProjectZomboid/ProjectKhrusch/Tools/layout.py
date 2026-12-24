"""BuildingEd's layout rules (BuildingFloor::LayoutToSquares in TIS's B42 source),
for the features Khrusch uses:
  - walls between different rooms and around the building, plus corner posts
  - wall objects, and furniture in the Walls layer
  - doors and windows cut into walls, curtains on the room side
  - floors, stairs, furniture, wall furniture and rugs
  - grime along walls (room GrimeFloor / GrimeWall)
  - no floor above stairs

The checks, previews and map files use this; nothing here is written to the .tbx.
Square.tiles() lists a square's tiles in BuildingEd's section order, which is the order
of the TMX layers and so the order of the tiles in the game's map files.
"""
import kit
from tbx import TileEntry


class Square:
    __slots__ = ("x", "y", "exterior", "wallN", "wallW", "wallN_furn", "wallW_furn",
                 "walls", "floor", "door", "frame", "window", "curtains", "curtains_es",
                 "furniture", "wall_furn", "wall_furn_es", "rugs", "floor_grime",
                 "wall_grime", "wall_paint", "stairs", "notes")

    def __init__(self, x, y):
        self.x, self.y = x, y
        self.exterior = True
        self.wallN = self.wallW = None        # TileEntry (or "none" string)
        self.wallN_furn = self.wallW_furn = None
        self.walls = []        # list of (TileEntry, enum) in draw order
        self.floor = None      # tile name
        self.door = None       # (tile name, dir)
        self.frame = None
        self.window = None
        self.curtains = []     # tile names: curtains on west and north windows
        self.curtains_es = []  # curtains on east and south windows (drawn after furniture)
        self.furniture = []    # tile names, draw order
        self.wall_furn = []    # wall furniture on west and north walls (light switches)
        self.wall_furn_es = [] # wall furniture on east and south walls
        self.rugs = []         # FloorFurniture tiles, drawn on the floor
        self.floor_grime = []
        self.wall_grime = []
        self.wall_paint = []   # signs and steelwork, part of the wall (map only)
        self.stairs = None
        self.notes = []

    def tiles(self):
        """Tile names in BuildingEd's section order (Floor, FloorGrime, FloorFurniture,
        Walls, WallGrime, WallFurniture, Frames, Doors, Windows, Curtains, Furniture 1-4,
        Curtains2, WallFurniture3-4), as BuildingEd exports them and WorldEd stacks them."""
        out = []
        if self.floor:
            out.append(self.floor)
        out += self.floor_grime[:2]
        out += self.rugs[-1:]
        for e, en in self.walls:
            t = e.tile(en) if _real(e) else None
            if t:
                out.append(t)
        out += [t for t in (self.wallW_furn, self.wallN_furn) if t]
        out += self.wall_grime[:2]
        out += self.wall_paint
        out += self.wall_furn[-2:]
        out += [t for t in (self.frame, self.door[0] if self.door else None, self.window) if t]
        out += self.curtains[-1:]
        out += self.furniture[-4:]
        out += self.curtains_es[-1:]
        out += self.wall_furn_es[-2:]
        return out


NONE = "none"


def _real(e):
    return e is not None and e != NONE


def layout_floor(b, level, problems=None, worn=True):
    """Lay out one floor as {(x, y): Square}.

    - Includes the extra east column and south row that carry the outer walls.
    - Appends anything BuildingEd would draw wrongly to `problems`.
    - worn: paint and concrete differ from square to square.
    """
    if problems is None:
        problems = []
    f = b.floors[level]
    W, H = b.w, b.h
    sq = {(x, y): Square(x, y) for x in range(W + 1) for y in range(H + 1)}
    rooms = b.rooms()
    index = {id(r): i for i, r in enumerate(rooms)}

    def idx(x, y):
        r = f.room_at(x, y)
        if r is None or r.internal.lower() == "emptyoutside":
            return -1
        return index[id(r)]

    I = {(x, y): idx(x, y) for x in range(W) for y in range(H)}
    for (x, y), i in I.items():
        sq[x, y].exterior = i < 0
    ext = b.tiles["ExteriorWall"]

    # Put walls between different rooms and around the building
    for x in range(W + 1):
        for y in range(H + 1):
            s = sq[x, y]
            if x < W:
                if y == H and I[x, y - 1] >= 0:
                    s.wallN = ext
                elif y < H and I[x, y] < 0 and y > 0 and I[x, y - 1] != I[x, y]:
                    s.wallN = ext
                elif y < H and (y == 0 or I[x, y - 1] != I[x, y]) and I[x, y] >= 0:
                    s.wallN = rooms[I[x, y]].tiles["InteriorWall"] or NONE
            if y < H:
                if x == W and I[x - 1, y] >= 0:
                    s.wallW = ext
                elif x < W and I[x, y] < 0 and x > 0 and I[x - 1, y] != I[x, y]:
                    s.wallW = ext
                elif x < W and I[x, y] >= 0 and (x == 0 or I[x - 1, y] != I[x, y]):
                    s.wallW = rooms[I[x, y]].tiles["InteriorWall"] or NONE

    # Let wall objects replace those walls
    for o in f.objects:
        if o.kind != "wall":
            continue
        for k in range(o.length):
            if o.dir == "N":          # north-south, on west edges
                x, y = o.x, o.y + k
                if not (0 <= x <= W and 0 <= y < H):
                    continue
                s = sq[x, y]
                s.wallW = (o.ext if s.exterior else o.int) or NONE
                s.wallW_furn = None
            else:                     # west-east, on north edges
                x, y = o.x + k, o.y
                if not (0 <= x < W and 0 <= y <= H):
                    continue
                s = sq[x, y]
                s.wallN = (o.ext if s.exterior else o.int) or NONE
                s.wallN_furn = None

    # Let furniture in the Walls layer replace walls too
    for o in f.objects:
        if o.kind != "furniture" or o.ftiles.layer != "Walls":
            continue
        dx = 1 if o.orient == "E" else 0
        dy = 1 if o.orient == "S" else 0
        for (tx, ty), tile in o.ftiles.entries[o.orient].items():
            x, y = o.x + tx + dx, o.y + ty + dy
            if (x, y) in sq:
                if o.orient in ("W", "E"):
                    sq[x, y].wallW, sq[x, y].wallW_furn = None, tile
                elif o.orient in ("N", "S"):
                    sq[x, y].wallN, sq[x, y].wallN_furn = None, tile

    # Pick the wall piece for each square
    orient = {}
    for (x, y), s in sq.items():
        n, w = s.wallN, s.wallW
        o = None
        if n is not None or w is not None:
            n = n or NONE
            w = w or NONE
            if n is w or (n == NONE and w == NONE):
                o = "NW"
                if _real(n):
                    s.walls = [[n, "NorthWest"]]
            elif w == NONE:
                o = "N"
                s.walls = [[n, "North"]]
            elif n == NONE:
                o = "W"
                s.walls = [[w, "West"]]
            else:
                o = "NW"
                s.walls = [[n, "North"], [w, "West"]]
        if s.wallN_furn and s.wallW_furn:
            o = "NW"
        elif s.wallW_furn:
            o = "NW" if o in ("N", "NW") else "W"
        elif s.wallN_furn:
            o = "NW" if o in ("W", "NW") else "N"
        orient[x, y] = o

    def has_w(x, y):
        return orient.get((x, y)) in ("W", "NW")

    def has_n(x, y):
        return orient.get((x, y)) in ("N", "NW")

    # Add corner posts where walls end or meet
    for (x, y), s in sq.items():
        if s.walls or s.wallW_furn or s.wallN_furn:
            continue
        if x > 0 and y > 0 and has_w(x, y - 1) and has_n(x - 1, y):
            e = sq[x, y - 1].wallW
        elif y > 0 and has_w(x, y - 1):
            e = sq[x, y - 1].wallW
        elif x > 0 and has_n(x - 1, y):
            e = sq[x - 1, y].wallN
        else:
            continue
        if _real(e):
            s.walls = [[e, "SouthEast"]]
            orient[x, y] = None

    # Lay the floors
    for (x, y), i in I.items():
        if i >= 0:
            fl = rooms[i].tiles["Floor"]
            sq[x, y].floor = f.paving.get((x, y)) or (fl.tile("Floor") if fl else None)

    # Place doors, windows, stairs and furniture
    for o in f.objects:
        if o.kind == "door":
            s = sq.get((o.x, o.y))
            if s is None:
                problems.append(f"floor {level}: door outside building at {o.x},{o.y}")
                continue
            if not _edge_has_wall(s, o.dir) and not getattr(o, "in_fence", False):
                problems.append(f"floor {level}: door at {o.x},{o.y} {o.dir} is not on a wall")
            _cut(s, o.dir, "Door")
            s.door = (o.tile.tile("West" if o.dir == "W" else "North"), o.dir)
            if o.frame:
                s.frame = o.frame.tile("West" if o.dir == "W" else "North")
        elif o.kind == "window":
            s = sq.get((o.x, o.y))
            if s is None:
                problems.append(f"floor {level}: window outside building at {o.x},{o.y}")
                continue
            if not _edge_has_wall(s, o.dir):
                problems.append(f"floor {level}: window at {o.x},{o.y} {o.dir} is not on a wall")
            _cut(s, o.dir, "Window")
            for pair in s.walls:
                if pair[1] == ("West" if o.dir == "W" else "North") + "Window":
                    pair[0] = kit.window_wall(pair[0], o.tile)
            s.window = o.tile.tile("West" if o.dir == "W" else "North")
            if o.curtains:
                if s.exterior:
                    dx, dy = (1, 0) if o.dir == "W" else (0, 1)
                    t = sq.get((o.x - dx, o.y - dy))
                    if t is not None:
                        t.curtains_es.append(o.curtains.tile("East" if o.dir == "W" else "South"))
                else:
                    s.curtains.append(o.curtains.tile("West" if o.dir == "W" else "North"))
        elif o.kind == "stairs":
            for k in (1, 2, 3):
                x, y = (o.x, o.y + k) if o.dir == "N" else (o.x + k, o.y)
                en = {1: "3", 2: "2", 3: "1"}[k]
                tile = o.tile.tile(("North" if o.dir == "N" else "West") + en)
                if (x, y) in sq:
                    sq[x, y].furniture.append(tile)
                    sq[x, y].stairs = o
        elif o.kind == "furniture" and o.ftiles.layer != "Walls":
            for (tx, ty), tile in o.ftiles.entries[o.orient].items():
                x, y = o.x + tx, o.y + ty
                if (x, y) not in sq:
                    continue
                if o.ftiles.layer == kit.WALL_PAINT:
                    sq[x, y].wall_paint.append(tile)
                elif o.ftiles.layer == "FloorFurniture":
                    sq[x, y].rugs.append(tile)
                elif o.ftiles.layer == "WallFurniture":
                    (sq[x, y].wall_furn if o.orient in ("W", "N") else
                     sq[x, y].wall_furn_es).append(tile)
                else:
                    sq[x, y].furniture.append(tile)

    _panel_seams(f, sq)

    # Add grime along the walls of rooms that have it (none by doors on the floor)
    for (x, y), i in I.items():
        if i < 0:
            continue
        s = sq[x, y]
        gf, gw = rooms[i].tiles["GrimeFloor"], rooms[i].tiles["GrimeWall"]
        for e, en in s.walls:
            if kit.is_railing(e):
                continue
            if gf:
                if en in ("West", "WestWindow", "NorthWest"):
                    s.floor_grime.append(gf.tile("West"))
                if en in ("North", "NorthWindow", "NorthWest"):
                    s.floor_grime.append(gf.tile("North"))
            if gw and gw.tile(en):
                s.wall_grime.append(kit.window_grime(gw, e.tile(en)) or gw.tile(en))

    # Old paint and concrete differ from square to square
    for (x, y), s in sq.items() if worn else ():
        if s.floor:
            s.floor = kit.vary(s.floor, x, y, level)
        signs = {("West", "North")[int(t[-3:]) % 2] for t in s.wall_paint if t.startswith(kit.SIGN_TILES)}
        for pair in s.walls:
            if pair[1] in ("West", "North") and _real(pair[0]):
                tile = pair[0].tile(pair[1])
                other = kit.vary(tile, x, y, level, pair[1] in signs)
                if other != tile:
                    pair[0] = TileEntry(pair[0].category, dict(pair[0].tiles, **{pair[1]: other}),
                                        pair[0].label)

    # Remove the floor above stairs on the floor below
    if level > 0:
        for o in b.floors[level - 1].objects:
            if o.kind != "stairs":
                continue
            for k in (1, 2, 3):
                x, y = (o.x, o.y + k) if o.dir == "N" else (o.x + k, o.y)
                if 0 <= x < W and 0 <= y < H:
                    sq[x, y].floor = None
                    sq[x, y].notes.append("stairwell")
    return sq


PANEL_MAX = 5        # squares: a longer panel is split


def _panel_seams(f, sq):
    """Give the concrete outer walls their vertical seams: one panel per room behind the wall.

    - Long rooms get several panels, 3 and 4 squares wide in turn (flats have the same rhythm).
    - A seam sits on the left edge of a plain wall piece as you look at it: the west edge of a
      north wall, the south edge of a west wall. Windows and doors never get one."""
    plain = kit.EXT_WALL.tile("West")

    def piece(x, y, d):
        """The [entry, enum] of our concrete on edge d of a square, or None."""
        s = sq.get((x, y))
        for p in s.walls if s else ():
            if _real(p[0]) and p[0].tile("West") == plain and p[1].startswith(d):
                return p
        return None

    for d in ("North", "West"):
        runs = {}                              # along the wall: {line: [(position, room)]}
        for (x, y), s in sq.items():
            if s.exterior and piece(x, y, d):
                room = f.room_at(x, y - 1) if d == "North" else f.room_at(x - 1, y)
                if room is not None:
                    # Positions grow to the right as you look at the wall
                    line, pos = (y, x) if d == "North" else (x, -y)
                    runs.setdefault(line, []).append((pos, room))
        for line, items in runs.items():
            items.sort(key=lambda i: i[0])
            groups = []
            for pos, room in items:
                if groups and groups[-1][1] is room and groups[-1][0][-1] == pos - 1:
                    groups[-1][0].append(pos)
                else:
                    groups.append(([pos], room))
            for squares, _ in groups:
                seams, start = [squares[0]], squares[0]
                while squares[-1] + 1 - start > PANEL_MAX:
                    for step in (4, 3, 5, 2):
                        p = _at(piece, line, start + step, d)
                        if p and p[1] == d:
                            break
                    start += step
                    seams.append(start)
                for pos in seams:
                    p = _at(piece, line, pos, d)
                    if p and p[1] == d:
                        p[0] = kit.EXT_SEAM


def _at(piece, line, pos, d):
    return piece(pos, line, d) if d == "North" else piece(line, -pos, d)


def _edge_has_wall(s, d):
    if d == "W":
        return _real(s.wallW) or s.wallW_furn is not None
    return _real(s.wallN) or s.wallN_furn is not None


def _cut(s, d, what):
    """Swap the wall piece on edge d for its door or window version."""
    want = ("West" if d == "W" else "North")
    for pair in s.walls:
        if pair[1] == want:
            pair[1] = want + what
            return
        if pair[1] == "NorthWest":
            # Split the corner in two, with the opening on top
            e = pair[0]
            other = "North" if d == "W" else "West"
            s.walls = [[e, other], [e, want + what]]
            return
