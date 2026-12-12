"""Writes the empty structure the GameTests build in: python3 make_template.py <out.nbt> <x> <y> <z>"""
import gzip
import struct
import sys

DATA_VERSION = 3955  # Minecraft 1.21.1


def name(text):
    data = text.encode("utf-8")
    return struct.pack(">H", len(data)) + data


def tag_int(key, value):
    return b"\x03" + name(key) + struct.pack(">i", value)


def tag_int_list(key, values):
    return b"\x09" + name(key) + b"\x03" + struct.pack(">i", len(values)) + b"".join(struct.pack(">i", v) for v in values)


def tag_compound_list(key, compounds):
    body = b"".join(c + b"\x00" for c in compounds)
    return b"\x09" + name(key) + b"\x0a" + struct.pack(">i", len(compounds)) + body


def tag_string(key, value):
    return b"\x08" + name(key) + name(value)


out, size = sys.argv[1], [int(v) for v in sys.argv[2:5]]
root = (b"\x0a" + name("")
        + tag_int("DataVersion", DATA_VERSION)
        + tag_int_list("size", size)
        + tag_compound_list("palette", [tag_string("Name", "minecraft:air")])
        + tag_compound_list("blocks", [])
        + tag_compound_list("entities", [])
        + b"\x00")
with gzip.open(out, "wb") as f:
    f.write(root)
