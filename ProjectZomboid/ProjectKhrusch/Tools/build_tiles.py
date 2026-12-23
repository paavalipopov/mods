"""Build Khrusch's own tiles: python build_tiles.py

Redraws vanilla wall sprites, so the new tiles keep the vanilla shapes (and with them
how the game treats them), and writes:
  ProjectKhrusch/42.0/media/texturepacks/ProjectKhrusch.pack   the sprites
  ProjectKhrusch/42.0/media/ProjectKhrusch.tiles               their properties
  ProjectKhrusch/common/media/depthmaps/DEPTH_*.png            depth maps (windows, curtains)
  ProjectKhrusch/common/media/tileGeometry.txt                 their shapes, and where curtains hang
  Previews/custom_tiles.png                                    a contact sheet
  .cache/khrusch_walls_01.png                                  the tilesheet, for TileZed

Tileset khrusch_walls_01 (8 columns). Wall styles follow the vanilla sheet layout:
plain pieces at base..base+3 (W, N, NW, SE), window and door pieces at base+8..base+11.

Tileset khrusch_fixtures_01 (8 columns): 0-3 the red emergency lamp on a W, N, E or S wall.
Its light comes from media/lua/server/ProjectKhrusch_EmergencyLights.lua, not from the tile,
so it shines with the power off.

Tileset khrusch_windows_01 (8 columns): the living-room window, two squares wide, in two halves
(A 0-7, B 8-15; each W, N closed, then open, smashed and without glass, as in vanilla), and
the narrow window for kitchens and stair halls (C, 16-23).
Tileset khrusch_walls_02 (8 columns): wall pieces with the wide opening, 4 per wall style
in the order of kit.WIDE_WALLS, then the same for wall grime (kit.WIDE_GRIME).
Tileset khrusch_walls_03 (8 columns): the same for the narrow window, 2 pieces per wall style in
the order of kit.NARROW_WALLS, then grime.
Tileset khrusch_curtains_01 (8 columns): curtains for the windows (A, B, C as above).
"""
import os
import shutil
import zlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import kit
import paths
import tilepack as T
from pzdata import norm
from pzpack import Sprites

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
MEDIA = os.path.join(ROOT, "ProjectKhrusch", "42.0", "media")
COMMON = os.path.join(ROOT, "ProjectKhrusch", "common", "media")
PACK_NAME = "ProjectKhrusch"
TILESET = "khrusch_walls_01"
FIXTURES = "khrusch_fixtures_01"
WINDOWS = "khrusch_windows_01"
WIDE_WALLS = "khrusch_walls_02"
NARROW_WALLS = "khrusch_walls_03"
CURTAINS = "khrusch_curtains_01"
COLUMNS = 8
SEAM_BASE = 12          # khrusch_walls_01: outer walls with a seam (free, as parapets have no doors)
OFFSETS = (0, 1, 2, 3, 8, 9, 10, 11)

# Lower paint, upper whitewash, and the thin line between them (corridors, stair halls)
PAINTS = {"green": (70, 98, 78), "blue": (72, 92, 110), "brown": (112, 78, 62)}
WHITEWASH = (226, 223, 212)
PAINT_LINE = (60, 52, 48)
PAINT_SPLIT = 0.42          # share of the wall height under the line


def frame(sprites, name):
    r = sprites.get(name)
    img = Image.new("RGBA", (T.FRAME_W, T.FRAME_H), (0, 0, 0, 0))
    if r:
        sp, ox, oy, fx, fy = r
        img.alpha_composite(sp, (ox, oy))
    return img


def _rng(name):
    return np.random.default_rng(zlib.crc32(name.encode()))


def aggregate(img, name):
    """Concrete with small stones in it: light and dark specks, a few that glint."""
    a = np.asarray(img).astype(np.float32)
    alpha = a[..., 3] > 200
    rng = _rng(name)
    out = a.copy()
    h, w = alpha.shape
    n = int(alpha.sum() * 0.035)
    ys, xs = np.nonzero(alpha)
    pick = rng.choice(len(ys), size=n, replace=False)
    for k, i in enumerate(pick):
        y, x = ys[i], xs[i]
        r = rng.random()
        if r < 0.08:
            delta, size = 70, 1                     # glint
        elif r < 0.55:
            delta, size = rng.uniform(18, 38), rng.integers(1, 3)
        else:
            delta, size = -rng.uniform(18, 34), rng.integers(1, 3)
        y1, x1 = min(h, y + size), min(w, x + size)
        m = alpha[y:y1, x:x1]
        out[y:y1, x:x1, :3][m] = np.clip(out[y:y1, x:x1, :3][m] + delta, 0, 255)
    return Image.fromarray(out.astype(np.uint8), "RGBA")


GROOVE = (56, 66)            # vanilla's groove across the middle of this concrete, px over the floor
JOINT = (58, 56, 53)         # old mastic in the seams between panels
JOINT_W = 3.2                # half of the horizontal seam's width shows on each floor


def panel(img, name, geometry, seam=None):
    """Turn a concrete wall piece into part of a prefabricated panel one floor high.

    - Vanilla's groove across the middle goes; the seam runs along the floor line instead.
    - seam: "W" or "N" also draws the seam between two panels, on the piece's left edge."""
    _, bot = geometry
    a = np.asarray(img).astype(np.float32)
    h, w, _ = a.shape
    yy = np.arange(h)[:, None].repeat(w, axis=1)
    t = np.where(bot >= 0, bot[None, :] - yy, -1)                 # height over the floor line
    lo, hi = GROOVE
    span = hi - lo
    ys, xs = np.nonzero((t >= lo) & (t < hi) & (a[..., 3] > 0))
    a[ys, xs, :3] = a[np.minimum(ys + span + 2, h - 1), xs, :3]   # cover it with concrete below
    rng = _rng(name + "/seam")
    ripple = 0.5 * np.sin(np.arange(w) * 2 * np.pi / 32.0) + rng.normal(0, 0.25, w)
    depth = np.clip((JOINT_W + ripple[None, :] - t) / 1.2, 0, 1) * (t >= 0)
    grime = np.clip(1 - t / 14.0, 0, 1) * 0.12 * (t >= 0)         # dirt just over the seam
    if seam:
        x0 = WALL_FACES[seam][0]
        s = (np.arange(w) - x0)[None, :].repeat(h, axis=0)
        ripple = 0.5 * np.sin(yy * 2 * np.pi / 48.0) + rng.normal(0, 0.25, (h, 1))
        depth = np.maximum(depth, np.clip((JOINT_W + ripple - s) / 1.2, 0, 1) * (s >= -2))
        grime = np.maximum(grime, np.clip(1 - s / 10.0, 0, 1) * 0.10 * (s >= -2))
    # Leave the dark line along the very top of the wall as it is
    height = (bot - geometry[0])[None, :]
    keep = t > height - 4
    depth, grime = np.where(keep, 0, depth), np.where(keep, 0, grime)
    vis = a[..., 3] > 0
    dirt = np.array(JOINT, np.float32)
    rgb = a[..., :3] * (1 - grime[..., None])
    mix = (depth * rng.uniform(0.75, 0.95, (h, w)))[..., None]
    rgb = rgb * (1 - mix) + dirt * mix
    a[..., :3] = np.where(vis[..., None], np.clip(rgb, 0, 255), a[..., :3])
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def faded(img, name):
    """The same wallpaper, washed out: less colour, less contrast, a little yellowed."""
    a = np.asarray(img).astype(np.float32)
    rgb = a[..., :3]
    grey = rgb.mean(axis=2, keepdims=True)
    rgb = grey + (rgb - grey) * 0.35
    rgb = rgb * 0.82 + 255 * 0.12
    rgb = rgb * 0.85 + np.array([205, 195, 170], np.float32) * 0.15
    a[..., :3] = np.clip(rgb, 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def wall_columns(img):
    """Per column: the lowest and highest visible pixel of a plain wall piece."""
    alpha = np.asarray(img)[..., 3] > 0
    bot = np.full(alpha.shape[1], -1)
    top = np.full(alpha.shape[1], -1)
    for x in range(alpha.shape[1]):
        ys = np.nonzero(alpha[:, x])[0]
        if len(ys):
            top[x], bot[x] = ys[0], ys[-1]
    return top, bot


def corner_geometry(off, geo_w, geo_n):
    """wall_columns for the piece at this offset of a wall style."""
    if off in (2, 3):                     # corner and post: W face left of x=64, N face right
        left = np.arange(T.FRAME_W) < 64
        return tuple(np.where(left, geo_w[i], geo_n[i]) for i in (0, 1))
    return geo_n if off in (1, 9, 11) else geo_w


def two_tone(lower):
    """Paint the lower part of a plain wall, whitewash above, a thin line between."""
    def paint(img, name, geometry):
        top, bot = geometry
        a = np.asarray(img).astype(np.float32)
        lum = a[..., :3].mean(axis=2)
        vis = a[..., 3] > 0
        ref = np.median(lum[vis]) if vis.any() else 1.0
        shade = np.clip(lum / max(ref, 1.0), 0.55, 1.25)[..., None]
        h, w = lum.shape
        yy = np.arange(h)[:, None].repeat(w, axis=1)
        height = np.where(bot >= 0, bot - top, 0)[None, :].repeat(h, axis=0)
        above = np.where(bot >= 0, bot[None, :] - yy, 0)
        under = above < height * PAINT_SPLIT
        line = np.abs(above - height * PAINT_SPLIT) < 1.6
        colour = np.where(under[..., None], np.array(lower, np.float32),
                          np.array(WHITEWASH, np.float32))
        colour = np.where(line[..., None], np.array(PAINT_LINE, np.float32), colour)
        rng = _rng(name)
        noise = rng.normal(0, 2.5, size=(h, w, 1)).astype(np.float32)
        a[..., :3] = np.where(vis[..., None], np.clip(colour * shade + noise, 0, 255), a[..., :3])
        return Image.fromarray(a.astype(np.uint8), "RGBA")
    return paint


# (label, base in our sheet, vanilla tileset, vanilla base, how to redraw)
STYLES = [
    ("concrete panels", 0, "walls_garage_02", 16, "panel"),
    ("concrete parapet", 4, "walls_garage_02", 20, "aggregate"),
    ("green paint, whitewash", 16, "walls_interior_house_03", 20, "green"),
    ("blue paint, whitewash", 20, "walls_interior_house_03", 20, "blue"),
    ("brown paint, whitewash", 32, "walls_interior_house_03", 20, "brown"),
    ("faded floral wallpaper", 48, "walls_interior_house_03", 52, "faded"),
    ("faded pink wallpaper", 52, "walls_interior_house_04", 52, "faded"),
    ("faded green damask", 64, "walls_interior_house_02", 84, "faded"),
]


def tile_name(i):
    return f"{TILESET}_{i}"


# Wall planes in a 128 x 256 frame: corner where the wall starts, the step along it per
# pixel of width, and the step out of the wall into the square (1 px)
WALL_PLANES = {
    "W": ((0, 224), (1, -0.5), (0.9, 0.45)),
    "N": ((64, 192), (1, 0.5), (-0.9, 0.45)),
    "E": ((128, 224), (-1, 0.5), (-0.9, -0.45)),
    "S": ((0, 224), (1, 0.5), (0.9, -0.45)),
}
LAMP_FACINGS = ("W", "N", "E", "S")


def emergency_lamp(facing, ss=4):
    """A small steel box high on the wall with a glowing red lens."""
    (ox, oy), (ax, ay), (nx, ny) = WALL_PLANES[facing]
    s0, s1, t0, t1, depth = 22, 42, 150, 160, 5

    def p(s, t, out=0.0):
        return ((ox + ax * s + nx * out) * ss, (oy + ay * s - t + ny * out) * ss)

    size = (T.FRAME_W * ss, T.FRAME_H * ss)
    glow = Image.new("RGBA", size, (0, 0, 0, 0))
    gx, gy = p((s0 + s1) / 2, (t0 + t1) / 2)
    ImageDraw.Draw(glow).ellipse((gx - 22 * ss, gy - 14 * ss, gx + 22 * ss, gy + 14 * ss),
                                 fill=(255, 40, 30, 70))
    glow = glow.filter(ImageFilter.GaussianBlur(7 * ss))
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    img.alpha_composite(glow)
    d = ImageDraw.Draw(img)
    end = s0 if facing in ("W", "E", "S") else s1          # the end that faces the camera
    d.polygon([p(end, t0), p(end, t0, depth), p(end, t1, depth), p(end, t1)],
              fill=(120, 120, 118, 255))                      # side
    d.polygon([p(s0, t1), p(s1, t1), p(s1, t1, depth), p(s0, t1, depth)],
              fill=(196, 196, 190, 255))                      # top
    d.polygon([p(s0, t0, depth), p(s1, t0, depth), p(s1, t1, depth), p(s0, t1, depth)],
              fill=(150, 150, 146, 255))                      # front frame
    d.polygon([p(s0 + 2.5, t0 + 2, depth), p(s1 - 2.5, t0 + 2, depth),
               p(s1 - 2.5, t1 - 2, depth), p(s0 + 2.5, t1 - 2, depth)],
              fill=(185, 28, 22, 255))                        # lens
    d.polygon([p(s0 + 7, t0 + 3.5, depth), p(s1 - 7, t0 + 3.5, depth),
               p(s1 - 7, t1 - 3.5, depth), p(s0 + 7, t1 - 3.5, depth)],
              fill=(255, 105, 80, 255))                       # bright core
    return img.resize((T.FRAME_W, T.FRAME_H), Image.LANCZOS)


# ---------------------------------------------------------------------------------------
# The wide window: one squarish window over two squares, drawn in two halves. Half A holds one
# large pane; half B a casement with a small vent pane over it (the khrushchyovka pattern).
# s runs along the wall (0-64 per square), t up from the floor.
# ---------------------------------------------------------------------------------------
OPENING = {"A": (11, 64), "B": (0, 53),     # the hole in the wall, along s
           "C": (10, 54)}                   # C is the narrow window for kitchens and stairs
# WindowShape says which opening the game outlines when it cuts a wall away. Vanilla's shapes 6
# and 7 are the halves of a window two squares wide (s as above, t 60-188), 9 is a tall single
# one (s 5-57); ours fit inside.
SHAPE = {"A": "6", "B": "7", "C": "9"}
SILL, HEAD, TRANSOM = 60, 150, 124          # its bottom and top, and the bar under the vent
WALL_FACES = {"W": (2, 223), "N": (60, 190)}    # where vanilla's wall sprites start
GLASS = (153, 183, 193, 99)                 # vanilla's
WHITE = {"W": (204, 201, 196), "N": (232, 229, 223)}    # frame paint on each wall
SHADE = {"W": (150, 147, 142), "N": (176, 172, 166)}
STATES = ("closed", "open", "smashed", "no glass")      # vanilla's tile offsets 0, 2, 4, 6


def _on_wall(facing, ss):
    _, (ax, ay), (nx, ny) = WALL_PLANES[facing]
    ox, oy = WALL_FACES[facing]

    def p(s, t, out=0.0):
        return ((ox + ax * s + nx * out) * ss, (oy + ay * s - t + ny * out) * ss)
    return p


def _quad(p, s0, s1, t0, t1, out=0.0):
    return [p(s0, t0, out), p(s1, t0, out), p(s1, t1, out), p(s0, t1, out)]


def _mask(facing, quads, ss=4):
    """Pixels of a 1x frame that the given (s0, s1, t0, t1) rectangles on the wall cover."""
    p = _on_wall(facing, ss)
    m = Image.new("L", (T.FRAME_W * ss, T.FRAME_H * ss), 0)
    for q in quads:
        ImageDraw.Draw(m).polygon(_quad(p, *q), fill=255)
    return np.asarray(m.resize((T.FRAME_W, T.FRAME_H), Image.BOX)) > 127


def opening_masks(facing, half):
    """-> (window, reveal): the pixels the window fills, and the thickness of the wall seen in
    the hole (at the bottom, and at the far end of the opening).

    The window sprite and the wall piece must not share a pixel: they lie at the same depth,
    and the game would mix them in a dotted pattern."""
    s0, s1 = OPENING[half]
    hole = _mask(facing, [(s0, s1, SILL, HEAD)])
    bands = [(s0 - 9, s1 + 9, SILL - 9, SILL + 3)]
    if facing == "N" and half in "AC":
        bands.append((s0 - 9, s0 + 3, SILL - 9, HEAD + 9))
    if facing == "W" and half in "BC":
        bands.append((s1 - 3, s1 + 9, SILL - 9, HEAD + 9))
    band = _mask(facing, bands)
    return hole & ~band, hole & band


def wide_wall(plain, piece, facing, half):
    """Cut the wide opening into a plain wall piece; `piece` is its vanilla window piece,
    which gives the colour of the reveal."""
    window, reveal = opening_masks(facing, half)
    colour = piece.getpixel((74, 90) if facing == "N" else (52, 90))
    if colour[3] < 200:
        colour = (110, 104, 96, 255)
    a = np.asarray(plain).copy()
    a[window] = 0
    a[reveal] = colour
    return Image.fromarray(a, "RGBA")


def wide_window(facing, half, state, ss=4):
    """One half of the window. Everything is clipped to the opening, with hard edges."""
    p = _on_wall(facing, ss)
    white, shade = WHITE[facing] + (255,), SHADE[facing] + (255,)
    size = (T.FRAME_W * ss, T.FRAME_H * ss)
    s0, s1 = OPENING[half]
    if facing == "N" and half in "AC":       # the frame starts where the reveal ends
        s0 += 3
    if facing == "W" and half in "BC":
        s1 -= 3
    jamb, post = 4.5, 2.5                    # outer frame, and each half of the middle post
    left, right = {"A": (jamb, post), "B": (post, jamb), "C": (jamb, jamb)}[half]
    panes = [(s0 + left, s1 - right, SILL + 7.5, HEAD - 4.5)]
    if half in "BC":
        a, b, lo, hi = panes[0]
        panes = [(a, b, lo, TRANSOM - 1.8), (a, b, TRANSOM + 1.8, hi)]

    # Glass and shards, on their own layer behind the frame
    glass = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(glass)
    rng = _rng(f"{facing}{state}{half}")
    for k, (a, b, lo, hi) in enumerate(panes):
        if state == "closed" or (state == "open" and k > 0):
            d.polygon(_quad(p, a - 1, b + 1, lo - 1, hi + 1), fill=GLASS)
            for u in (0.18, 0.3):                              # a faint reflection
                x = a + (b - a) * u
                d.polygon([p(x, lo), p(x + 2.5, lo), p(min(b, x + 14), hi), p(min(b, x + 11.5), hi)],
                          fill=(196, 214, 220, 120))
        elif state == "smashed":                               # shards left along the edges
            for edge in range(4):
                n = 6 if edge < 2 else 4
                for i in range(n):
                    u0, u1 = i / n, (i + 1) / n
                    depth = rng.uniform(3, 13)
                    mid = (u0 + u1) / 2 + rng.uniform(-0.04, 0.04)
                    if edge < 2:                               # sides
                        base, sign = ((a, 1), (b, -1))[edge]
                        tri = [p(base, lo + (hi - lo) * u0), p(base, lo + (hi - lo) * u1),
                               p(base + sign * depth, lo + (hi - lo) * mid)]
                    else:                                      # bottom and top
                        base, sign = ((lo, 1), (hi, -1))[edge - 2]
                        tri = [p(a + (b - a) * u0, base), p(a + (b - a) * u1, base),
                               p(a + (b - a) * mid, base + sign * depth)]
                    d.polygon(tri, fill=(170, 198, 207, 150))

    # Frame: fill more than the outline (it is clipped below), then clear the panes
    frame_ = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(frame_)
    d.polygon(_quad(p, s0 - 4, s1 + 4, SILL - 4, HEAD + 4), fill=white)
    d.polygon(_quad(p, s0 - 4, s1 + 4, SILL - 4, SILL + 4.2), fill=shade)
    for a, b, lo, hi in panes:
        d.polygon(_quad(p, a - 0.9, b + 0.9, lo - 0.9, hi + 0.9), fill=shade)
        d.polygon(_quad(p, a, b, lo, hi), fill=(0, 0, 0, 0))
    if state == "open":
        # The leaf, swung into the room from the side that keeps it in front of its opening
        a, b, lo, hi = panes[0]
        hinge = b if facing == "N" else a

        def q(o0, o1, y0, y1):
            return [p(hinge, y0, o0), p(hinge, y0, o1), p(hinge, y1, o1), p(hinge, y1, o0)]
        d.polygon(q(0, 21, lo, hi), fill=white)
        d.polygon(q(2.6, 18.4, lo + 3.4, hi - 3.4), fill=shade)
        d.polygon(q(3.2, 17.8, lo + 4, hi - 4), fill=GLASS)

    window, _ = opening_masks(facing, half)
    g = np.asarray(glass.resize((T.FRAME_W, T.FRAME_H), Image.LANCZOS)).copy()
    fr = np.asarray(frame_).astype(np.float32).reshape(T.FRAME_H, ss, T.FRAME_W, ss, 4)
    solid = (fr[..., 3] > 200)[..., None]
    share = solid.mean(axis=(1, 3))[..., 0]
    rgb = (fr[..., :3] * solid).sum(axis=(1, 3)) / np.maximum(solid.sum(axis=(1, 3)), 1)
    out = g
    leaf_glass = (fr[..., 3].mean(axis=(1, 3)) > 60) & (share <= 0.5)
    out[leaf_glass] = GLASS
    m = share > 0.5
    out[m, :3], out[m, 3] = rgb[m].astype(np.uint8), 255
    out[~window] = 0
    return Image.fromarray(out, "RGBA")


def wide_grime(plain, facing, half):
    """Wall grime for a wall with the wide opening: the plain piece without the opening."""
    window, reveal = opening_masks(facing, half)
    a = np.asarray(plain).copy()
    a[window | reveal] = 0
    return Image.fromarray(a, "RGBA")


# Curtains for the wide window: one rod over both halves, a panel at each outer side. Made from
# vanilla's white curtains, without their soft shadows, which would lie on the glass.
CURTAIN_SIDES = "WENS"                      # vanilla's order; open versions follow at +4
CURTAIN_LEFT = {"W": 2, "E": 62, "N": 60, "S": 1}       # first pixel column of a square's share
CURTAIN_SLOPE = {"W": -0.5, "E": -0.5, "N": 0.5, "S": 0.5}


def wide_curtain(closed_img, open_img, side, half, state):
    """half A keeps the left panel, half B the right one, and the rod runs through; C, for the
    narrow window, keeps both panels."""
    src = np.asarray(closed_img if state == "closed" else open_img).copy()
    src[src[..., 3] < 200] = 0
    if half == "C":
        return Image.fromarray(src, "RGBA")
    x0, slope = CURTAIN_LEFT[side], CURTAIN_SLOPE[side]
    x1 = min(x0 + 63, T.FRAME_W - 1)
    cols = np.nonzero(src[..., 3].any(axis=0))[0]
    mid = int(cols[0] + cols[-1]) // 2
    out = np.zeros_like(src)
    inner = range(mid, x1 + 1) if half == "A" else range(x0, mid + 1)
    outer = range(0, mid) if half == "A" else range(mid + 1, T.FRAME_W)
    for x in outer:
        out[:, x] = src[:, x]
    end = cols[-1] - 5 if half == "A" else cols[0] + 5          # last column before the knob
    for x in inner:
        if state == "open":                                     # only the rod goes on
            sx = mid
        else:                                                   # stretch the cloth to the middle
            far = x1 if half == "A" else x0
            sx = int(round(mid + (x - mid) * (end - mid) / max(1, abs(far - mid)) *
                           (1 if far > mid else -1)))
        dy = int(round((x - sx) * slope))
        col = src[:, sx]
        ys = np.nonzero(col[:, 3])[0]
        ys = ys[(ys + dy >= 0) & (ys + dy < T.FRAME_H)]
        out[ys + dy, x] = col[ys]
    return Image.fromarray(out, "RGBA")


def window_props(facing, half, state):
    """Vanilla's window properties, without those that let you pick the window up."""
    p = {"CustomName": "Window", "GroupName": "Wide White", "Facing": facing,
         "WindowShape": SHAPE[half], "attached" + facing: ""}
    if state == "closed":
        p.update({"window" + facing: "", "IsClosedState": "", "OpenTileOffset": "2",
                  "SmashedTileOffset": "4", "GlassRemovedOffset": "6"})
    if state != "no glass":
        p["MaterialType"] = "Glass_Light" if state == "smashed" else "Glass"
    return p


def curtain_props(side, state):
    facing = {"W": "E", "E": "W", "N": "S", "S": "N"}[side]
    p = {"CustomName": "Curtain", "GroupName": "Wide White", "Facing": facing, "IsLow": "",
         "attached" + side: "", "curtain" + side: ""}
    if state == "closed":
        p.update({"IsClosedState": "", "MaterialType": "Fabric"})
    return p


# Depth (B42): the game sorts what stands on a square by depth maps, one picture per tileset.
# Ours are vanilla's: without them the curtains hung in front of a bed against the same wall.
# (tileDepthTextureAssignments.txt can't lend a mod's tile a vanilla map.)
CURTAIN_OFFSET = {"W": "-0.4062 1.9688 0.0000", "N": "0.0000 1.9688 -0.4062"}


def depth_map(tileset, images, source):
    """The depth picture for one of our tilesets; source(i) -> (vanilla tileset, tile index)."""
    sheets = {}
    out = np.zeros((tileset.rows * T.FRAME_H, COLUMNS * T.FRAME_W), np.uint8)
    for i in range(len(tileset.tiles)):
        name, idx = source(i)
        if name not in sheets:
            sheets[name] = np.asarray(Image.open(paths.depth_map(name)).convert("RGBA"))
        x, y = idx % COLUMNS * T.FRAME_W, idx // COLUMNS * T.FRAME_H
        tile = sheets[name][y:y + T.FRAME_H, x:x + T.FRAME_W]
        d = np.where(tile[..., 3] > 0, tile[..., 0], 0).astype(np.uint8)
        # Vanilla's maps can be a pixel or two narrower than our sprites: spread them outwards
        need = np.asarray(images[f"{tileset.name}_{i}"])[..., 3] > 0
        for _ in range(8):
            if not (need & (d == 0)).any():
                break
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                near = np.roll(d, (dy, dx), (0, 1))
                d = np.where((d == 0) & (near > 0), near, d)
        x, y = i % COLUMNS * T.FRAME_W, i // COLUMNS * T.FRAME_H
        out[y:y + T.FRAME_H, x:x + T.FRAME_W] = d
    img = Image.fromarray(out, "P")
    img.putpalette([v for g in range(256) for v in (g, g, g)])
    return img


# Vanilla's curtain shapes (W, E, N, S): boxes in 1/10000 of a square, x east, y up, z south
CURTAIN_BOXES = [
    [("-4284x0x1", "-247x0x-5000", "247x24494x5000")],
    [("4220x0x-78", "-229x0x-5000", "229x24494x5000"), ("0x0x0", "4900x0x-8000", "5000x24495x8000")],
    [("0x0x0", "-5000x0x-4500", "5000x24495x-4300")],
    [("0x0x0", "-4500x0x4500", "5000x24495x5000")]]


def geometry_file(n_windows, n_curtains):
    """tileGeometry.txt: curtain positions for the windows, shapes for the curtains. Curtains
    must be Translucent, as vanilla's are, or the game draws them over a bed in front of them."""
    def tile(tileset, i, boxes, prop):
        out = [f"        /* {tileset}_{i} */", "        tile", "        {",
               f"            xy = {i % COLUMNS}x{i // COLUMNS},", ""]
        for move, lo, hi in boxes:
            out += ["            box", "            {", f"                translate = {move},",
                    "                rotate = 0x0x0,", f"                min = {lo},",
                    f"                max = {hi},", "            }", ""]
        return out + ["            properties", "            {", f"                {prop},",
                      "            }", "        }", ""]

    geo = ["tileGeometry", "{", "    VERSION = 2,", ""]
    for name, n, boxes, prop in (
            (WINDOWS, n_windows, lambda i: [], lambda i: f"CurtainOffset = {CURTAIN_OFFSET['WN'[i % 2]]}"),
            (CURTAINS, n_curtains, lambda i: CURTAIN_BOXES[i % 4], lambda i: "Translucent = true")):
        geo += ["    tileset", "    {", f"        name = {name},", ""]
        for i in range(n):
            geo += tile(name, i, boxes(i), prop(i))
        geo += ["    }", ""]
    return "\n".join(geo + ["}", ""])


def lamp_props(facing):
    return {"CustomName": "Emergency Light", "GroupName": "Red", "Facing": facing,
            "IsHigh": "", "MoveType": "WallObject", "attached" + facing: ""}


def build(preview=True):
    import tilepack
    sprites = Sprites(paths.texture_packs())
    vanilla = {t.name: t for t in tilepack.read_tiles(open(
        paths.tile_definitions().replace(".tiles.txt", ".tiles"), "rb").read())}
    rows = (max(b for _, b, *_ in STYLES) + 12 + COLUMNS - 1) // COLUMNS
    ts = T.Tileset(TILESET, COLUMNS, rows, ident=1)
    images = {}
    for label, base, src, sbase, how in STYLES:
        # Wall geometry comes from the plain W and N pieces of the same vanilla style
        geo_w = wall_columns(frame(sprites, f"{src}_{sbase}"))
        geo_n = wall_columns(frame(sprites, f"{src}_{sbase + 1}"))
        for off in OFFSETS:
            vname = f"{src}_{sbase + off}"
            if label == "concrete parapet" and off > 3:
                continue                  # a low wall has no window or door pieces
            img = frame(sprites, vname)
            if how in ("aggregate", "panel"):
                img = aggregate(img, tile_name(base + off))
                if how == "panel":
                    img = panel(img, tile_name(base + off), corner_geometry(off, geo_w, geo_n))
            elif how == "faded":
                img = faded(img, tile_name(base + off))
            else:
                img = two_tone(PAINTS[how])(img, tile_name(base + off),
                                            corner_geometry(off, geo_w, geo_n))
            images[tile_name(base + off)] = img
            props = dict(vanilla[src].tiles[sbase + off])
            for key in ("CornerNorthWall", "CornerWestWall"):
                if key in props:
                    vidx = int(props[key].rsplit("_", 1)[1]) - sbase
                    props[key] = tile_name(base + vidx)
            ts.tiles[base + off] = props
    # Outer walls with the seam between two panels on their left edge: W and N, plain pieces only
    src, sbase = "walls_garage_02", 16
    for k, facing in enumerate("WN"):
        i = SEAM_BASE + k
        img = aggregate(frame(sprites, f"{src}_{sbase + k}"), tile_name(k))
        geo = wall_columns(frame(sprites, f"{src}_{sbase + k}"))
        images[tile_name(i)] = panel(img, tile_name(k), geo, seam=facing)
        ts.tiles[i] = dict(vanilla[src].tiles[sbase + k])
    fixtures = T.Tileset(FIXTURES, COLUMNS, 1, ident=2)
    for i, facing in enumerate(LAMP_FACINGS):
        images[f"{FIXTURES}_{i}"] = emergency_lamp(facing)
        fixtures.tiles[i] = lamp_props(facing)

    # The wide window (A in 0-7, B in 8-15), the narrow one (C in 16-23) and the wall pieces
    windows = T.Tileset(WINDOWS, COLUMNS, 3, ident=3)
    for h, half in enumerate("ABC"):
        for s, state in enumerate(STATES):
            for f, facing in enumerate("WN"):
                i = 8 * h + 2 * s + f
                images[f"{WINDOWS}_{i}"] = wide_window(facing, half, state)
                windows.tiles[i] = window_props(facing, half, state)
    pieces = 4 * (len(kit.WIDE_WALLS) + len(kit.WIDE_GRIME))
    wide = T.Tileset(WIDE_WALLS, COLUMNS, (pieces + COLUMNS - 1) // COLUMNS, ident=4)

    def picture(tile):
        return images[norm(tile)] if norm(tile) in images else frame(sprites, norm(tile))

    for k, entry in enumerate(kit.WIDE_WALLS):
        for h, half in enumerate("AB"):
            for f, facing in enumerate("WN"):
                i = 4 * k + 2 * h + f
                name = {"W": "West", "N": "North"}[facing]
                images[f"{WIDE_WALLS}_{i}"] = wide_wall(
                    picture(entry.tile(name)), picture(entry.tile(name + "Window")), facing, half)
                wide.tiles[i] = {"Window" + facing: "", "WindowShape": SHAPE[half], "wall": ""}
    for k, entry in enumerate(kit.WIDE_GRIME, len(kit.WIDE_WALLS)):
        for h, half in enumerate("AB"):
            for f, facing in enumerate("WN"):
                i = 4 * k + 2 * h + f
                src = norm(entry.tile({"W": "West", "N": "North"}[facing]))
                images[f"{WIDE_WALLS}_{i}"] = wide_grime(frame(sprites, src), facing, half)
                sheet_, idx = src.rsplit("_", 1)
                wide.tiles[i] = dict(vanilla[sheet_].tiles[int(idx)])

    # The same for the narrow window: 2 pieces per wall style, then grime
    pieces = 2 * (len(kit.NARROW_WALLS) + len(kit.WIDE_GRIME))
    narrow = T.Tileset(NARROW_WALLS, COLUMNS, (pieces + COLUMNS - 1) // COLUMNS, ident=6)
    for k, entry in enumerate(kit.NARROW_WALLS + kit.WIDE_GRIME):
        for f, facing in enumerate("WN"):
            i = 2 * k + f
            name = {"W": "West", "N": "North"}[facing]
            if k < len(kit.NARROW_WALLS):
                img = wide_wall(picture(entry.tile(name)), picture(entry.tile(name + "Window")),
                                facing, "C")
                props = {"Window" + facing: "", "WindowShape": SHAPE["C"], "wall": ""}
            else:
                src = norm(entry.tile(name))
                img = wide_grime(frame(sprites, src), facing, "C")
                sheet_, idx = src.rsplit("_", 1)
                props = dict(vanilla[sheet_].tiles[int(idx)])
            images[f"{NARROW_WALLS}_{i}"], narrow.tiles[i] = img, props

    # Curtains (A in 0-7, B in 8-15, C in 16-23; closed W, E, N, S, then the same drawn back)
    curtains = T.Tileset(CURTAINS, COLUMNS, 3, ident=5)
    for h, half in enumerate("ABC"):
        for s, state in enumerate(("closed", "open")):
            for k, side in enumerate(CURTAIN_SIDES):
                i = 8 * h + 4 * s + k
                images[f"{CURTAINS}_{i}"] = wide_curtain(
                    frame(sprites, f"fixtures_windows_curtains_01_{8 + k}"),
                    frame(sprites, f"fixtures_windows_curtains_01_{12 + k}"), side, half, state)
                curtains.tiles[i] = curtain_props(side, state)

    os.makedirs(os.path.join(MEDIA, "texturepacks"), exist_ok=True)
    with open(os.path.join(MEDIA, "texturepacks", PACK_NAME + ".pack"), "wb") as f:
        # Pages named like vanilla's (Tiles2x0, ...) and no wider than its 1024: a page
        # named like one of its sprites could stand in for that sprite.
        f.write(T.build_pack(images, page_size=1024, page_prefix="ProjectKhrusch"))
    with open(os.path.join(MEDIA, PACK_NAME + ".tiles"), "wb") as f:
        f.write(T.write_tiles([ts, fixtures, windows, wide, curtains, narrow]))

    # Depth data goes in common/: in 42.23 the game did not read it from the 42.0/ folder
    os.makedirs(os.path.join(COMMON, "depthmaps"), exist_ok=True)
    with open(os.path.join(COMMON, "tileGeometry.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(geometry_file(len(windows.tiles), len(curtains.tiles)))
    for tset, source in ((windows, lambda i: ("fixtures_windows_01", i % 2)),
                         (curtains, lambda i: ("fixtures_windows_curtains_01", i % 4))):
        depth_map(tset, images, source).save(
            os.path.join(COMMON, "depthmaps", f"DEPTH_{tset.name}.png"), transparency=0)
    for old in ("tileDepthTextureAssignments.txt", "tileGeometry.txt", "depthmaps"):
        p = os.path.join(MEDIA, old)          # from earlier builds
        if os.path.isdir(p):
            shutil.rmtree(p)
        elif os.path.exists(p):
            os.remove(p)

    # The tilesheet for TileZed, and a contact sheet
    os.makedirs(paths.CACHE, exist_ok=True)
    for tset in (ts, fixtures, windows, wide, curtains, narrow):
        sheet = Image.new("RGBA", (COLUMNS * T.FRAME_W, tset.rows * T.FRAME_H), (0, 0, 0, 0))
        for name, img in images.items():
            if name.rsplit("_", 1)[0] == tset.name:
                i = int(name.rsplit("_", 1)[1])
                sheet.alpha_composite(img, ((i % COLUMNS) * T.FRAME_W, (i // COLUMNS) * T.FRAME_H))
        sheet.save(os.path.join(paths.CACHE, tset.name + ".png"))
    if not preview:
        print(f"{len(images)} tiles in 6 tilesets; pack and .tiles written to {MEDIA}")
        return ts
    from sheet import grid
    cells = []
    for label, base, *_ in STYLES:
        for off in (0, 1, 8) if tile_name(base + 8) in images and base != 4 else (0, 1, 2):
            cells.append((f"{base + off} {label[:6]}", [tile_name(base + off)]))
    # The lamp on painted walls (W, N), and its E and S versions alone
    cells.append(("lamp W", [tile_name(16), f"{FIXTURES}_0"]))
    cells.append(("lamp N", [tile_name(17), f"{FIXTURES}_1"]))
    cells.append(("lamp E", [f"{FIXTURES}_2"]))
    cells.append(("lamp S", [f"{FIXTURES}_3"]))
    # The wide window in its concrete wall: both halves on a north wall, in every state
    for s, state in enumerate(STATES):
        for h, half in enumerate("ABC"):
            cells.append((f"window {half} {state}",
                          [f"{NARROW_WALLS}_1" if half == "C" else f"{WIDE_WALLS}_{2 * h + 1}",
                           f"{WINDOWS}_{8 * h + 2 * s + 1}"]))
    grid(cells, os.path.join(ROOT, "Previews", "custom_tiles.png"), cols=9, scale=0.6,
         title="Khrusch's own tiles: walls (W, N, window piece), emergency lamp, wide window",
         sprites=dict(images))
    print(f"{len(images)} tiles in 6 tilesets; pack and .tiles written to {MEDIA}")
    return ts


if __name__ == "__main__":
    build()
