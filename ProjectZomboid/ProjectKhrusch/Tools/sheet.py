"""Contact sheets of tiles, for choosing tiles by eye:

    python sheet.py out.png walls_interior_house_03_052 walls_interior_house_03_053 ...
"""
import sys

from PIL import Image, ImageDraw, ImageFont

import paths
from pzdata import norm
from pzpack import Sprites

_S = None


def sprites():
    global _S
    if _S is None:
        _S = Sprites(paths.texture_packs() + paths.mod_packs())
    return _S


def frame(name):
    r = sprites().get(norm(name))
    img = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    if r:
        sp, ox, oy, fx, fy = r
        img.alpha_composite(sp, (ox, oy))
    return img, r is not None


def sheet(groups, out, cols=8, scale=0.5, crop_top=64):
    """groups: list of (label, [tile names]); each group is drawn as one row."""
    font = ImageFont.load_default()
    cw, ch = int(128 * scale), int((256 - crop_top) * scale)
    img = Image.new("RGB", (cols * cw, len(groups) * (ch + 14)), (60, 64, 70))
    d = ImageDraw.Draw(img)
    y = 0
    for label, names in groups:
        d.text((2, y), label[:120], fill=(255, 255, 160), font=font)
        y += 12
        for i, n in enumerate(names[:cols]):
            f, ok = frame(n)
            f = f.crop((0, crop_top, 128, 256)).resize((cw, ch))
            bg = Image.new("RGBA", (cw, ch), (90, 96, 104, 255) if ok else (140, 40, 40, 255))
            bg.alpha_composite(f)
            img.paste(bg.convert("RGB"), (i * cw, y))
        y += ch + 2
    img.save(out)
    return out


if __name__ == "__main__":
    out, names = sys.argv[1], sys.argv[2:]
    sheet([(n, [n]) for n in names], out, cols=1, scale=0.75)


def grid(cells, out, cols=10, scale=0.5, crop_top=0, title=None, sprites=None):
    """cells: list of (label, [tile names drawn on top of each other]); one cell each.
    sprites: optional {tile name: full-frame image} for tiles not in the game's packs."""
    font = ImageFont.load_default()
    cw, ch = int(128 * scale), int((256 - crop_top) * scale)
    rows = (len(cells) + cols - 1) // cols
    top = 16 if title else 0
    img = Image.new("RGB", (cols * cw, top + rows * (ch + 12)), (60, 64, 70))
    d = ImageDraw.Draw(img)
    if title:
        d.text((4, 2), title, fill=(255, 255, 255), font=font)
    for i, (label, names) in enumerate(cells):
        x, y = (i % cols) * cw, top + (i // cols) * (ch + 12)
        bg = Image.new("RGBA", (128, 256), (90, 96, 104, 255))
        for n in names:
            f = sprites[n] if sprites and n in sprites else frame(n)[0]
            bg.alpha_composite(f)
        img.paste(bg.crop((0, crop_top, 128, 256)).resize((cw, ch)).convert("RGB"), (x, y))
        d.text((x + 2, y + ch), label[:12], fill=(255, 255, 160), font=font)
    img.save(out)
    return out
