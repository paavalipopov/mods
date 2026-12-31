"""What somebody has drawn or painted on the floor of a corridor: a hopscotch in chalk that doesn't stop at ten,
footprints in plaster dust, an arrow, a place to stand, the letter of a floor that doesn't exist.

Each is one square. Seen from above, x runs east and y south. Words read eastwards, or northwards in corridors that run
north to south. They go to khrusch_marks_01; index() says which tile is which."""
import numpy as np
from PIL import Image

import tile_signs as T
import tilepack
from tile_base import noise, seeded, smooth

SIDE = 64                                       # px, a square seen from above
LAST = 49                                       # squares in a corridor, and boxes of the hopscotch
CHALK, PAINT, DUST = (226, 223, 214), (206, 204, 194), (216, 211, 200)
WORDS = ("here", "letter")                      # these and the boxes: read eastwards (N) or northwards (W)
TURNED = ("walk", "stand", "arrow")             # these look N, E, S or W


def index():
    """{(name, side): tile}"""
    keys = [(f"box {n}", side) for n in range(1, LAST + 1) for side in "NW"]
    keys += [(name, side) for name in WORDS for side in "NW"] + [(name, side) for name in TURNED for side in "NESW"]
    return {key: n for n, key in enumerate(keys)}


def _stencil(strip, name, chalk=False):
    """The lowest square of a strip as a (SIDE, SIDE) mask from 0 to 1, top down."""
    if not chalk:
        return T.brushed(strip, name)[-SIDE:]
    mask = np.asarray(strip.img.resize((strip.w, T.TALL), Image.BOX)).astype(np.float32)[-SIDE:] / 255
    rng = seeded("chalk mark/" + name)
    grain = 0.5 * noise(rng, 0.8, 0.8, mask.shape) + 0.5 * noise(rng, 5, 5, mask.shape)
    return mask * np.clip(0.62 + 0.55 * grain, 0, 0.95)


def _box(n):
    s = T.Strip(1)
    lean = 1.2 * np.sin(2.1 * n)                # drawn by hand
    corners = [(4 + lean, 5), (60, 4 - lean), (59 - lean, 59), (5, 60 + lean)]
    s.shape([[*corners, corners[0]]], 2.3)
    s.text(str(n), 32 + lean, 20, 25, 14, 4, 3.0)
    return _stencil(s, f"box {n}", True), CHALK


def _here():
    s = T.Strip(1)
    s.shape([[(3, 3), (61, 3), (61, 61), (3, 61), (3, 3)]], 2.6)
    s.text("СТОЯТЬ", 32, 36, 14, 7, 1.9, 2.1)
    s.text("ЗДЕСЬ", 32, 14, 14, 8, 2.1, 2.2)
    return _stencil(s, "here"), PAINT


def _letter():
    s = T.Strip(1)
    s.text("Е", 32, 7, 40, 27, 0, 7)
    for at in (24, 40):                         # the two dots that make it a letter without a floor
        s.shape([[(at - 2.6, 54), (at + 2.6, 54)]], 5.5)
    return _stencil(s, "letter"), PAINT


def _arrow():
    s = T.Strip(1)
    s.shape([[(32, 8), (32, 52)], [(18, 38), (32, 54), (46, 38)]], 6)
    return _stencil(s, "arrow"), PAINT


def _soles(spots):
    """Prints of shoes that point north. spots: (x, y, is it the left one)"""
    y, x = np.mgrid[0:SIDE, 0:SIDE].astype(np.float32) + 0.5
    out = np.zeros((SIDE, SIDE), np.float32)
    for cx, cy, left in spots:
        turn = -0.10 if left else 0.10
        u, v = x - cx - turn * (cy - y), y - cy
        bend = (-1 if left else 1) * 0.8 * np.exp(-(v / 5) ** 2)                # the hollow of the foot
        ball = 1 - np.hypot((u + 0.2 * bend) / 4.3, (v + 4.5) / 6.6)
        heel = 1 - np.hypot(u / 3.4, (v - 7.0) / 4.4)
        waist = np.minimum(1 - np.abs(u + bend) / 2.4, 1 - np.abs(v - 1.5) / 6)
        shape = np.maximum(np.maximum(ball, heel), waist)
        tread = 0.75 + 0.25 * np.cos(v * 2 * np.pi / 3.1)
        out = np.maximum(out, smooth(shape, 0.0, 0.16) * tread)
    rng = seeded(f"soles/{len(spots)}{spots[0]}")
    return out * np.clip(0.62 + 0.5 * noise(rng, 2.2, 2.2, out.shape), 0.05, 0.9), DUST


DRAW = {"here": _here, "letter": _letter, "arrow": _arrow,
        "walk": lambda: _soles([(26, 48, True), (38, 16, False)]), "stand": lambda: _soles([(26, 30, True), (38, 31, False)])}


def _on_floor(mask, colour):
    """A square seen from above, laid on the ground. -> a tile's picture"""
    k = 4
    Y, X = np.mgrid[0:64 * k, 0:128 * k].astype(np.float32)
    X, Y = (X + 0.5) / k - 64, (Y + 0.5) / k
    u, v = Y + X / 2, Y - X / 2                 # px along x and along y
    inside = (u >= 0) & (u < SIDE) & (v >= 0) & (v < SIDE)
    a = mask[np.clip(v, 0, SIDE - 1).astype(int), np.clip(u, 0, SIDE - 1).astype(int)] * inside
    out = np.zeros((tilepack.FRAME_H, tilepack.FRAME_W, 4), np.float32)
    out[..., :3] = np.array(colour, np.float32) * 0.92
    out[192:256, :, 3] = 255 * a.reshape(64, k, 128, k).mean((1, 3))
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def pictures():
    """In the order of index()"""
    out = []
    for name, side in index():
        mask, colour = _box(int(name[4:])) if name.startswith("box") else DRAW[name]()
        # A quarter to the left for each step from N: W, S, E
        out.append(_on_floor(np.rot90(mask, "NWSE".index(side)), colour))
    return out


if __name__ == "__main__":
    import sys
    pics, keys = pictures(), list(index())
    sheet = Image.new("RGB", (12 * 134, 5 * 80), (96, 92, 84))
    for n_, k_ in enumerate([keys.index((f"box {n}", s)) for s in "NW" for n in (1, 9, 10, 27, 49)] +
                            [i for i, key in enumerate(keys) if not key[0].startswith("box")]):
        sheet.paste(pics[k_], (134 * (n_ % 12), 80 * (n_ // 12) - 186), pics[k_])
    sheet.save(sys.argv[1])
