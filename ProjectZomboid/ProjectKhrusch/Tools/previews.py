"""Preview images of the templates: floor plans plus isometric views drawn with the
game's sprites."""
import os

from PIL import Image, ImageDraw

from render import plan, iso, _font

BG = (34, 36, 40)


def _row(images, gap=12, top=False):
    W = sum(i.width for i in images) + gap * (len(images) - 1)
    H = max(i.height for i in images)
    out = Image.new("RGB", (W, H), BG)
    x = 0
    for i in images:
        out.paste(i, (x, 0 if top else (H - i.height) // 2))
        x += i.width + gap
    return out


def _col(images, gap=8):
    W = max(i.width for i in images)
    H = sum(i.height for i in images) + gap * (len(images) - 1)
    out = Image.new("RGB", (W, H), BG)
    y = 0
    for i in images:
        out.paste(i, (0, y))
        y += i.height + gap
    return out


def _titled(img, title):
    out = Image.new("RGB", (img.width, img.height + 24), BG)
    out.paste(img, (0, 24))
    ImageDraw.Draw(out).text((8, 5), title, fill=(235, 235, 235), font=_font(13))
    return out


def _zoom(b, level, x0, y0, x1, y1, scale):
    """Draw an isometric close-up of squares [x0, x1) x [y0, y1) on one floor."""
    full = iso(b, [level], None, cut=True, scale=1.0)
    ox = (b.h + 1) * 64 - 64

    def S(x, y):
        return ox + (x - y) * 64 + 64, (x + y) * 32 + 192

    pts = [S(x, y) for x in (x0, x1) for y in (y0, y1)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    crop = full.crop((min(xs) - 64, min(ys) - 230, max(xs) + 64, max(ys) + 40))
    return crop.resize((int(crop.width * scale), int(crop.height * scale)), Image.LANCZOS)


def preview(name, b, outdir):
    """Write the preview images of one building; return their paths."""
    outs = []
    n = len(b.floors)
    big = b.w > 20
    px = 16 if big else (40 if b.w <= 7 else 30)
    plans = [plan(b, lv, None, title=f"floor {lv}" if n > 1 else None, px=px,
                  legend=(lv == n - 1))[0] for lv in range(n)]
    if n == 1:
        img = _row([plans[0], iso(b, [0], None, cut=True, scale=0.6)])
        path = os.path.join(outdir, name + ".png")
        _titled(img, name).save(path)
        return [path]
    if not big:
        # Show the plans in a row, with a close-up of each floor below
        views = [_titled(_zoom(b, lv, 2, 2, b.w - 2, b.h - 2, 0.5), f"floor {lv}")
                 for lv in range(n)]
        img = _col([_row(plans, top=True), _row(views, top=True)], gap=20)
        path = os.path.join(outdir, name + ".png")
        _titled(img, name).save(path)
        return [path]
    # Stack the plans of a long building, then add two isometric views
    path = os.path.join(outdir, name + "_plans.png")
    _titled(_col(plans), name + " - plans").save(path)
    outs.append(path)
    path = os.path.join(outdir, name + "_floor1.png")
    _titled(iso(b, [1], None, cut=True, scale=0.32), name + " - floor 1").save(path)
    outs.append(path)
    path = os.path.join(outdir, name + "_floor1_close.png")
    _titled(_zoom(b, 1, 0, 0, 30, 15, 0.55),
            name + " - floor 1, crossing and the first flats").save(path)
    outs.append(path)
    return outs
