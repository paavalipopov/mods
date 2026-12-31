"""Our windows, the wall pieces around them, their curtains and their grilles.

The wide window is one squarish window over two squares, drawn in two halves. Half A holds one
large pane; half B a casement with a small vent pane over it (the khrushchyovka pattern). C is
the narrow window for kitchens and stair halls."""
import math

import numpy as np
from PIL import Image, ImageDraw

import tilepack as T
from tile_base import noise, on_wall, quad, seeded

OPENING = {"A": (11, 64), "B": (0, 53),     # the hole in the wall, along s
           "C": (10, 54)}                   # C is the narrow window for kitchens and stairs
# WindowShape says which opening the game outlines when it cuts a wall away. Vanilla's shapes 6
# and 7 are the halves of a window two squares wide (s as above, t 60-188), 9 is a tall single
# one (s 5-57); ours fit inside.
SHAPE = {"A": "6", "B": "7", "C": "9"}
SILL, HEAD, TRANSOM = 60, 150, 124          # its bottom and top, and the bar under the vent
GLASS = (153, 183, 193, 99)                 # vanilla's
WHITE = {"W": (204, 201, 196), "N": (232, 229, 223)}    # frame paint on each wall
SHADE = {"W": (150, 147, 142), "N": (176, 172, 166)}
STATES = ("closed", "open", "smashed", "no glass")      # vanilla's tile offsets 0, 2, 4, 6
CHARRED = "charred"                                     # one more: what a fire leaves, a frame without glass


def _mask(facing, quads, ss=4):
    """Pixels of a 1x frame that the given (s0, s1, t0, t1) rectangles on the wall cover."""
    p = on_wall(facing, ss)
    m = Image.new("L", (T.FRAME_W * ss, T.FRAME_H * ss), 0)
    for q in quads:
        ImageDraw.Draw(m).polygon(quad(p, *q), fill=255)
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


def front_wall(plain, pattern):
    """Cut the opening of vanilla's shop window, as wide as the square, into a plain wall piece.
    pattern: one of vanilla's wall pieces with that opening."""
    a = np.asarray(plain).copy()
    a[np.asarray(pattern)[..., 3] < 128] = 0
    return Image.fromarray(a, "RGBA")


def wide_window(facing, half, state, ss=4):
    """One half of the window. Everything is clipped to the opening, with hard edges."""
    p = on_wall(facing, ss)
    white, shade = WHITE[facing] + (255,), SHADE[facing] + (255,)
    if state == CHARRED:
        white, shade = (74, 68, 63, 255), (48, 44, 41, 255)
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
    rng = seeded(f"{facing}{state}{half}")
    for k, (a, b, lo, hi) in enumerate(panes):
        if state == "closed" or (state == "open" and k > 0):
            d.polygon(quad(p, a - 1, b + 1, lo - 1, hi + 1), fill=GLASS)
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
    d.polygon(quad(p, s0 - 4, s1 + 4, SILL - 4, HEAD + 4), fill=white)
    d.polygon(quad(p, s0 - 4, s1 + 4, SILL - 4, SILL + 4.2), fill=shade)
    for a, b, lo, hi in panes:
        d.polygon(quad(p, a - 0.9, b + 0.9, lo - 0.9, hi + 0.9), fill=shade)
        d.polygon(quad(p, a, b, lo, hi), fill=(0, 0, 0, 0))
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


DARK = (24, 25, 28)                         # what one sees behind the glass of a room without light


def blind_window(plain, piece, facing, half, curtain):
    """A window that is only painted on the wall: from the street it looks like the others, inside there is none.
    plain, piece: as for wide_wall; curtain: a picture of the curtain behind the glass."""
    window, reveal = opening_masks(facing, half)
    wall = np.asarray(wide_wall(plain, piece, facing, half))
    out = np.zeros((T.FRAME_H, T.FRAME_W, 4), np.uint8)
    out[reveal] = wall[reveal]
    out[window] = (*DARK, 255)
    img = Image.fromarray(out, "RGBA")
    for layer in (curtain, wide_window(facing, half, "closed")):
        a = np.asarray(layer).copy()
        a[~window] = 0
        img.alpha_composite(Image.fromarray(a, "RGBA"))
    return img


# ---------------------------------------------------------------------------------------
# Grilles for the ground floor, after a photo Pavel sent: a sun in one lower corner and a frame,
# welded from bars. The photo has 11 thin rays; at the game's scale they blurred together, so ours has
# few, thick ones and a big sun, half a pane in radius. The wide window has one grille over both
# halves.
# ---------------------------------------------------------------------------------------
# The same window with a grille, four kinds: where the sun rises (as seen in the picture) and
# whether the bars are in front of the glass (seen from the street) or behind it (from inside)
GRILLES = [("left", True), ("left", False), ("right", True), ("right", False)]
GRILLE_PAINT, GRILLE_RUST = (210, 204, 188), (120, 74, 46)
# Degrees of the rays, and the width of rays, sun and frame
GRILLE_WIDE, GRILLE_NARROW = ((18, 36, 54, 72), 3.4, 3.6, 2.8), ((28, 52, 73), 3.0, 3.2, 2.6)


def _grille(facing, half, sun, ss=6):
    """The bars alone, over the whole frame. Half B shows the right half of the same grille."""
    p = on_wall(facing, ss)
    if half == "C":
        s0, s1 = OPENING["C"]
    else:
        s0, s1 = OPENING["A"][0], 64 + OPENING["B"][1]
    if facing == "N":                        # the reveal takes the far end of the opening
        s0 += 3
    else:
        s1 -= 3
    shift = 64 if half == "B" else 0
    x0, x1, y0, y1 = s0 + 1.6, s1 - 1.6, SILL + 4.8, HEAD - 1.6
    w, h, left = x1 - x0, y1 - y0, sun == "left"

    def at(x, y):                            # x, y from the corner where the sun rises
        return (x0 + x if left else x1 - x), y0 + y

    rays, ray_w, sun_w, frame_w = GRILLE_NARROW if half == "C" else GRILLE_WIDE
    radius = w / 2 if half == "C" else w / 4                # half a pane
    lines = []
    for a in map(math.radians, rays):
        far = min(w / math.cos(a), h / math.sin(a))
        lines.append(([at(r * math.cos(a), r * math.sin(a)) for r in (radius, far)], ray_w))
    arc = [math.radians(d) for d in range(0, 91, 3)]
    lines.append(([at(radius * math.cos(a), radius * math.sin(a)) for a in arc], sun_w))
    lines.append(([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], frame_w))

    img = Image.new("RGBA", (T.FRAME_W * ss, T.FRAME_H * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # A dark edge first: the bars must stand out from the white frame and curtains behind them
    edge = tuple(int(c * 0.36) for c in GRILLE_PAINT)
    for drop, grow, colour in ((0.6, 1.5, edge), (0, 0, GRILLE_PAINT)):
        for pts, width in lines:
            d.line([p(x - shift, y - drop) for x, y in pts], fill=colour + (255,),
                   width=int(round((width + grow) * ss)), joint="curve")
    return img.resize((T.FRAME_W, T.FRAME_H), Image.LANCZOS)


def barred_window(facing, half, state, sun, front):
    """wide_window with a grille. Baked into one sprite, so nothing lies at the window's depth."""
    window, _ = opening_masks(facing, half)
    shape = (T.FRAME_H, T.FRAME_W)
    b = np.asarray(wide_window(facing, half, state)).astype(np.float32)
    g = np.asarray(_grille(facing, half, sun)).astype(np.float32)
    rng = seeded(f"grille/{facing}/{half}/{sun}")
    bars, glass = g[..., 3:] / 255, b[..., 3:] / 255
    rust = np.clip(noise(rng, 2.2, 2.2, shape) - 0.55, 0, 1)[..., None] * 0.9
    dull = 1 - 0.10 * np.clip(noise(rng, 5, 5, shape), -1, 1)[..., None]
    colour = g[..., :3] * dull * (0.86 if facing == "W" else 1.0)
    colour = colour * (1 - rust) + np.array(GRILLE_RUST, np.float32) * rust
    if front:
        alpha = bars + glass * (1 - bars)
        rgb = colour * bars + b[..., :3] * glass * (1 - bars)
    else:
        alpha = glass + bars * (1 - glass)
        rgb = b[..., :3] * glass + colour * 0.72 * bars * (1 - glass)
    out = np.concatenate([rgb / np.maximum(alpha, 1e-4), alpha * 255], axis=2)
    out[~window] = 0
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def barred_props(facing, half, state):
    """makeWindowInvincible: nobody can break the glass or climb through (vanilla's jail windows)."""
    return dict(window_props(facing, half, state), GroupName="Barred White", makeWindowInvincible="")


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
    if state not in ("no glass", CHARRED):
        p["MaterialType"] = "Glass_Light" if state == "smashed" else "Glass"
    return p


def curtain_props(side, state):
    facing = {"W": "E", "E": "W", "N": "S", "S": "N"}[side]
    p = {"CustomName": "Curtain", "GroupName": "Wide White", "Facing": facing, "IsLow": "",
         "attached" + side: "", "curtain" + side: ""}
    if state == "closed":
        p.update({"IsClosedState": "", "MaterialType": "Fabric"})
    return p
