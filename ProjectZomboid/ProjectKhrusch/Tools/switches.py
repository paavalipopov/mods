"""Light switches: on a wall the camera shows (north or west), as near the room's door as it can
be without standing behind furniture.

The game draws the inner faces of north and west walls only, and it draws tall furniture on the same
square, or on the squares in front, over them. So each spot is tested with the real sprites."""
from functools import lru_cache

import numpy as np

import kit
from pzdata import norm

HIDDEN = 0.25           # a switch with more of it covered than this is hidden
SHELVES = ("bookcase", "pale bookcase", "metal shelves", "shop shelves", "metal cabinet", "metal locker")
IN_FRONT = [(0, 0), (1, 0), (0, 1), (1, 1), (2, 1), (1, 2), (2, 2)]     # squares drawn over the wall


@lru_cache(maxsize=None)
def _mask(tile):
    """Where a tile covers its frame."""
    from sheet import frame
    return np.asarray(frame(norm(tile))[0])[..., 3] > 100


@lru_cache(maxsize=None)
def _covered(tile, dx, dy, side):
    """The share of a switch on a north or west wall that `tile`, dx east and dy south, covers."""
    switch = _mask(kit.LIGHT_SWITCH.entries[side][0, 0])
    ys, xs = np.nonzero(switch)
    ys, xs = ys - (dx + dy) * 32, xs - (dx - dy) * 64            # into that tile's frame
    m = _mask(tile)
    ok = (ys >= 0) & (ys < m.shape[0]) & (xs >= 0) & (xs < m.shape[1])
    return float(m[ys[ok], xs[ok]].sum()) / len(ys)


def hidden(f, x, y, side):
    """How much of a switch on that wall of a square furniture would cover, 0-1."""
    return max((_covered(tile, dx, dy, side) for dx, dy in IN_FRONT
                for o, tile in f.pieces.get((x + dx, y + dy), ())
                if o.ftiles.layer == "Furniture"), default=0.0)


def spots(f, squares):
    """Edges of these squares with a plain north or west wall and nothing hanging on it."""
    for x, y in squares:
        room = f.room_at(x, y)
        if room.tiles["InteriorWall"] is None:
            continue
        for side, other in (("N", f.room_at(x, y - 1)), ("W", f.room_at(x - 1, y))):
            if other is room or (x, y, side) in f.openings:
                continue
            if any(o.ftiles.layer == "WallFurniture" and o.orient == side
                   for o, _ in f.pieces.get((x, y), ())):
                continue
            yield x, y, side


def at_end(f, x, y, side):
    """Does the wall end beside this square, on the side where the switch hangs? The picture has it near the east end of
    a north wall and near the south end of a west one, so there it would be right on the edge."""
    dx, dy = (1, 0) if side == "N" else (0, 1)
    here, next_ = f.room_at(x, y), f.room_at(x + dx, y + dy)
    return next_ is not here or f.room_at(x + dx - dy, y + dy - dx) is here


def _occupied(f, x, y):
    return any(o.ftiles.layer == "Furniture" for o, _ in f.pieces.get((x, y), ()))


def _rank(f, spot, door):
    x, y, side = spot
    dx, dy = x-door[0], y-door[1]
    d = abs(dx) + abs(dy)
    cover = hidden(f, x, y, side)
    occupied = _occupied(f, x, y)
    # The template gives the doorway but not its hinge. Prefer the same wall.
    same = (side == "N" and not dy) or (side == "W" and not dx)
    return (cover > HIDDEN, d > 2, occupied, max(0, d-2), at_end(f, x, y, side), not same, d == 0, d, cover)


def place(f, squares, door):
    """Choose a visible switch near the inside square of the doorway."""
    options = list(spots(f, squares))
    if not options:
        raise ValueError(f"no wall for a light switch in the room at {door}")
    rank, (x, y, side) = min((_rank(f, spot, door), spot) for spot in options)
    if rank[0] or rank[1]:
        # Only sacrifice a shelf if that alone gives us a clear, reachable position.
        for a, b, wall in sorted(options, key=lambda q: abs(q[0]-door[0]) + abs(q[1]-door[1])):
            if abs(a-door[0]) + abs(b-door[1]) > 2:
                break
            blockers = {o for dx, dy in IN_FRONT for o, t in f.pieces.get((a+dx, b+dy), ())
                        if o.ftiles.layer == "Furniture" and
                        ((dx, dy) == (0, 0) or _covered(t, dx, dy, wall) > HIDDEN)}
            if len(blockers) == 1 and next(iter(blockers)).ftiles.label in SHELVES:
                f.take_away(blockers.pop())
                x, y, side = a, b, wall
                break
    return f.furniture(kit.LIGHT_SWITCH, side, x, y)


def place_in(p, lx, ly, w, h, door):
    """Consider both sides of a shared light circuit, but only inside the same flat."""
    squares = [p.sq(x, y) for y in range(ly, ly+h) for x in range(lx, lx+w)]
    room = p.f.room_at(*p.sq(*door))
    if room and room.part_of and room.internal == "bathroom" and not any(
            not _occupied(p.f, a, b)
            for a, b, _ in spots(p.f, squares)):
        # A fitted bathroom often has no free visible wall. The adjacent hall
        # controls the same lights (lotgen._rooms). Never cross into another flat.
        for x in range(max(0, door[0]-2), min(p.w, door[0]+3)):
            for y in range(max(0, door[1]-2), min(p.h, door[1]+3)):
                q = p.sq(x, y)
                if p.f.room_at(*q) is room.part_of and abs(x-door[0])+abs(y-door[1]) <= 2:
                    if not any(o.ftiles == kit.LIGHT_SWITCH for o, _ in p.f.pieces.get(q, ())):
                        squares.append(q)
    return place(p.f, squares, p.sq(*door))
