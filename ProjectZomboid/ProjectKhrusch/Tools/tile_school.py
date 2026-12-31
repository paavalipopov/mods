"""What halls have on their walls. Drapes for a stage: red velvet from the ceiling to the floor, one square wide, hanging
straight or tied back to one side. They hang in the middle of a room, on the north or west edge of a square, and nobody
has to walk around them. The screen of a cinema and the barre of a dance hall: a left end, a middle that repeats, a right
end.

Drapes go to khrusch_school_01, W and N of each. What is part of a wall goes to khrusch_school_02, which has no depth map,
as with signs: W and N for each of FLAT, then the children's drawings for a west wall, which vanilla only has for a north
one."""
import numpy as np
from PIL import Image

import tile_signs as T
from tile_base import WALL_FACES, WALL_PLANES, noise, seeded, smooth
from tile_posters import on_wall
from tilepack import FRAME_H, FRAME_W

DRAPES = ("full", "left", "right")              # right: tied back to the right, as one looks at them
SCREEN = ("screen, left", "screen", "screen, right")
BARRE = ("barre, left", "barre", "barre, right")
FLAT = SCREEN + BARRE
DRAWINGS = [f"location_community_school_01_{n:03d}" for n in (61, 62, 63)]      # vanilla's, west to east
TOP, HEM = 187, 5                               # pixels over the floor
WAIST, BAND = 74, 5                             # where the rope is, and half its height
VELVET, GOLD = np.array((132, 26, 32), np.float32), np.array((186, 146, 62), np.float32)
FOLDS = 5.2                                     # across a square


def _drawn(up):
    """How much of the square a drape covers that is tied back, by the height over the floor."""
    over = np.clip((up - WAIST) / (TOP - WAIST), 0, 1)
    under = np.clip((WAIST - up) / (WAIST - HEM), 0, 1)
    return np.where(up >= WAIST, 0.27 + 0.73 * over ** 2.1, 0.27 + 0.20 * under ** 0.8)


def drape(name):
    """-> (T.TALL, T.SPAN, 4), top down"""
    rng = seeded("drape/" + name)
    t, s = np.mgrid[0:T.TALL, 0:T.SPAN].astype(np.float32) + 0.5
    up = T.TALL - t
    share = np.ones_like(up) if name == "full" else _drawn(up)
    along = s / T.SPAN if name != "right" else 1 - s / T.SPAN       # 0 at the side that it is tied to
    u = along / share                                               # 0 to 1 across the cloth
    wave = u * FOLDS * 2 * np.pi + 0.5 * noise(rng, 30, 6, up.shape)
    light = 0.62 + 0.30 * (0.5 + 0.5 * np.cos(wave)) ** 0.7 + 0.12 * (0.5 + 0.5 * np.cos(2.3 * wave + 1)) ** 2
    light *= 1 + 0.05 * noise(rng, 7, 2, up.shape)
    light *= 0.86 + 0.14 * smooth(up, HEM, TOP)                     # darker towards the floor
    light *= 1 - 0.30 * smooth(up, TOP - 12, TOP)                   # and in the shadow of the rail
    out = VELVET * light[..., None]
    if name == "full":
        rope = np.zeros_like(up, bool)
    else:
        rope = (np.abs(up - WAIST) < BAND * (0.8 + 0.2 * np.cos(6 * wave))) & (u < 1.02)
    fringe = (up > HEM) & (up < HEM + 7)
    out = np.where(rope[..., None] | fringe[..., None], GOLD * (light * (0.9 + 0.1 * np.cos(9 * wave)))[..., None], out)
    alpha = ((up > HEM) & (up < TOP)) * np.clip((1 - u) * share * T.SPAN + 0.5, 0, 1)
    return np.dstack([np.clip(out, 0, 255), alpha * 255])


def _grid():
    """-> how high over the floor, and how far along the square, for each pixel of (T.TALL, T.SPAN)"""
    t, s = np.mgrid[0:T.TALL, 0:T.SPAN].astype(np.float32) + 0.5
    return T.TALL - t, s


def screen(name):
    """Painted cloth in a black frame, no longer white."""
    (up, s), rng = _grid(), seeded("cinema/" + name)
    low, high, edge = 62, 176, 5
    cloth = np.array((206, 203, 190), np.float32) * (0.93 + 0.05 * noise(rng, 40, 25, up.shape)
                                                    + 0.02 * noise(rng, 4, 4, up.shape))[..., None]
    damp = smooth(noise(rng, 14, 9, up.shape) - (up - low) / 34, -0.1, 0.9)         # it came up from below
    cloth = cloth * (1 - 0.16 * damp[..., None] * np.array((0.5, 0.8, 1.2), np.float32))
    frame = (up < low + edge) | (up > high - edge)
    if name == "screen, left":
        frame |= s < edge
    if name == "screen, right":
        frame |= s > T.SPAN - edge
    out = np.where(frame[..., None], np.array((26, 25, 27), np.float32), cloth)
    return np.dstack([np.clip(out, 0, 255), ((up > low) & (up < high)) * 255.0])


def barre(name):
    """A wooden rail on steel brackets, for the hands of those who learn to dance."""
    up, s = _grid()
    a, b = (14 if name == "barre, left" else 0), (T.SPAN - 14 if name == "barre, right" else T.SPAN)
    along, rail = (s >= a) & (s < b), 66
    out, alpha = np.zeros((*up.shape, 3), np.float32), np.zeros_like(up)
    shade = along & (up > rail - 11) & (up < rail - 4)
    alpha[shade] = 46                                               # its shadow on the wall
    bracket = (np.abs(s - T.SPAN / 2) < 2) & (up > rail - 7) & (up < rail + 1)
    plate = (np.abs(s - T.SPAN / 2) < 3.2) & (up > rail - 11) & (up <= rail - 6)
    out[bracket | plate], alpha[bracket | plate] = (112, 114, 116), 255
    wood = along & (np.abs(up - rail) < 2.6)
    light = 1.12 - 0.17 * np.clip(rail - up + 1, 0, 3)
    out[wood], alpha[wood] = (np.array((158, 108, 62), np.float32) * light[..., None])[wood], 255
    return np.dstack([np.clip(out, 0, 255), alpha])


def picture(name):
    return (drape if name in DRAPES else screen if name in SCREEN else barre)(name)


def turned(picture):
    """A thing on a north wall, for a west one: the other way round, and as dark as things there are."""
    a = np.asarray(picture.convert("RGBA")).astype(np.float32)[:, ::-1].copy()
    a[..., :3] *= 0.80 / 0.90
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def depth(facing):
    """How far each point of a sheet on that edge of a square is from the viewer, as the game's depth maps have it."""
    ox, oy = WALL_FACES[facing]
    y, x = np.mgrid[0:FRAME_H, 0:FRAME_W].astype(np.float32)
    foot = oy + WALL_PLANES[facing][1][1] * (x - ox)
    return np.clip(638 - 2 * foot - (foot - y) * 2 / 3, 1, 254).astype(np.uint8)
