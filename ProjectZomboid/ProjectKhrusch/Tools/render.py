"""Previews of generated buildings:
  - plan: a top-down plan of one floor
  - iso: an isometric view drawn with the game's own sprites (from Tiles2x.pack)
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from layout import layout_floor
from pzdata import norm

PX = 22   # plan: pixels per square


def _font(size=11):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/segoeui.ttf",
              "C:/Windows/Fonts/arial.ttf"]:
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            pass
    return ImageFont.load_default()


def plan(b, level, path=None, title=None, px=PX, legend=True):
    """Draw a top-down plan of one floor: rooms, walls, doors, windows, stairs, furniture."""
    problems = []
    sq = layout_floor(b, level, problems)
    f = b.floors[level]
    pad = 24
    top = 26 if title else 6
    W = max(b.w * px + 2 * pad, 560 if legend else 0)
    H = b.h * px + pad + top + (70 if legend else 10)
    img = Image.new("RGB", (W, H), (34, 36, 40))
    d = ImageDraw.Draw(img)
    fnt, small = _font(12), _font(9)
    if title:
        d.text((pad, 6), title, fill=(235, 235, 235), font=fnt)

    def P(x, y):
        return pad + x * px, top + y * px

    # Colour the rooms; mark holes
    for y in range(b.h):
        for x in range(b.w):
            r = f.grid[y][x]
            x0, y0 = P(x, y)
            if r is None:
                continue
            c = tuple(int(v * 0.55 + 20) for v in r.color)
            if sq[x, y].floor is None:          # hole (no floor)
                d.rectangle([x0, y0, x0 + px - 1, y0 + px - 1], fill=(12, 12, 14))
                d.line([x0, y0, x0 + px, y0 + px], fill=(70, 70, 80))
                d.line([x0 + px, y0, x0, y0 + px], fill=(70, 70, 80))
            else:
                d.rectangle([x0, y0, x0 + px - 1, y0 + px - 1], fill=c)
    # Draw the square grid
    for x in range(b.w + 1):
        d.line([P(x, 0), P(x, b.h)], fill=(52, 55, 60))
    for y in range(b.h + 1):
        d.line([P(0, y), P(b.w, y)], fill=(52, 55, 60))
    # Draw furniture as boxes
    for o in f.objects:
        if o.kind == "furniture" and o.ftiles.layer == "FloorFurniture":
            w, h = o.ftiles.size(o.orient)
            x0, y0 = P(o.x, o.y)
            d.rectangle([x0 + 2, y0 + 2, x0 + w * px - 3, y0 + h * px - 3], outline=(170, 90, 80))
    for o in f.objects:
        if o.kind == "furniture" and o.ftiles.layer not in ("Walls", "FloorFurniture"):
            w, h = o.ftiles.size(o.orient)
            x0, y0 = P(o.x, o.y)
            d.rectangle([x0 + 3, y0 + 3, x0 + w * px - 4, y0 + h * px - 4],
                        fill=(150, 150, 150), outline=(230, 230, 230))
            # Darken the side it stands against
            side = {"W": (x0 + 3, y0 + 3, x0 + 6, y0 + h * px - 4),
                    "N": (x0 + 3, y0 + 3, x0 + w * px - 4, y0 + 6),
                    "E": (x0 + w * px - 7, y0 + 3, x0 + w * px - 4, y0 + h * px - 4),
                    "S": (x0 + 3, y0 + h * px - 7, x0 + w * px - 4, y0 + h * px - 4)}
            if o.orient in side:
                d.rectangle(side[o.orient], fill=(60, 60, 60))
            if px >= 26:
                lab = (o.ftiles.label or "")[:max(4, (w * px) // 7)]
                d.text((x0 + 5, y0 + h * px / 2 - 5), lab, fill=(20, 20, 20), font=small)
    # Draw the stairs
    for o in f.objects:
        if o.kind == "stairs":
            for k in (1, 2, 3):
                x, y = (o.x, o.y + k) if o.dir == "N" else (o.x + k, o.y)
                x0, y0 = P(x, y)
                d.rectangle([x0 + 1, y0 + 1, x0 + px - 2, y0 + px - 2], fill=(205, 190, 120))
                for t in range(4):
                    if o.dir == "N":
                        yy = y0 + t * px / 4
                        d.line([x0 + 2, yy, x0 + px - 3, yy], fill=(120, 105, 60))
                    else:
                        xx = x0 + t * px / 4
                        d.line([xx, y0 + 2, xx, y0 + px - 3], fill=(120, 105, 60))
            # Point an arrow up the flight
            if o.dir == "N":
                ax, ay0 = P(o.x, o.y + 4)
                ax += px / 2
                ay1 = P(o.x, o.y + 1)[1] + 2
                d.line([ax, ay0 - 3, ax, ay1], fill=(40, 30, 10), width=2)
                d.polygon([(ax - 4, ay1 + 6), (ax + 4, ay1 + 6), (ax, ay1)], fill=(40, 30, 10))
            else:
                ay = P(o.x, o.y)[1] + px / 2
                ax0, ax1 = P(o.x + 4, o.y)[0] - 3, P(o.x + 1, o.y)[0] + 2
                d.line([ax0, ay, ax1, ay], fill=(40, 30, 10), width=2)
                d.polygon([(ax1 + 6, ay - 4), (ax1 + 6, ay + 4), (ax1, ay)], fill=(40, 30, 10))
    # Draw walls, railings, doors and windows
    for (x, y), s in sq.items():
        x0, y0 = P(x, y)
        for e, en in s.walls:
            rail = _is_rail(e)
            col = (120, 200, 255) if rail else (238, 238, 238)
            wid = 2 if rail else 3
            if en.startswith("North") and en != "NorthWest" or en == "NorthWest":
                _edge(d, x0, y0, px, "N", col, wid, dashed=rail)
            if en.startswith("West") or en == "NorthWest":
                _edge(d, x0, y0, px, "W", col, wid, dashed=rail)
            if en == "SouthEast":
                d.rectangle([x0 - 1, y0 - 1, x0 + 1, y0 + 1], fill=col)
        if s.door:
            dd = s.door[1]
            if dd == "N":
                d.line([x0 + 3, y0, x0 + px - 3, y0], fill=(34, 36, 40), width=4)
                d.line([x0 + 3, y0 - 2, x0 + px - 3, y0 + 2], fill=(255, 170, 60), width=2)
            else:
                d.line([x0, y0 + 3, x0, y0 + px - 3], fill=(34, 36, 40), width=4)
                d.line([x0 - 2, y0 + 3, x0 + 2, y0 + px - 3], fill=(255, 170, 60), width=2)
        if s.window:
            if (s.walls and any(en.endswith("Window") and en.startswith("North") for _, en in s.walls)):
                d.line([x0 + 3, y0, x0 + px - 3, y0], fill=(120, 220, 255), width=4)
            elif any(en.endswith("Window") and en.startswith("West") for _, en in s.walls):
                d.line([x0, y0 + 3, x0, y0 + px - 3], fill=(120, 220, 255), width=4)
    # Label each room area once, at its first square
    seen = set()
    for y in range(b.h):
        for x in range(b.w):
            r = f.grid[y][x]
            if r is None or (r, _area_id(f, x, y)) in seen:
                continue
            seen.add((r, _area_id(f, x, y)))
            x0, y0 = P(x, y)
            name = r.name if px >= 26 else r.name.replace("Flat ", "").split(":")[0]
            tw = d.textlength(name[:14], font=small)
            d.rectangle([x0 + 1, y0 + 1, x0 + tw + 4, y0 + 12], fill=(25, 25, 28))
            d.text((x0 + 2, y0 + 1), name[:14], fill=(250, 250, 250), font=small)
    if legend:
        ly = top + b.h * px + 12
        items = [((238, 238, 238), "wall"), ((120, 200, 255), "railing"),
                 ((255, 170, 60), "door"), ((120, 220, 255), "window"),
                 ((205, 190, 120), "stairs (arrow = up)"), ((150, 150, 150), "furniture")]
        xx = pad
        for c, t in items:
            d.rectangle([xx, ly + 2, xx + 12, ly + 10], fill=c)
            d.text((xx + 16, ly), t, fill=(220, 220, 220), font=small)
            xx += 30 + 7 * len(t)
        d.rectangle([pad, ly + 20, pad + 12, ly + 28], fill=(12, 12, 14))
        d.text((pad + 16, ly + 18), "no floor (well / opening above stairs)",
               fill=(220, 220, 220), font=small)
        if problems:
            d.text((pad, ly + 36), "; ".join(problems)[:150], fill=(255, 120, 120), font=small)
    if path:
        img.save(path)
    return img, problems


def _is_rail(e):
    import kit
    return kit.is_railing(e)


def _area_id(f, x, y):
    """Return an id for the connected area of one room that contains (x, y)."""
    r = f.grid[y][x]
    seen, stack = {(x, y)}, [(x, y)]
    while stack:
        cx, cy = stack.pop()
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if (nx, ny) not in seen and f.room_at(nx, ny) is r:
                seen.add((nx, ny))
                stack.append((nx, ny))
    return min(seen)


def _edge(d, x0, y0, px, side, col, wid, dashed=False):
    if side == "N":
        pts = (x0, y0, x0 + px, y0)
    else:
        pts = (x0, y0, x0, y0 + px)
    if not dashed:
        d.line(pts, fill=col, width=wid)
        return
    n = 4
    for i in range(n):
        if i % 2 == 0:
            a = i / n
            bb = (i + 1) / n
            d.line((pts[0] + (pts[2] - pts[0]) * a, pts[1] + (pts[3] - pts[1]) * a,
                    pts[0] + (pts[2] - pts[0]) * bb, pts[1] + (pts[3] - pts[1]) * bb),
                   fill=col, width=wid)


# ---------------------------------------------------------------------------------------
# Isometric view
# ---------------------------------------------------------------------------------------
_sprites = None


def sprites():
    global _sprites
    if _sprites is None:
        from sheet import sprites as s
        _sprites = s()
    return _sprites


LOW = 34            # px: how high a wall is that has been cut


def _draw(img, name, X, Y, low=False):
    """low: only what is within LOW px of the floor along the north and west edges of the square."""
    if not name:
        return
    r = sprites().get(norm(name))
    if r is None:
        return
    sp, ox, oy, fx, fy = r
    if low:
        x, y = np.arange(sp.width) + ox, np.arange(sp.height)[:, None] + oy
        a = np.asarray(sp).copy()
        a[y < 192 + abs(x - 64) / 2 - LOW] = 0
        sp = Image.fromarray(a, "RGBA")
    img.alpha_composite(sp, (int(X + ox), int(Y + oy)))


def iso(b, levels=None, path=None, cut=True, scale=0.5, bg=(30, 32, 36), level_gap=192):
    """Draw an isometric view of the given floors.

    - cut=True lowers the walls so the rooms show, like the game's cutaway. Or cut(square) says for which
      squares of layout.py to do that.
    - Floors are stacked level_gap pixels apart (at the sprites' 2x scale).
    """
    levels = list(range(len(b.floors))) if levels is None else levels
    W = (b.w + b.h + 2) * 64
    Ht = (b.w + b.h + 2) * 32 + 256 + level_gap * (max(levels) - min(levels))
    img = Image.new("RGBA", (W, Ht), bg + (255,))
    ox = (b.h + 1) * 64 - 64
    oy = level_gap * (max(levels) - min(levels))
    for lv in levels:
        sq = layout_floor(b, lv)
        zoff = -(lv - min(levels)) * level_gap

        def XY(x, y):
            return ox + (x - y) * 64, oy + zoff + (x + y) * 32

        # Lay all floor tiles first, then draw back to front
        order = sorted(sq.values(), key=lambda s: (s.x + s.y, s.x))
        for s in order:
            X, Y = XY(s.x, s.y)
            for t in [s.floor] + s.rugs + s.floor_grime:
                _draw(img, t, X, Y)

        for s in order:
            X, Y = XY(s.x, s.y)
            low = cut(s) if callable(cut) else cut
            for e, en in s.walls:
                rail = _is_rail(e)
                _draw(img, e.tile(en) or e.tile(en.replace("Door", "").replace("Window", "")),
                      X, Y, low and not rail)
            for t in s.wall_grime + s.wall_paint + s.wall_furn:
                _draw(img, t, X, Y, low)
            _draw(img, s.frame, X, Y, low)
            if s.door:
                _draw(img, s.door[0], X, Y, low)
            _draw(img, s.window, X, Y, low)
            for c in s.curtains:
                _draw(img, c, X, Y, low)
            for t in s.furniture:
                _draw(img, t, X, Y)
            if not low:                         # on walls whose other side is cut
                for t in s.curtains_es + s.wall_furn_es:
                    _draw(img, t, X, Y)
    out = img.convert("RGB")
    if scale != 1:
        out = out.resize((int(out.width * scale), int(out.height * scale)), Image.LANCZOS)
    if path:
        out.save(path)
    return out


# ---------------------------------------------------------------------------------------
# Views of a whole cell, drawn from the map data (lotgen.CellMap) rather than a building
# ---------------------------------------------------------------------------------------
_kinds = None


def _tile_kinds():
    """Game tile names of the kit, sorted into floor-like and wall-like."""
    global _kinds
    if _kinds is None:
        import kit
        from tbx import TileEntry, FurnitureTiles
        floor, wall = set(), set()
        values = []
        for v in vars(kit).values():
            values += v if isinstance(v, list) else [v]     # palettes are lists of entries
        for v in list(values):                                  # railings and dicts of entries
            if isinstance(v, kit.Railing):
                values += [*v.walls.values(), v.slope]
            elif isinstance(v, dict):
                values += [e for e in v.values() if isinstance(e, (TileEntry, FurnitureTiles))]
        for v in values:
            if isinstance(v, TileEntry):
                names = {norm(t) for t in v.tiles.values() if t}
                if v.category in ("floors", "grime_floor"):
                    floor |= names
                elif v.category in ("exterior_walls", "interior_walls", "doors", "door_frames",
                                    "windows", "curtains", "grime_wall"):
                    wall |= names
            elif isinstance(v, FurnitureTiles):
                names = {norm(t) for e in v.entries.values() for t in e.values()}
                if v.layer == "FloorFurniture":
                    floor |= names
                elif v.layer in ("WallFurniture", "Walls", kit.WALL_PAINT):
                    wall |= names
        floor |= {norm(t) for t in kit.GROUND_GRASS + kit.GROUND_ASPHALT + kit.GROUND_PAVING}
        floor.add(kit.CEILING)
        for tile, (tiles, _) in kit.VARIANTS.items():
            (floor if norm(tile) in floor else wall).update(norm(t) for t in tiles)
        _kinds = (floor, wall)
    return _kinds


ROOM_COLOURS = {"livingroom": (205, 140, 105), "kitchen": (230, 205, 120),
                "bathroom": (120, 190, 220), "hall": (190, 170, 140),
                "stairwell": (150, 190, 215), "laundry": (110, 150, 220),
                "garbage": (140, 130, 90), "storageunit": (160, 140, 115),
                "janitor": (190, 160, 80)}


def cell_plan(cm, path, level=0, px=4):
    """Top-down plan of one level: rooms by type, room borders, open ground and holes."""
    n = cm.size
    img = Image.new("RGB", (n * px, n * px), (40, 44, 40))
    d = ImageDraw.Draw(img)
    st = cm.levels.get(level, {})
    floor, _ = _tile_kinds()
    for (x, y), ts in st.items():
        idx = cm.room_sq.get((x, y, level))
        if idx is not None:
            col = ROOM_COLOURS.get(cm.rooms[idx].name, (200, 200, 200))
            if not any(t in floor for t in ts):
                col = (25, 25, 35)                      # hole
        elif any(t.startswith("blends_natural") for t in ts):
            col = (95, 130, 75)
        elif ts and ts[0] in floor:
            col = (120, 120, 115)
        else:
            continue
        d.rectangle([x * px, y * px, x * px + px - 1, y * px + px - 1], fill=col)
    for (x, y, z), idx in cm.room_sq.items():
        if z != level:
            continue
        if cm.room_sq.get((x + 1, y, z)) != idx:
            d.line([(x + 1) * px - 1, y * px, (x + 1) * px - 1, (y + 1) * px - 1], fill=(30, 30, 30))
        if cm.room_sq.get((x, y + 1, z)) != idx:
            d.line([x * px, (y + 1) * px - 1, (x + 1) * px - 1, (y + 1) * px - 1], fill=(30, 30, 30))
    img.save(path)


def cell_iso(cm, x0, y0, w, h, levels, path, cut=True, scale=0.5, bg=(30, 32, 36),
             level_gap=192):
    """Isometric view of a w x h window of the cell, drawn from the map's tile stacks."""
    floor, wall = _tile_kinds()
    W = (w + h + 2) * 64
    Ht = (w + h + 2) * 32 + 256 + level_gap * (max(levels) - min(levels))
    img = Image.new("RGBA", (W, Ht), bg + (255,))
    ox = (h + 1) * 64 - 64
    oy = level_gap * (max(levels) - min(levels))
    for lv in levels:
        st = cm.levels.get(lv, {})
        zoff = -(lv - min(levels)) * level_gap
        cells = sorted(((x, y) for x in range(x0, x0 + w) for y in range(y0, y0 + h)
                        if (x, y) in st), key=lambda p: (p[0] + p[1], p[0]))
        for x, y in cells:
            X, Y = ox + (x - x0 - (y - y0)) * 64, oy + zoff + (x - x0 + y - y0) * 32
            for t in st[x, y]:
                if t in floor:
                    _draw(img, t, X, Y)
        for x, y in cells:
            X, Y = ox + (x - x0 - (y - y0)) * 64, oy + zoff + (x - x0 + y - y0) * 32
            for t in st[x, y]:
                if t not in floor:
                    _draw(img, t, X, Y, cut and t in wall)
    out = img.convert("RGB")
    if scale != 1:
        out = out.resize((int(out.width * scale), int(out.height * scale)), Image.LANCZOS)
    out.save(path)
