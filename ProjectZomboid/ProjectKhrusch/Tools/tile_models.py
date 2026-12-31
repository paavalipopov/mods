"""Furniture of our own, which vanilla doesn't have: drawing boards, typewriters, a computer of the seventies,
a model of the block, a sandbox, laundry on a line, a frame to beat carpets on, a game of chess,
a long table laid for many, what stands around a swimming pool (tile_pool.py).

Each piece is built of flat faces in space and drawn the way the game draws its own: x runs east and y south
in squares, z up in pixels. The painter keeps the depth of every pixel, and the game gets that too, so that
it can sort our pieces among its own. A piece is modelled with its back to the north wall and turned for the
other sides."""
import math
import sys

import numpy as np
from PIL import Image

import tile_pool
import tilepack as T
from tile_base import noise, seeded

SS = 4
TABLE = 68                      # px: how high things on a table stand, in vanilla's pictures too
STOREY = 192
CUT = (13, 13, 14)              # where something goes on upstairs: flat black, like the top of a cut wall
LIGHT = {"top": 1.12, "south": 1.0, "east": 0.80}       # how much light a face gets
STEEL, DARK, BLACK, CREAM = (128, 132, 128), (66, 69, 68), (34, 35, 36), (206, 198, 172)
WOOD, PALE_WOOD, PAPER = (128, 92, 58), (176, 144, 98), (222, 216, 198)
BLUE, RED, GREEN, GREY = (66, 88, 112), (142, 48, 40), (84, 104, 84), (164, 166, 160)


class Model:
    """Faces of one piece, w x h squares with its back to the north. stains: how blotchy its paint is."""

    def __init__(self, name, w=1, h=1, stains=0.10):
        self.name, self.w, self.h, self.stains = name, w, h, stains
        self.faces = []             # (points, colour, shade or None, layer)
        self.shades = []            # patches of shadow on the floor: (x0, y0, x1, y1, strength)

    # ---- shapes. A point is (x, y, z) -------------------------------------------------
    def face(self, points, colour, shade=None, layer=0):
        """A flat face. Its light follows from where it looks; layer: above others in the same plane."""
        self.faces.append(([tuple(map(float, p)) for p in points], colour, shade, layer))

    def box(self, x0, y0, z0, x1, y1, z1, colour, top=None):
        a, b = (x0, y0), (x1, y1)
        self.face([(a[0], a[1], z1), (b[0], a[1], z1), (b[0], b[1], z1), (a[0], b[1], z1)], top or colour)
        for (xa, ya), (xb, yb) in (((a[0], b[1]), (b[0], b[1])), ((b[0], a[1]), (b[0], b[1])),
                                   ((a[0], a[1]), (b[0], a[1])), ((a[0], a[1]), (a[0], b[1]))):
            self.face([(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)], colour)

    def rod(self, a, b, r, colour, n=6):
        """A bar from a to b. r: half its width in px."""
        a, b = np.array(a, float), np.array(b, float)
        scale = np.array((90.5, 90.5, 1.0))         # a square is this many px along x or y
        d = (b - a) * scale
        d /= np.linalg.norm(d)
        u = np.cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0))
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        ring = [(math.cos(2 * math.pi * k / n) * u + math.sin(2 * math.pi * k / n) * v) * r / scale
                for k in range(n)]
        for k in range(n):
            p, q = ring[k], ring[(k + 1) % n]
            self.face([a + p, a + q, b + q, b + p], colour)
        for end in (a, b):
            self.face([end + p for p in ring], colour)

    def disc(self, centre, r, colour, plane="south", layer=1, n=20, inner=None):
        """A round face that looks south (or up, or east). r in px."""
        x, y, z = centre
        k = 90.5
        ring = []
        for i in range(n):
            c, s = r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)
            ring.append({"south": (x + c / k, y, z + s), "top": (x + c / k, y + s / k, z),
                         "east": (x, y + c / k, z + s)}[plane])
        self.face(ring, colour, layer=layer)

    def shadow(self, x0, y0, x1, y1, strength=0.34):
        self.shades.append((x0, y0, x1, y1, strength))


def _turned(p, side, w, h):
    """A point of a model with its back to the north, for its back to another side."""
    x, y, z = p
    return {"N": (x, y, z), "S": (w - x, h - y, z), "W": (y, w - x, z), "E": (h - y, x, z)}[side]


def _light(points):
    """How bright a face is, or None if it looks away from us."""
    p = np.array(points) * (90.5, 90.5, 1.0)
    normal = np.zeros(3)
    for a, b in zip(p, np.roll(p, -1, axis=0)):
        normal += np.cross(a, b)
    length = np.linalg.norm(normal)
    if length < 1e-6:
        return None
    normal /= length
    towards = np.array((0.612, 0.612, 0.5))
    if normal @ towards < 0:
        normal = -normal                            # faces have two sides
    x, y, z = normal
    light = 0.62 + 0.5 * max(z, 0) + 0.38 * max(y, 0) + 0.18 * max(x, 0)
    return light


def paint(model, side, level=None, ss=SS):
    """-> {(i, j): (picture, depth map)} for the squares of a model that stands with its back to a side.
    level: only what is on that floor, of a model that is higher than one. ss: how much finer than the picture
    we draw. A big model gets only the squares where something shows."""
    w, h = (model.w, model.h) if side in "NS" else (model.h, model.w)
    # The canvas: square (0, 0) has its top corner at (ox, oy)
    ox, oy = h * 64, 192
    W, H = (w + h) * 64, (w + h) * 32 + 192
    n, big = ss, w * h > 9
    colour = np.zeros((H * n, W * n, 3), np.float32)
    depth = np.full((H * n, W * n), 1e9, np.float32)
    square = np.full((H * n, W * n), -1, np.int32)
    base = STOREY * (level or 0)

    def fill(points, rgb, k, layer):
        pts = [_turned(p, side, model.w, model.h) for p in points]
        pts = [(x, y, z - base) for x, y, z in pts]
        if level is not None and (max(q[2] for q in pts) < 0 or min(q[2] for q in pts) >= STOREY):
            return
        flat = [((ox + 64 * (x - y)) * n, (oy + 32 * (x + y) - z) * n) for x, y, z in pts]
        xs, ys = [q[0] for q in flat], [q[1] for q in flat]
        x0, x1 = max(0, int(min(xs))), min(W * n, int(max(xs)) + 2)
        y0, y1 = max(0, int(min(ys))), min(H * n, int(max(ys)) + 2)
        if x0 >= x1 or y0 >= y1:
            return
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(flat, flat[1:] + flat[:1]))
        if abs(area) < 1e-3:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1] + 0.5
        inside = np.ones(xx.shape, bool)
        for a, b in zip(flat, flat[1:] + flat[:1]):
            cross = (b[0] - a[0]) * (yy - a[1]) - (b[1] - a[1]) * (xx - a[0])
            inside &= (cross >= 0) if area > 0 else (cross <= 0)
        if not inside.any():
            return
        light = k if k is not None else _light(pts)
        # Where each pixel of the face is in space: the face is flat, so three of its points will do
        A = np.array([(q[0], q[1], 1.0) for q in flat])
        plane, *_ = np.linalg.lstsq(A, np.array(pts), rcond=None)
        px = plane[0, 0] * xx + plane[1, 0] * yy + plane[2, 0]
        py = plane[0, 1] * xx + plane[1, 1] * yy + plane[2, 1]
        pz = plane[0, 2] * xx + plane[1, 2] * yy + plane[2, 2]
        if level is not None:
            inside &= (pz >= 0) & (pz < STOREY)
        d = 254 - 64 * (px + py) - pz * 2 / 3 - 0.4 * layer
        nearer = inside & (d < depth[y0:y1, x0:x1] - 1e-3)
        depth[y0:y1, x0:x1][nearer] = d[nearer]
        colour[y0:y1, x0:x1][nearer] = np.array(rgb, np.float32) * light
        at = np.clip(np.floor(py + 1e-6), 0, h - 1) * w + np.clip(np.floor(px + 1e-6), 0, w - 1)
        square[y0:y1, x0:x1][nearer] = at[nearer]

    for points, rgb, k, layer in model.faces:
        fill(points, rgb, k, layer)
    solid = depth < 1e8
    rng = seeded(f"model/{model.name}/{side}" + (f"/{level}" if level else ""))
    if big:                                         # rougher, but much faster
        spots = noise(rng, 4, 4, (H, W)) * model.stains * 0.6 + noise(rng, 1, 1, (H, W)) * 0.04
        spots = spots.astype(np.float32).repeat(n, axis=0).repeat(n, axis=1)
    else:
        spots = noise(rng, 4 * n, 4 * n, solid.shape) * model.stains * 0.6 + noise(rng, n, n, solid.shape) * 0.04
    spots[(colour == CUT).all(axis=2)] = 0
    colour *= (1 + spots)[..., None]

    out = {}
    yy, xx = (np.mgrid[0:H * n, 0:W * n] + 0.5) / n
    fx, fy = ((xx - ox) / 64 + (yy - oy) / 32) / 2, ((yy - oy) / 32 - (xx - ox) / 64) / 2    # on the floor
    shade = np.zeros(solid.shape, np.float32)
    for x0, y0, x1, y1, strength in model.shades if not level else ():
        (ax, ay, _), (bx, by, _) = (_turned(p, side, model.w, model.h) for p in ((x0, y0, 0), (x1, y1, 0)))
        ax, bx, ay, by = min(ax, bx), max(ax, bx), min(ay, by), max(ay, by)
        soft = np.minimum(np.minimum(fx - ax, bx - fx), np.minimum(fy - ay, by - fy))
        shade = np.maximum(shade, np.clip(soft / 0.10, 0, 1) * strength)
    # Pixels where two squares meet go to the one that has more of them, or a line would show there
    shape = H, n, W, n
    owner = _most(square.reshape(shape).transpose(0, 2, 1, 3).reshape(H, W, n * n))
    cover = solid.reshape(shape).mean(axis=(1, 3))
    tint = (colour * solid[..., None]).reshape(shape + (3,)).mean(axis=(1, 3)) / np.maximum(cover, 1e-4)[..., None]
    near = np.where(solid, depth, 1e9).reshape(shape).min(axis=(1, 3))
    shade = shade.reshape(shape).mean(axis=(1, 3))
    fx, fy = (f.reshape(shape).mean(axis=(1, 3)) for f in (fx, fy))
    for j in range(h):
        for i in range(w):
            left, top = ox + 64 * (i - j) - 64, 32 * (i + j)
            box = slice(top, top + T.FRAME_H), slice(left, left + T.FRAME_W)
            own, dark, gx, gy = owner[box], shade[box], fx[box], fy[box]
            mine = own == j * w + i
            ground = (np.floor(gx) == i) & (np.floor(gy) == j) & (dark > 0.01) & (mine | (own < 0))
            if big and not mine.any() and not ground.any():
                continue
            alpha = np.where(mine, cover[box], 0)
            under = np.where(ground, dark * (1 - alpha), 0)         # shadow shows beside the piece
            total = alpha + under
            rgb = np.where(mine[..., None], tint[box], 0) * (alpha / np.maximum(total, 1e-4))[..., None]
            deep = np.where(mine, near[box], 1e9)
            deep = np.where(ground, np.minimum(deep, 254 - 64 * (gx + gy)), deep) + 64 * (i + j)
            seen = total >= 0.02
            img = np.concatenate([np.clip(rgb, 0, 255), total[..., None] * 255], axis=2)
            img = _pad(np.where(seen[..., None], img, 0))
            deep = _pad(np.where(seen & (deep < 1e8), np.clip(deep, 1, 255), 0))
            out[i, j] = Image.fromarray(img.astype(np.uint8), "RGBA"), deep.astype(np.uint8)
    return out


def _most(numbers):
    """Along the last axis of an array: the number that is there most often, not counting -1 unless all are."""
    numbers = np.sort(numbers, axis=-1)
    best = np.full(numbers.shape[:-1], -1, numbers.dtype)
    most, run = np.zeros(best.shape, np.int16), np.zeros(best.shape, np.int16)
    for k in range(numbers.shape[-1]):
        run = np.where(numbers[..., k] == numbers[..., k - 1], run + 1, 1) if k else run + 1
        more = (numbers[..., k] >= 0) & (run > most)
        best[more], most[more] = numbers[..., k][more], run[more]
    return best


def _pad(a):
    """A slice of the canvas, filled up to a whole frame at its bottom."""
    missing = T.FRAME_H - a.shape[0]
    return np.concatenate([a, np.zeros((missing,) + a.shape[1:], a.dtype)]) if missing > 0 else a


# ---------------------------------------------------------------------------------------
# The pieces
# ---------------------------------------------------------------------------------------
def drawing_board():
    """A board on a stand, tilted, with a sheet on it, a ruler on two arms and a counterweight behind."""
    m = Model("drawing board", stains=0.05)
    lo, hi = (0.60, 64), (0.34, 156)                # the board's lower and upper edge: y, z

    def on(u, v, out=0.0):
        """A point of the board: u from the left, v up, both 0-1; out from it towards us, in px"""
        y, z = lo[0] + (hi[0] - lo[0]) * v, lo[1] + (hi[1] - lo[1]) * v
        return 0.05 + 0.90 * u, y + out / 90.5, z + out * 0.26
    m.shadow(0.10, 0.18, 0.92, 0.86)
    for x in (0.24, 0.76):                          # the stand: two feet, two posts, bars between them
        m.box(x - 0.03, 0.14, 0, x + 0.03, 0.88, 5, DARK)
        m.rod((x, 0.44, 3), (x, 0.44, 112), 3.0, STEEL)
    m.rod((0.24, 0.44, 24), (0.76, 0.44, 24), 2.2, STEEL)
    m.rod((0.24, 0.40, 104), (0.76, 0.40, 104), 3.0, DARK)
    for x in (0.30, 0.70):                          # arms with the weight that holds the board up
        m.rod((x, 0.44, 100), (x, 0.16, 70), 2.0, DARK)
    m.box(0.27, 0.10, 58, 0.73, 0.18, 74, BLACK)
    # The board, its back, its edges
    back = [on(0, 0, -5), on(1, 0, -5), on(1, 1, -5), on(0, 1, -5)]
    front = [on(0, 0), on(1, 0), on(1, 1), on(0, 1)]
    m.face(back, WOOD)
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
        m.face([front[a], front[b], back[b], back[a]], WOOD)
    m.face(front, PALE_WOOD, 0.98)
    for x in (0.18, 0.82):
        m.face([on(x - 0.03, 0.05, -5.6), on(x + 0.03, 0.05, -5.6), on(x + 0.03, 0.95, -5.6),
                on(x - 0.03, 0.95, -5.6)], (104, 74, 46))
    # The sheet, and on it a plan of the block
    m.face([on(0.07, 0.10), on(0.93, 0.10), on(0.93, 0.93), on(0.07, 0.93)], PAPER, 1.0, 1)

    def line(u0, v0, u1, v1, width=0.007, colour=(70, 84, 112)):
        du, dv = (width, 0) if abs(u1 - u0) < abs(v1 - v0) else (0, width * 1.0)
        m.face([on(u0 - du, v0 - dv), on(u1 - du, v1 - dv), on(u1 + du, v1 + dv), on(u0 + du, v0 + dv)],
               colour, 1.0, 2)
    for u in (0.16, 0.36, 0.56):
        line(u, 0.32, u, 0.84)
        line(u + 0.05, 0.32, u + 0.05, 0.84)
    for v in (0.32, 0.55, 0.78):
        line(0.16, v, 0.61, v)
        line(0.16, v + 0.06, 0.61, v + 0.06)
    for v in (0.84, 0.76, 0.68, 0.60):
        line(0.69, v, 0.87, v, 0.005)
    m.face([on(0.66, 0.13), on(0.90, 0.13), on(0.90, 0.26), on(0.66, 0.26)], (150, 156, 166), 1.0, 2)
    # The ruler: a long and a short one on the end of two arms
    joint, elbow, hinge = on(0.44, 0.44, 5), on(0.72, 0.72, 5), on(0.34, 1.0, 5)
    m.rod(hinge, elbow, 1.5, GREY)
    m.rod(elbow, joint, 1.5, GREY)
    m.face([on(0.44, 0.40, 3), on(0.80, 0.40, 3), on(0.80, 0.45, 3), on(0.44, 0.45, 3)], CREAM, 1.05, 3)
    m.face([on(0.42, 0.16, 3), on(0.46, 0.16, 3), on(0.46, 0.44, 3), on(0.42, 0.44, 3)], CREAM, 1.05, 3)
    m.rod(on(0.44, 0.42, 3), on(0.44, 0.42, 8), 5.5, BLACK, 10)
    m.box(0.08, 0.585, 62, 0.92, 0.66, 65, PALE_WOOD)       # a ledge for pencils
    m.box(0.20, 0.60, 65, 0.34, 0.625, 67, (150, 60, 44))
    m.rod(on(0.96, 1.0, 0), (0.98, 0.42, 174), 1.3, DARK)   # a lamp on the corner
    m.rod((0.98, 0.42, 174), (0.86, 0.56, 178), 1.3, DARK)
    m.box(0.78, 0.52, 170, 0.92, 0.62, 176, DARK, GREEN)
    return m


def typewriter():
    """On a desk, with a sheet in it."""
    m = Model("typewriter", stains=0.04)
    z = TABLE
    m.shadow(0.5, 0.5, 0.5, 0.5, 0)
    m.box(0.28, 0.34, z, 0.72, 0.70, z + 7, (74, 82, 84))
    m.box(0.28, 0.34, z + 7, 0.72, 0.52, z + 19, (84, 94, 96))
    m.face([(0.28, 0.52, z + 19), (0.72, 0.52, z + 19), (0.72, 0.70, z + 7), (0.28, 0.70, z + 7)], (60, 66, 68))
    for r in range(4):
        y, h = 0.545 + 0.042 * r, z + 17.8 - 2.8 * r
        for k in range(9):
            x = 0.315 + 0.041 * k + 0.008 * (r % 2)
            m.box(x, y, h - 1, x + 0.028, y + 0.026, h + 1.8, (216, 212, 196))
    m.rod((0.22, 0.42, z + 23), (0.78, 0.42, z + 23), 4.2, BLACK, 10)       # the roller and its knobs
    for x in (0.20, 0.78):
        m.rod((x, 0.42, z + 23), (x + 0.02, 0.42, z + 23), 6, DARK, 10)
    m.rod((0.24, 0.40, z + 27), (0.17, 0.46, z + 31), 1.0, STEEL)
    m.face([(0.36, 0.41, z + 24), (0.64, 0.41, z + 24), (0.64, 0.36, z + 50), (0.36, 0.36, z + 50)], PAPER, 1.08)
    for k in range(4):
        t = 46 - 5 * k
        y = 0.41 - 0.05 * (t - 24) / 26 + 0.004
        m.face([(0.39, y, z + t), (0.60 - 0.05 * (k % 3), y, z + t), (0.60 - 0.05 * (k % 3), y, z + t - 1.4),
                (0.39, y, z + t - 1.4)], (96, 96, 100), 1.0, 1)
    return m


def chess_board():
    """On a table, a game that somebody left in the middle."""
    m = Model("chess board", stains=0.02)
    z, a, step = TABLE, 0.22, 0.07
    pale, dark = (214, 186, 138), (104, 68, 42)
    m.shadow(0.5, 0.5, 0.5, 0.5, 0)
    m.box(a - 0.03, a - 0.03, z, a + 8 * step + 0.03, a + 8 * step + 0.03, z + 3, (122, 82, 50))
    for i in range(8):
        for j in range(8):
            x, y = a + i * step, a + j * step
            m.face([(x, y, z + 3.1), (x + step, y, z + 3.1), (x + step, y + step, z + 3.1), (x, y + step, z + 3.1)],
                   dark if (i + j) % 2 else pale, 1.0, 1)
    white, black = (226, 212, 176), (52, 40, 34)
    game = {white: ((6, 7, 9), (5, 7, 6), (0, 7, 6), (5, 6, 5), (6, 6, 5), (7, 5, 5), (2, 5, 7), (3, 4, 5), (1, 6, 5)),
            black: ((6, 0, 9), (3, 0, 8), (0, 0, 6), (5, 1, 5), (6, 1, 5), (7, 1, 5), (4, 2, 5), (3, 3, 5), (2, 2, 7),
                    (0, 1, 5))}
    for colour, men in game.items():
        for i, j, tall in men:
            x, y = a + (i + 0.5) * step, a + (j + 0.5) * step
            m.rod((x, y, z + 3), (x, y, z + 5), 2.0, colour, 8)
            m.rod((x, y, z + 5), (x, y, z + 3 + tall), 1.2, colour, 6)
            m.rod((x, y, z + 3 + tall), (x, y, z + 5 + tall), 1.7, colour, 8)
    for k, (x, y) in enumerate(((0.12, 0.40), (0.13, 0.52), (0.89, 0.60))):         # those that were taken
        m.rod((x, y, z), (x, y, z + 6), 1.7, (white, white, black)[k], 8)
    return m


def laid_table(what):
    """One square of a long table under a white cloth, laid for two: one sits north of it, one south. what: "candle",
    "bowl", "bottle", "eaten" (somebody was here) or "end", which closes it to the west."""
    m = Model("laid table, " + what, stains=0.03)
    z, cloth, west = TABLE, (212, 208, 196), 0.30 if what == "end" else 0
    m.shadow(west, 0.10, 1, 0.98, 0.55)
    for y in (0.22, 0.74):
        m.box(west + 0.42 * (1 - west), y, 0, west + 0.42 * (1 - west) + 0.07, y + 0.07, z - 3, (70, 50, 36))
    m.box(west, 0.13, z - 2, 1, 0.87, z, cloth)
    n = 7
    for y, way in ((0.13, -1), (0.87, 1)):              # the cloth hangs in folds
        for k in range(n):
            a, b = west + (1 - west) * k / n, west + (1 - west) * (k + 1) / n
            deep = [0.014 * way * (1 if i % 2 else -0.3) for i in (k, k + 1)]
            low = z - 34 + 2 * (k % 3)
            m.face([(a, y, z), (b, y, z), (b, y + deep[1], low), (a, y + deep[0], low)], cloth, 0.98 if k % 2 else 0.86)
    if what == "end":
        for k in range(4):
            a, b = 0.13 + 0.185 * k, 0.13 + 0.185 * (k + 1)
            m.face([(west, a, z), (west, b, z), (west - 0.012 * (k % 2), b, z - 34), (west - 0.012 * (1 - k % 2), a, z - 34)],
                   cloth, 0.84 if k % 2 else 0.76)
        return m
    for y, way in ((0.28, 1), (0.72, -1)):              # way: towards the middle of the table
        used = what == "eaten" and way < 0
        m.disc((0.5, y, z + 0.6), 11.5, (188, 186, 178), "top", 1)
        m.disc((0.5, y, z + 1.2), 10.6, (232, 230, 222), "top", 2)
        m.disc((0.5, y, z + 1.4), 6.6, (216, 213, 204), "top", 3)
        fork, knife = ((0.42, 0.40), (0.55, 0.62)) if used else ((0.33, 0.33), (0.67, 0.67))
        for a, b in (fork, knife):
            m.rod((a, y - 0.07, z + (3 if used else 1)), (b, y + 0.07, z + (3 if used else 1)), 0.75, (150, 152, 150), 4)
        gx, gy = 0.71, y + 0.15 * way
        if used:                                        # what is left, and the glass that fell over
            for k in range(7):
                m.disc((0.5 + 0.07 * math.cos(2.3 * k), y + 0.05 * math.sin(3.1 * k), z + 1.7), 1.7, (126, 84, 54), "top", 4, 7)
            m.disc((gx + 0.05, gy + 0.03, z + 0.4), 7, (118, 34, 40), "top", 1, 11)
            m.disc((gx + 0.13, gy - 0.02, z + 0.4), 3.4, (118, 34, 40), "top", 1, 9)
            m.rod((gx - 0.04, gy, z + 2.4), (gx + 0.07, gy + 0.03, z + 2.4), 2.4, (170, 184, 188), 8)
        else:
            m.rod((gx, gy, z), (gx, gy, z + 1.2), 2.6, (176, 188, 192), 8)
            m.rod((gx, gy, z + 1), (gx, gy, z + 6), 0.7, (176, 188, 192), 6)
            m.rod((gx, gy, z + 6), (gx, gy, z + 13), 2.7, (184, 196, 200), 8)
    if what == "candle":
        m.disc((0.5, 0.5, z + 0.8), 5.5, (150, 120, 62), "top", 1)
        m.rod((0.5, 0.5, z), (0.5, 0.5, z + 5), 1.5, (164, 130, 66), 8)
        m.rod((0.5, 0.5, z + 5), (0.5, 0.5, z + 21), 1.9, (234, 224, 190), 8)
        for r, h, c in ((1.7, 7.5, (255, 176, 74)), (1.0, 5.0, (255, 236, 168))):
            for way in (1, -1):
                m.face([(0.5 - r / 90, 0.5 + way * r / 90, z + 22.5), (0.5, 0.5, z + 21),
                        (0.5 + r / 90, 0.5 - way * r / 90, z + 22.5), (0.5, 0.5, z + 22 + h)], c, 1.5, 5)
    elif what == "bottle":
        m.rod((0.5, 0.5, z), (0.5, 0.5, z + 19), 3.6, (58, 80, 58), 10)
        m.rod((0.5, 0.5, z + 19), (0.5, 0.5, z + 29), 1.4, (58, 80, 58), 8)
        m.rod((0.3, 0.52, z), (0.3, 0.52, z + 5), 1.6, (222, 220, 212), 8)
    elif what == "bowl":
        m.disc((0.5, 0.5, z + 1), 6, (196, 192, 180), "top", 1)
        m.rod((0.5, 0.5, z + 1), (0.5, 0.5, z + 6), 9.5, (218, 214, 202), 14)
        for k in range(9):
            a, r = 2.4 * k, 0.028 * math.sqrt(k)
            m.rod((0.5 + r * math.cos(a), 0.5 + r * math.sin(a), z + 6), (0.5 + r * math.cos(a), 0.5 + r * math.sin(a), z + 9.5 - 0.3 * k),
                  2.6, ((150, 58, 44), (168, 112, 60), (132, 128, 70))[k % 3], 7)
    return m


def _cabinet(name, height=150, colour=GREY):
    """A steel cabinet of a computer. -> the model, and a way to draw on its front: (x, z) -> a point"""
    m = Model(name, stains=0.035)
    m.shadow(0.02, 0.10, 0.99, 0.95)
    m.box(0.05, 0.12, 0, 0.95, 0.80, 7, DARK)
    m.box(0.03, 0.10, 7, 0.97, 0.82, height, colour, tuple(min(255, c + 14) for c in colour))
    for z in (20, height - 8):                      # seams around it
        m.face([(0.03, 0.8205, z), (0.97, 0.8205, z), (0.97, 0.8205, z + 1.4), (0.03, 0.8205, z + 1.4)], DARK, 1, 1)
    for x in (0.975,):
        for z in range(28, height - 20, 7):         # louvres on the side
            m.face([(x, 0.24, z), (x, 0.68, z), (x, 0.68, z + 2.6), (x, 0.24, z + 2.6)], DARK, 0.9, 1)

    def panel(x0, x1, z0, z1, c, layer=2, light=1.0):
        m.face([(x0, 0.822, z0), (x1, 0.822, z0), (x1, 0.822, z1), (x0, 0.822, z1)], c, light, layer)
    return m, panel


def tape_cabinet():
    """Two reels of magnetic tape behind glass."""
    m, panel = _cabinet("tape cabinet", 164)
    panel(0.10, 0.90, 66, 156, BLACK)
    panel(0.12, 0.88, 68, 154, (44, 50, 54), 3)
    for x, z in ((0.32, 126), (0.68, 126)):
        m.disc((x, 0.823, z), 17.5, (92, 60, 40), layer=4)
        m.disc((x, 0.823, z), 13.0, (188, 190, 186), layer=5)
        m.disc((x, 0.823, z), 4.0, BLACK, layer=6)
        for a in (0.3, 2.4, 4.5):
            m.disc((x + 7.6 * math.cos(a) / 90.5, 0.823, z + 7.6 * math.sin(a)), 2.7, (44, 50, 54), layer=6)
    for x0, z0, x1, z1 in ((0.22, 112, 0.40, 84), (0.78, 112, 0.60, 84), (0.40, 84, 0.60, 84)):   # the tape
        m.rod((x0, 0.823, z0), (x1, 0.823, z1), 0.9, (92, 60, 40), 4)
    m.box(0.42, 0.82, 76, 0.58, 0.85, 90, STEEL)
    panel(0.10, 0.90, 48, 60, (110, 116, 114))
    for k in range(6):
        panel(0.14 + 0.07 * k, 0.18 + 0.07 * k, 51, 57, ((190, 60, 44), CREAM, CREAM, (90, 130, 90), CREAM, CREAM)[k], 3)
    panel(0.62, 0.86, 51, 57, BLACK, 3)
    panel(0.46, 0.54, 26, 40, DARK)
    return m


def logic_cabinet():
    """Rows of lamps and switches over a pair of doors."""
    m, panel = _cabinet("logic cabinet", 164, (150, 158, 152))
    panel(0.10, 0.90, 92, 154, (58, 64, 66))
    rng = seeded("lamps")
    for r in range(5):
        for k in range(12):
            on = rng.random() < 0.42
            c = ((232, 150, 60) if rng.random() < 0.8 else (206, 62, 46)) if on else (92, 78, 62)
            x, z = 0.145 + 0.062 * k, 146 - 7 * r
            panel(x, x + 0.030, z - 1.6, z + 1.6, c, 3, 1.12 if on else 0.9)
    for k in range(9):                              # switches
        x = 0.16 + 0.08 * k
        panel(x, x + 0.03, 97, 107, BLACK, 3)
        panel(x + 0.006, x + 0.024, 102 if k % 3 else 98, 106 if k % 3 else 102, CREAM, 4)
    for x0, x1 in ((0.10, 0.49), (0.51, 0.90)):
        panel(x0, x1, 26, 86, (160, 168, 162), 2)
        panel(x0, x1, 26, 27.2, DARK, 3)
        for z in (30, 34, 38, 42):
            panel(x0 + 0.06, x1 - 0.06, z, z + 1.6, DARK, 3)
    for x in (0.45, 0.53):
        panel(x, x + 0.02, 56, 68, DARK, 4)
    return m


def block_model():
    """The block in miniature on a table two squares wide and deep: rings of wings around courtyards."""
    m = Model("model of the block", 2, 2, stains=0.05)
    m.shadow(0.08, 0.08, 1.94, 1.94)
    for x, y in ((0.12, 0.12), (1.80, 0.12), (0.12, 1.80), (1.80, 1.80)):
        m.box(x, y, 0, x + 0.08, y + 0.08, 56, WOOD)
    m.box(0.06, 0.06, 54, 1.94, 1.94, 62, WOOD)
    m.box(0.10, 0.10, 62, 1.90, 1.90, 63.5, (112, 122, 88))
    step, wide = 0.40, 0.105                        # from crossing to crossing, and how thick a wing is
    first = 0.14
    white, roof = (214, 210, 200), (182, 178, 168)
    for k in range(5):
        at = first + step * k
        for q in range(4):
            a, b = first + step * q + wide, first + step * (q + 1)
            m.box(a, at + 0.015, 63.5, b, at + wide - 0.015, 76, white, roof)
            m.box(at + 0.015, a, 63.5, at + wide - 0.015, b, 76, white, roof)
        for q in range(5):
            y = first + step * q
            m.box(at, y, 63.5, at + wide, y + wide, 77.5, (202, 198, 188), roof)
            m.box(at + 0.035, y + 0.035, 77.5, at + 0.07, y + 0.07, 81, white, roof)
    m.box(first + step + wide, first + step + wide, 63.5, first + 2 * step, first + 2 * step, 73, (150, 120, 96),
          (128, 104, 86))                           # the factory, and a chimney
    m.rod((first + step + wide + 0.1, first + step + wide + 0.1, 73), (first + step + wide + 0.1,
          first + step + wide + 0.1, 96), 2.4, (150, 84, 66), 8)
    for z in (66.5, 69.5, 72.5):                    # floors, as lines on the walls of the southern row
        y = first + step * 4 + wide - 0.0145
        m.face([(first, y, z), (first + 4 * step + wide, y, z), (first + 4 * step + wide, y, z + 0.8), (first, y, z + 0.8)],
               (120, 118, 112), 0.95, 1)
    return m


def sandbox():
    """Two squares by two of sand in a wooden frame."""
    m = Model("sandbox", 2, 2)
    m.shadow(0.02, 0.02, 1.99, 1.99, 0.30)
    m.face([(0.1, 0.1, 9), (1.9, 0.1, 9), (1.9, 1.9, 9), (0.1, 1.9, 9)], (196, 172, 124), 1.08)
    for x, y, r, high in ((0.62, 0.70, 0.30, 13), (1.28, 1.20, 0.36, 16), (1.40, 0.52, 0.20, 9)):
        for k in range(8):                          # heaps
            a, b = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
            m.face([(x, y, 9 + high), (x + r * math.cos(a), y + r * math.sin(a), 9),
                    (x + r * math.cos(b), y + r * math.sin(b), 9)], (190, 166, 118))
    plank = (150, 86, 60), (74, 104, 110)
    for k, (x0, y0, x1, y1) in enumerate(((0.03, 0.03, 1.97, 0.13), (0.03, 0.03, 0.13, 1.97),
                                          (0.03, 1.87, 1.97, 1.97), (1.87, 0.03, 1.97, 1.97))):
        m.box(x0, y0, 0, x1, y1, 17, plank[k % 2])
    m.box(0.90, 1.44, 9, 1.02, 1.56, 19, (170, 52, 44))        # a bucket, forgotten
    return m


def _cloth(m, x0, x1, y, z0, z1, colour, stripe=None):
    m.face([(x0, y, z0), (x1, y, z0 + 1), (x1, y, z1), (x0, y, z1)], colour, None)
    if stripe:
        for z in np.arange(z0 + 6, z1 - 3, 11):
            m.face([(x0, y, z), (x1, y, z + 1), (x1, y, z + 3), (x0, y, z + 2)], stripe, None, 1)


def clothes_line():
    """Two posts, ropes, and laundry nobody has taken in. Three squares long."""
    m = Model("laundry line", 3, 1, stains=0.05)
    for x in (0.10, 2.90):
        m.shadow(x - 0.10, 0.36, x + 0.10, 0.66, 0.4)
        m.rod((x, 0.5, 0), (x, 0.5, 158), 2.6, (92, 112, 104))
        m.rod((x, 0.12, 156), (x, 0.88, 156), 2.2, (92, 112, 104))
    for y in (0.20, 0.50, 0.80):
        m.rod((0.10, y, 157), (2.90, y, 157), 0.6, (190, 186, 172), 4)
    m.shadow(0.3, 0.1, 2.7, 0.9, 0.12)
    _cloth(m, 0.25, 1.15, 0.20, 74, 157, (206, 204, 196))
    _cloth(m, 1.35, 1.95, 0.20, 88, 157, (150, 168, 184))
    _cloth(m, 2.15, 2.72, 0.20, 96, 157, (196, 186, 160), (150, 90, 80))
    _cloth(m, 0.45, 0.85, 0.50, 104, 157, (120, 132, 150))
    _cloth(m, 1.60, 2.40, 0.50, 70, 157, (214, 210, 200))
    _cloth(m, 0.30, 0.62, 0.80, 116, 157, (182, 176, 160), (96, 110, 140))
    _cloth(m, 0.90, 1.22, 0.80, 116, 157, (158, 78, 70))
    _cloth(m, 2.30, 2.62, 0.80, 110, 157, (190, 188, 178))
    return m


def carpet_frame():
    """The frame that every yard had to beat carpets on, with a carpet on it. Two squares long."""
    m = Model("carpet frame", 2, 1, stains=0.06)
    paint_ = (108, 124, 116)
    for x in (0.14, 1.86):
        m.shadow(x - 0.10, 0.36, x + 0.10, 0.66, 0.4)
        m.rod((x, 0.5, 0), (x, 0.5, 136), 3.0, paint_)
    m.rod((0.14, 0.5, 136), (1.86, 0.5, 136), 3.0, paint_)
    m.shadow(0.4, 0.30, 1.6, 0.74, 0.2)
    dark, light, blue = (118, 38, 36), (186, 142, 84), (52, 62, 88)
    for y, z0 in ((0.455, 44), (0.545, 36)):
        m.face([(0.42, y, z0), (1.58, y, z0), (1.58, y, 139), (0.42, y, 139)], dark)
        for k, c in ((5, light), (9, blue), (14, light)):
            a, b, lo, hi = 0.42 + k / 90, 1.58 - k / 90, z0 + k, 139 - k * 0.4
            m.face([(a, y, lo), (b, y, lo), (b, y, hi), (a, y, hi)], c, None, 1 + k // 4)
            m.face([(a + 0.02, y, lo + 2), (b - 0.02, y, lo + 2), (b - 0.02, y, hi), (a + 0.02, y, hi)], dark, None,
                   2 + k // 4)
        for x in (0.75, 1.0, 1.25):                 # diamonds down the middle
            z = (z0 + 139) / 2
            m.face([(x - 0.09, y, z), (x, y, z - 16), (x + 0.09, y, z), (x, y, z + 16)], light, None, 6)
            m.face([(x - 0.055, y, z), (x, y, z - 10), (x + 0.055, y, z), (x, y, z + 10)], blue, None, 7)
    m.face([(0.42, 0.455, 139), (1.58, 0.455, 139), (1.58, 0.545, 139), (0.42, 0.545, 139)], dark)
    return m


def street_lamp():
    """A concrete post with a lamp on a bent arm. It has been dark since the power went."""
    m = Model("street lamp", stains=0.06)
    m.shadow(0.36, 0.36, 0.66, 0.66, 0.4)
    m.rod((0.5, 0.5, 0), (0.5, 0.5, 34), 7.5, (150, 148, 138), 8)
    m.rod((0.5, 0.5, 34), (0.5, 0.5, 168), 5.0, (158, 156, 146), 8)
    arm = [(0.5, 0.5, 164), (0.5, 0.56, 178), (0.5, 0.70, 184), (0.5, 0.86, 183)]
    for a, b in zip(arm, arm[1:]):
        m.rod(a, b, 2.4, STEEL)
    m.box(0.42, 0.80, 177, 0.58, 1.12, 184, (112, 116, 112))
    m.box(0.44, 0.83, 174, 0.56, 1.09, 177, (206, 204, 178))
    return m


# name -> (how to make it, properties besides its name). In the order of khrusch_models_01, each W, N, E, S,
# with a tile for every square, row by row
SOLID = {"BlocksPlacement": "", "solidtrans": ""}
ON_TABLE = {"BlocksPlacement": "", "IsTableTop": "", "IsSurfaceOffset": "", "Surface": "34"}
MODELS = {
    "drawing board": (drawing_board, dict(SOLID, MaterialType="Wood")),
    "typewriter": (typewriter, dict(ON_TABLE, MaterialType="Metal_Solid")),
    "tape cabinet": (tape_cabinet, dict(SOLID, MaterialType="Metal_Solid")),
    "logic cabinet": (logic_cabinet, dict(SOLID, MaterialType="Metal_Solid")),
    "model of the block": (block_model, dict(SOLID, MaterialType="Wood")),
    "sandbox": (sandbox, dict(BlocksPlacement="", MaterialType="Sand")),
    "laundry line": (clothes_line, dict(BlocksPlacement="", MaterialType="Fabric")),
    "carpet frame": (carpet_frame, dict(SOLID, MaterialType="Metal_Solid")),
    "street lamp": (street_lamp, dict(SOLID, MaterialType="Concrete")),
    "chess board": (chess_board, dict(ON_TABLE, MaterialType="Wood")),
    **{f"laid table, {what}": (lambda what=what: laid_table(what), dict(SOLID, MaterialType="Wood"))
       for what in ("candle", "bowl", "bottle", "eaten", "end")},
    **{name: (lambda make=make: make(sys.modules[__name__]), dict(BlocksPlacement="", MaterialType=stuff, **(
        {} if name == "pool ladder" else {"solidtrans": ""})))
       for (name, (make, _)), stuff in zip(tile_pool.THINGS.items(), ("Concrete", "Wood", "Metal_Solid", "Wood", "Plastic"))},
}
SIZES = {"model of the block": (2, 2), "sandbox": (2, 2), "laundry line": (3, 1), "carpet frame": (2, 1),
         "springboard": (1, 3)}
SIDES = "WNES"


def squares(name, side):
    """The squares of a piece that stands with its back to a side, in tile order."""
    w, h = SIZES.get(name, (1, 1))
    if side in "WE":
        w, h = h, w
    return [(i, j) for j in range(h) for i in range(w)]


def index():
    """{(name, side): first tile}"""
    out, at = {}, 0
    for name in MODELS:
        for side in SIDES:
            out[name, side] = at
            at += len(squares(name, side))
    return out


def count():
    return sum(len(squares(name, side)) for name in MODELS for side in SIDES)


if __name__ == "__main__":
    pics = []
    for name in MODELS:
        for side in "NWSE":
            m = MODELS[name][0]()
            tiles = paint(m, side)
            w, h = (m.w, m.h) if side in "NS" else (m.h, m.w)
            img = Image.new("RGBA", ((w + h) * 64, (w + h) * 32 + 192), (92, 96, 104, 255))
            for (i, j), (pic, _) in sorted(tiles.items(), key=lambda t: sum(t[0])):
                img.alpha_composite(pic, (h * 64 + 64 * (i - j) - 64, 32 * (i + j)))
            pics.append(img)
    wide, high = 4 * 384, sum(max(p.height for p in pics[k:k + 4]) for k in range(0, len(pics), 4))
    sheet, y = Image.new("RGB", (wide, high), (60, 62, 66)), 0
    for k in range(0, len(pics), 4):
        for q, p in enumerate(pics[k:k + 4]):
            sheet.paste(p.convert("RGB"), (384 * q, y))
        y += max(p.height for p in pics[k:k + 4])
    sheet.save(sys.argv[1])
