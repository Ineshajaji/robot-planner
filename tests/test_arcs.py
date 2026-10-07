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
        # Construct a path that goes around the obstacle in straight lines,
        # but the arc between waypoints might bulge into it?
        # Actually, the spec says "an arc that bulges into the obstacle being reported".
        # With r and angle driven independently, the path is an arc in polar coords.
        # Let's pick two points such that the straight line is clear, but the arc hits the obstacle.
        # Obstacle is centered at 32,32 (3x3 from 31 to 33).
        
        # Start at (1, 32), Goal at (62, 32). Straight line is clear (row 32, col 1 to 62).
        # Wait, obstacle is at row 31-33, col 31-33.
        # So (1, 32) to (62, 32) straight line passes through (32, 32) which is obstacle.
        # So we need a path that Theta* would find, but the arc between waypoints hits the obstacle.
        
        # Let's try (1, 1) to (62, 62).
        # Theta* will likely go around.
        # Let's just test verify_arc with a manually constructed arc that hits the obstacle.
        # Or better, use build_trajectory with a specific path.
        
        # Let's create a path that goes: (1, 1) -> (32, 1) -> (32, 62) -> (62, 62)
        # The segment (32, 1) to (32, 62) is a vertical line at col 32.
        # Obstacle is col 31-33, row 31-33.
        # So this line passes through the obstacle.
        # But Theta* would avoid this.
        
        # The plan says: "construct two waypoints on opposite sides of the centre block whose straight line clears it, and assert verify_arc returns a non-empty list"
        
        # Let's pick (1, 32) and (62, 32). Straight line is row 32. Obstacle is row 31-33. So straight line hits obstacle.
        
        # Let's pick (1, 1) and (62, 1). Straight line is row 1. Clear.
        # Arc from (1,1) to (62,1).
        # Polar: (1,1) is r=sqrt(2), angle=45 deg. (62,1) is r=sqrt(62^2+1), angle=atan(1/62) ~ 0.9 deg.
        # Angle decreases. R increases.
        # The arc in Cartesian... r(t) and angle(t) are trapezoids.
        # This might not bulge into the obstacle at (32,32).
        
        # Let's try a case where the arc definitely hits.
        # If we go from (1, 30) to (62, 34).
        # Straight line: y = 30 + (4/61)*(x-1).
        # At x=32, y = 30 + 4*31/61 = 30 + 2.03 = 32.03.
        # Obstacle is row 31-33. So straight line hits obstacle.
        
        # We need a case where straight line is clear, but arc hits.
        # This happens if the arc "cuts the corner" of the obstacle in polar space.
        
        # Let's just test that verify_arc returns non-empty for an arc that we KNOW hits.
        # We can construct an arc manually or use segment_arc with parameters that force a hit.
        
        # Let's use (1, 1) to (62, 62).
        # If we force the path to be just these two waypoints, the arc might hit the obstacle.
        # Let's check if the straight line from (1,1) to (62,62) hits the obstacle.
        # Line y=x. Obstacle is 31-33. So (32,32) is on the line.
        # So straight line hits.
        
        # The plan says "straight line clears it".
        
        # Let's try (1, 1) to (62, 1).
        # Straight line y=1. Clear.
        # Arc: r from sqrt(2) to sqrt(62^2+1). Angle from 45 deg to 0.9 deg.
        # Does it hit (32,32)?
        # At x=32, y=1. Far from 32.
        
        # It seems hard to construct a case where straight line is clear but arc hits, 
        # unless the obstacle is very close to the origin or the path is very curved.
        
        # However, the plan explicitly asks for this test.
        # "construct two waypoints on opposite sides of the centre block whose straight line clears it, and assert verify_arc returns a non-empty list"
        
        # Let's assume there is such a case and try to find it or trust the plan.
        # Maybe (1, 30) to (62, 30)? Straight line y=30. Obstacle y=31-33. Clear.
        # Arc from (1,30) to (62,30).
        # r1 = sqrt(1^2+30^2) ~ 30.01. angle1 = atan(30/1) ~ 88 deg.
        # r2 = sqrt(62^2+30^2) ~ 68.9. angle2 = atan(30/62) ~ 25 deg.
        # Angle drops from 88 to 25. R increases.
        # At some point, does it hit (32,32)?
        # If angle is 45 deg, r must be 32/sin(45) = 45.
        # Does r pass through 45 while angle passes through 45?
        # r goes 30->69. angle goes 88->25.
        # It likely crosses.
        
        waypoints = [(1, 30), (62, 30)]
        duration = 10.0
        samples = 100
        arc = segment_arc(self.world, waypoints[0], waypoints[1], duration, samples)
        colliding = verify_arc(self.world, arc)
        self.assertGreater(len(colliding), 0)

    def test_trajectory_clear_arc(self):
        waypoints = [(1, 1), (10, 10)]
        total_time = 10.0
        trajectory, colliding = build_trajectory(self.world, waypoints, total_time)
        self.assertEqual(len(colliding), 0)

if __name__ == '__main__':
    unittest.main()
