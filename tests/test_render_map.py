import unittest
import os
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from render_map import MapView
from world import World

class TestMapView(unittest.TestCase):
    def setUp(self):
        config_path = os.path.join(os.path.dirname(__file__), '..', 'config.json')
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        self.world = World(self.config)
        self.fig, self.ax = plt.subplots()
        self.view = MapView(self.ax, self.world, self.config)

    def tearDown(self):
        plt.close(self.fig)

    def test_obstacle_patch(self):
        # Find the rectangle patch
        rects = [p for p in self.ax.patches if isinstance(p, plt.Rectangle)]
        self.assertTrue(len(rects) >= 1)
        # Check one of them corresponds to the obstacle
        # The obstacle is black
        obs_rect = [r for r in rects if r.get_facecolor()[0] == 0.0][0]
        
        # Verify position and size roughly match config
        c_col, c_row = self.config['obstacle']['center']
        size = self.config['obstacle']['size']
        cell_size = self.config['grid']['cell_size']
        
        cx = (c_col + 0.5) * cell_size
        cy = (c_row + 0.5) * cell_size
        half_w = (size / 2.0) * cell_size
        
        self.assertAlmostEqual(obs_rect.get_x(), cx - half_w)
        self.assertAlmostEqual(obs_rect.get_y(), cy - half_w)
        self.assertAlmostEqual(obs_rect.get_width(), 2 * half_w)
        self.assertAlmostEqual(obs_rect.get_height(), 2 * half_w)

    def test_draw_path_replaces(self):
        cells = [(1, 1), (2, 2), (3, 3)]
        self.view.draw_path(cells)
        xs, ys = self.view.path_line.get_data()
        self.assertEqual(len(xs), 3)
        
        # Draw again with different path
        cells2 = [(1, 1), (10, 10)]
        self.view.draw_path(cells2)
        xs2, ys2 = self.view.path_line.get_data()
        self.assertEqual(len(xs2), 2)
        
        # Ensure we didn't accumulate
        self.assertNotEqual(len(xs), len(xs2))

    def test_draw_path_invalid(self):
        with self.assertRaises(ValueError):
            self.view.draw_path([(1, 1)])

    def test_trail_append_reset(self):
        self.view.append_trail(1, 1)
        xs, ys = self.view.trail_line.get_data()
        self.assertEqual(len(xs), 1)
        
        self.view.append_trail(2, 2)
        xs, ys = self.view.trail_line.get_data()
        self.assertEqual(len(xs), 2)
        
        self.view.reset_trail()
        xs, ys = self.view.trail_line.get_data()
        self.assertEqual(len(xs), 0)

    def test_robot_triangle_vertices(self):
        # Check that robot color is from config (no fallback)
        expected_color = mcolors.to_rgba(self.config['colors']['robot'])
        self.assertEqual(self.view.robot_triangle.get_facecolor(), expected_color)
        
        self.view.set_robot(1.0, 1.0, 0.0)
        verts = self.view.robot_triangle.get_xy()
        self.assertEqual(len(verts), 3)
        
        # Check rotation
        self.view.set_robot(1.0, 1.0, 1.57) # 90 degrees
        verts_rot = self.view.robot_triangle.get_xy()
        # The triangle should have rotated
        # Simple check: vertices should be different
        self.assertFalse((verts == verts_rot).all())

    def test_readout_text(self):
        # Mock robot position for readout placement
        self.view._robot_pos = (1.0, 1.0)
        self.view.set_readout(5.0, 0.5)
        text = self.view.readout_text.get_text()
        self.assertIn("5.00", text)
        self.assertIn("28.6", text) # 0.5 rad is approx 28.6 deg

    def test_resize_after_path(self):
        """Test that resizing after drawing a path keeps grid limits and aspect."""
        cells = [(1, 1), (2, 2), (3, 3)]
        self.view.draw_path(cells)
        
        # Simulate resize
        self.view._on_resize(None)
        
        # Check limits
        width = self.config['grid']['cols'] * self.config['grid']['cell_size']
        height = self.config['grid']['rows'] * self.config['grid']['cell_size']
        xmin, xmax = self.ax.get_xlim()
        ymin, ymax = self.ax.get_ylim()
        
        self.assertAlmostEqual(xmin, 0)
        self.assertAlmostEqual(xmax, width)
        self.assertAlmostEqual(ymin, 0)
        self.assertAlmostEqual(ymax, height)
        
        # Check aspect
        aspect = self.ax.get_aspect()
        # get_aspect can return 'equal' or 1.0
        self.assertIn(aspect, ['equal', 1.0, 1])

    def test_resize_without_path(self):
        """Test that resizing without a path drawn works and keeps grid limits."""
        # No path drawn yet
        
        # Simulate resize
        self.view._on_resize(None)
        
        # Check limits
        width = self.config['grid']['cols'] * self.config['grid']['cell_size']
        height = self.config['grid']['rows'] * self.config['grid']['cell_size']
        xmin, xmax = self.ax.get_xlim()
        ymin, ymax = self.ax.get_ylim()
        
        self.assertAlmostEqual(xmin, 0)
        self.assertAlmostEqual(xmax, width)
        self.assertAlmostEqual(ymin, 0)
        self.assertAlmostEqual(ymax, height)
        
        # Check aspect
        aspect = self.ax.get_aspect()
        self.assertIn(aspect, ['equal', 1.0, 1])

if __name__ == '__main__':
    unittest.main()
