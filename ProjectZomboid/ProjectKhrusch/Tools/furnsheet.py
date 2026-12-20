"""Contact sheet of BuildingFurniture.txt items, composed isometrically:

    python furnsheet.py out.png "Furniture - Storage" "Appliances - Laundry"
"""
import sys

from PIL import Image, ImageDraw

from pzdata import FurnitureLib
from render import _draw, _font


def compose(item, orient):
    tiles = item.entries[orient]["tiles"]
    w = max(x for x, y in tiles) + 1
    h = max(y for x, y in tiles) + 1
    img = Image.new("RGBA", ((w + h) * 64 + 64, (w + h) * 32 + 256), (0, 0, 0, 0))
    ox = h * 64 - 32
    for (x, y) in sorted(tiles, key=lambda p: (p[0] + p[1], p[0])):
        _draw(img, tiles[(x, y)], ox + (x - y) * 64, (x + y) * 32)
    return img


def sheet(items, out, cell=(150, 170), cols=8, scale=0.55):
    fnt = _font(9)
    rows = max(1, (len(items) + cols - 1) // cols)
    img = Image.new("RGB", (cols * cell[0], rows * cell[1]), (70, 74, 80))
    d = ImageDraw.Draw(img)
    for i, (label, item, orient) in enumerate(items):
        c = compose(item, orient)
        bb = c.getbbox()
        if bb:
            c = c.crop(bb)
        s = min(scale, (cell[0] - 6) / max(1, c.width), (cell[1] - 24) / max(1, c.height))
        c = c.resize((max(1, int(c.width * s)), max(1, int(c.height * s))))
        x0, y0 = (i % cols) * cell[0], (i // cols) * cell[1]
        img.paste(c, (x0 + 3, y0 + 18), c)
        d.text((x0 + 2, y0 + 2), label[:26], fill=(255, 255, 170), font=fnt)
    img.save(out)


if __name__ == "__main__":
    out, groups = sys.argv[1], sys.argv[2:]
    fl = FurnitureLib()
    items = []
    for i, f in enumerate(fl.items):
        if f.group in groups:
            o = "W" if "W" in f.entries else next(iter(f.entries))
            first = sorted(f.entries[o]["tiles"].items())[0][1]
            items.append((f"{i} {o} {first[-18:]}", f, o))
    sheet(items, out)
    print(out, len(items), "items")
