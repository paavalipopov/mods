"""Light switches: on a wall the camera shows (north or west), as near the room's door as it can
be without standing behind furniture.

The game draws the inner faces of north and west walls only, and it draws tall furniture on the same
square, or on the squares in front, over them. So each spot is tested with the real sprites."""
from functools import lru_cache

import numpy as np

import kit
from pzdata import norm

HIDDEN = 0.25           # a switch with more of it covered than this is hidden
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


def place(f, squares, door):
    """Put one switch in a room. squares: all of the room; door: the square just inside its door."""
    best = None
    for x, y, side in spots(f, squares):
        cover = hidden(f, x, y, side)
        over_furniture = any(o.ftiles.layer == "Furniture" for o, _ in f.pieces.get((x, y), ()))
        score = (cover > HIDDEN, abs(x - door[0]) + abs(y - door[1]) + 4 * cover
                 + 0.75 * over_furniture)
        if best is None or score < best[0]:
            best = (score, x, y, side)
    if best is None:
        raise ValueError(f"no wall for a light switch in the room at {door}")
    _, x, y, side = best
    return f.furniture(kit.LIGHT_SWITCH, side, x, y)


def place_in(p, lx, ly, w, h, door):
    """place(), for a rectangle and a door square in the coordinates of a template."""
    return place(p.f, [p.sq(x, y) for y in range(ly, ly + h) for x in range(lx, lx + w)],
                 p.sq(*door))
