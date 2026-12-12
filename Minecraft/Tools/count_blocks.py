"""Counts blocks in the fully generated chunks of a Minecraft 1.18+ world dimension.

Usage: python3 count_blocks.py <dimension folder with region/> <block id>...
- Reads every region/*.mca file; chunks still being generated are skipped.
- Prints the number of chunks read, then each block id with its count.
"""
import gzip, pathlib, struct, sys, zlib


def read_nbt(data):
    """Parses uncompressed NBT bytes into Python values (compounds become dicts)."""
    pos = 0

    def take(n):
        nonlocal pos
        pos += n
        return data[pos - n:pos]

    def payload(tag):
        if tag == 1: return struct.unpack('>b', take(1))[0]
        if tag == 2: return struct.unpack('>h', take(2))[0]
        if tag == 3: return struct.unpack('>i', take(4))[0]
        if tag == 4: return struct.unpack('>q', take(8))[0]
        if tag == 5: return struct.unpack('>f', take(4))[0]
        if tag == 6: return struct.unpack('>d', take(8))[0]
        if tag == 7: return take(struct.unpack('>i', take(4))[0])
        if tag == 8: return take(struct.unpack('>H', take(2))[0]).decode('utf-8', 'replace')
        if tag == 9:
            item, n = struct.unpack('>bi', take(5))
            return [payload(item) for _ in range(n)]
        if tag == 10:
            out = {}
            while (inner := take(1)[0]) != 0:
                name = take(struct.unpack('>H', take(2))[0]).decode('utf-8', 'replace')
                out[name] = payload(inner)
            return out
        if tag == 11: n = struct.unpack('>i', take(4))[0]; return struct.unpack(f'>{n}i', take(4 * n))
        if tag == 12: n = struct.unpack('>i', take(4))[0]; return struct.unpack(f'>{n}q', take(8 * n))
        raise ValueError(f'unknown NBT tag {tag}')

    tag = take(1)[0]
    take(struct.unpack('>H', take(2))[0])
    return payload(tag)


def chunks(region_file):
    """Yields the NBT of each chunk stored in one region file."""
    raw = region_file.read_bytes()
    for i in range(1024):
        offset = int.from_bytes(raw[4 * i:4 * i + 3], 'big') * 4096
        if offset == 0:
            continue
        length, kind = struct.unpack('>ib', raw[offset:offset + 5])
        body = raw[offset + 5:offset + 4 + length]
        yield read_nbt(gzip.decompress(body) if kind == 1 else zlib.decompress(body) if kind == 2 else body)


def count_section(section, wanted, counts):
    """Adds the wanted blocks of one 16x16x16 section to counts."""
    states = section.get('block_states', {})
    palette = [entry['Name'] for entry in states.get('palette', [])]
    if not palette or not wanted.intersection(palette):
        return
    if 'data' not in states:
        counts[palette[0]] += 4096
        return

    # Unpack the indices: at least 4 bits each, never split across two longs
    bits = max(4, (len(palette) - 1).bit_length())
    per_long, mask = 64 // bits, (1 << bits) - 1
    for i in range(4096):
        value = states['data'][i // per_long] & 0xFFFFFFFFFFFFFFFF
        name = palette[(value >> (i % per_long) * bits) & mask]
        if name in wanted:
            counts[name] += 1


def main():
    dimension, wanted = pathlib.Path(sys.argv[1]), set(sys.argv[2:])
    counts, read = dict.fromkeys(wanted, 0), 0
    for region_file in sorted((dimension / 'region').glob('*.mca')):
        for chunk in chunks(region_file):
            if chunk.get('Status') != 'minecraft:full':
                continue
            read += 1
            for section in chunk.get('sections', []):
                count_section(section, wanted, counts)
    print(f'{read} full chunks')
    for name in sorted(counts):
        print(f'{name} {counts[name]}')


if __name__ == '__main__':
    main()
