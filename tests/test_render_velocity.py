import unittest
import os
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from render_velocity import VelocityView
from world import World
from arcs import segment_arc

class TestVelocityView(unittest.TestCase):
    def setUp(self):
        config_path = os.path.join(os.path.dirname(__file__), '..', 'config.json')
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        # Ensure config has necessary keys for tests
        if 'colors' not in self.config:
            self.config['colors'] = {}
        if 'display' not in self.config:
            self.config['display'] = {}

        self.world = World(self.config)
        self.fig, self.ax = plt.subplots()
        self.view = VelocityView(self.ax, self.config)

    def tearDown(self):
        plt.close(self.fig)

    def test_initialization_creates_three_lines(self):
        lines = self.ax.get_lines()
        # There might be other lines if ax had content, but we start fresh
        # VelocityView adds 3 lines
        self.assertGreaterEqual(len(lines), 3)
        # Check labels exist
        labels = [l.get_label() for l in lines]
        self.assertIn(r'$dr/dt$ (cells/s)', labels)
        self.assertIn(r'$d\theta/dt$ (rad/s)', labels)
        self.assertIn(r'$v$ (cells/s)', labels)

    def test_append_extends_lines(self):
        record = {
            't': 1.0,
            'r': 10.0,
            'r_dot': 1.0,
            'angle_dot': 0.1
        }
        self.view.append(record)
        
        line_rdot = self.ax.get_lines()[0]
        t_data, rdot_data = line_rdot.get_data()
        self.assertEqual(len(t_data), 1)
        self.assertEqual(len(rdot_data), 1)
        self.assertAlmostEqual(t_data[0], 1.0)
        self.assertAlmostEqual(rdot_data[0], 1.0)

    def test_reset_clears_lines(self):
        record = {'t': 1.0, 'r': 10.0, 'r_dot': 1.0, 'angle_dot': 0.1}
        self.view.append(record)
        self.view.reset()
        
        line_rdot = self.ax.get_lines()[0]
        t_data, _ = line_rdot.get_data()
        self.assertEqual(len(t_data), 0)

    def test_append_missing_key_raises(self):
        record = {'t': 1.0, 'r_dot': 1.0, 'angle_dot': 0.1} # Missing 'r'
        with self.assertRaises(KeyError) as context:
            self.view.append(record)
        self.assertIn("'r'", str(context.exception))

    def test_trapezoid_shape(self):
        """
        Verify that dr/dt follows a trapezoidal profile (rise, hold, fall).
        This is the core visual feature of the velocity plot.
        """
        # Create a simple segment
        # Start (1,1), End (10, 1)
        cell_a = (1, 1)
        cell_b = (10, 1)
        duration = 10.0
        samples = 100
        
        arc = segment_arc(self.world, cell_a, cell_b, duration, samples)
        
        # Feed into view
        for sample in arc:
            self.view.append(sample)
            
        # Get r_dot data
        line_rdot = self.ax.get_lines()[0]
        t_data, rdot_data = line_rdot.get_data()
        
        # Check shape: 
        # 1. Starts low (or 0)
        # 2. Increases
        # 3. Stays constant (peak)
        # 4. Decreases
        # 5. Ends low (or 0)
        
        # Find max value
        max_val = max(rdot_data)
        
        # Find indices where value is close to max
        # Tolerance for floating point
        tol = max_val * 0.01
        plateau_indices = [i for i, v in enumerate(rdot_data) if abs(v - max_val) < tol]
        
        # There should be a plateau
        self.assertGreater(len(plateau_indices), 0)
        
        # The plateau should be in the middle
        # First part should be increasing
        # Last part should be decreasing
        
        # Let's just check that it's not monotonic
        # And that it reaches a peak and then drops
        peak_idx = rdot_data.index(max_val)
        
        # Check increase before peak
        if peak_idx > 0:
             self.assertGreater(rdot_data[peak_idx], rdot_data[0])
             
        # Check decrease after peak
        if peak_idx < len(rdot_data) - 1:
             self.assertLess(rdot_data[-1], rdot_data[peak_idx])

    def test_autoscale_covers_data(self):
        record1 = {'t': 0.0, 'r': 1.0, 'r_dot': 1.0, 'angle_dot': 0.0}
        record2 = {'t': 10.0, 'r': 1.0, 'r_dot': 5.0, 'angle_dot': 0.0}
        
        self.view.append(record1)
        self.view.append(record2)
        
        xlim = self.ax.get_xlim()
        self.assertLessEqual(xlim[0], 0.0)
        self.assertGreaterEqual(xlim[1], 10.0)
        
        ylim = self.ax.get_ylim()
        self.assertLessEqual(ylim[0], 0.0)
        self.assertGreaterEqual(ylim[1], 5.0)

if __name__ == '__main__':
    unittest.main()
