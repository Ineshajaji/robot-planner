import unittest
import os
import json
import math
from arcs import segment_arc, cartesian_speed, verify_arc, build_trajectory
from world import World
from trajectory import allocate_times

class TestArcs(unittest.TestCase):
    def setUp(self):
        config_path = os.path.join(os.path.dirname(__file__), '..', 'config.json')
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        self.world = World(self.config)

    def test_segment_arc_endpoints(self):
        cell_a = (1, 1)
        cell_b = (10, 10)
        duration = 10.0
        samples = 100
        arc = segment_arc(self.world, cell_a, cell_b, duration, samples)
        
        x_a, y_a = self.world.cell_to_xy(*cell_a)
        x_b, y_b = self.world.cell_to_xy(*cell_b)
        
        # First sample should be close to start
        self.assertAlmostEqual(arc[0]['x'], x_a, places=5)
        self.assertAlmostEqual(arc[0]['y'], y_a, places=5)
        
        # Last sample should be close to end
        self.assertAlmostEqual(arc[-1]['x'], x_b, places=5)
        self.assertAlmostEqual(arc[-1]['y'], y_b, places=5)

    def test_segment_arc_zero_samples_raises(self):
        with self.assertRaises(ValueError):
            segment_arc(self.world, (1, 1), (10, 10), 10.0, 0)

    def test_cartesian_speed_zero_at_ends(self):
        cell_a = (1, 1)
        cell_b = (10, 10)
        duration = 10.0
        samples = 100
        arc = segment_arc(self.world, cell_a, cell_b, duration, samples)
        
        speed_start = cartesian_speed(arc[0])
        speed_end = cartesian_speed(arc[-1])
        
        self.assertAlmostEqual(speed_start, 0.0, places=5)
        self.assertAlmostEqual(speed_end, 0.0, places=5)

    def test_trajectory_t_increasing(self):
        waypoints = [(1, 1), (10, 10), (20, 20)]
        total_time = 30.0
        trajectory, _ = build_trajectory(self.world, waypoints, total_time)
        
        for i in range(1, len(trajectory)):
            self.assertGreater(trajectory[i]['t'], trajectory[i-1]['t'])

    def test_trajectory_collision_bulge(self):
        """
        Purpose: Verify that an arc which bulges into the obstacle is detected,
        even if the straight line segment between the endpoints is clear.
        Details: Uses cells (43, 11) and (11, 43). Their centers are at similar
        distance from the polar origin, creating an arc that passes near the
        center where the obstacle is. The straight line between them does not
        intersect the obstacle, but the arc does.
        """
        from planner import line_of_sight
        
        cell_a = (43, 11)
        cell_b = (11, 43)
        
        # 1. The straight line of sight should be clear
        self.assertTrue(line_of_sight(self.world, cell_a, cell_b))
        
        # 2. But the arc should collide
        duration = 10.0
        samples = 100
        arc = segment_arc(self.world, cell_a, cell_b, duration, samples)
        colliding = verify_arc(self.world, arc)
        self.assertGreater(len(colliding), 0)

    def test_trajectory_clear_arc(self):
        """
        Purpose: Verify that a short arc far from the obstacle is clear.
        Details: Uses cells (5, 5) to (10, 5).
        """
        waypoints = [(5, 5), (10, 5)]
        total_time = 10.0
        trajectory, colliding = build_trajectory(self.world, waypoints, total_time)
        self.assertEqual(len(colliding), 0)

    def test_zero_total_length_raises(self):
        """
        Purpose: Test that allocate_times raises ValueError for zero total time.
        """
        waypoints = [(1, 1), (10, 10)]
        with self.assertRaises(ValueError):
            allocate_times(waypoints, 0.0, self.world)

if __name__ == '__main__':
    unittest.main()
