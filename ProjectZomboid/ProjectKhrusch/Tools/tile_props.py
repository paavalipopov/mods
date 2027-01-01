"""Fixtures of our own: emergency lamps, steel flat doors, mailboxes, concrete floors and steps,
foot grates, rag mats, a carpet runner, painted railings."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import tilepack as T
from tile_base import DIRTY, WALL_FACES, WALL_PLANES, frame, mix, noise, seeded, smooth

LAMP_FACINGS = ("W", "N", "E", "S")
# Lamps on vanilla's steel column: the column's tile, and the plane of the flange we face
BURNING_LAMP = "lighting_indoor_01_58"
COLUMN_LAMPS = (("industry_01_48", ((61, 249), (1, -0.5), (0.9, 0.45))),
                ("industry_01_49", ((29, 229), (1, 0.5), (-0.9, 0.45))))


def emergency_lamp(facing, plane=None, start=22, ss=4):
    """A small steel box high on the wall with a glowing red lens. On E and S walls we see its back
    and the glow around it. plane: like WALL_PLANES, for a lamp that hangs on something else."""
    (ox, oy), (ax, ay), (nx, ny) = plane or WALL_PLANES[facing]
    s0, s1, t0, t1, depth = start, start + 20, 150, 160, 5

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
    if facing in "ES":
        d.polygon([p(s0, t0), p(s1, t0), p(s1, t1), p(s0, t1)], fill=(84, 82, 80, 255))        # back
        d.line([p(s0, t1), p(s1, t1)], fill=(150, 96, 90, 255), width=ss)
    return img.resize((T.FRAME_W, T.FRAME_H), Image.LANCZOS)


def light_switch(facing, ss=8):
    """What one had then: a square plate with one wide key, no longer quite white. It hangs in the middle of its square.
    Vanilla's hangs near one end, and at the end of a wall that looks wrong."""
    _, (ax, ay), (nx, ny) = WALL_PLANES[facing]
    ox, oy = WALL_FACES.get(facing, WALL_PLANES[facing][0])
    light = 0.88 if facing in "WE" else 1.0
    s0, s1, t0, t1, depth = 25.5, 38.5, 101, 118, 2.0

    def p(s, t, out=0.0):
        return ((ox + ax * s + nx * out) * ss, (oy + ay * s - t + ny * out) * ss)

    def shade(k, colour=(226, 220, 202)):
        return tuple(int(min(255, v * k * light)) for v in colour) + (255,)

    size = (T.FRAME_W * ss, T.FRAME_H * ss)
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    if facing in "WN":
        shadow = Image.new("RGBA", size, (0, 0, 0, 0))
        ImageDraw.Draw(shadow).polygon([p(s0 - 1, t0 - 3), p(s1 + 1.5, t0 - 3), p(s1 + 1.5, t1 - 1), p(s0 - 1, t1 - 1)],
                                       fill=(0, 0, 0, 130))
        img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(1.3 * ss)))
    d = ImageDraw.Draw(img)

    def face(a, b, lo, hi, colour, out=depth):
        d.polygon([p(a, lo, out), p(b, lo, out), p(b, hi, out), p(a, hi, out)], fill=colour)

    d.polygon([p(s0, t1), p(s1, t1), p(s1, t1, depth), p(s0, t1, depth)], fill=shade(1.1))
    if facing in "ES":
        face(s0, s1, t0, t1, shade(0.5), out=0)
        return img.resize((T.FRAME_W, T.FRAME_H), Image.LANCZOS)
    end = s0 if facing == "W" else s1                       # the end that faces the camera
    d.polygon([p(end, t0), p(end, t0, depth), p(end, t1, depth), p(end, t1)], fill=shade(0.62))
    face(s0, s1, t0, t1, shade(0.94))
    face(s0 + 2.6, s1 - 2.6, t0 + 2.6, t1 - 2.6, shade(0.45))                       # the gap around the key
    middle = (t0 + t1) / 2
    face(s0 + 3.3, s1 - 3.3, t0 + 3.3, middle, shade(1.12))                         # its lower half looks up
    face(s0 + 3.3, s1 - 3.3, middle, t1 - 3.3, shade(0.84))
    return img.resize((T.FRAME_W, T.FRAME_H), Image.LANCZOS)


def switch_props(vanilla):
    """Vanilla's, but there is no second picture of ours for when the light is on."""
    return {name: value for name, value in vanilla.items() if name != "HasLightOnSprite"}


def column_lamp(sprites, k):
    """Vanilla's steel column k (of COLUMN_LAMPS) with an emergency lamp on it."""
    tile, plane = COLUMN_LAMPS[k]
    img = frame(sprites, tile)
    img.alpha_composite(emergency_lamp("WN"[k], plane, start=9))
    return img


def burning_lamp(sprites):
    """Vanilla's floor lamp, lit."""
    img = frame(sprites, BURNING_LAMP)
    img.alpha_composite(frame(sprites, BURNING_LAMP.replace("_01_", "_01_on_")))
    return img


def lamp_props(facing):
    return {"CustomName": "Emergency Light", "GroupName": "Red", "Facing": facing,
            "IsHigh": "", "MoveType": "WallObject", "attached" + facing: ""}


# ---------------------------------------------------------------------------------------
# Steel doors: vanilla's plain metal door, repainted. The leaf is drawn as a flat texture
# (u from the hinge to the lock, v up from the floor) and laid over vanilla's four pictures.
# ---------------------------------------------------------------------------------------
DOOR_SOURCE = ("fixtures_doors_01", 52)         # closed W and N, open W and N
DOOR_W, DOOR_H = 50, 153
DOORS = {"brown": (88, 62, 48), "green": (62, 76, 62), "primer": (100, 62, 52),
         "grey": (104, 104, 100), "gate": (84, 88, 82), "service": (94, 97, 92),
         "yard": (80, 87, 84)}
# The gate again, with its bar across (ProjectKhrusch_Bars.lua). They come after all other doors
BARRED = ("gate barred",)
# One more, the door of better flats, is vanilla's own picture: dark red panels, closed W and N, open W and N
RICH_DOOR = ("fixtures_doors_01", 12)
# These stay shut without their key from either side. Others open from inside a building, and all of the block
# is one building. ProjectKhrusch_Locks.lua locks some of them
WITH_LOCKS = ("brown", "green", "primer", "grey", "gate", "rich")
PANE = (9, 41, 79, 141)                         # the yard door's window: u from, to, v from, to
PANE_GLASS = (150, 178, 184, 105)               # see-through, like vanilla's
DOOR_RUST = (98, 58, 36)
# Per picture: the first column of the leaf, is the lock on the left, how much light it gets
LEAVES = ((8, True, 0.84), (69, False, 1.0), (54, False, 1.0), (22, True, 0.84))


def _kind(style):
    return "gate" if style in BARRED else style


def _door_leaf(style, ss=6):
    """The flat texture of one door, (DOOR_H, DOOR_W, 4), v up."""
    kind = _kind(style)
    rng = seeded(f"door/{kind}")
    v, u = (g.astype(np.float32) for g in np.mgrid[0:DOOR_H, 0:DOOR_W])

    def n(scale_v, scale_u):
        return noise(rng, scale_v, scale_u, (DOOR_H, DOOR_W))

    img = Image.new("RGBA", (DOOR_W * ss, DOOR_H * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    lit, dark = (255, 250, 235, 70), (0, 0, 0, 105)
    steel, bright, black = (150, 148, 142, 255), (196, 194, 186, 255), (52, 50, 48, 255)

    def line(x0, y0, x1, y1, colour, width):
        d.line([x0 * ss, (DOOR_H - y0) * ss, x1 * ss, (DOOR_H - y1) * ss], fill=colour,
               width=int(width * ss))

    def rect(x0, x1, y0, y1, colour):
        d.rectangle([x0 * ss, (DOOR_H - y1) * ss, x1 * ss, (DOOR_H - y0) * ss], fill=colour)

    def disc(x, y, r, colour):
        d.ellipse([(x - r) * ss, (DOOR_H - y - r) * ss, (x + r) * ss, (DOOR_H - y + r) * ss],
                  fill=colour)

    def box(x0, x1, y0, y1, width=0.9, raised=True):
        top, low = (lit, dark) if raised else (dark, lit)
        line(x0, y1, x1, y1, top, width)
        line(x0, y0, x0, y1, top, width)
        line(x0, y0, x1, y0, low, width)
        line(x1, y0, x1, y1, low, width)

    def bar(across):
        """The gate's bar, across the door in its hook, or hanging down from its bolt."""
        hook = 43, 47.6, 90, 97.5
        rect(*hook, (66, 67, 63, 255))
        box(*hook, 0.8)
        x0, x1, y0, y1 = (2.6, 50, 93.6, 99.4) if across else (3.6, 9.2, 50, 100)
        rect(*((4, 50, 90, 93.6) if across else (9.2, 11.2, 50, 97)), (0, 0, 0, 90))            # its shadow
        rect(x0, x1, y0, y1, (120, 116, 107, 255))
        for _ in range(7):                      # scratches
            at, on, much = rng.uniform(0.1, 0.9), rng.uniform(0.2, 0.8), rng.uniform(1.5, 5)
            if across:
                x, y = x0 + (x1 - x0) * at, y0 + (y1 - y0) * on
                line(x, y, x + much, y, (160, 155, 145, 200), 0.6)
            else:
                x, y = x0 + (x1 - x0) * on, y1 - (y1 - y0) * at
                line(x, y, x, y - much, (160, 155, 145, 200), 0.6)
        if across:
            line(x0, y1 - 0.5, x1, y1 - 0.5, (186, 182, 171, 255), 0.9)
            line(x0, y0 + 0.4, x1, y0 + 0.4, (66, 63, 58, 255), 0.9)
            for x in (43, 46.4):                # the hook in front of it
                rect(x, x + 1.2, 90, 102.4, (62, 63, 60, 255))
        else:
            line(x0 + 0.5, y0, x0 + 0.5, y1, (180, 176, 165, 255), 0.8)
            line(x1 - 0.4, y0, x1 - 0.4, y1, (70, 67, 62, 255), 0.8)
            line(x0, y0 + 0.4, x1, y0 + 0.4, (66, 63, 58, 255), 0.8)
        disc(6.4, 96.6, 2.8, black)
        disc(6.4, 97, 1.7, (170, 167, 158, 255))

    def finished():
        return np.asarray(img.resize((DOOR_W, DOOR_H), Image.LANCZOS)).astype(np.float32)[::-1]

    if style == "bar":                          # nothing else
        bar(True)
        return finished()
    if style == "brown":                        # two pressed panels
        for y0, y1 in ((12, 62), (74, 140)):
            box(8, 41, y0, y1)
            box(10.5, 38.5, y0 + 2.5, y1 - 2.5, 0.8, raised=False)
    elif style == "green":                      # sheet steel in a welded frame, one rib across
        box(3.4, 46.6, 4, 149, 1.0, raised=False)
        for y in range(9, 148, 12):
            disc(3.4, y, 0.8, (0, 0, 0, 70))
            disc(46.6, y, 0.8, (0, 0, 0, 70))
        rect(4, 46, 69, 73.5, (255, 255, 255, 16))
        box(4, 46, 69, 73.5, 0.8)
    elif style == "primer":                     # red primer over crossed ribs
        box(3, 47, 3.5, 149.5, 1.0, raised=False)
        for y0, y1 in ((6, 72), (72, 6), (78, 146), (146, 78)):
            line(4, y0, 46, y1, (0, 0, 0, 60), 1.6)
            line(4, y0 + 1.1, 46, y1 + 1.1, (255, 240, 225, 42), 0.9)
        rect(4, 46, 72.5, 77.5, (0, 0, 0, 22))
        box(4, 46, 72.5, 77.5, 0.8)
    elif kind == "gate":                        # between corridors: thick sheet steel, angle iron all round
        for x0, x1, y0, y1 in ((0, 5, 0, DOOR_H), (45, 50, 0, DOOR_H), (5, 45, 0, 6), (5, 45, 147, DOOR_H)):
            rect(x0, x1, y0, y1, (255, 255, 255, 15))
        box(0.6, 49.4, 0.8, 152.2, 1.0)
        box(5, 45, 6, 147, 1.0, raised=False)
        for x, y in ((2.6, 3.4), (47.4, 3.4), (2.6, 149.6), (47.4, 149.6)):     # weld seams in the corners
            line(x - 2, y - 2, x + 2, y + 2, (0, 0, 0, 90), 1.0)
        for y in (43, 116):                     # it is made of three sheets
            line(5.6, y, 44.4, y, dark, 0.7)
            line(5.6, y + 0.8, 44.4, y + 0.8, lit, 0.7)
        for y in (24, 129):                     # hinges
            rect(0, 2.6, y - 6, y + 6, (58, 60, 57, 255))
            box(0, 2.6, y - 6, y + 6, 0.6)
            line(0, y, 2.6, y, black, 0.6)
        bar(style in BARRED)
    elif style == "yard":                       # out to a courtyard: wired glass behind two bars
        box(3, 47, 3.5, 149.5, 1.1, raised=False)
        u0, u1, v0, v1 = PANE
        for x in np.arange(u0 + 4, u1, 5.4):
            line(x, v0, x, v1, (176, 184, 182, 210), 0.45)
        for y in np.arange(v0 + 4, v1, 5.4):
            line(u0, y, u1, y, (176, 184, 182, 210), 0.45)
        for y in (v0 + 20.5, v1 - 20.5):                        # the bars
            line(u0, y - 0.9, u1, y - 0.9, black, 3.4)
            line(u0, y, u1, y, steel, 2.2)
        for x0, x1, y0, y1 in ((u0 - 3, u1 + 3, v1, v1 + 3), (u0 - 3, u1 + 3, v0 - 3, v0),
                               (u0 - 3, u0, v0, v1), (u1, u1 + 3, v0, v1)):
            rect(x0, x1, y0, y1, (92, 98, 95, 255))             # its frame, bolted on
        box(u0 - 3, u1 + 3, v0 - 3, v1 + 3, 0.9)
        box(u0, u1, v0, v1, 0.9, raised=False)
        for x in (u0 - 1.5, (u0 + u1) / 2, u1 + 1.5):
            for y in (v0 - 1.5, v1 + 1.5):
                disc(x, y, 0.8, (30, 30, 28, 200))
        rect(5, 45, 5, 27, (112, 112, 106, 255))                # kick plate
        box(5, 45, 5, 27, 0.9)
    elif style == "service":                    # rooms off the stair halls: louvres at the bottom
        box(3.4, 46.6, 4, 149, 1.0, raised=False)
        box(9, 41, 12, 42, 0.8, raised=False)
        for y in range(15, 40, 4):
            line(11, y, 39, y, (0, 0, 0, 150), 1.6)
            line(11, y + 1.3, 39, y + 1.3, lit, 0.8)
    else:                                       # battered grey, a plate welded over the old lock
        box(3.4, 46.6, 4, 149, 1.0, raised=False)
        rect(33, 46, 60, 84, (255, 255, 255, 20))
        box(33, 46, 60, 84, 1.0)
        for x, y in ((34, 61), (45, 61), (34, 83), (45, 83)):
            disc(x, y, 0.9, (30, 28, 26, 160))
    if style in ("brown", "green", "primer"):   # peephole and number plate
        disc(25, 104, 2.0, black)
        disc(25, 104, 1.25, bright)
        disc(25, 104, 0.7, (20, 20, 20, 255))
        rect(20, 30, 113, 118, (196, 184, 140, 255) if style == "brown" else (178, 176, 168, 255))
        for x in (22, 25.4):
            rect(x, x + 2.2, 114, 117, (40, 36, 30, 255))
    rect(41, 45.5, 60, 74, steel)               # the lock, a second one above
    box(41, 45.5, 60, 74, 0.6)
    disc(43.2, 63.5, 0.9, black)
    if kind not in ("yard", "gate"):
        disc(43.2, 92 if style == "grey" else 84, 1.9, steel)
        disc(43.2, 92 if style == "grey" else 84, 0.8, black)
    if kind in ("green", "primer", "gate"):     # the handle: a bent bar, or a lever
        thick = 1.5 if kind == "gate" else 1
        line(38.5, 56, 38.5, 80, black, 2.2 * thick)
        line(38.1, 56, 38.1, 80, bright, 1.0 * thick)
        for y in (56, 80):
            disc(38.5, y, 1.7 * thick, black)
    else:
        line(43, 69.5, 34, 69.5, black, 2.4)
        line(43, 70, 34, 70, bright, 1.2)

    o = finished()
    k = np.clip(o[..., 3:] / 255, 0, 1)
    paint = k[..., 0] <= 0.75                   # not the fittings
    a = np.ones((DOOR_H, DOOR_W, 3), np.float32) * np.array(DOORS[kind], np.float32)
    a *= (1 + 0.05 * n(14, 10) + 0.03 * n(18, 1.0) + 0.02 * n(1, 1))[..., None]
    a = a * (1 - k) + o[..., :3] * k
    # Hands around the lock, boots at the bottom, rust where the paint is gone
    a *= (1 - 0.22 * paint * np.exp(-(((u - 40) / 9) ** 2 + ((v - 70) / 20) ** 2)))[..., None]
    low = np.clip(1 - v / (26 + 8 * n(50, 6)), 0, 1)
    a *= (1 - 0.42 * low)[..., None]
    edge = np.minimum(np.minimum(u, DOOR_W - 1 - u), np.minimum(v, DOOR_H - 1 - v))
    worn = n(5, 4) + 0.8 * n(1.8, 1.8) + 0.9 * low + 0.55 * np.clip(1 - edge / 5, 0, 1)
    worn += {"primer": 0.35, "grey": 0.35, "service": 0.15}.get(style, 0)
    a = mix(a, DOOR_RUST, np.clip((worn - 1.30) * 2.4, 0, 1) * 0.85 * paint)
    a = mix(a, (60, 40, 30), np.clip((worn - 1.75) * 2, 0, 1) * 0.7 * paint)
    a *= (1 - 0.2 * np.clip(n(40, 0.9) - 0.75, 0, 1) * smooth(v, 0, 50))[..., None]
    a += rng.normal(0, 2.0, (DOOR_H, DOOR_W, 1))
    alpha = np.full((DOOR_H, DOOR_W, 1), 255.0, np.float32)
    if style == "yard":
        u0, u1, v0, v1 = PANE
        pane = ((u >= u0) & (u < u1) & (v >= v0) & (v < v1))[..., None]
        glass = np.array(PANE_GLASS[:3], np.float32) * (1 + 0.10 * n(12, 9)[..., None])
        glass += 26 * np.exp(-(((u - u0) * 1.2 - (v - v0) * 0.45 + 6) / 3.5) ** 2)[..., None]     # a reflection
        a = np.where(pane, glass * (1 - k) + o[..., :3] * k, a)
        alpha = np.where(pane, PANE_GLASS[3] + (255 - PANE_GLASS[3]) * k, alpha)
    return np.clip(np.concatenate([a, alpha], 2), 0, 255)


def steel_door(sprites, style, k):
    """Picture k (closed W, closed N, open W, open N) of a steel door. Of the style "bar", nothing but the bar."""
    tileset, base = DOOR_SOURCE
    van = np.asarray(frame(sprites, f"{tileset}_{base + k}")).astype(np.float32)
    vis = van[..., 3] > 0
    leaf = _door_leaf(style)
    first, lock_left, light = LEAVES[k]
    out = np.zeros_like(van)
    # The edges of the leaf keep vanilla's shading
    shade = 0.35 + 0.75 * van[..., :3].mean(axis=2) / 128
    out[..., :3] = np.clip(np.array(DOORS.get(_kind(style), (0, 0, 0)), np.float32) * shade[..., None], 0, 255)
    out[..., 3] = 0 if style == "bar" else 255
    for i in range(DOOR_W):
        x = first + i
        ys = np.nonzero(vis[:, x])[0]
        if not len(ys):
            continue
        top, bottom = ys[0] + (3 if k < 2 else 4), ys[-1]
        for y in range(max(top, bottom - DOOR_H + 1), bottom + 1):
            out[y, x] = leaf[bottom - y, DOOR_W - 1 - i if lock_left else i] * (light, light, light, 1)
    out[~vis] = 0
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def bar_behind(sprites, k):
    """The bar on the side of a gate that turns away from us, for the square behind it. One sees it when one stands
    there, because then the door is nearly transparent. k: 0 behind a W door, on the E edge of that square; 1 behind
    a N door, on the S edge."""
    img = Image.new("RGBA", (T.FRAME_W, T.FRAME_H), (0, 0, 0, 0))
    img.paste(steel_door(sprites, "bar", k), ((64, 32), (-64, 32))[k])
    return img


def bar_props(k):
    return {"CustomName": "Steel Bar", "attached" + "ES"[k]: ""}


def door_props(props, style):
    """A vanilla door's properties, for ours. One with a window can be seen through."""
    props = dict(props)
    if style != "rich":
        props["MaterialType"] = "Metal_Solid"
    if style == "yard":
        props.update(Material3="Glass", doorTrans="")
    if _kind(style) in WITH_LOCKS:
        props["forceLocked"] = ""
    return props


# ---------------------------------------------------------------------------------------
# Floors: pictures of one square seen from above (rows go south, columns east), laid flat
# ---------------------------------------------------------------------------------------
TEXELS = 96                                     # across one square
CONCRETE = (116, 112, 104)
SLABS = ("plain", "plain", "plain", "crack", "crack across", "stain", "patched", "worn")


def lay_flat(tex, outline=None):
    """Put a square picture on the floor of a frame. outline: a floor tile that gives the alpha
    (for pictures without one)."""
    yy, xx = np.mgrid[0:T.FRAME_H, 0:T.FRAME_W].astype(np.float32)
    acc = np.zeros((T.FRAME_H, T.FRAME_W, tex.shape[2]), np.float32)
    for oy in (0.25, 0.75):
        for ox in (0.25, 0.75):
            a, b = (xx + ox - 64) / 64, (yy + oy - 192) / 32
            east, south = np.clip((a + b) / 2, 0, 0.9999), np.clip((b - a) / 2, 0, 0.9999)
            acc += tex[(south * TEXELS).astype(int), (east * TEXELS).astype(int)] / 4
    out = np.zeros((T.FRAME_H, T.FRAME_W, 4), np.float32)
    out[..., :tex.shape[2]] = acc
    if outline is not None:
        out[..., 3] = np.asarray(outline)[..., 3]
    else:
        a, b = (xx + 0.5 - 64) / 64, (yy + 0.5 - 192) / 32
        out[(a + b < 0) | (a + b > 2) | (b - a < 0) | (b - a > 2)] = 0
    out[out[..., 3] < 1] = 0
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def concrete_slab(variant, dirt=DIRTY):
    """One square of old concrete floor. All variants share their outer edge, so they join. dirt: how
    much of the stains and trodden-in dirt (0-1)."""
    name, what = "floor/concrete", SLABS[variant]
    size = (TEXELS, TEXELS)
    q = np.arange(TEXELS)
    d = np.minimum(q, TEXELS - 1 - q)
    border = np.minimum(d[:, None], d[None, :])
    w = smooth(border, 2, 16)

    def n(scale):
        edge = noise(seeded(f"{name}/edge/{scale}"), scale, scale, size, wrap_y=True)
        own = noise(seeded(f"{name}/{variant}/{scale}"), scale, scale, size, wrap_y=True)
        return edge * (0.3 if scale >= 10 else 1) * np.sqrt(1 - w) + own * np.sqrt(w)

    a = np.ones(size + (3,), np.float32) * np.array(CONCRETE, np.float32) * (1.06 - 0.06 * dirt)
    a *= (1 + (0.3 + 0.7 * dirt) * (0.055 * n(14) + 0.045 * n(5)) + 0.035 * n(1.6))[..., None]
    a *= (1 - 0.16 * dirt * np.clip(n(9) - 0.35, 0, 1))[..., None]      # dirt trodden in
    grit = n(0.9)
    a *= np.where(grit > 1.15, 1.16, np.where(grit < -1.2, 0.80, 1.0))[..., None]
    rng = seeded(f"{name}/{variant}/extra")
    yy, xx = np.mgrid[0:TEXELS, 0:TEXELS].astype(np.float32)

    def patch(cx, cy, rx, ry, rough):
        rag = sum(k * noise(rng, s, s, size) for k, s in ((1, 8), (0.6, 3), (0.4, 1.5)))
        return (1 - ((xx - cx) / rx) ** 2 - ((yy - cy) / ry) ** 2 + rough * rag
                - 3 * (1 - np.clip((border - 4) / 8, 0, 1)))

    if what.startswith("crack"):
        img = Image.new("L", (TEXELS * 4, TEXELS * 4), 0)
        x, y, dx, dy = (8, 30, 7.5, 3.4) if what == "crack" else (70, 8, -3.2, 7.5)
        pts = [(x, y)]
        while 7 < x + dx < TEXELS - 7 and 7 < y + dy < TEXELS - 7:
            x = min(max(x + dx + rng.uniform(-3.5, 3.5), 6), TEXELS - 7)
            y = min(max(y + dy + rng.uniform(-3.5, 3.5), 6), TEXELS - 7)
            pts.append((x, y))
        x, y = pts[len(pts) // 2]
        draw = ImageDraw.Draw(img)
        draw.line([(px * 4, py * 4) for px, py in pts], fill=255, width=6)
        draw.line([(x * 4, y * 4), (x * 4 + 36, y * 4 - 44), (x * 4 + 52, y * 4 - 84)], fill=255, width=4)
        m = np.asarray(img.resize(size, Image.BOX)).astype(np.float32) / 255
        a = mix(a, (48, 45, 41), np.clip(m * 1.4, 0, 0.85))
        a = np.where((np.roll(m, 1, 0) > 0.3)[..., None], a * 1.10, a)
    elif what == "stain":
        a *= (1 - 0.24 * (0.4 + 0.6 * dirt) * smooth(patch(46, 50, 30, 23, 0.6), 0, 0.7))[..., None]
    elif what == "patched":                     # newer cement
        m = patch(50, 45, 25, 19, 0.35) > 0
        a = np.where(m[..., None], a * 0.55 + np.array((136, 133, 126), np.float32) * 0.45, a)
        a = np.where((m & ~np.roll(m, -1, 0))[..., None], a * 0.72, a)
    elif what == "worn":                        # the smooth top is gone, the gravel shows
        m = patch(45, 49, 29, 25, 0.6) > 0
        gravel = np.where((noise(rng, 1.4, 1.4, size) > 0.35)[..., None],
                          np.array((138, 132, 122), np.float32), np.array((86, 82, 75), np.float32))
        a = np.where(m[..., None], a * 0.35 + gravel * 0.65, a)
        a = np.where((m & ~np.roll(m, 1, 0))[..., None], a * 0.68, a)
    a += rng.normal(0, 1.8, size + (1,))
    return np.clip(a, 0, 255)


def foot_grate(along, ss=8):
    """A steel grate let into the floor in front of a door, to scrape boots on. along "x" for doors
    in north and south walls, "y" for west and east ones."""
    img = Image.new("RGBA", (TEXELS * ss, TEXELS * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def rect(x0, y0, x1, y1, colour):
        d.rectangle([x0 * ss, y0 * ss, x1 * ss, y1 * ss], fill=colour)

    x0, x1, y0, y1 = 12, 84, 24, 72
    rect(x0 - 2, y0 - 2, x1 + 2, y1 + 2, (60, 56, 50, 120))
    rect(x0, y0, x1, y1, (126, 118, 104, 255))
    rect(x0 + 2.4, y0 + 2.4, x1 - 2.4, y1 - 2.4, (20, 18, 16, 255))
    for y in (37, 48, 59):
        rect(x0 + 2.4, y, x1 - 2.4, y + 1.4, (70, 62, 54, 255))
    for i in range(15):
        x = x0 + 4.6 + (x1 - x0 - 9.2) * i / 14
        rect(x - 0.95, y0 + 2.4, x + 0.95, y1 - 2.4, (112, 104, 92, 255))
        rect(x + 0.5, y0 + 2.4, x + 0.95, y1 - 2.4, (150, 142, 128, 255))
    a = np.asarray(img.resize((TEXELS, TEXELS), Image.BOX)).astype(np.float32).copy()
    rng = seeded("grate")
    size = (TEXELS, TEXELS)
    rust = np.clip(noise(rng, 6, 6, size) + 0.4 * noise(rng, 2, 2, size) + 0.1, 0, 1) * 0.5
    a[..., :3] = mix(a[..., :3], (104, 66, 42), rust * (a[..., :3].mean(axis=2) > 45))
    return lay_flat(a if along == "x" else a.transpose(1, 0, 2))


def rag_mat(along):
    """A wet rag folded in front of a flat's door, as mats go here."""
    rng = seeded("rag")
    size = (TEXELS, TEXELS)
    yy, xx = np.mgrid[0:TEXELS, 0:TEXELS].astype(np.float32)
    ragged = 2.6 * noise(rng, 5, 5, size) + 1.2 * noise(rng, 1.5, 1.5, size)
    f = np.minimum(27 - np.abs(xx - 48), 15 - np.abs(yy - 26)) + ragged
    a = np.zeros(size + (4,), np.float32)
    weave = 1 + 0.10 * np.sin(xx * 2.1) * np.sin(yy * 2.1) + 0.10 * noise(rng, 6, 6, size)
    stripes = np.where(np.abs((xx - 48) % 18 - 9) < 2.2, 0.80, 1.0)
    a[..., :3] = np.array((88, 80, 70), np.float32) * (weave * stripes)[..., None]
    a[..., :3] *= (1 - 0.35 * np.clip(1 - f / 3, 0, 1))[..., None]
    a[..., 3] = np.where(f > 0, 255, np.where(f > -2, 70, 0))
    a[..., :3] = np.where((f <= 0)[..., None], 25, a[..., :3])
    return lay_flat(a if along == "x" else a.transpose(1, 0, 2))


def runner(along, outline):
    """One square of a red carpet runner along a corridor, with a border on both sides."""
    size = (TEXELS, TEXELS)
    rng = seeded("runner")
    yy, xx = np.mgrid[0:TEXELS, 0:TEXELS].astype(np.float32)
    off = np.abs(yy - (TEXELS - 1) / 2)                             # from the middle of the corridor
    a = np.zeros(size + (4,), np.float32)
    a[..., :3] = (122, 34, 32)
    for lo, hi, colour in ((33, 35.5, (170, 132, 66)), (38, 41, (54, 60, 46)), (28.5, 29.5, (170, 132, 66))):
        a[..., :3] = np.where(((off >= lo) & (off < hi))[..., None], np.array(colour, np.float32), a[..., :3])
    weave = 1 + 0.07 * np.sin(xx * 2.3) * np.sin(yy * 2.3)
    # Trodden thin where people walk. The noise repeats along the corridor, so the squares join
    worn = np.clip(1 - off / 26, 0, 1) * (0.5 + 0.35 * noise(rng, 9, 9, size))
    a[..., :3] = mix(a[..., :3] * weave[..., None], (112, 74, 62), np.clip(worn, 0, 0.6))
    a[..., 3] = np.where(off < 42, 255, 0)
    # The outline of a floor tile, a little wider than the square, so that no gap shows between two
    whole = a if along == "x" else a.transpose(1, 0, 2)
    img = np.asarray(lay_flat(whole[..., :3], outline)).copy()
    img[np.asarray(lay_flat(np.repeat(whole[..., 3:], 3, 2), outline))[..., 0] < 128] = 0
    return Image.fromarray(img, "RGBA")


# ---------------------------------------------------------------------------------------
# Mailboxes: a steel bank of two by six on the wall
# ---------------------------------------------------------------------------------------
MAIL_PAINT = {"blue": (74, 92, 106), "green": (72, 90, 74)}
MAILBOXES = (("blue", False), ("green", False), ("blue", True), ("green", True))    # paint, broken open?


def mailboxes(facing, paint, broken=False, ss=6):
    """facing: the wall it hangs on. From behind (E and S walls) only its back and top show."""
    (ox, oy), (ax, ay), (nx, ny) = WALL_PLANES[facing]
    ox, oy = WALL_FACES.get(facing, (ox, oy))
    depth, light = 9.0, 0.86 if facing in "WE" else 1.0

    def p(s, t, out=0.0):
        return ((ox + ax * s + nx * out) * ss, (oy + ay * s - t + ny * out) * ss)

    def shade(k):
        return tuple(int(min(255, v * k * light)) for v in MAIL_PAINT[paint]) + (255,)

    size = (T.FRAME_W * ss, T.FRAME_H * ss)
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    s0, s1, t0, t1 = 5, 59, 72, 144
    shadow = Image.new("RGBA", size, (0, 0, 0, 0))
    if facing in "WN":
        ImageDraw.Draw(shadow).polygon([p(s0 + 1, t0 - 7), p(s1 + 1, t0 - 7), p(s1 + 1, t0 + 4),
                                        p(s0 + 1, t0 + 4)], fill=(0, 0, 0, 120))
        img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(2.2 * ss)))
    d = ImageDraw.Draw(img)

    def face(a, b, lo, hi, colour, out=depth):
        d.polygon([p(a, lo, out), p(b, lo, out), p(b, hi, out), p(a, hi, out)], fill=colour)

    d.polygon([p(s0, t1), p(s1, t1), p(s1, t1, depth), p(s0, t1, depth)], fill=shade(1.28))
    if facing in "ES":
        face(s0, s1, t0, t1, shade(0.62), out=0)
        return img.resize((T.FRAME_W, T.FRAME_H), Image.LANCZOS)
    end = s0 if facing == "W" else s1           # the end that faces the camera
    d.polygon([p(end, t0), p(end, t0, depth), p(end, t1, depth), p(end, t1)], fill=shade(0.72))
    face(s0, s1, t0, t1, shade(0.90))
    rng = seeded(f"mail/{facing}/{paint}/{broken}")
    ink, white = (22, 21, 20, 255), (206, 202, 186, 255)
    w, h = (s1 - s0) / 2, (t1 - t0) / 6
    for i in range(2):
        for j in range(6):
            a, b = s0 + i * w + 1.3, s0 + (i + 1) * w - 1.3
            lo, hi = t0 + j * h + 1.1, t0 + (j + 1) * h - 1.1
            state = rng.choice(["shut", "paper", "gone", "ajar"],
                               p=[.45, .1, .25, .2] if broken else [.80, .14, .02, .04])
            tone = rng.uniform(0.92, 1.08)
            if state in ("gone", "ajar"):
                face(a, b, lo, hi, (16, 15, 14, 255))
                if rng.random() < 0.5:
                    face(a + 4, b - 6, lo + 0.6, lo + 2.4, white)
                if state == "ajar":             # the flap hangs open
                    d.polygon([p(a, lo, depth), p(b, lo, depth), p(b, lo - 3.5, depth + 6),
                               p(a, lo - 3.5, depth + 6)], fill=shade(1.12 * tone))
                continue
            face(a, b, lo, hi, shade(1.06 * tone))
            face(a, b, hi - 0.8, hi, shade(1.34 * tone))
            face(a, b, lo, lo + 0.8, shade(0.70 * tone))
            face(a + 3.5, b - 9, hi - 3.6, hi - 2.2, ink)                       # the slot
            face(b - 6.2, b - 2.2, hi - 4.6, hi - 1.8, white)                  # its number
            face(b - 5.4, b - 4.4, hi - 4.0, hi - 2.3, ink)
            face(b - 3.9, b - 3.0, hi - 4.0, hi - 2.3, ink)
            for q in range(3):                                                 # holes to look in
                face(a + 6 + 3.6 * q, a + 7.5 + 3.6 * q, lo + 2.4, lo + 4.0, ink)
            face(b - 4.8, b - 3.2, lo + 2.3, lo + 4.4, (150, 146, 136, 255))    # the lock
            if state == "paper":
                d.polygon([p(a + 5, hi - 3.2, depth), p(b - 11, hi - 2.6, depth),
                           p(b - 12, hi + 1.2, depth + 3.5), p(a + 4, hi + 0.4, depth + 3.5)],
                          fill=(208, 202, 184, 255))
    a = np.asarray(img.resize((T.FRAME_W, T.FRAME_H), Image.LANCZOS)).astype(np.float32).copy()
    shape = a.shape[:2]
    worn = noise(rng, 4, 4, shape) + 0.6 * noise(rng, 1.5, 1.5, shape)
    rust = np.clip((worn - (0.75 if broken else 1.1)) * 1.6, 0, 1) * 0.75
    rust *= (a[..., 3] > 200) & (a[..., :3].mean(axis=2) > 40)
    a[..., :3] = mix(a[..., :3], (104, 64, 40), rust) * (1 + 0.05 * noise(rng, 8, 8, shape))[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def mail_props(facing, paint):
    return {"CustomName": "Mailboxes", "GroupName": paint.capitalize() + " Wall",
            "Facing": {"W": "E", "E": "W", "N": "S", "S": "N"}[facing], "IsHigh": "",
            "container": "postbox", "ContainerCapacity": "15", "ContainerPosition": "High",
            "Material": "MetalScrap", "MaterialType": "Metal_Light", "attached" + facing: ""}


# ---------------------------------------------------------------------------------------
# Stairs and railings, repainted from vanilla
# ---------------------------------------------------------------------------------------
STEPS_SOURCE = "location_hospitality_sunstarmotel_01"   # W 40-42, N 48-50
RAIL_SOURCE = "fixtures_railings_01"
RAIL_TILES = (28, 29, 30, 31, 4, 5, 6, 7)       # level W, N, corner, post; then down a north flight
RAILS = {"leaf": ((68, 108, 84), (84, 48, 39)), "pine": ((60, 98, 82), (84, 48, 39)),
         "washed": ((77, 112, 91), (84, 48, 39))}       # bars painted like the walls, handrail


def concrete_steps(sprites, i):
    """Vanilla's motel stairs as old concrete."""
    a = np.asarray(frame(sprites, f"{STEPS_SOURCE}_{i}")).astype(np.float32).copy()
    shape = a.shape[:2]
    rng = seeded(f"steps/{i}")
    tone = np.interp(a[..., :3].mean(axis=2), [0, 60, 150, 170, 200, 215, 235, 255],
                     [0, 34, 84, 92, 112, 134, 150, 158])
    tone *= 1 + 0.07 * noise(rng, 5, 5, shape) + 0.05 * noise(rng, 1.4, 1.4, shape)
    grit = noise(rng, 0.8, 0.8, shape)
    tone *= np.where(grit > 1.25, 1.15, np.where(grit < -1.3, 0.78, 1.0))
    tone *= 1 - 0.26 * np.clip(noise(rng, 7, 9, shape) - 0.2, 0, 1)
    solid = a[..., 3] > 250                     # the soft shadow stays
    a[..., :3] = np.where(solid[..., None], tone[..., None] * np.array((1.02, 0.99, 0.93), np.float32),
                          a[..., :3])
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def painted_railing(sprites, i, paint):
    """Vanilla's steel railing with a wooden handrail, in the colours of a stair hall."""
    a = np.asarray(frame(sprites, f"{RAIL_SOURCE}_{i}")).astype(np.float32).copy()
    shape = a.shape[:2]
    vis = a[..., 3] > 0
    wood = (a[..., 0] - a[..., 2]) > 40         # the handrail is the orange part
    lum = a[..., :3].mean(axis=2)
    rng = seeded(f"rail/{i}/{paint}")

    def relative(m):
        m = m & vis
        return lum / (np.median(lum[m]) if m.any() else 1)

    bars, rail = (np.array(c, np.float32) for c in RAILS[paint])
    colour = np.where(wood[..., None], rail * np.clip(relative(wood), 0.55, 1.5)[..., None],
                      bars * np.clip(0.55 + 0.45 * relative(~wood), 0.6, 1.15)[..., None])
    chips = np.clip((noise(rng, 2, 1.5, shape) - 0.75) * 2, 0, 1) * 0.8 * ~wood
    a[..., :3] = np.where(vis[..., None], mix(colour, (58, 50, 44), chips), a[..., :3])
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


# ---------------------------------------------------------------------------------------
# What hangs on vanilla's clothes rail (location_shop_generic_01_48 to 51). Vanilla shows dresses for a party. In a store
# of protective suits it is these, and elsewhere the same dresses in the colours of coats.
# ---------------------------------------------------------------------------------------
HANGERS = 50, 51, 48, 49                        # a rail along a north wall, west to east, and one along a west wall
DRESSES = (26, 27, 24, 25), (30, 31, 28, 29)    # what vanilla hangs on each of them, in clothing_01 and _02: many, few
RAIL = (47.5, 120.5, 0.489)                     # the rail's west end in the frame of tile 50; its slope
RUBBER = {"olive": (112, 116, 84), "grey": (122, 124, 116), "sand": (134, 126, 98)}
SUITS = {"full": ((4, "grey"), (16, "olive"), (27, "olive"), (40, "sand"), (51, "olive"), (64, "olive"),
                  (76, "grey"), (87, "olive")),
         "half": ((9, "olive"), (22, "olive"), (62, "sand"), (84, "olive"))}


def everyday(picture):
    """Vanilla's dresses in the colours of coats and working clothes."""
    h, s, v = (np.asarray(c).astype(np.float32) for c in picture.convert("RGB").convert("HSV").split())
    violet, yellow, red = (h > 170) & (h < 225), (h > 22) & (h < 50), (h < 14) | (h >= 225)
    h = np.where(violet, 158, np.where(yellow, 22, h))
    v = v * np.select((yellow, violet, red), (0.62, 0.72, 0.52), 0.82)
    out = Image.merge("HSV", [Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)) for c in (h, s * 0.36, v)]).convert("RGB")
    out.putalpha(picture.getchannel("A"))
    return out


def hanging_suits(fill, ss=6):
    """Rubber overalls with hoods, gloves and boots, on hangers. -> the pictures over tiles 50 and 51"""
    size = (T.FRAME_W + 64) * ss, (T.FRAME_H + 32) * ss
    halves = [Image.new("RGBA", size, (0, 0, 0, 0)) for _ in range(2)]
    x0, y0, slope = RAIL
    for along, colour in SUITS[fill]:
        rng = seeded(f"suit/{fill}/{along}")
        base = np.array(RUBBER[colour], float) * rng.uniform(0.92, 1.05)
        x, y = x0 + along, y0 + along * slope
        tilt = rng.uniform(-0.5, 0.5)

        def tone(f):
            return (*(int(c) for c in np.clip(base * f, 0, 255)), 255)

        layer = Image.new("RGBA", size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)

        def shape(points, f, mirrored=False):
            for side in (1, -1) if mirrored else (1,):
                d.polygon([((x + side * u + tilt * v / 40) * ss, (y + v) * ss) for u, v in points],
                          fill=tone(f * (1 if side > 0 or not mirrored else 1.1)))

        def fold(u0, v0, u1, v1, f, width=1.0):
            d.line([(x + u0 + tilt * v0 / 40) * ss, (y + v0) * ss, (x + u1 + tilt * v1 / 40) * ss,
                    (y + v1) * ss], fill=tone(f), width=int(width * ss))

        d.arc([(x - 1.8) * ss, (y - 2) * ss, (x + 1.8) * ss, (y + 3) * ss], 150, 60, fill=(38, 32, 34, 255),
              width=ss)
        d.line([x * ss, (y + 2.5) * ss, x * ss, (y + 8) * ss], fill=(38, 32, 34, 255), width=ss)
        shape([(8, 13), (11, 16), (12.5, 30), (12, 46), (8.5, 46), (8, 30)], 0.8, mirrored=True)       # sleeves
        shape([(8.8, 45), (12.2, 45), (12.4, 51), (11, 54.5), (9.2, 53)], 0.42, mirrored=True)          # gloves
        shape([(0.6, 46), (8.6, 46), (8.2, 74), (1.4, 74)], 0.88, mirrored=True)                        # legs
        shape([(1.2, 72.5), (8.6, 72.5), (9.4, 80), (0.8, 80)], 0.4, mirrored=True)                     # boots
        shape([(-4, 9), (4, 9), (9.6, 13.5), (9, 30), (9, 49), (-9, 49), (-9, 30), (-9.6, 13.5)], 1.0)  # body
        shape([(-5, 5), (-2.5, 3), (2.5, 3), (5, 5), (5.6, 11), (3.5, 14.5), (-3.5, 14.5), (-5.6, 11)], 1.12)
        shape([(-2.8, 6.5), (0, 5.2), (2.8, 6.5), (3.2, 11), (0, 13), (-3.2, 11)], 0.36)                # hood
        fold(0, 15, 0, 47, 0.62, 1.2)                                                                   # flap
        fold(1.3, 15, 1.3, 47, 1.16, 0.8)
        fold(-8.6, 31, 8.6, 31, 0.66, 1.3)                                                              # belt
        for u in rng.uniform(-7.5, 7.5, 4):
            v = rng.uniform(17, 34)
            fold(u, v, u + rng.uniform(-1.2, 1.2), v + rng.uniform(8, 14), rng.choice([0.82, 0.86, 1.1]), 1.1)
        for u in (-6.5, -3.6, 3.6, 6.5):
            fold(u, 50, u + rng.uniform(-0.8, 0.8), 70, rng.choice([0.76, 0.98]), 1.0)
        dark = Image.new("RGBA", size, (24, 24, 20, 255))       # a soft outline, as vanilla's clothes have
        dark.putalpha(layer.getchannel("A").filter(ImageFilter.MaxFilter(ss + 1 - ss % 2)).point(lambda a: a * 0.75))
        half = halves[along > 48]
        half.alpha_composite(dark)
        half.alpha_composite(layer)
    small = [h.resize((T.FRAME_W + 64, T.FRAME_H + 32), Image.LANCZOS) for h in halves]
    return small[0].crop((0, 0, T.FRAME_W, T.FRAME_H)), small[1].crop((64, 32, 64 + T.FRAME_W, 32 + T.FRAME_H))
