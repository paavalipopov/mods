"""Our own tiles for the game: the .tiles file (tile properties) and the .pack file
(sprites), in the formats TileZed writes (tiled, basements branch: tiledeffile.cpp and
texturepackfile.cpp).

  .tiles  little-endian. 'tdef', version 1, then per tileset: name and image file (one
          line each), columns, rows, id, tile count, then per tile its properties as
          key/value lines.
  .pack   little-endian. 'PZPK', version 1, then per page: name, sprite count, a mask
          flag, then per sprite its name, x, y, w, h (the trimmed rect in the page),
          ox, oy (where that rect sits in the full frame) and fx, fy (the frame size),
          then the page as PNG bytes.

A mod lists them in mod.info as `pack=<name>` (media/texturepacks/<name>.pack) and
`tiledef=<name> <number>` (media/<name>.tiles); the number must be unique among the
loaded tile definitions.
"""
import io
import struct

FRAME_W, FRAME_H = 128, 256      # one 2x tile


class Tileset:
    def __init__(self, name, columns, rows, ident=0, tiles=None):
        self.name = name
        self.image = name + ".png"
        self.columns, self.rows = columns, rows
        self.id = ident
        self.tiles = tiles if tiles is not None else [dict() for _ in range(columns * rows)]


def _line(s):
    return s.replace("\n", "").encode("latin-1") + b"\n"


def read_tiles(data):
    p = 0

    def i32():
        nonlocal p
        v = struct.unpack_from("<i", data, p)[0]
        p += 4
        return v

    def line():
        nonlocal p
        e = data.index(b"\n", p)
        s = data[p:e].decode("latin-1")
        p = e + 1
        return s

    if data[:4] != b"tdef":
        raise ValueError("not a version 1 .tiles file")
    p = 4
    if i32() != 1:
        raise ValueError("unknown .tiles version")
    out = []
    for _ in range(i32()):
        name, image = line(), line()
        cols, rows, ident, count = i32(), i32(), i32(), i32()
        ts = Tileset(name, cols, rows, ident, [])
        ts.image = image
        for _ in range(count):
            props = {}
            for _ in range(i32()):
                k = line()
                props[k] = line()
            ts.tiles.append(props)
        out.append(ts)
    return out


def write_tiles(tilesets):
    out = [b"tdef", struct.pack("<ii", 1, len(tilesets))]
    for ts in tilesets:
        out += [_line(ts.name), _line(ts.image),
                struct.pack("<iiii", ts.columns, ts.rows, ts.id, len(ts.tiles))]
        for props in ts.tiles:
            out.append(struct.pack("<i", len(props)))
            for k in sorted(props):           # TileZed writes a QMap: sorted keys
                out += [_line(k), _line(props[k])]
    return b"".join(out)


def _str(s):
    b = s.encode("latin-1")
    return struct.pack("<i", len(b)) + b


def build_pack(sprites, page_size=2048, page_prefix="page"):
    """sprites: {name: RGBA image of FRAME_W x FRAME_H}. Trims each sprite to its
    visible pixels and shelf-packs them into pages. Returns the .pack bytes."""
    from PIL import Image
    items = []
    for name in sorted(sprites):
        img = sprites[name]
        if img.size != (FRAME_W, FRAME_H):
            raise ValueError(f"{name}: sprite is {img.size}, not {FRAME_W}x{FRAME_H}")
        box = img.getbbox() or (0, 0, 1, 1)
        items.append((name, img.crop(box), box[0], box[1]))
    items.sort(key=lambda it: -it[1].height)

    pages, cur, x, y, shelf = [], None, 0, 0, 0
    for name, crop, ox, oy in items:
        w, h = crop.size
        if cur is None or x + w > page_size:
            x, y, shelf = 0, y + shelf, 0
        if cur is None or y + h > page_size:
            cur = (Image.new("RGBA", (page_size, page_size), (0, 0, 0, 0)), [])
            pages.append(cur)
            x, y, shelf = 0, 0, 0
        cur[0].paste(crop, (x, y))
        cur[1].append((name, x, y, w, h, ox, oy, FRAME_W, FRAME_H))
        x += w + 1
        shelf = max(shelf, h + 1)

    out = [b"PZPK", struct.pack("<ii", 1, len(pages))]
    for n, (img, entries) in enumerate(pages):
        used = max(e[2] + e[4] for e in entries)          # trim the unused bottom
        img = img.crop((0, 0, page_size, min(page_size, used + 1)))
        buf = io.BytesIO()
        img.save(buf, "PNG")
        png = buf.getvalue()
        out += [_str(f"{page_prefix}{n}"), struct.pack("<ii", len(entries), 1)]
        for name, *vals in entries:
            out += [_str(name), struct.pack("<8i", *vals)]
        out += [struct.pack("<i", len(png)), png]
    return b"".join(out)
