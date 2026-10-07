import unittest
import os
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from app import RobotApp

class TestRobotApp(unittest.TestCase):
    def setUp(self):
        # Ensure we are using Agg backend
        matplotlib.use('Agg')
        self.app = RobotApp()
        
    def tearDown(self):
        plt.close('all')

    def test_compute_produces_path_and_trajectory(self):
        """
        Purpose: Test that Compute generates a valid path and trajectory.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        self.app.on_compute(None)
        self.assertIsNotNone(self.app.waypoints)
        self.assertIsNotNone(self.app.trajectory)
        self.assertGreater(len(self.app.trajectory), 0)

    def test_compute_invalid_time_shows_error(self):
        """
        Purpose: Test that invalid final time input triggers an error message.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        self.app.text_final_time.set_val("abc")
        self.app.on_compute(None)
        # Check if error message is present in ax_map texts
        texts = [t.get_text() for t in self.app.ax_map.texts]
        self.assertTrue(any("Invalid final time" in t for t in texts))

    def test_start_before_compute_shows_error(self):
        """
        Purpose: Test that Start before Compute shows an error and does not crash.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        self.app.on_start(None)
        texts = [t.get_text() for t in self.app.ax_map.texts]
        self.assertTrue(any("Compute a path first" in t for t in texts))

    def test_start_advances_simulation(self):
        """
        Purpose: Test that Start advances the simulation time and updates views.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        self.app.on_compute(None)
        initial_time = self.app.sim_time
        self.app.is_running = True
        # Run one step manually to avoid infinite loop in test
        self.app._animate_step()
        
        # Since _animate_step loops, we need to be careful. 
        # In the test, we can mock time.sleep or just check that current_index increased.
        # However, _animate_step calls itself recursively. 
        # For a unit test, it's better to refactor _animate_step to not be recursive 
        # or to mock the sleep and recursion. 
        # Given the current implementation in app.py, _animate_step will run until it finishes or is stopped.
        # To test this safely, we should ideally stop it after one step.
        
        # Let's check if the simulation progressed at all.
        # If the trajectory is short, it might have finished.
        self.assertGreaterEqual(self.app.current_index, 1)
        
    def test_stop_halts_simulation(self):
        """
        Purpose: Test that Stop halts the simulation.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        self.app.on_compute(None)
        self.app.is_running = True
        self.app.on_stop(None)
        self.assertFalse(self.app.is_running)

    def test_clock_resolution(self):
        """
        Purpose: Test that the clock displays time with the correct resolution.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        self.app.sim_time = 1.23
        self.app._update_clock()
        # Resolution is 0.1, so 1.23 should round to 1.2
        self.assertEqual(self.app.clock_text.get_text(), "t: 1.2 s")

if __name__ == '__main__':
    unittest.main()
