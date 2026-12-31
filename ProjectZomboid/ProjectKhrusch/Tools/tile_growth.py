"""A growth of plaster, the stuff that mannequins are made of: grey-white knobs like lime on a damp wall, a dull pink
where it is cracked. Hands and faces come out of it, and in the end whole figures.

Everything is a height over the wall or the floor, lit from the upper left. Walls: strips of four squares that repeat, so
any run of them joins: patches at the foot of a wall, a crust that reaches halfway up, and one from floor to ceiling, plain
or with something in it. Both crusts also come thinning out to the left and to the right, and the high one with an opening
for a door or for each kind of window. Floors: a pattern of 3 x 3 squares that repeats, thin and thick. And mounds that
stand on a square.

index() says which tile is which. What is part of a wall has a tileset without a depth map, as signs do: with one the game
hides it behind the wall."""
import numpy as np
from PIL import Image

import tilepack as T
from tile_base import noise, seeded, smooth
from tile_posters import on_wall

SPAN, TALL, SS = 64, 200, 2
RUN, FIELD = 4, 3                               # squares after which walls and floors repeat
WALLS = ("patches", "low", "low, left end", "low, right end", "high", "high, left end", "high, right end",
         "alive",                               # high, with something in each square
         "door", "window A", "window B", "window C")
FLOORS = ("thin", "thick")
MOUNDS = 4
PALE, GREY, PINK, DARK = ((222, 218, 208), (158, 154, 146), (164, 116, 106), (74, 66, 62))


ON_FLOORS, ON_WALLS = "khrusch_growth_01", "khrusch_growth_02"


def index():
    """{(kind, square, facing or None): (tileset, tile)}"""
    walls = [(kind, q, facing) for kind in WALLS for q in range(RUN) for facing in "WN"]
    floors = [(kind, q, None) for kind in FLOORS for q in range(FIELD * FIELD)] + [("mound", q, None) for q in range(MOUNDS)]
    return {key: (tileset, at) for tileset, keys in ((ON_WALLS, walls), (ON_FLOORS, floors)) for at, key in enumerate(keys)}


# ---------------------------------------------------------------------------------------
# Heights, in px over the surface. (up, along) are px of the finished picture
# ---------------------------------------------------------------------------------------
def _union(a, b, soft=0.45):
    """The higher of two heights, with a soft seam."""
    m = np.maximum(a, b)
    return m + np.log(np.exp(soft * (a - m)) + np.exp(soft * (b - m))) / soft


def _knobs(rng, shape, n, small, big, around=True):
    """Round knobs all over, as on a cauliflower. They repeat along x, and along y with around."""
    h, w = shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    out = np.zeros(shape, np.float32)
    for _ in range(n):
        y, x, r = rng.uniform(0, h), rng.uniform(0, w), rng.uniform(small, big) * SS
        dx = np.abs(xx - x)
        dx = np.minimum(dx, w - dx)
        dy = np.abs(yy - y)
        if around:
            dy = np.minimum(dy, h - dy)
        d = dx * dx + dy * dy
        out = np.maximum(out, np.sqrt(np.maximum(r * r - d, 0)) * 0.62)
    return out / SS


def _capsule(up, along, a, b, r0, r1):
    """A round limb from a to b, points (up, along), that lies on the surface."""
    (ua, sa), (ub, sb) = a, b
    du, ds = ub - ua, sb - sa
    t = np.clip(((up - ua) * du + (along - sa) * ds) / (du * du + ds * ds + 1e-6), 0, 1)
    d = np.hypot(up - ua - t * du, along - sa - t * ds)
    r = r0 + (r1 - r0) * t
    return np.sqrt(np.maximum(r * r - d * d, 0))


def _face(up, along, middle, high, turn=0.0):
    """A face with its eyes shut."""
    c, s = np.cos(turn), np.sin(turn)
    a, b = along - middle[1], up - middle[0]
    u, v = (c * a + s * b) / (0.40 * high), (-s * a + c * b) / (0.5 * high)

    def bump(u0, v0, su, sv):
        return np.exp(-((u - u0) / su) ** 2 - ((v - v0) / sv) ** 2)
    f = 1.0 * np.sqrt(np.maximum(1 - u * u - v * v, 0))
    ridge = np.exp(-(u / 0.15) ** 2) * smooth(v, -0.30, -0.18) * (1 - smooth(v, 0.05, 0.34))
    f = f + 0.42 * ridge * (1 - 0.8 * smooth(v, -0.2, 0.3)) + 0.16 * bump(0, 0.30, 0.6, 0.10)
    for side in (-1, 1):
        f = f - 0.34 * bump(0.38 * side, 0.12, 0.20, 0.11) + 0.20 * bump(0.38 * side, 0.09, 0.15, 0.055)
        f = f + 0.05 * bump(0.55 * side, -0.2, 0.2, 0.2)
    f = f + 0.17 * bump(0, -0.47, 0.27, 0.055) - 0.24 * bump(0, -0.53, 0.30, 0.022) + 0.15 * bump(0, -0.60, 0.22, 0.05)
    f = f + 0.10 * bump(0, -0.82, 0.25, 0.10)
    return np.where(u * u + v * v < 1, f, 0) * 0.36 * high


def _hand(up, along, wrist, size, turn=0.0, mirror=1):
    """A hand that reaches up, its fingers spread."""
    def at(u, s):
        c, n = np.cos(turn), np.sin(turn)
        s *= mirror
        return wrist[0] + size * (c * u - n * s), wrist[1] + size * (n * u + c * s)
    out = _capsule(up, along, at(-0.9, 0), at(0.1, 0), 0.19 * size, 0.18 * size)
    for s in (-0.14, 0.0, 0.14):
        out = np.maximum(out, _capsule(up, along, at(0.1, 0.6 * s), at(0.52, s), 0.17 * size, 0.13 * size))
    for s, to, long_ in ((-0.20, -0.34, 0.98), (-0.07, -0.11, 1.10), (0.07, 0.13, 1.06), (0.19, 0.36, 0.92)):
        out = np.maximum(out, _capsule(up, along, at(0.52, s), at(long_, to), 0.085 * size, 0.062 * size))
    return np.maximum(out, _capsule(up, along, at(0.16, 0.16), at(0.52, 0.52), 0.10 * size, 0.07 * size))


def _figure(up, along, foot, high, arm=1):
    """Somebody who comes out of the wall: a head without a face, shoulders, a body that fades out below."""
    def at(u, s):
        return foot[0] + high * u, foot[1] + high * s
    out = _capsule(up, along, at(0.90, 0), at(0.95, 0), 0.066 * high, 0.062 * high) * 1.35
    parts = [((0.80, 0), (0.88, 0), 0.036, 0.034), ((0.76, -0.085), (0.76, 0.085), 0.050, 0.050),
             ((0.52, 0), (0.72, 0), 0.090, 0.105), ((0.42, -0.03), (0.52, 0), 0.080, 0.085),
             ((0.06, -0.075), (0.44, -0.045), 0.040, 0.062), ((0.16, 0.085), (0.44, 0.045), 0.042, 0.062),
             ((0.76, -0.12 * arm), (0.90, -0.24 * arm), 0.038, 0.032), ((0.90, -0.24 * arm), (1.08, -0.20 * arm), 0.031, 0.024),
             ((0.75, 0.12 * arm), (0.56, 0.17 * arm), 0.038, 0.032), ((0.56, 0.17 * arm), (0.42, 0.10 * arm), 0.031, 0.026)]
    for a, b, r0, r1 in parts:
        out = np.maximum(out, _capsule(up, along, at(*a), at(*b), r0 * high, r1 * high))
    return out * 0.8


# ---------------------------------------------------------------------------------------
# From heights to pictures
# ---------------------------------------------------------------------------------------
def _blur(a, r):
    """Soft, repeating along both axes."""
    ky, kx = np.fft.fftfreq(a.shape[0])[:, None], np.fft.fftfreq(a.shape[1])[None, :]
    return np.real(np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * np.pi ** 2 * r * r * (ky ** 2 + kx ** 2))))


def _lit(rng, height, cover, skin=None):
    """-> (h, w, 4) as the light shows a height. cover: 0 where there is none. skin: where it is smooth."""
    h = height * SS
    dy, dx = np.roll(h, -1, 0) - np.roll(h, 1, 0), np.roll(h, -1, 1) - np.roll(h, 1, 1)
    n = np.dstack([-dx / 2, -dy / 2, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    light = np.clip(n @ np.array((-0.50, -0.58, 0.64)), 0, 1)
    deep = np.clip((_blur(h, 5 * SS) - h) / (6 * SS), -1, 1)        # over 0 in cracks and hollows
    out = np.array(PALE, np.float32) * (0.44 + 0.64 * light)[..., None]
    grain = noise(rng, 1.1, 1.1, h.shape)
    out *= (1 + 0.035 * grain * (1 if skin is None else 1 - 0.7 * skin))[..., None]
    old = smooth(noise(rng, 26, 26, h.shape), 0.1, 1.1)
    out = out * (1 - 0.30 * old[..., None]) + np.array(GREY, np.float32) * (0.30 * old * (0.5 + 0.6 * light))[..., None]
    if skin is not None:
        out = out * (1 - 0.24 * skin[..., None]) + np.array(PINK, np.float32) * (0.24 * skin * (0.6 + 0.8 * light))[..., None]
    crack = smooth(deep, 0.05, 0.42)
    out = out * (1 - 0.72 * crack[..., None]) + np.array(PINK, np.float32) * (0.72 * crack * (0.45 + 0.6 * light))[..., None]
    pit = smooth(deep, 0.34, 0.9)
    out = out * (1 - 0.75 * pit[..., None]) + np.array(DARK, np.float32) * (0.75 * pit)[..., None]
    rim = smooth(cover, 0.0, 0.16) * (1 - smooth(cover, 0.16, 0.5))                 # its edge is thin and lets the wall through
    alpha = smooth(cover, 0.02, 0.16) * (1 - 0.25 * rim)
    return np.dstack([np.clip(out, 0, 255), 255 * alpha])


def _small(a):
    """Half as big, with the colours of what is covered only."""
    h, w = a.shape[0] // SS, a.shape[1] // SS
    b = a.reshape(h, SS, w, SS, 4)
    alpha = b[..., 3:].sum((1, 3))
    rgb = (b[..., :3] * b[..., 3:]).sum((1, 3)) / np.maximum(alpha, 1e-3)
    return np.dstack([rgb, alpha / SS ** 2])


def strip(kind):
    """A run of walls. -> (TALL, RUN * SPAN, 4), top down"""
    kind, _, end = ("high" if kind == "door" or kind.startswith("window") else kind).partition(", ")
    rng = seeded("growth/walls")                # the same knobs in all, so that they join each other too
    shape = TALL * SS, RUN * SPAN * SS
    y, x = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32)
    up, along = TALL - (y + 0.5) / SS, (x + 0.5) / SS
    knobs = np.maximum(_knobs(rng, shape, 430, 3.4, 10.5), 1.6 + _knobs(rng, shape, 900, 1.4, 3.6))
    knobs += 1.7 * noise(rng, 2.6 * SS, 2.6 * SS, shape) + 4.5 * noise(rng, 15 * SS, 15 * SS, shape)
    edge = noise(rng, 9 * SS, 9 * SS, shape)
    skin = None
    if kind == "patches":
        hills = noise(seeded("growth/patches"), 1e4, 11 * SS, shape)            # only along the wall
        cover = (22 + 24 * hills + 12 * edge - up) / 26
    elif kind == "low":
        hills = noise(seeded("growth/low"), 1e4, 20 * SS, shape)
        cover = (92 + 26 * hills + 16 * edge - up) / 40
    else:
        cover = np.ones(shape, np.float32)
    if end:                                     # 0 to 1 across each square, from the thin side
        t = (along % SPAN) / SPAN
        t = t if end == "left end" else 1 - t
        cover = np.minimum(cover, 2.6 * t - 0.75 + 0.5 * edge + 0.55 * (1 - up / 110) * (1 - (2 * t - 1) ** 2))
    height = np.maximum(knobs, 0) * (0.35 + 0.65 * smooth(cover, 0, 0.9)) + 5 * smooth(cover, 0, 0.6)
    if kind == "alive":
        def near(s):                            # along, for a thing in the middle of the strip's square s
            return (along - SPAN * s + 2 * SPAN) % (RUN * SPAN) - 2 * SPAN + SPAN * s
        things = [_face(up, near(0.5), (118, 32), 44, 0.12), _face(up, near(0.5), (66, 14), 25, -0.5),
                  _figure(up, near(1.5), (8, 96), 112), _hand(up, near(2.5), (74, 148), 40, 0.25),
                  _hand(up, near(2.5), (112, 176), 32, -0.35, -1), _hand(up, near(2.5), (30, 172), 30, 0.1, -1),
                  _face(up, near(3.5), (92, 226), 38, -0.2), _hand(up, near(3.5), (128, 206), 30, -0.5)]
        shape_ = np.maximum.reduce(things)
        skin = _blur((shape_ > 1).astype(np.float32), 1.2 * SS)
        height = _union(height * (1 - 0.55 * skin), np.where(shape_ > 0, shape_ + 5, 0), 0.9)
    return _small(_lit(rng, height, cover, skin))


def ground(kind):
    """The floor's pattern seen from above. -> (FIELD * SPAN, FIELD * SPAN, 4)"""
    rng = seeded("growth/floor")
    shape = (FIELD * SPAN * SS,) * 2
    knobs = np.maximum(_knobs(rng, shape, 300, 3, 9.5), 1.4 + _knobs(rng, shape, 620, 1.4, 3.4))
    knobs += 1.5 * noise(rng, 2.6 * SS, 2.6 * SS, shape, True)
    edge = 0.6 * noise(rng, 17 * SS, 17 * SS, shape, True) + 0.4 * noise(rng, 6 * SS, 6 * SS, shape, True)
    cover = 1.6 * edge - 0.30 if kind == "thin" else 1.4 * edge + 1.15
    height = np.maximum(knobs, 0) * (0.35 + 0.65 * smooth(cover, 0, 0.9)) + 4 * smooth(cover, 0, 0.6)
    return _small(_lit(rng, height, cover))


def on_floor(flat, q):
    """Square q of the floor's pattern, laid on the ground. -> a tile's picture"""
    i, j = q % FIELD, q // FIELD
    k, n = 4, FIELD * SPAN
    Y, X = np.mgrid[0:64 * k, 0:128 * k].astype(np.float32)
    X, Y = (X + 0.5) / k - 64, (Y + 0.5) / k
    u, v = Y + X / 2, Y - X / 2                 # px along x and along y, 0 to 64
    inside = (u >= 0) & (u < 64) & (v >= 0) & (v < 64)
    a = flat[(v + j * SPAN).astype(int) % n, (u + i * SPAN).astype(int) % n].astype(np.float32)
    a[..., 3] *= inside
    b = a.reshape(64, k, 128, k, 4)
    alpha = b[..., 3:].sum((1, 3))
    rgb = (b[..., :3] * b[..., 3:]).sum((1, 3)) / np.maximum(alpha, 1e-3)
    out = np.zeros((T.FRAME_H, T.FRAME_W, 4), np.float32)
    out[192:256] = np.dstack([rgb * 0.94, alpha / k ** 2])
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def mound(k):
    """Knobs in a heap on a square, up to the knee or to the hip. One has a hand on top."""
    rng, n = seeded(f"growth/mound/{k}"), 3
    tall, wide = (20, 34, 58, 46)[k], (30, 26, 19, 24)[k]
    H, W = 160 * n, T.FRAME_W * n
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    xx, yy = (xx + 0.5) / n, (yy + 0.5) / n + T.FRAME_H - 160
    rgb, alpha = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)
    cx, cy = 64, 226
    shade = np.exp(-(((xx - cx - 5) / (wide * 1.15)) ** 2 + ((yy - cy - 2) / (wide * 0.6)) ** 2) ** 2) * 0.42
    alpha[:] = shade
    balls = []
    for _ in range(150):
        z = rng.uniform(0, 1) ** 1.25
        a, r = rng.uniform(0, 2 * np.pi), wide * (1 - z) ** 0.62 * rng.uniform(0.35, 1)
        balls.append((r * np.cos(a), 0.5 * r * np.sin(a), z * tall, rng.uniform(3.2, 7.5) * (1 - 0.35 * z)))
    if k == 3:                                  # a wrist and four fingers and a thumb, as rows of balls
        def limb(a, b, r0, r1):
            for t in np.linspace(0, 1, 16):
                balls.append((*(p + (q - p) * t for p, q in zip(a, b)), r0 + (r1 - r0) * t))
        limb((0, 0, tall - 6), (1, 0, tall + 12), 5, 4.6)
        for dx, up, bend in ((-7, 32, -2), (-2.5, 37, 0), (2.5, 36, 1), (7, 31, 3)):
            limb((1 + 0.6 * dx, 0, tall + 14), (1 + dx + bend, 2, tall + up), 2.7, 1.9)
        limb((4, 1, tall + 10), (13, 2, tall + 20), 2.7, 2.0)
    for bx, by, bz, r in sorted(balls, key=lambda b: (b[1], b[2])):
        dx, dy = (xx - cx - bx) / r, (yy - cy - by + bz) / r
        d = dx * dx + dy * dy
        on = d < 1
        nz = np.sqrt(np.maximum(1 - d, 0))
        light = np.clip(-0.50 * dx - 0.58 * dy + 0.64 * nz, 0, 1)
        dark = smooth(1 - nz, 0.45, 1.0) * 0.8                      # between the knobs
        c = np.array(PALE, np.float32) * (0.34 + 0.74 * light)[..., None]
        c = c * (1 - 0.7 * dark[..., None]) + np.array(PINK, np.float32) * (0.7 * dark * (0.4 + 0.5 * light))[..., None]
        c *= 0.80 + 0.20 * min(1, bz / 14)
        rgb[on], alpha[on] = c[on], 1
    small = np.dstack([rgb * alpha[..., None], alpha]).reshape(160, n, T.FRAME_W, n, 4).mean((1, 3))
    out = np.zeros((T.FRAME_H, T.FRAME_W, 4), np.float32)
    out[T.FRAME_H - 160:, :, :3] = small[..., :3] / np.maximum(small[..., 3:], 1e-3)
    out[T.FRAME_H - 160:, :, 3] = 255 * small[..., 3]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def _open(picture, hole):
    """The same with an opening. Around it the edge is ragged: hole is where nothing may be"""
    a = np.asarray(picture).astype(np.float32).copy()
    far = _blur(hole.astype(np.float32), 1.6) + 0.10 * noise(seeded("growth/rim"), 2.2, 2.2, hole.shape)
    a[..., 3] *= np.where(hole, 0, 1 - smooth(far, 0.10, 0.34))
    a[..., :3] *= (1 - 0.45 * smooth(far, 0.0, 0.10))[..., None]                    # darker where it ends
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def pictures(holes=None):
    """[(picture, kind, facing, tileset, tile)] in the order of index(). holes: {(kind, facing): where a wall has its opening}, as (h, w)
    of a tile's picture"""
    strips, fields = {kind: strip(kind) for kind in WALLS}, {kind: ground(kind) for kind in FLOORS}
    out = []
    for (kind, q, facing), where in index().items():
        img = (on_wall(strips[kind], facing, q) if facing else mound(q) if kind == "mound" else on_floor(fields[kind], q))
        if holes and (kind, facing) in holes:
            img = _open(img, holes[kind, facing])
        out.append((img, kind, facing, *where))
    return out


if __name__ == "__main__":
    import sys
    sheet = Image.new("RGB", (2 * RUN * SPAN + 20, 6 * TALL), (118, 128, 112))
    for n_, kind_ in enumerate(WALLS):
        im = Image.fromarray(np.clip(strip(kind_), 0, 255).astype(np.uint8), "RGBA")
        sheet.paste(im, ((n_ % 2) * (RUN * SPAN + 20), (n_ // 2) * TALL), im)
    sheet.save(sys.argv[1])
