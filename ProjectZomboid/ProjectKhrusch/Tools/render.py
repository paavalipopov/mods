"""Previews of generated buildings:
  - plan: a top-down plan of one floor
  - iso: an isometric view drawn with the game's own sprites (from Tiles2x.pack)
"""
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
    return any("railings" in (t or "") for t in e.tiles.values())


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


def _draw(img, name, X, Y, crop_top=None):
    if not name:
        return
    r = sprites().get(norm(name))
    if r is None:
        return
    sp, ox, oy, fx, fy = r
    if crop_top is not None and oy < crop_top:
        cut = crop_top - oy
        if cut >= sp.height:
            return
        sp = sp.crop((0, cut, sp.width, sp.height))
        oy = crop_top
    img.alpha_composite(sp, (int(X + ox), int(Y + oy)))


def iso(b, levels=None, path=None, cut=True, scale=0.5, bg=(30, 32, 36), level_gap=192):
    """Draw an isometric view of the given floors.

    - cut=True lowers the walls so the rooms show, like the game's cutaway.
    - Floors are stacked level_gap pixels apart (at the sprites' 2x scale).
    """
    levels = list(range(len(b.floors))) if levels is None else levels
    W = (b.w + b.h + 2) * 64
    Ht = (b.w + b.h + 2) * 32 + 256 + level_gap * (max(levels) - min(levels))
    img = Image.new("RGBA", (W, Ht), bg + (255,))
    ox = (b.h + 1) * 64 - 64
    oy = level_gap * (max(levels) - min(levels))
    wall_crop = 150 if cut else None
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
            for e, en in s.walls:
                rail = _is_rail(e)
                _draw(img, e.tile(en) or e.tile(en.replace("Door", "").replace("Window", "")),
                      X, Y, None if rail else wall_crop)
            for t in s.wall_grime:
                _draw(img, t, X, Y, wall_crop)
            _draw(img, s.frame, X, Y, wall_crop)
            if s.door:
                _draw(img, s.door[0], X, Y, wall_crop)
            _draw(img, s.window, X, Y, wall_crop)
            for c in s.curtains:
                _draw(img, c, X, Y, wall_crop)
            for t in s.furniture:
                _draw(img, t, X, Y)
    out = img.convert("RGB")
    if scale != 1:
        out = out.resize((int(out.width * scale), int(out.height * scale)), Image.LANCZOS)
    if path:
        out.save(path)
    return out
