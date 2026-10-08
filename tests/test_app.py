import unittest
import os
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from unittest.mock import MagicMock, patch
from app import RobotApp
from world import World

class TestRobotApp(unittest.TestCase):
    def setUp(self):
        # Ensure we are using Agg backend
        matplotlib.use('Agg')
        
        # Mock dependencies to isolate the app logic
        self.mock_world = MagicMock(spec=World)
        self.mock_world.polar_to_xy.return_value = (1.0, 1.0)
        self.mock_world.cell_to_xy.side_effect = lambda col, row: (col + 0.5, row + 0.5)
        
        # Mock plan_path and build_trajectory
        self.mock_plan = MagicMock(return_value=[(1,1), (2,2)])
        self.mock_traj = MagicMock(return_value=[
            {'t': 0.0, 'r': 1.0, 'angle': 0.0, 'r_dot': 0.0, 'angle_dot': 0.0},
            {'t': 1.0, 'r': 2.0, 'angle': 1.0, 'r_dot': 1.0, 'angle_dot': 0.5}
        ])
        
        self.app = RobotApp(
            world=self.mock_world,
            plan_func=self.mock_plan,
            traj_func=self.mock_traj
        )
        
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
        self.assertEqual(len(self.app.trajectory), 2)
        self.mock_plan.assert_called_once()
        self.mock_traj.assert_called_once()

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
        self.mock_plan.assert_not_called()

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
        self.app.on_start(None)
        
        # The timer is started, but we need to manually trigger the callback to test the step
        # Since we are using Agg backend and no real event loop, we call the callback directly
        self.app._animate_step()
        
        # After one step, index should be 1
        self.assertEqual(self.app.current_index, 1)
        self.assertEqual(self.app.sim_time, 0.0)  # premier echantillon traite : t = 0.0
        
        # Check that views were updated
        self.assertGreaterEqual(len(self.app.map_view.robot_triangle.get_xy()), 3)  # robot dessine
        self.assertEqual(len(self.app.vel_view._t_data), 1)  # un point de vitesse ajoute

    def test_stop_halts_simulation(self):
        """
        Purpose: Test that Stop halts the simulation.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        self.app.on_compute(None)
        self.app.on_start(None)
        self.app.on_stop(None)
        self.assertFalse(self.app.is_running)
        # Timer should be stopped
        # We can check if timer is stopped by trying to start it again or checking internal state if available
        # For now, just checking is_running is sufficient for the logic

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

    def test_controls_created_with_correct_labels(self):
        """
        Purpose: Verify that buttons have correct labels and text box has default value.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        self.assertEqual(self.app.btn_compute.label.get_text(), 'Compute')
        self.assertEqual(self.app.btn_start.label.get_text(), 'Start')
        self.assertEqual(self.app.btn_stop.label.get_text(), 'Stop')
        
        expected_default = str(self.app.config['time']['default_final_s'])
        text_obj = self.app.text_final_time.text
        if hasattr(text_obj, 'get_text'):
            self.assertEqual(text_obj.get_text(), expected_default)
        else:
            self.assertEqual(text_obj, expected_default)

    def test_missing_controls_config_raises_keyerror(self):
        """
        Purpose: Verify that missing 'controls' config raises KeyError.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        # Create a config without 'controls'
        config_no_controls = {k: v for k, v in self.app.config.items() if k != 'controls'}
        
        with self.assertRaises(KeyError) as context:
            RobotApp(config_dict=config_no_controls, world=self.mock_world, plan_func=self.mock_plan, traj_func=self.mock_traj)
        
        self.assertIn("'controls'", str(context.exception))

    def test_animate_step_increments_index(self):
        """
        Purpose: Verify that _animate_step increments current_index by exactly 1.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        self.app.on_compute(None)
        self.app.is_running = True
        initial_index = self.app.current_index
        self.app._animate_step()
        self.assertEqual(self.app.current_index, initial_index + 1)

    def test_start_stop_leaves_is_running_false(self):
        """
        Purpose: Verify that on_start then on_stop leaves is_running as False.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        self.app.on_compute(None)
        self.app.on_start(None)
        self.assertTrue(self.app.is_running)
        self.app.on_stop(None)
        self.assertFalse(self.app.is_running)

    def test_finished_trajectory_stops_running(self):
        """
        Purpose: Verify that after the last sample, is_running is False.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        self.app.on_compute(None)
        self.app.is_running = True
        # Simulate reaching the end
        self.app.current_index = len(self.app.trajectory)
        self.app._animate_step()
        self.assertFalse(self.app.is_running)

    def test_start_before_compute_does_not_start_animation(self):
        """
        Purpose: Verify that on_start before compute does not start animation.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        # trajectory is None initially
        self.assertIsNone(self.app.trajectory)
        self.app.on_start(None)
        self.assertFalse(self.app.is_running)
        # Check that an error message was displayed
        texts = [t.get_text() for t in self.app.ax_map.texts]
        self.assertTrue(any("Compute a path first" in t for t in texts))

    def test_animate_step_without_trajectory_is_safe(self):
        """
        Purpose: Verify that _animate_step does not crash when trajectory is None.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        self.app.trajectory = None
        self.app.is_running = True
        # Should return early without raising
        self.app._animate_step()
        self.assertFalse(self.app.is_running) # It stays false or becomes false? 
        # Actually, if trajectory is None, it returns immediately. 
        # is_running was set to True manually, but the logic `if not self.is_running or self.trajectory is None: return` 
        # means it returns before changing is_running. 
        # However, the requirement is just that it doesn't crash.
        # Let's check if it stays True or if we expect it to be stopped.
        # The code says: if not self.is_running or self.trajectory is None: return.
        # So is_running remains True.
        self.assertTrue(self.app.is_running)

    def test_animate_step_with_empty_trajectory_stops(self):
        """
        Purpose: Verify that _animate_step stops if trajectory is empty.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        self.app.trajectory = []
        self.app.is_running = True
        self.app.current_index = 0
        self.app._animate_step()
        self.assertFalse(self.app.is_running)

if __name__ == '__main__':
    unittest.main()
