"""Regression checks for the power plant and its neighboring wings."""
import unittest

import khrusch_block as block


class PlantPlan(unittest.TestCase):
    def test_lab_spawn(self):
        plan = block.standard(7)
        self.assertEqual(plan.starts()["Power plant"], [(224, 432, 1)])
        self.assertEqual(plan.plants, [(2, 5)])

    def test_small_fixture_has_no_plant(self):
        plan = block.standard(3)
        self.assertNotIn("Power plant", plan.starts())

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
