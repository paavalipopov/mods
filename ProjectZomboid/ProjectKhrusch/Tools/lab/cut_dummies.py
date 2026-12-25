"""Cuts the mannequins out of the pictures that dummies.lua takes in the game, for the tiles of khrusch_dummies_01:

    python cut_dummies.py FOLDER [../pictures/dummies.png]

FOLDER has khrusch_dummies_empty.png and khrusch_dummies_N.png, _E, _S and _W: the same floor without them and
with them, looking that way. The result is a sheet, a row for every figure in PICKED: N, E, S, W."""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

WAYS = "NESW"
W, H, TOP = 128, 256, 88                # a tile, and how much of it is empty above everybody's head
# Where the best of them stood: the north corner of their square on the screen, as dummies.lua says
PICKED = [(384, 224), (640, 224), (896, 224), (256, 416), (896, 416), (1152, 416), (768, 608),      # women
          (512, 224), (768, 224), (768, 416), (1024, 416), (384, 608)]                              # men


def cut(picture, empty):
    """One figure, (H, W, 4), with a shadow of our own: the game's isn't the same everywhere."""
    k = (picture * empty).sum(-1) / np.maximum((empty * empty).sum(-1), 1)      # how much light the floor still gets
    other = np.abs(picture - k[..., None] * empty).max(-1)                      # and how far this isn't a darker floor
    change = np.abs(picture - empty).max(-1)
    figure = (other > 9) & (change > 10) | (k > 1.25) & (change > 14) | (k < 0.3) & (change > 14)
    y, x = np.mgrid[0:H, 0:W]
    figure &= (abs(x - 64) < 52) & (y > TOP) & (y < 250)
    parts, _ = ndimage.label(ndimage.binary_closing(figure) | figure)
    figure = parts == np.bincount(parts[parts > 0]).argmax()
    black = (picture.max(-1) < 45) & ((other > 4) | (k < 0.36))                 # as trousers are, and the floor isn't
    figure |= ndimage.binary_closing(figure, iterations=4) & black
    # Holes in it are dark clothes, but for bigger ones where the floor shows, between arms or legs
    holes, count = ndimage.label(ndimage.binary_fill_holes(figure) & ~figure)
    for n in range(1, count + 1):
        hole = holes == n
        if hole.sum() < 14 or np.median(other[hole]) > 5:
            figure |= hole
    out = np.zeros((H, W, 4), np.float32)
    out[..., 3] = 140 * np.clip(1 - ((x - 64) / 36) ** 2 - ((y - 226) / 17) ** 2, 0, 1)
    out[figure, :3], out[figure, 3] = picture[figure], 255
    return out


def main(folder, out=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pictures", "dummies.png")):
    def read(name):
        a = np.asarray(Image.open(os.path.join(folder, f"khrusch_dummies_{name}.png")).convert("RGB"))
        return np.pad(a, ((0, H), (W, W), (0, 0))).astype(np.float32)
    empty, sheet = read("empty"), np.zeros((len(PICKED) * (H - TOP), len(WAYS) * W, 4), np.uint8)
    for column, way in enumerate(WAYS):
        full = read(way)
        for row, (x, y) in enumerate(PICKED):
            at = slice(y - 192, y + 64), slice(x - 64 + W, x + 64 + W)
            one = cut(full[at], empty[at])[TOP:]
            sheet[row * (H - TOP):(row + 1) * (H - TOP), column * W:(column + 1) * W] = one
    Image.fromarray(sheet, "RGBA").save(out)


if __name__ == "__main__":
    main(*sys.argv[1:])
