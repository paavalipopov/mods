"""Reports how long players have been near each chunk of a Minecraft 1.18+ dimension, to find chunks worth resetting.

Usage: python3 inhabited_report.py <dimension folder with region/> [map.png]
- Reads each chunk's InhabitedTime (ticks with a player within about 128 blocks) from region/*.mca; changes nothing.
- Prints how many fully generated chunks stay below 30 seconds, 1, 5 and 15 minutes of that time.
- With a PNG path it also draws one pixel per chunk, north up: grey = no time at all, yellow to red = more time,
  black = 15 minutes or more, white = not generated. A blue pixel marks chunk 0, 0.
"""
import gzip, pathlib, struct, sys, zlib

THRESHOLDS = [('30 seconds', 600), ('1 minute', 1_200), ('5 minutes', 6_000), ('15 minutes', 18_000)]
# No time, then below each threshold, then above the last one
COLORS = [(190, 190, 190), (255, 236, 140), (255, 196, 60), (255, 128, 0), (215, 40, 0), (25, 25, 25)]


def tagged_value(data, tag, name, fmt):
    """The value of the first named tag of that type; chunk-level names like these don't occur deeper in the NBT."""
    key = bytes([tag]) + struct.pack('>H', len(name)) + name
    i = data.find(key)
    if i < 0:
        return None
    start = i + len(key)
    if fmt == 'string':
        length = struct.unpack('>H', data[start:start + 2])[0]
        return data[start + 2:start + 2 + length].decode('utf-8', 'replace')
    return struct.unpack(fmt, data[start:start + struct.calcsize(fmt)])[0]


def read_region(region_file):
    """Yields (chunk x, chunk z, status, inhabited ticks) for the chunks stored in one region file."""
    _, region_x, region_z, _ = region_file.name.split('.')
    raw = region_file.read_bytes()
    for i in range(1024):
        offset = int.from_bytes(raw[4 * i:4 * i + 3], 'big') * 4096
        if offset == 0 or offset + 5 > len(raw):
            continue
        length, kind = struct.unpack('>ib', raw[offset:offset + 5])
        if kind not in (1, 2, 3):
            # Oversized chunks live in separate .mcc files; skip them
            continue
        body = raw[offset + 5:offset + 4 + length]
        data = gzip.decompress(body) if kind == 1 else zlib.decompress(body) if kind == 2 else body
        x, z = int(region_x) * 32 + i % 32, int(region_z) * 32 + i // 32
        yield x, z, tagged_value(data, 8, b'Status', 'string'), tagged_value(data, 4, b'InhabitedTime', '>q') or 0


def bucket(ticks):
    if ticks <= 0:
        return 0
    for index, (_, limit) in enumerate(THRESHOLDS):
        if ticks < limit:
            return index + 1
    return len(THRESHOLDS) + 1


def write_png(path, chunks):
    xs, zs = [c[0] for c in chunks], [c[1] for c in chunks]
    min_x, min_z = min(xs), min(zs)
    width, height = max(xs) - min_x + 1, max(zs) - min_z + 1
    rows = [bytearray(b'\xff' * (3 * width)) for _ in range(height)]
    for x, z, ticks in chunks:
        r, g, b = COLORS[bucket(ticks)]
        rows[z - min_z][3 * (x - min_x):3 * (x - min_x) + 3] = bytes((r, g, b))
    if min_x <= 0 < min_x + width and min_z <= 0 < min_z + height:
        rows[-min_z][3 * -min_x:3 * -min_x + 3] = bytes((0, 90, 255))

    def block(kind, payload):
        return struct.pack('>I', len(payload)) + kind + payload + struct.pack('>I', zlib.crc32(kind + payload))

    raw = b''.join(b'\x00' + bytes(row) for row in rows)
    png = (b'\x89PNG\r\n\x1a\n' + block(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
           + block(b'IDAT', zlib.compress(raw, 6)) + block(b'IEND', b''))
    pathlib.Path(path).write_bytes(png)
    return min_x, min_z, width, height


def main():
    dimension = pathlib.Path(sys.argv[1])
    chunks, partial = [], 0
    for region_file in sorted((dimension / 'region').glob('r.*.*.mca')):
        for x, z, status, ticks in read_region(region_file):
            if status != 'minecraft:full':
                partial += 1
                continue
            chunks.append((x, z, ticks))

    total = len(chunks)
    print(f'{total} fully generated chunks ({partial} more only partly generated)')
    if not total:
        return
    untouched = sum(1 for c in chunks if c[2] <= 0)
    print(f'no time at all: {untouched} ({100 * untouched / total:.1f}%)')
    for label, limit in THRESHOLDS:
        below = sum(1 for c in chunks if c[2] < limit)
        print(f'under {label}: {below} ({100 * below / total:.1f}%)')

    if len(sys.argv) > 2:
        min_x, min_z, width, height = write_png(sys.argv[2], chunks)
        print(f'map: {width} x {height} chunks, top left chunk {min_x}, {min_z} '
              f'(blocks {min_x * 16}, {min_z * 16}), one pixel per chunk')


if __name__ == '__main__':
    main()
