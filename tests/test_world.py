import json
import os
import unittest
from unittest.mock import patch

import world


class TestWorld(unittest.TestCase):
    def setUp(self):
        # Load the actual config.json
        config_path = os.path.join(os.path.dirname(__file__), '..', 'config.json')
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        self.world = world.World(self.config)

    def test_obstacle_occupancy(self):
        # The obstacle is 3x3 in the center of a 64x64 grid.
        # Center cell is (31.5, 31.5). The 3x3 block covers cols 31-33, rows 31-33.
        # Let's verify specific cells.
        # Center of grid is between 31 and 32.
        # Obstacle center cols = 3. So it spans 1.5 cells around center?
        # Spec says: "obstacle.center_cols": 3.
        # In plan1 step 2: "obstacle's cell extent computed from the grid centre — not written as literal cell indices, because the obstacle is defined as 'the centre 3 x 3'."
        
        # If grid is 64x64, center is 32.
        # A 3x3 obstacle centered at 32 would cover 31, 32, 33.
        
        # Let's check (32, 32)
        self.assertTrue(self.world.is_obstacle(32, 32))
        # Check corners of the obstacle
        self.assertTrue(self.world.is_obstacle(31, 31))
        self.assertTrue(self.world.is_obstacle(33, 33))
        
        # Check just outside
        self.assertFalse(self.world.is_obstacle(30, 32))
        self.assertFalse(self.world.is_obstacle(34, 32))
        
        # Check map corners (should not be obstacle)
        self.assertFalse(self.world.is_obstacle(0, 0))
        self.assertFalse(self.world.is_obstacle(63, 63))

    def test_out_of_range_raises_index_error(self):
        with self.assertRaises(IndexError) as context:
            self.world.is_obstacle(64, 0)
        self.assertIn("64", str(context.exception))
        
        with self.assertRaises(IndexError) as context:
            self.world.is_obstacle(0, -1)
        self.assertIn("-1", str(context.exception))

    def test_cell_to_xy_and_round_trip(self):
        # Cell (1, 1) center.
        # cell_size is 1.0.
        # x = 1 + 0.5 = 1.5
        # y = 1 + 0.5 = 1.5
        x, y = self.world.cell_to_xy(1, 1)
        self.assertAlmostEqual(x, 1.5)
        self.assertAlmostEqual(y, 1.5)
        
        col, row = self.world.xy_to_cell(1.5, 1.5)
        self.assertEqual(col, 1)
        self.assertEqual(row, 1)

    def test_xy_to_polar_and_round_trip(self):
        # Origin is (0,0) which is the bottom-left corner of the grid.
        # Cell (1,1) center is (1.5, 1.5).
        x, y = self.world.cell_to_xy(1, 1)
        r, angle = self.world.xy_to_polar(x, y)
        
        # r = sqrt(1.5^2 + 1.5^2) = sqrt(4.5)
        import math
        expected_r = math.sqrt(1.5**2 + 1.5**2)
        self.assertAlmostEqual(r, expected_r)
        
        # angle = atan2(1.5, 1.5) = pi/4
        expected_angle = math.pi / 4
        self.assertAlmostEqual(angle, expected_angle)
        
        # Round trip
        x2, y2 = self.world.polar_to_xy(r, angle)
        self.assertAlmostEqual(x2, x)
        self.assertAlmostEqual(y2, y)

    def test_start_cell_polar(self):
        # Start cell is (1,1).
        x, y = self.world.cell_to_xy(1, 1)
        r, angle = self.world.xy_to_polar(x, y)
        
        # r should be small positive
        self.assertGreater(r, 0)
        self.assertLess(r, 5) # Just a sanity check
        
        # angle should be near 45 degrees (pi/4)
        import math
        self.assertAlmostEqual(angle, math.pi / 4, delta=0.01)

    def test_missing_config_key_raises(self):
        # Create a config missing 'grid'
        bad_config = {"start": {"cell": [1, 1]}}
        with self.assertRaises(KeyError) as context:
            world.World(bad_config)
        self.assertIn("grid", str(context.exception))
        
        # Create a config missing obstacle bounds
        bad_config_obs = {
            "grid": {"cols": 64, "rows": 64, "cell_size": 1.0},
            "obstacle": {"center_cols": 3, "center_rows": 3}
        }
        with self.assertRaises(KeyError) as context:
            world.World(bad_config_obs)
        self.assertIn("obstacle.min_col", str(context.exception))

if __name__ == '__main__':
    unittest.main()
