"""Shared by the modules that draw Khrusch's own tiles: vanilla frames, wall planes, noise.

Wall coordinates: s runs along the wall (0-64 per square, left to right as you look at it), t up
from the floor, "out" from the wall into the square."""
import zlib

import numpy as np
from PIL import Image

import tilepack as T

# Wall planes in a 128 x 256 frame: corner where the wall starts, the step along it per
# pixel of width, and the step out of the wall into the square (1 px)
WALL_PLANES = {
    "W": ((0, 224), (1, -0.5), (0.9, 0.45)),
    "N": ((64, 192), (1, 0.5), (-0.9, 0.45)),
    "E": ((128, 224), (-1, 0.5), (-0.9, -0.45)),
    "S": ((0, 224), (1, 0.5), (0.9, -0.45)),
}
WALL_FACES = {"W": (2, 223), "N": (60, 190)}    # where vanilla's wall sprites start


# How much dirt our walls and floors carry: in most of the block, and in its run-down parts
TIDY, DIRTY = 0.4, 1.0


def frame(sprites, name):
    r = sprites.get(name)
    img = Image.new("RGBA", (T.FRAME_W, T.FRAME_H), (0, 0, 0, 0))
    if r:
        sp, ox, oy, fx, fy = r
        img.alpha_composite(sp, (ox, oy))
    return img


def seeded(name):
    return np.random.default_rng(zlib.crc32(name.encode()))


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


def on_wall(facing, ss):
    _, (ax, ay), (nx, ny) = WALL_PLANES[facing]
    ox, oy = WALL_FACES[facing]

    def p(s, t, out=0.0):
        return ((ox + ax * s + nx * out) * ss, (oy + ay * s - t + ny * out) * ss)
    return p


def quad(p, s0, s1, t0, t1, out=0.0):
    return [p(s0, t0, out), p(s1, t0, out), p(s1, t1, out), p(s0, t1, out)]


def smooth(x, lo, hi):
    """0 below lo, 1 above hi, a soft step between."""
    v = np.clip((x - lo) / (hi - lo), 0, 1)
    return v * v * (3 - 2 * v)


def mix(a, colour, share):
    """Blend a colour into an (h, w, 3) picture; share is (h, w), 0-1."""
    return a * (1 - share[..., None]) + np.array(colour, np.float32) * share[..., None]


def noise(rng, scale_y, scale_x, shape, wrap_y=False):
    """Smooth noise, about -1 to 1, that repeats along x (and along y with wrap_y)."""
    h, w = shape
    tall = h if wrap_y else 2 * h
    f = np.fft.fft2(rng.normal(size=(tall, w)))
    ky, kx = np.fft.fftfreq(tall)[:, None], np.fft.fftfreq(w)[None, :]
    f *= np.exp(-2 * np.pi ** 2 * ((ky * scale_y) ** 2 + (kx * scale_x) ** 2))
    n = np.real(np.fft.ifft2(f))[:h]
    return n / (n.std() + 1e-9) / 2.2
