"""Steam at the foot of a corridor wall, and damage left by heat and condensation."""
import numpy as np
from PIL import Image, ImageDraw

from tile_base import noise, on_wall as project, seeded, smooth
from tile_frost import RUN, SPAN, TALL, relief
from tile_posters import on_wall
from tile_signs import sign_props

JET, WALL = "khrusch_steam_01", "khrusch_steam_02"
FRAMES = 8
DAMAGE = ("blisters", "strips", "streaks")


def index():
    """(kind, square or frame, facing) -> (tileset, tile). W even, N odd."""
    keys = [(kind, q, side) for kind in DAMAGE for q in range(RUN) for side in "WN"]
    out = {key: (WALL, i) for i, key in enumerate(keys)}
    for q in range(FRAMES):
        for i, side in enumerate("WN"):
            out["jet", q, side] = JET, 2*q + i
    return out


def strip(kind):
    rng = seeded("heat/" + kind)
    shape = TALL, RUN*SPAN
    y, x = np.mgrid[:shape[0], :shape[1]]
    grain = noise(rng, .8, .6, shape)
    patches = noise(rng, 18, 13, shape) + .23*grain
    if kind == "streaks":
        wet = np.zeros(shape)
        wander = noise(rng, 9, 3, shape)
        for _ in range(54):
            start, length = rng.uniform(0, 75), rng.uniform(25, 175)
            d = (x - rng.uniform(0, shape[1]) + .95*wander + shape[1]/2) % shape[1] - shape[1]/2
            trail = smooth(y-start, -12, 5) * smooth(start+length-y, 0, 6)
            wet += trail * np.exp(-d*d / rng.uniform(1, 20))
        wet = np.clip(wet + .28*patches, 0, 1)
        return relief(wet*1.8, np.array([82, 73, 53]), wet * (116 + 21*grain))

    if kind == "blisters":
        domes = np.zeros(shape)
        for _ in range(190):
            a, b = rng.uniform(0, shape[1]), rng.uniform(63, 192)
            dx = (x-a+shape[1]/2) % shape[1] - shape[1]/2
            cap = rng.uniform(1.6, 8)**2 - dx**2 - .72*(y-b)**2
            domes = np.maximum(domes, np.sqrt(np.maximum(cap, 0)))
        height = domes * smooth(patches, -.45, .24)
        colour = np.where((y < 102)[..., None], [209, 201, 176], [108, 135, 112])
        return relief(height, colour, 222*smooth(height, 0, .85))

    tear = noise(rng, 15, 2.7, shape) + .55*patches + .2*grain
    tear -= np.maximum(0, 96-y)/26
    bare = smooth(tear, .17, .36)
    lip = smooth(tear, .02, .22) * (1-smooth(tear, .22, .42))
    colour = np.array([149, 132, 108]) + (42*lip + 15*grain)[..., None]
    return relief(3*lip - 1.8*bare + .24*grain, colour, 240*np.maximum(bare, lip))


def pipe(side):
    """Short flanged outlet with a dark bore and two bands of reflected light."""
    p = project(side, 3)
    image = Image.new("RGBA", (384, 768))
    draw = ImageDraw.Draw(image)
    for out in range(25):
        radius = 11 if out < 4 else 8 if out >= 21 else 6
        x, y = p(32, 23, out)
        r = 3*radius
        draw.ellipse((x-.78*r, y-r, x+.78*r, y+r), fill=(64, 61, 54))
        if out < 24:
            draw.ellipse((x-.62*r, y-.93*r, x+.62*r, y+.33*r), fill=(132, 131, 119))
            draw.ellipse((x-.42*r, y-.76*r, x+.42*r, y-.42*r), fill=(182, 177, 157))
    draw.ellipse((x-13, y-17, x+13, y+17), fill=(39, 37, 34))
    return image.resize((128, 256), Image.LANCZOS)


def jet(side, frame):
    # Reuse the same eddies every cycle. Fade each to zero before its age wraps.
    rng = seeded("pipe/steam")
    x0, y0 = project(side, 1)(32, 23, 24)
    y, x = np.mgrid[:256, :128]
    sign = 1 if side == "W" else -1
    # A continuous core keeps the jet connected to the pipe between puffs.
    along = (x-x0)*sign
    density = 1.3*np.exp(-((y-y0+.23*along)/(1.6+.16*np.maximum(along, 0)))**2)
    density *= smooth(along, -2, 2)*smooth(17-along, 0, 10)
    for _ in range(58):
        t = (rng.random() + frame / FRAMES) % 1
        width = 2 + 13*t
        cx = x0 + sign*(21*(1-np.exp(-5*t)) + rng.normal()*width*.77)
        cy = y0 - 125*t**1.5 + 7*np.sin(4*t) + rng.normal()*width*.52
        r = width*rng.uniform(.46, 1.17)
        d = ((x-cx)**2 + (y-cy)**2) / r**2
        density += np.exp(-d)*smooth(t, 0, .06)*(1-t)**1.4
    alpha = (1-np.exp(-.62*density))*194*smooth(np.minimum(x, 127-x), 0, 8)
    rgb = np.array([232, 231, 222]) + (12*np.tanh(density-1))[..., None]
    image = pipe(side)
    image.alpha_composite(Image.fromarray(np.dstack([rgb, alpha]).astype(np.uint8)))
    return image


def build(sheets, depth):
    jets = sheets.tileset(JET, 54, 2*FRAMES, lambda i: depth)
    wall = sheets.tileset(WALL, 55, 2*RUN*len(DAMAGE))
    strips = {kind: strip(kind) for kind in DAMAGE}
    for (kind, q, side), (ts, i) in index().items():
        if ts == JET:
            sheets.put(jets, i, jet(side, q), {})
        else:
            sheets.put(wall, i, on_wall(strips[kind], side, q), sign_props(side))


def preview(sheets, path):
    """Two corridor corners in the game's projection, then all frames in order."""
    import tile_frost as frost

    canvas = Image.new("RGBA", (1696, 1736), (35, 39, 42, 255))
    effects = {key: sheets.images[f"{ts}_{i}"] for key, (ts, i) in (frost.index() | index()).items()}

    def put(piece, at):
        canvas.alpha_composite(sheets.images[piece] if isinstance(piece, str) else piece, at)

    for cold, top in ((True, 8), (False, 666)):
        def pos(x, y, offset=top):
            return 784 + (x-y)*64, offset + (x+y)*32

        for y in range(12):
            for x in range(12):
                if min(x, y) > 2:
                    continue
                at = pos(x, y)
                put(f"khrusch_floors_01_{(x*3 + y) % 8}", at)
                if cold and max(x, y) < 7:
                    put(effects["ice", x % 3 + 3*(y % 3), None], at)
                elif cold and max(x, y) in (8, 10) and min(x, y) == 1:
                    put(effects["puddle", int(max(x, y) == 10), None], at)

        for f, side in enumerate("WN"):
            for k in range(12):
                at = pos(k, 0) if f else pos(0, k)
                q = k % 4 if f else 3 - k % 4
                if cold and k in (5, 6, 8):
                    half = "C" if k == 8 else "AB"[k-5 if f else 6-k]
                    h = "ABC".index(half)
                    put(f"khrusch_walls_03_{f}" if h == 2 else f"khrusch_walls_02_{2*h+f}", at)
                    put(f"khrusch_windows_01_{8*h+f}", at)
                    put(effects["window " + half, 0, side], at)
                elif cold and k == 10:
                    put(f"khrusch_walls_01_{26+f}", at)
                    put(f"khrusch_doors_01_{20+f}", at)
                    put(effects["door", 0, side], at)
                else:
                    put(f"khrusch_walls_01_{16+f}", at)
                    if cold:
                        put(effects["thin" if f else "thick", q, side], at)
                    else:
                        put(effects[DAMAGE[k//4], q, side], at)
                        if k in (2, 7, 10):
                            put(effects["jet", k % FRAMES, side], at)
                if cold and k % 3 != 1:
                    put(effects["icicles", k % 2, side], at)

    for f, side in enumerate("WN"):
        for q in range(FRAMES):
            put(effects["jet", q, side], (112 + q*192, 1260 + f*205))
    canvas.convert("RGB").save(path)
