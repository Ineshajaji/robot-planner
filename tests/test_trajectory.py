import unittest
import os
import json
import math
import sys

# Add parent directory to path to import world.py
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from world import World
from trajectory import TrapezoidProfile, allocate_times


class TestTrapezoidProfile(unittest.TestCase):
    def setUp(self):
        config_path = os.path.join(os.path.dirname(__file__), '..', 'config.json')
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        self.world = World(self.config)
        self.accel_fraction = self.config['time']['accel_fraction']

    def test_endpoint_conditions(self):
        start = 0.0
        end = 10.0
        duration = 5.0
        profile = TrapezoidProfile(start, end, duration, self.accel_fraction)

        self.assertEqual(profile.value(0), start)
        self.assertEqual(profile.value(duration), end)
        self.assertEqual(profile.velocity(0), 0.0)
        self.assertEqual(profile.velocity(duration), 0.0)

    def test_integral_equals_delta(self):
        start = 0.0
        end = 10.0
        duration = 5.0
        profile = TrapezoidProfile(start, end, duration, self.accel_fraction)

        # Numerical integration
        steps = 1000
        dt = duration / steps
        integral = 0.0
        for i in range(steps):
            t = i * dt
            integral += profile.velocity(t) * dt

        self.assertAlmostEqual(integral, end - start, places=5)

    def test_triangular_profile(self):
        start = 0.0
        end = 10.0
        duration = 5.0
        profile = TrapezoidProfile(start, end, duration, 0.5)

        # At t = duration/2, velocity should be max
        t_mid = duration / 2
        v_mid = profile.velocity(t_mid)

        # For triangular, v_cruise is not used in same way, but effectively peak velocity
        # Area = 0.5 * base * height = 0.5 * duration * v_peak
        # 10 = 0.5 * 5 * v_peak => v_peak = 4
        self.assertAlmostEqual(v_mid, 4.0, places=5)

    def test_equal_start_end(self):
        start = 5.0
        end = 5.0
        duration = 5.0
        profile = TrapezoidProfile(start, end, duration, self.accel_fraction)

        self.assertEqual(profile.value(0), 5.0)
        self.assertEqual(profile.value(2.5), 5.0)
        self.assertEqual(profile.value(5.0), 5.0)
        self.assertEqual(profile.velocity(2.5), 0.0)

    def test_zero_duration_raises(self):
        with self.assertRaises(ValueError):
            TrapezoidProfile(0, 1, 0, self.accel_fraction)

    def test_negative_duration_raises(self):
        with self.assertRaises(ValueError):
            TrapezoidProfile(0, 1, -1, self.accel_fraction)


class TestAllocateTimes(unittest.TestCase):
    def setUp(self):
        config_path = os.path.join(os.path.dirname(__file__), '..', 'config.json')
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        self.world = World(self.config)

    def test_allocation_sums_to_total(self):
        waypoints = [(1, 1), (10, 1), (10, 10)]
        total_time = 10.0
        durations = allocate_times(waypoints, total_time, self.world)

        self.assertEqual(len(durations), 2)
        self.assertAlmostEqual(sum(durations), total_time, places=5)

    def test_allocation_proportional_to_length(self):
        # Segment 1: (1,1) to (10,1) -> length 9
        # Segment 2: (10,1) to (10,10) -> length 9
        # Should be 5.0 and 5.0
        waypoints = [(1, 1), (10, 1), (10, 10)]
        total_time = 10.0
        durations = allocate_times(waypoints, total_time, self.world)

        self.assertAlmostEqual(durations[0], 5.0, places=5)
        self.assertAlmostEqual(durations[1], 5.0, places=5)

    def test_allocation_unequal_lengths(self):
        # Segment 1: (1,1) to (2,1) -> length 1
        # Segment 2: (2,1) to (2,11) -> length 10
        # Total length 11.
        # d1 = 10 * (1/11) = 0.909...
        # d2 = 10 - d1 = 9.090...
        waypoints = [(1, 1), (2, 1), (2, 11)]
        total_time = 10.0
        durations = allocate_times(waypoints, total_time, self.world)

        expected_d1 = 10.0 * (1.0 / 11.0)
        self.assertAlmostEqual(durations[0], expected_d1, places=5)
        self.assertAlmostEqual(durations[1], 10.0 - expected_d1, places=5)

    def test_fewer_than_two_waypoints_raises(self):
        with self.assertRaises(ValueError):
            allocate_times([(1, 1)], 10.0, self.world)


if __name__ == '__main__':
    unittest.main()
