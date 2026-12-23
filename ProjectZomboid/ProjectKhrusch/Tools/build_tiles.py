"""Build Khrusch's own tiles: python build_tiles.py

Redraws vanilla wall sprites, so the new tiles keep the vanilla shapes (and with them
how the game treats them), and writes:
  ProjectKhrusch/42.0/media/texturepacks/ProjectKhrusch.pack   the sprites
  ProjectKhrusch/42.0/media/ProjectKhrusch.tiles               their properties
  Previews/custom_tiles.png                                    a contact sheet
  .cache/khrusch_walls_01.png                                  the tilesheet, for TileZed

Tileset khrusch_walls_01 (8 columns). Wall styles follow the vanilla sheet layout:
plain pieces at base..base+3 (W, N, NW, SE), window and door pieces at base+8..base+11.

Tileset khrusch_fixtures_01 (8 columns): 0-3 the red emergency lamp on a W, N, E or S wall.
Its light comes from media/lua/server/ProjectKhrusch_EmergencyLights.lua, not from the tile,
so it shines with the power off.
"""
import os
import zlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import paths
import tilepack as T
from pzpack import Sprites

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
MEDIA = os.path.join(ROOT, "ProjectKhrusch", "42.0", "media")
PACK_NAME = "ProjectKhrusch"
TILESET = "khrusch_walls_01"
FIXTURES = "khrusch_fixtures_01"
COLUMNS = 8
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
    ("concrete with stones", 0, "walls_garage_02", 16, "aggregate"),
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
            if how == "aggregate":
                img = aggregate(img, tile_name(base + off))
            elif how == "faded":
                img = faded(img, tile_name(base + off))
            else:
                north = off in (1, 9, 11)
                if off in (2, 3):         # corner and post: W face left of x=64, N face right
                    top = np.where(np.arange(T.FRAME_W) < 64, geo_w[0], geo_n[0])
                    bot = np.where(np.arange(T.FRAME_W) < 64, geo_w[1], geo_n[1])
                    geo = (top, bot)
                else:
                    geo = geo_n if north else geo_w
                img = two_tone(PAINTS[how])(img, tile_name(base + off), geo)
            images[tile_name(base + off)] = img
            props = dict(vanilla[src].tiles[sbase + off])
            for key in ("CornerNorthWall", "CornerWestWall"):
                if key in props:
                    vidx = int(props[key].rsplit("_", 1)[1]) - sbase
                    props[key] = tile_name(base + vidx)
            ts.tiles[base + off] = props
    fixtures = T.Tileset(FIXTURES, COLUMNS, 1, ident=2)
    for i, facing in enumerate(LAMP_FACINGS):
        images[f"{FIXTURES}_{i}"] = emergency_lamp(facing)
        fixtures.tiles[i] = lamp_props(facing)

    os.makedirs(os.path.join(MEDIA, "texturepacks"), exist_ok=True)
    with open(os.path.join(MEDIA, "texturepacks", PACK_NAME + ".pack"), "wb") as f:
        # Pages named like vanilla's (Tiles2x0, ...) and no wider than its 1024: a page
        # named like one of its sprites could stand in for that sprite.
        f.write(T.build_pack(images, page_size=1024, page_prefix="ProjectKhrusch"))
    with open(os.path.join(MEDIA, PACK_NAME + ".tiles"), "wb") as f:
        f.write(T.write_tiles([ts, fixtures]))

    # The tilesheet for TileZed, and a contact sheet
    os.makedirs(paths.CACHE, exist_ok=True)
    for tset in (ts, fixtures):
        sheet = Image.new("RGBA", (COLUMNS * T.FRAME_W, tset.rows * T.FRAME_H), (0, 0, 0, 0))
        for name, img in images.items():
            if name.rsplit("_", 1)[0] == tset.name:
                i = int(name.rsplit("_", 1)[1])
                sheet.alpha_composite(img, ((i % COLUMNS) * T.FRAME_W, (i // COLUMNS) * T.FRAME_H))
        sheet.save(os.path.join(paths.CACHE, tset.name + ".png"))
    if not preview:
        print(f"{len(images)} tiles in {TILESET} and {FIXTURES}; pack and .tiles written to {MEDIA}")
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
    grid(cells, os.path.join(ROOT, "Previews", "custom_tiles.png"), cols=9, scale=0.6,
         title=f"{TILESET} (walls: W, N, window piece per style) and {FIXTURES} (emergency lamp)",
         sprites=dict(images))
    print(f"{len(images)} tiles in {TILESET} and {FIXTURES}; pack and .tiles written to {MEDIA}")
    return ts


if __name__ == "__main__":
    build()
