"""Regression checks for the power plant and its neighboring wings."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import khrusch_block as block
import build_map


class PlantPlan(unittest.TestCase):
    def test_light_origins(self):
        with TemporaryDirectory() as tmp:
            shared = Path(tmp)
            with patch.object(build_map, "TRANSLATIONS", str(shared / "Translate/EN")):
                for courts in (7, 33, 3):
                    plan = block.standard(courts)
                    build_map.write_layout(plan)
                    layout = (shared / "ProjectKhrusch_Layout.lua").read_text().splitlines()
                    self.assertEqual(layout[-2], "ProjectKhruschOrigin = %d" % plan.origin[0])
                    self.assertIn("last = %d," % (plan.crossing_at(courts, courts)[0] + 14), layout[-1])
                    self.assertIn("floors = 6, step = 64, width = 15", layout[-1])
                    lines = layout[2:-3]
                    starts = plan.starts().get("Power plant", [])
                    self.assertEqual(lines, ["    {%d, %d}," % (x-32, y-48) for x,y,z in starts])
                    for x,y,z in starts:
                        for anchor, lamp in ((y-19, y-20), (y-25, y-28)):
                            self.assertEqual(anchor // 8, lamp // 8)

    def test_lab_spawn(self):
        plan = block.standard(7)
        self.assertEqual(plan.starts()["Power plant"], [(224, 432, 1)])
        self.assertEqual(plan.plants, [(2, 5)])

    def test_small_fixture_has_no_plant(self):
        plan = block.standard(3)
        self.assertNotIn("Power plant", plan.starts())

    def test_one_cell_plant(self):
        plan = block.standard(3, factory=False)
        self.assertEqual(plan.cells(), [(0, 0)])
        self.assertEqual(plan.starts()["Power plant"], [(56, 200, 1)])
        self.assertFalse(plan.parting())

    def test_large_block(self):
        plan = block.standard(33)
        self.assertEqual(len(plan.plants), 4)
        self.assertEqual(len(plan.starts()["Power plant"]), 4)
        self.assertFalse(plan.parting())
        sites = set(plan.factories)
        for i, j in plan.plants:
            for x, y in sites:
                self.assertGreater(max(abs(x - i), abs(y - j)), 1)
            sites.add((i, j))
            for wing in block.court_wings(i, j):
                for level in range(plan.floors):
                    name, floor = plan.places[wing, level]
                    self.assertTrue(name.startswith("plant "))
                    self.assertEqual(floor, level)


if __name__ == "__main__":
    unittest.main()
