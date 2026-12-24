"""Build 42 map files: X_Y.lotheader, world_X_Y.lotpack and chunkdata_X_Y.bin.

The formats follow The Indie Stone's own writer (pzworlded, basements branch:
lotfilesmanager256.cpp and navigation/chunkdatafile256.cpp). A cell is 256x256 squares
in 32x32 chunks of 8x8.

  .lotheader  little-endian. 'LOTH', version 1, the tile names used (sorted, one per
              line), chunk size, min and max level, rooms (name, level, rects, objects),
              buildings (lists of room indices), then one zombie-intensity byte per chunk.
              Room rects are in cell coordinates.
  .lotpack    little-endian. 'LOTP', version 1, 1024 chunk offsets (int64), then per chunk
              and per level, x then y: for each square either a run of empty squares
              (-1, count) or (number of tiles + 1, room index or -1, tile indices).
  chunkdata   big-endian. Version 1 (int16), then per chunk (y rows, then x) a type byte,
              followed by 64 bit bytes (x + 8y) when the chunk is mixed. Level 0 only.
"""
import struct

CELL = 256
CHUNK = 8
CHUNKS = CELL // CHUNK            # 32 chunks per side
VERSION = 1

# chunkdata bits and chunk types
BIT_SOLID, BIT_WALLN, BIT_WALLW, BIT_WATER, BIT_ROOM, BIT_NULL = 1, 2, 4, 8, 16, 32
EMPTY_CHUNK, SOLID_CHUNK, REGULAR_CHUNK, WATER_CHUNK, ROOM_CHUNK, NULL_CHUNK = range(6)
_UNIFORM = {0: EMPTY_CHUNK, BIT_SOLID: SOLID_CHUNK, BIT_WATER: WATER_CHUNK,
            BIT_ROOM: ROOM_CHUNK, BIT_NULL: NULL_CHUNK}


class Room:
    __slots__ = ("name", "level", "rects", "objects")

    def __init__(self, name, level, rects=None, objects=None):
        self.name = name
        self.level = level
        self.rects = rects or []          # [(x, y, w, h)] in cell coordinates
        self.objects = objects or []      # [(meta enum, x, y)]

    def moved(self, dx, dy):
        return Room(self.name, self.level, [(x + dx, y + dy, w, h) for x, y, w, h in self.rects],
                    [(kind, x + dx, y + dy) for kind, x, y in self.objects])


class LotHeader:
    def __init__(self):
        self.version = VERSION
        self.tiles = []                   # tile names; a square's tiles index this list
        self.chunk_w = self.chunk_h = CHUNK
        self.min_level = self.max_level = 0
        self.rooms = []
        self.buildings = []               # [[room index]]
        self.zombies = bytearray(CHUNKS * CHUNKS)   # index cx * 32 + cy

    def zombie(self, cx, cy):
        return self.zombies[cx * CHUNKS + cy]

    def set_zombie(self, cx, cy, value):
        self.zombies[cx * CHUNKS + cy] = max(0, min(255, int(value)))


class _Reader:
    def __init__(self, data, endian="<"):
        self.d, self.p, self.e = data, 0, endian

    def i32(self):
        v = struct.unpack_from(self.e + "i", self.d, self.p)[0]
        self.p += 4
        return v

    def i64(self):
        v = struct.unpack_from(self.e + "q", self.d, self.p)[0]
        self.p += 8
        return v

    def i16(self):
        v = struct.unpack_from(self.e + "h", self.d, self.p)[0]
        self.p += 2
        return v

    def u8(self):
        v = self.d[self.p]
        self.p += 1
        return v

    def line(self):
        end = self.d.index(b"\n", self.p)
        s = self.d[self.p:end].decode("latin-1")
        self.p = end + 1
        return s

    def magic(self, want):
        got = self.d[self.p:self.p + 4]
        if got != want:
            raise ValueError(f"expected {want!r}, found {got!r}")
        self.p += 4


def read_header(data):
    r = _Reader(data)
    h = LotHeader()
    r.magic(b"LOTH")
    h.version = r.i32()
    h.tiles = [r.line() for _ in range(r.i32())]
    h.chunk_w, h.chunk_h = r.i32(), r.i32()
    h.min_level, h.max_level = r.i32(), r.i32()
    for _ in range(r.i32()):
        room = Room(r.line(), r.i32())
        room.rects = [(r.i32(), r.i32(), r.i32(), r.i32()) for _ in range(r.i32())]
        room.objects = [(r.i32(), r.i32(), r.i32()) for _ in range(r.i32())]
        h.rooms.append(room)
    h.buildings = [[r.i32() for _ in range(r.i32())] for _ in range(r.i32())]
    h.zombies = bytearray(data[r.p:r.p + CHUNKS * CHUNKS])
    if len(h.zombies) != CHUNKS * CHUNKS or r.p + CHUNKS * CHUNKS != len(data):
        raise ValueError("lotheader: unexpected length")
    return h


def _line(s):
    return s.replace("\n", "").encode("latin-1") + b"\n"


def write_header(h):
    out = [b"LOTH", struct.pack("<ii", h.version, len(h.tiles))]
    out += [_line(t) for t in h.tiles]
    out.append(struct.pack("<iiiii", h.chunk_w, h.chunk_h, h.min_level, h.max_level, len(h.rooms)))
    for room in h.rooms:
        out.append(_line(room.name))
        out.append(struct.pack("<ii", room.level, len(room.rects)))
        out += [struct.pack("<iiii", *rr) for rr in room.rects]
        out.append(struct.pack("<i", len(room.objects)))
        out += [struct.pack("<iii", *o) for o in room.objects]
    out.append(struct.pack("<i", len(h.buildings)))
    for b in h.buildings:
        out.append(struct.pack("<i%di" % len(b), len(b), *b))
    out.append(bytes(h.zombies))
    return b"".join(out)


def read_pack(data, min_level, max_level):
    """-> {(cx, cy): {(x, y, z): (room index, [tile index])}} with x, y inside the chunk."""
    r = _Reader(data)
    r.magic(b"LOTP")
    if r.i32() != VERSION:
        raise ValueError("lotpack: unknown version")
    r.i32()                       # chunk count; some vanilla files write 8 here, the table is always 1024
    offsets = [r.i64() for _ in range(CHUNKS * CHUNKS)]
    chunks = {}
    for m, off in enumerate(offsets):
        r.p = off
        squares = {}
        skip = 0
        for z in range(min_level, max_level + 1):
            for x in range(CHUNK):
                for y in range(CHUNK):
                    if skip > 0:
                        skip -= 1
                        continue
                    count = r.i32()
                    if count == -1:
                        skip = r.i32() - 1
                        continue
                    room = r.i32()
                    squares[x, y, z] = (room, [r.i32() for _ in range(count - 1)])
        chunks[m // CHUNKS, m % CHUNKS] = squares
    return chunks


def write_pack(chunks, min_level, max_level):
    """`chunks` as read_pack returns; missing chunks are empty."""
    n = CHUNKS * CHUNKS
    head = b"LOTP" + struct.pack("<ii", VERSION, n)
    body = []
    pos = len(head) + 8 * n
    offsets = []
    for cx in range(CHUNKS):
        for cy in range(CHUNKS):
            offsets.append(pos)
            squares = chunks.get((cx, cy), {})
            parts = []
            empty = 0
            for z in range(min_level, max_level + 1):
                for x in range(CHUNK):
                    for y in range(CHUNK):
                        sq = squares.get((x, y, z))
                        if not sq or not sq[1]:
                            empty += 1
                            continue
                        if empty:
                            parts.append(struct.pack("<ii", -1, empty))
                            empty = 0
                        room, tiles = sq
                        parts.append(struct.pack("<ii%di" % len(tiles), len(tiles) + 1, room, *tiles))
            if empty:
                parts.append(struct.pack("<ii", -1, empty))
            blob = b"".join(parts)
            body.append(blob)
            pos += len(blob)
    return head + struct.pack("<%dq" % n, *offsets) + b"".join(body)


def read_chunkdata(data):
    """-> {(cx, cy): bytes of 64 bits (x + 8y)}"""
    r = _Reader(data, ">")
    if r.i16() != VERSION:
        raise ValueError("chunkdata: unknown version")
    out = {}
    uniform = {v: k for k, v in _UNIFORM.items()}
    for cy in range(CHUNKS):
        for cx in range(CHUNKS):
            t = r.u8()
            if t == REGULAR_CHUNK:
                out[cx, cy] = bytes(data[r.p:r.p + 64])
                r.p += 64
            else:
                out[cx, cy] = bytes([uniform[t]]) * 64
    return out


def write_chunkdata(bits):
    """`bits` as read_chunkdata returns."""
    out = [struct.pack(">h", VERSION)]
    for cy in range(CHUNKS):
        for cx in range(CHUNKS):
            b = bits.get((cx, cy), bytes(64))
            first = b[0]
            if first in _UNIFORM and b.count(first) == 64:
                out.append(bytes([_UNIFORM[first]]))
            else:
                out.append(bytes([REGULAR_CHUNK]) + bytes(b))
    return b"".join(out)
