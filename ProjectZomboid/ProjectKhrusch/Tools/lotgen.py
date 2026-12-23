"""Turn a Khrusch building that covers one 256 x 256 cell into the game's map files.

This does what the TIS tools do for a .tbx placed in a world (BuildingEd's layout, then
WorldEd's Generate Lots), so the result matches what they would write:

  - Tiles per square in BuildingEd's section order (layout.Square.tiles).
  - Flat roofs: a square with no room over a room below gets the ceiling tile, a concrete
    roof floor on it (as vanilla flat roofs have) and a parapet where the roof ends.
  - B42 ceilings: a level with no room over a room below gets the ceiling tile, and the
    level above the top floor gets one over every room, which makes the flat roof.
  - Ground tiles on level 0 wherever there is no room (courtyards, open ground).
  - Rooms per level and per connected area of one BuildingEd room, split into rects.
  - Room objects for tiles with a TileZed meta-enum (doors, light switches), plus doors on
    a room's south and east edges, as WorldEd records them.
  - Buildings: rooms whose squares touch, on any level, form one building (WorldEd's rule).
  - chunkdata from tile properties on level 0 (solid, walls, water, room).
"""
import os
import zlib
from collections import defaultdict

import lotfile as L
from layout import layout_floor
from pzdata import norm

# TileZed's meta-enums (Tilesets.txt in TIS's tiled, basements branch): DoorW = 1,
# DoorN = 3, Seat = 5, Bed = 6, LightSwitch = 7. Only these tiles carry one in B42.
DOOR_W, DOOR_N, LIGHT_SWITCH = 1, 3, 7
_META = {}
for _i in (0, 8, 16, 24, 32, 40, 48, 56, 64, 4, 12, 20, 28, 36, 44, 52, 60):
    _META[f"fixtures_doors_01_{_i}"] = DOOR_W
    _META[f"fixtures_doors_01_{_i + 1}"] = DOOR_N
for _i in range(8):
    _META[f"lighting_indoor_01_{_i}"] = LIGHT_SWITCH
for _i in (10, 26, 42, 58, 14, 30):
    _META[f"walls_exterior_house_01_{_i}"] = DOOR_W
    _META[f"walls_exterior_house_01_{_i + 1}"] = DOOR_N

_WALL_W = ("WallW", "WallNW", "WallWTrans", "WallNWTrans", "doorFrW", "DoorWallW",
           "windowW", "WindowW")
_WALL_N = ("WallN", "WallNW", "WallNTrans", "WallNWTrans", "doorFrN", "DoorWallN",
           "windowN", "WindowN")


def room_rects(squares):
    """Split a set of (x, y) into rectangles: runs along x, merged down while they match."""
    rows = defaultdict(list)
    for x, y in squares:
        rows[y].append(x)
    runs = {}
    for y, xs in rows.items():
        xs.sort()
        start = prev = xs[0]
        out = []
        for x in xs[1:]:
            if x != prev + 1:
                out.append((start, prev - start + 1))
                start = x
            prev = x
        out.append((start, prev - start + 1))
        runs[y] = out
    rects, open_ = [], {}
    for y in sorted(runs):
        nxt = {}
        for run in runs[y]:
            if run in open_ and open_[run][1] + open_[run][3] == y:
                x, y0, w, h = open_.pop(run)
                nxt[run] = (x, y0, w, h + 1)
            else:
                nxt[run] = (run[0], y, run[1], 1)
        rects += open_.values()
        open_ = nxt
    rects += open_.values()
    return sorted(rects, key=lambda r: (r[1], r[0]))


def _components(squares):
    """4-connected areas of a set of squares."""
    left, out = set(squares), []
    while left:
        start = left.pop()
        comp, todo = {start}, [start]
        while todo:
            x, y = todo.pop()
            for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if n in left:
                    left.remove(n)
                    comp.add(n)
                    todo.append(n)
        out.append(comp)
    return out


class CellMap:
    """Everything the game files hold for one cell, in cell coordinates."""

    def __init__(self, size=L.CELL):
        self.size = size
        self.levels = {}        # z -> {(x, y): [tile name]}
        self.rooms = []         # L.Room
        self.room_sq = {}       # (x, y, z) -> room index
        self.buildings = []
        self.zombies = {}       # (cx, cy) -> intensity

    def stack(self, z):
        return self.levels.setdefault(z, {})


def from_building(b, ground=None, roof=True, problems=None, roof_extra=None, beyond=None):
    """Lay out every floor of `b` (which must cover the cell from 0, 0) into a CellMap.

    ground(x, y) -> tile names for level 0 squares outside any room.
    roof_extra(x, y, z) -> tile names standing on a roof square (vents), or None.
    beyond(x, y) -> does the roof go on at this square just outside the cell?
    """
    cm = CellMap()
    if problems is None:
        problems = []
    n = len(b.floors)
    for z, f in enumerate(b.floors):
        sq = layout_floor(b, z, problems)
        below = b.floors[z - 1] if z > 0 else None
        st = cm.stack(z)
        for y in range(cm.size):
            for x in range(cm.size):
                s = sq.get((x, y))
                tiles = s.tiles() if s else []
                room = f.room_at(x, y)
                if room is None:
                    if z == 0 and ground and (s is None or s.floor is None):
                        tiles = list(ground(x, y)) + tiles
                    elif below is not None and below.room_at(x, y) is not None:
                        tiles = _roof_floor(below.room_at(x, y), x, y) + tiles
                        tiles += (roof_extra and roof_extra(x, y, z)) or []
                if tiles:
                    st[x, y] = [norm(t) for t in tiles]
    if roof:
        top = b.floors[n - 1]
        st = cm.stack(n)
        for y in range(cm.size):
            for x in range(cm.size):
                r = top.room_at(x, y)
                if r is not None:
                    st[x, y] = _roof_floor(r, x, y)
    for z in range(1, n):          # not around the topmost roof: that is the stair booths'
        _parapets(cm, b, z, beyond if z == n - 1 else None)
    _rooms(cm, b)
    _buildings(cm)
    return cm


def _roof_floor(room, x, y):
    """The ceiling of the room below, and the concrete roof floor on top of it."""
    import kit
    tiles = [getattr(room, "ceiling", None) or kit.CEILING]
    h = zlib.crc32(f"roof,{x},{y}".encode())
    tiles.append(kit.ROOF_FLOOR[h % len(kit.ROOF_FLOOR)])
    if (h >> 8) % 100 < kit.ROOF_GRIME_SHARE:
        tiles.append(kit.ROOF_GRIME[(h >> 16) % len(kit.ROOF_GRIME)])
    return tiles


def _parapets(cm, b, z, beyond=None):
    """A low wall on every edge where the roof at level z ends in the open. beyond: see
    from_building; without it the roof ends at the cell's border."""
    import kit
    below = b.floors[z - 1]
    here = b.floors[z] if z < len(b.floors) else None

    def room(f, x, y):
        return f is not None and 0 <= x < f.w and 0 <= y < f.h and f.room_at(x, y) is not None

    n = cm.size
    roof = {(x, y) for x in range(n) for y in range(n)
            if room(below, x, y) and not room(here, x, y)}
    if beyond:
        rim = [(x, y) for k in range(n) for x, y in ((-1, k), (n, k), (k, -1), (k, n))]
        roof |= {(x, y) for x, y in rim if beyond(x, y)}

    def edge(a, c):
        """One side is roof, the other is open air."""
        return ((a in roof) != (c in roof)) and not room(here, *(c if a in roof else a))

    west = {(x, y) for x, y in roof | {(x + 1, y) for x, y in roof} if edge((x - 1, y), (x, y))}
    north = {(x, y) for x, y in roof | {(x, y + 1) for x, y in roof} if edge((x, y - 1), (x, y))}
    st = cm.stack(z)
    corners = {(x, y) for x, y in ({(x, y + 1) for x, y in west} & {(x + 1, y) for x, y in north})}
    for sq in {(x, y) for x, y in west | north | corners if 0 <= x < n and 0 <= y < n}:
        key = ("NorthWest" if sq in west and sq in north else "West" if sq in west else
               "North" if sq in north else "SouthEast")
        st.setdefault(sq, []).append(norm(kit.PARAPET.tile(key)))


def _rooms(cm, b):
    for z, f in enumerate(b.floors):
        by_room = defaultdict(set)
        names = {}
        for y in range(min(f.h, cm.size)):
            row = f.grid[y]
            for x in range(min(f.w, cm.size)):
                r = row[x]
                if r is not None and r.internal.lower() != "emptyoutside":
                    by_room[id(r)].add((x, y))
                    names[id(r)] = r.internal
        st = cm.stack(z)
        for rid, squares in by_room.items():
            for comp in _components(squares):
                room = L.Room(names[rid], z, room_rects(comp))
                idx = len(cm.rooms)
                cm.rooms.append(room)
                for x, y in comp:
                    cm.room_sq[x, y, z] = idx
                room.objects = _room_objects(st, comp)


def _room_objects(st, comp):
    objs = []
    for x, y in sorted(comp, key=lambda p: (p[1], p[0])):
        for t in st.get((x, y), ()):
            e = _META.get(t)
            if e is not None:
                objs.append((e, x, y))
        # Doors on the room's south and east edges belong to the squares beyond them
        if (x, y + 1) not in comp:
            for t in st.get((x, y + 1), ()):
                if _META.get(t) == DOOR_N:
                    objs.append((DOOR_N + 1, x, y))
        if (x + 1, y) not in comp:
            for t in st.get((x + 1, y), ()):
                if _META.get(t) == DOOR_W:
                    objs.append((DOOR_W + 1, x, y))
    return objs


def _buildings(cm):
    """WorldEd's rule: rooms whose squares lie within one square of each other, on any
    level, belong to one building (below-ground rooms never join above-ground ones)."""
    cols = defaultdict(set)
    for (x, y, z), idx in cm.room_sq.items():
        cols[x, y, z < 0].add(idx)
    parent = list(range(len(cm.rooms)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)

    for (x, y, under), ids in cols.items():
        ids = list(ids)
        for o in ids[1:]:
            union(ids[0], o)
        for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1)):
            other = cols.get((x + dx, y + dy, under))
            if other:
                union(ids[0], next(iter(other)))
    groups = defaultdict(list)
    for i in range(len(cm.rooms)):
        groups[find(i)].append(i)
    cm.buildings = sorted(groups.values())


def write(cm, cell_x, cell_y, outdir, tiledefs=None, zombies=None, joined=False):
    """Write X_Y.lotheader, world_X_Y.lotpack and chunkdata_X_Y.bin.

    - zombies(cx, cy) -> intensity byte per 8 x 8 chunk (vanilla B42 uses 0-10).
    - joined: another cell's header will list this cell's rooms (join_buildings), so the squares
      get no room index, like vanilla's squares of a building that belongs to the next cell.
    - tiledefs: pzdata.TileDefs, for chunkdata and for checking that every tile exists.
    Returns a list of warnings.
    """
    warnings = []
    names = sorted({t for st in cm.levels.values() for ts in st.values() for t in ts})
    if tiledefs is not None:
        missing = [t for t in names if not tiledefs.exists(t)]
        if missing:
            warnings.append(f"{len(missing)} tiles not in the B42 tile definitions: "
                            + ", ".join(missing[:10]))
    index = {t: i for i, t in enumerate(names)}
    zs = sorted(cm.levels)
    h = L.LotHeader()
    h.tiles = names
    h.min_level, h.max_level = zs[0], zs[-1]
    h.rooms = cm.rooms
    h.buildings = cm.buildings
    for cx in range(L.CHUNKS):
        for cy in range(L.CHUNKS):
            h.set_zombie(cx, cy, zombies(cx, cy) if zombies else 0)

    chunks = {}
    for z, st in cm.levels.items():
        for (x, y), ts in st.items():
            cx, cy = x // L.CHUNK, y // L.CHUNK
            room = -1 if joined else cm.room_sq.get((x, y, z), -1)
            chunks.setdefault((cx, cy), {})[x % L.CHUNK, y % L.CHUNK, z] = (
                room, [index[t] for t in ts])

    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, f"{cell_x}_{cell_y}.lotheader"), "wb") as fh:
        fh.write(L.write_header(h))
    with open(os.path.join(outdir, f"world_{cell_x}_{cell_y}.lotpack"), "wb") as fh:
        fh.write(L.write_pack(chunks, h.min_level, h.max_level))
    with open(os.path.join(outdir, f"chunkdata_{cell_x}_{cell_y}.bin"), "wb") as fh:
        fh.write(L.write_chunkdata(chunk_bits(cm, tiledefs)))
    return warnings


def join_buildings(outdir, cells, home):
    """Make the rooms of all these cells one building, listed in cell `home`'s header.

    The game hides the upper floors of the building you are in, not those of the building next to
    it, so a structure that goes on over cell borders has to be one building. Vanilla does the same
    with a building that crosses a border: one header lists it, with room rects that run past that
    cell (east and south only, so `home` is the north-west cell)."""
    def path(c):
        return os.path.join(outdir, f"{c[0]}_{c[1]}.lotheader")

    headers = {}
    for c in cells:
        with open(path(c), "rb") as fh:
            headers[c] = L.read_header(fh.read())
    rooms = []
    for c in sorted(cells, key=lambda c: c != home):    # home first: its squares keep their indices
        dx, dy = (c[0] - home[0]) * L.CELL, (c[1] - home[1]) * L.CELL
        for r in headers[c].rooms:
            r.rects = [(x + dx, y + dy, w, d) for x, y, w, d in r.rects]
            r.objects = [(kind, x + dx, y + dy) for kind, x, y in r.objects]
        rooms += headers[c].rooms
        headers[c].rooms, headers[c].buildings = [], []
    headers[home].rooms, headers[home].buildings = rooms, [list(range(len(rooms)))]
    for c, h in headers.items():
        with open(path(c), "wb") as fh:
            fh.write(L.write_header(h))


def chunk_bits(cm, tiledefs):
    """Level-0 navigation bits per square, as the TIS tools compute them."""
    props_cache = {}

    def props(t):
        if t not in props_cache:
            props_cache[t] = tiledefs.props(t) if tiledefs is not None else {}
        return props_cache[t]

    st = cm.levels.get(0, {})
    bits = {}
    for cy in range(L.CHUNKS):
        for cx in range(L.CHUNKS):
            arr = bytearray(64)
            for y in range(L.CHUNK):
                for x in range(L.CHUNK):
                    gx, gy = cx * L.CHUNK + x, cy * L.CHUNK + y
                    solid = wall_w = wall_n = water = False
                    for t in st.get((gx, gy), ()):
                        p = props(t) or {}
                        if any(k in p for k in _WALL_W):
                            wall_w = True
                        if any(k in p for k in _WALL_N):
                            wall_n = True
                        if "solid" in p or "solidtrans" in p:
                            solid = True
                        if "water" in p:
                            solid, water = False, True
                        if "tree" in p:
                            solid = False
                        if "HoppableW" in p:
                            wall_w = False
                        if "HoppableN" in p:
                            wall_n = False
                    v = ((L.BIT_SOLID if solid else 0) | (L.BIT_WALLN if wall_n else 0) |
                         (L.BIT_WALLW if wall_w else 0) | (L.BIT_WATER if water else 0) |
                         (L.BIT_ROOM if (gx, gy, 0) in cm.room_sq else 0))
                    arr[x + y * L.CHUNK] = v
            bits[cx, cy] = bytes(arr)
    return bits
