import unittest
import os
import json
from planner import plan_path, line_of_sight
from world import World

class TestPlanner(unittest.TestCase):
    def setUp(self):
        config_path = os.path.join(os.path.dirname(__file__), '..', 'config.json')
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        self.world = World(self.config)
        self.start = tuple(self.config['start']['cell'])
        self.goal = tuple(self.config['goal']['cell'])

    def test_clear_corridor_two_waypoints(self):
        """
        Purpose: Test that a clear corridor gives a two-waypoint path.
        Details: Start and goal only, because line of sight spans it.
        """
        # Create a small world without obstacle for this test
        small_config = {
            "grid": {"cols": 10, "rows": 10, "cell_size": 1.0},
            "obstacle": {"min_col": 100, "max_col": 100, "min_row": 100, "max_row": 100}, # Obstacle out of bounds
            "arc": {"samples_per_segment": 64},
            "planner": {"los_samples": 100}
        }
        small_world = World(small_config)
        start = (0, 0)
        goal = (9, 9)
        
        path = plan_path(small_world, start, goal)
        self.assertEqual(len(path), 2)
        self.assertEqual(path[0], start)
        self.assertEqual(path[-1], goal)

    def test_path_around_obstacle(self):
        """
        Purpose: Test a path around the centre obstacle.
        Details: Every waypoint must be outside the obstacle.
        """
        path = plan_path(self.world, self.start, self.goal)
        
        # Check that no waypoint is in the obstacle
        for cell in path:
            self.assertFalse(self.world.is_obstacle(*cell), f"Waypoint {cell} is in obstacle")
            
        # Check start and goal
        self.assertEqual(path[0], self.start)
        self.assertEqual(path[-1], self.goal)

    def test_line_of_sight_through_obstacle(self):
        """
        Purpose: Test line_of_sight False through the obstacle.
        """
        # Pick two cells that have the obstacle between them
        # Obstacle is 31-33, 31-33
        a = (10, 32)
        b = (50, 32)
        
        self.assertFalse(line_of_sight(self.world, a, b))

    def test_line_of_sight_beside_obstacle(self):
        """
        Purpose: Test line_of_sight True beside the obstacle.
        """
        a = (10, 10)
        b = (50, 10)
        
        self.assertTrue(line_of_sight(self.world, a, b))

    def test_theta_star_property(self):
        """
        Purpose: Test the Theta* property that on an open grid the returned path
        has fewer waypoints than the number of cells an A* path would visit.
        """
        # Use the small world without obstacle
        small_config = {
            "grid": {"cols": 10, "rows": 10, "cell_size": 1.0},
            "obstacle": {"min_col": 100, "max_col": 100, "min_row": 100, "max_row": 100},
            "arc": {"samples_per_segment": 64},
            "planner": {"los_samples": 100}
        }
        small_world = World(small_config)
        start = (0, 0)
        goal = (9, 9)
        
        theta_path = plan_path(small_world, start, goal)
        
        # A* would visit at least 19 cells (Manhattan distance + 1)
        # Theta* should be 2
        self.assertLess(len(theta_path), 19)

    def test_no_path_raises_value_error(self):
        """
        Purpose: Test that no path available raises ValueError.
        """
        # Create a small grid where start is isolated by obstacles
        # Grid 5x5, start at (0,0)
        # Obstacles at (1,0), (0,1) to block start
        # Goal at (4,4)
        config = {
            "grid": {"cols": 5, "rows": 5, "cell_size": 1.0},
            "obstacle": {
                "min_col": 0, "max_col": 1,
                "min_row": 0, "max_row": 1
            },
            "start": {"cell": [0, 0]},
            "goal": {"cell": [4, 4]},
            "arc": {"samples_per_segment": 10},
            "planner": {"los_samples": 10}
        }
        world = World(config)
        
        # Start is inside obstacle in this config, so it will raise "Start cell ... is inside the obstacle"
        # To test "No path exists", we need start NOT in obstacle but unreachable.
        # Let's make a wall.
        # Grid 5x5. Start (0,0). Goal (4,4).
        # Wall at col=2, rows 0-4.
        config_wall = {
            "grid": {"cols": 5, "rows": 5, "cell_size": 1.0},
            "obstacle": {
                "min_col": 2, "max_col": 2,
                "min_row": 0, "max_row": 4
            },
            "start": {"cell": [0, 0]},
            "goal": {"cell": [4, 4]},
            "arc": {"samples_per_segment": 10},
            "planner": {"los_samples": 10}
        }
        world_wall = World(config_wall)
        
        with self.assertRaises(ValueError) as context:
            plan_path(world_wall, (0, 0), (4, 4))
        self.assertIn("No path exists", str(context.exception))

    def test_start_inside_obstacle_raises(self):
        """
        Purpose: Test that a start inside the obstacle raises ValueError with the cell named.
        """
        # Obstacle is 31-33
        start_in_obs = (32, 32)
        
        with self.assertRaises(ValueError) as context:
            plan_path(self.world, start_in_obs, self.goal)
            
        self.assertIn("32, 32", str(context.exception))

    def test_goal_inside_obstacle_raises(self):
        """
        Purpose: Test that a goal inside the obstacle raises ValueError with the cell named.
        """
        goal_in_obs = (32, 32)
        
        with self.assertRaises(ValueError) as context:
            plan_path(self.world, self.start, goal_in_obs)
            
        self.assertIn("32, 32", str(context.exception))

if __name__ == '__main__':
    unittest.main()
