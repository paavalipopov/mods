"""Light switches: on a wall the camera shows (north or west), at most two squares from the room's door if it can be, and
not behind furniture or over it. test_switches.py measures how well that works in the whole block.

The game draws the inner faces of north and west walls only, and it draws tall furniture on the same
square, or on the squares in front, over them. So each spot is tested with the real sprites."""
from functools import lru_cache

import numpy as np

import kit
from pzdata import norm

HIDDEN = 0.25           # a switch with more of it covered than this is hidden
NEAR = 2                # squares from the door: one finds it there in the dark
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


def _occupied(f, x, y):
    return any(o.ftiles.layer == "Furniture" for o, _ in f.pieces.get((x, y), ()))


def _away(spot, door):
    return abs(spot[0] - door[0]) + abs(spot[1] - door[1])


def _rank(f, spot, door):
    """The lower, the better."""
    x, y, side = spot
    d, cover = _away(spot, door), hidden(f, x, y, side)
    # The template gives the doorway but not its hinge. Prefer the same wall.
    same = y == door[1] if side == "N" else x == door[0]
    return cover > HIDDEN, d > NEAR, _occupied(f, x, y), max(0, d - NEAR), not same, d == 0, d, cover


def place(f, squares, door):
    """Put one switch in a room. squares: all of the room; door: the square just inside its door."""
    options = list(spots(f, squares))
    if not options:
        raise ValueError(f"no wall for a light switch in the room at {door}")
    rank, (x, y, side) = min((_rank(f, spot, door), spot) for spot in options)
    if rank[0] or rank[1]:
        # Only sacrifice a shelf if that alone gives us a clear, reachable position.
        for a, b, wall in sorted(options, key=lambda spot: _away(spot, door)):
            if _away((a, b), door) > NEAR:
                break
            blockers = {o for dx, dy in IN_FRONT for o, t in f.pieces.get((a + dx, b + dy), ())
                        if o.ftiles.layer == "Furniture" and
                        ((dx, dy) == (0, 0) or _covered(t, dx, dy, wall) > HIDDEN)}
            if len(blockers) == 1 and next(iter(blockers)).ftiles.label in SHELVES:
                f.take_away(blockers.pop())
                x, y, side = a, b, wall
                break
    return f.furniture(kit.LIGHT_SWITCH, side, x, y)


def place_in(p, lx, ly, w, h, door):
    """place(), for a rectangle and a door square in the coordinates of a template."""
    squares = [p.sq(x, y) for y in range(ly, ly + h) for x in range(lx, lx + w)]
    room = p.f.room_at(*p.sq(*door))
    if room and room.part_of and room.internal == "bathroom" and all(
            _occupied(p.f, a, b) for a, b, _ in spots(p.f, squares)):
        # Many bathrooms have no free wall that we see. Their switch is in the hall, as in real flats: for the game both
        # are one room and have one light (lotgen._rooms). Never in the hall of another flat
        for x in range(max(0, door[0] - NEAR), min(p.w, door[0] + NEAR + 1)):
            for y in range(max(0, door[1] - NEAR), min(p.h, door[1] + NEAR + 1)):
                q = p.sq(x, y)
                if p.f.room_at(*q) is room.part_of and _away((x, y), door) <= NEAR:
                    if not any(o.ftiles == kit.LIGHT_SWITCH for o, _ in p.f.pieces.get(q, ())):
                        squares.append(q)
    return place(p.f, squares, p.sq(*door))
