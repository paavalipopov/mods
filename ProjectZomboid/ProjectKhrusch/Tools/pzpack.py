"""Index and extract sprites from Project Zomboid .pack texture packs."""
import io
import struct


def index_pack(path):
    """Return {sprite_name: (page_offset, page_len, x, y, w, h, ox, oy, fx, fy)}."""
    out = {}
    with open(path, "rb") as f:
        data = f.read()
    p = 0
    version = 0
    if data[:4] == b"PZPK":
        version, npages = struct.unpack_from("<ii", data, 4)
        p = 12
    else:
        (npages,) = struct.unpack_from("<i", data, 0)
        p = 4
    for _ in range(npages):
        (n,) = struct.unpack_from("<i", data, p); p += 4
        p += n  # page name
        nent, mask = struct.unpack_from("<ii", data, p); p += 8
        ents = []
        for _ in range(nent):
            (n,) = struct.unpack_from("<i", data, p); p += 4
            name = data[p:p + n].decode("latin1"); p += n
            vals = struct.unpack_from("<8i", data, p); p += 32
            ents.append((name, vals))
        if version == 0:
            end = data.index(b"\xde\xad\xbe\xef", p)
            off, ln = p, end - p
            p = end + 4
        else:
            (ln,) = struct.unpack_from("<i", data, p); p += 4
            off = p
            p += ln
        for name, vals in ents:
            out[name] = (off, ln) + vals
    return out


class Sprites:
    def __init__(self, packs):
        self.packs = []      # (path, index)
        for path in packs:
            self.packs.append((path, index_pack(path)))
        self._pages = {}

    def _page(self, path, off, ln):
        from PIL import Image
        key = (path, off)
        if key not in self._pages:
            with open(path, "rb") as f:
                f.seek(off)
                img = Image.open(io.BytesIO(f.read(ln)))
                img.load()
            self._pages[key] = img.convert("RGBA")
        return self._pages[key]

    def get(self, name):
        """Return (image, ox, oy, fx, fy) or None. Image is the trimmed sprite."""
        for path, idx in self.packs:
            if name in idx:
                off, ln, x, y, w, h, ox, oy, fx, fy = idx[name]
                page = self._page(path, off, ln)
                return page.crop((x, y, x + w, y + h)), ox, oy, fx, fy
        return None
