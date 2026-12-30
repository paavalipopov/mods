"""Reuse intact development tiles only when inputs and outputs still match."""
import hashlib
import json
import sys
from pathlib import Path

import numpy
import PIL
import paths


def fingerprint(files):
    h = hashlib.sha256()
    for p in sorted(files):
        h.update(p.name.encode("utf8") + b"\0")
        h.update(hashlib.sha256(p.read_bytes()).digest())
    return h.hexdigest()


def inputs():
    media = Path(paths.media())
    files = [*Path(paths.HERE).glob("*.py"), *map(Path, paths.texture_packs()),
             *media.glob("tile_definitions/*.tiles*"), *media.glob("depthmaps/*.png")]
    return [sys.version, PIL.__version__, numpy.__version__, fingerprint(files)]


def outputs(tiles):
    media, common = Path(tiles.MEDIA), Path(tiles.COMMON)
    return fingerprint([media / "ProjectKhrusch.tiles", media / "texturepacks/ProjectKhrusch.pack",
                        common / "tileGeometry.txt", *(common / "depthmaps").glob("*.png")])


def build(tiles):
    stamp = Path(paths.CACHE) / "development-tiles.json"
    key = inputs()
    try:
        if json.loads(stamp.read_text()) == [key, outputs(tiles)]:
            print("Reusing verified tile files")
            return
    except (OSError, ValueError):
        pass
    tiles.build(preview=False)
    stamp.write_text(json.dumps([key, outputs(tiles)]))
