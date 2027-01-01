"""Tilesets of machines and furniture that are drawn from models (tile_models.Model, tile_power.Big): which tile is which,
drawing them, and a picture of them all.

A module with such a tileset has SET, its name, and PIECES: (name, what draws it, width, depth, sides, floors). sides:
the walls it can stand with its back to. What looks the same from everywhere, or stands in one way only, has just "N".
No piece is larger than nine squares, or squares that show nothing would be left out."""
import tile_models as M
from tile_power import Big

FACES = {"N": "S", "S": "N", "W": "E", "E": "W"}


def order(tiles):
    """(first tile, name, what draws it, width, depth, side, floor) of everything in a tileset. Width and depth are for
    its back to the north"""
    first = 0
    for name, make, w, h, sides, levels in tiles.PIECES:
        for side in sides:
            for level in range(levels):
                yield first, name, make, w, h, side, level
                first += w * h


def looks(tiles):
    """{(name, floor): {side: [(x, y, tile)]}}, for kit._f"""
    out = {}
    for first, name, _, w, h, side, level in order(tiles):
        across, down = (w, h) if side in "NS" else (h, w)
        out.setdefault((name, level), {})[side] = [(x, y, f"{tiles.SET}_{first + y * across + x:03d}")
                                                   for y in range(down) for x in range(across)]
    for sides in out.values():
        if set(sides) == {"N"}:
            sides.update(dict.fromkeys("WES", sides["N"]))
    return out


def _model(name, make, w, h, levels):
    model = Big(name, w, h, levels, stains=.07)
    make(model)
    return model


def build(sheets, tiles, number):
    made, depths, models = list(order(tiles)), {}, {}
    levels = {name: n for name, _, _, _, _, n in tiles.PIECES}
    ts = sheets.tileset(tiles.SET, number, made[-1][0] + made[-1][3] * made[-1][4], lambda i: depths[i])
    for first, name, make, w, h, side, level in made:
        if name not in models:
            models[name] = _model(name, make, w, h, levels[name])
        painted = M.paint(models[name], side, level if levels[name] > 1 else None)
        across = w if side in "NS" else h
        for (x, y), (image, depth) in painted.items():
            i = first + y * across + x
            depths[i] = depth
            sheets.put(ts, i, image, dict(M.SOLID, CustomName=name, Facing=FACES[side]))


def sheet(tiles, path, columns=8):
    """Everything in one picture."""
    from PIL import Image
    levels, shots = {name: n for name, _, _, _, _, n in tiles.PIECES}, []
    for _, name, make, w, h, side, level in order(tiles):
        painted = M.paint(_model(name, make, w, h, levels[name]), side, level if levels[name] > 1 else None)
        across, down = (w, h) if side in "NS" else (h, w)
        shot = Image.new("RGBA", ((across + down) * 64, (across + down) * 32 + 192), (92, 92, 84, 255))
        for (x, y), (image, _) in sorted(painted.items(), key=lambda it: sum(it[0])):
            shot.alpha_composite(image, (down * 64 + 64 * (x - y) - 64, 32 * (x + y)))
        shots.append(shot)
    rows = [shots[k:k + columns] for k in range(0, len(shots), columns)]
    out = Image.new("RGB", (max(sum(s.width for s in r) for r in rows), sum(max(s.height for s in r) for r in rows)), (60, 60, 56))
    top = 0
    for r in rows:
        left, high = 0, max(s.height for s in r)
        for s in r:
            out.paste(s.convert("RGB"), (left, top + high - s.height))
            left += s.width
        top += high
    out.save(path)
