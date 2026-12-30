import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import tile_cache


class TileCache(unittest.TestCase):
    def test_hit_invalidations_and_missing_files(self):
        with tempfile.TemporaryDirectory() as d, patch.object(tile_cache.paths, "CACHE", d), \
                patch.object(tile_cache, "inputs", return_value=["v1"]) as inputs:
            root = Path(d)
            files = [root / name for name in ("ProjectKhrusch.tiles", "tileGeometry.txt",
                     "texturepacks/ProjectKhrusch.pack", "depthmaps/test.png")]
            calls = []

            def build(preview):
                calls.append(preview)
                for f in files:
                    f.parent.mkdir(exist_ok=True)
                    f.write_bytes(b"ok")

            tiles = SimpleNamespace(MEDIA=d, COMMON=d, build=build)
            tile_cache.build(tiles)
            tile_cache.build(tiles)
            self.assertEqual(calls, [False])
            files[2].write_bytes(b"changed")
            tile_cache.build(tiles)
            files[3].unlink()
            tile_cache.build(tiles)
            inputs.return_value = ["v2"]
            tile_cache.build(tiles)
            self.assertEqual(calls, [False] * 4)


if __name__ == "__main__":
    unittest.main()
