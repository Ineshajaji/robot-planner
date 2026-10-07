import math

from world import World
from trajectory import TrapezoidProfile, allocate_times


def segment_arc(world, cell_a, cell_b, duration, samples):
    """
    Purpose: Compute the sampled arc between two cells driven by trapezoidal profiles for r and angle.
    Details: Converts cell centers to polar, creates trapezoidal profiles for r and angle,
    samples them at 'samples' points over 'duration', and converts back to Cartesian.
    Inputs: world (World), cell_a (tuple), cell_b (tuple), duration (float), samples (int).
    Outputs: list of dicts with keys t, x, y, r, angle, r_dot, angle_dot.
    Raises: ValueError if samples is zero or duration is non-positive.
    """
    if samples <= 0:
        raise ValueError("samples must be positive")
    if duration <= 0:
        raise ValueError("duration must be positive")

    x_a, y_a = world.cell_to_xy(*cell_a)
    x_b, y_b = world.cell_to_xy(*cell_b)

    r_a, angle_a = world.xy_to_polar(x_a, y_a)
    r_b, angle_b = world.xy_to_polar(x_b, y_b)

    # Use default accel_fraction from world config if available, otherwise 0.3
    accel_fraction = 0.3
    if hasattr(world, 'config') and 'time' in world.config and 'accel_fraction' in world.config['time']:
        accel_fraction = world.config['time']['accel_fraction']

    profile_r = TrapezoidProfile(r_a, r_b, duration, accel_fraction)
    profile_angle = TrapezoidProfile(angle_a, angle_b, duration, accel_fraction)

    arc_samples = []
    for i in range(samples):
        t = i * duration / samples
        r = profile_r.value(t)
        angle = profile_angle.value(t)
        r_dot = profile_r.velocity(t)
        angle_dot = profile_angle.velocity(t)
        x, y = world.polar_to_xy(r, angle)
        arc_samples.append({
            't': t,
            'x': x,
            'y': y,
            'r': r,
            'angle': angle,
            'r_dot': r_dot,
            'angle_dot': angle_dot
        })
        
    # Ensure the last sample is exactly at the end if samples > 1
    if samples > 1:
        t_end = duration
        r_end = profile_r.value(t_end)
        angle_end = profile_angle.value(t_end)
        r_dot_end = profile_r.velocity(t_end)
        angle_dot_end = profile_angle.velocity(t_end)
        x_end, y_end = world.polar_to_xy(r_end, angle_end)
        arc_samples[-1] = {
            't': t_end,
            'x': x_end,
            'y': y_end,
            'r': r_end,
            'angle': angle_end,
            'r_dot': r_dot_end,
            'angle_dot': angle_dot_end
        }

    return arc_samples


def cartesian_speed(record):
    """
    Purpose: Calculate the Cartesian speed from a sample record.
    Details: speed = sqrt(r_dot^2 + (r * angle_dot)^2).
    Inputs: record (dict) with keys r, r_dot, angle_dot.
    Outputs: float.
    Raises: KeyError if required keys are missing.
    """
    r = record['r']
    r_dot = record['r_dot']
    angle_dot = record['angle_dot']
    return math.sqrt(r_dot**2 + (r * angle_dot)**2)


def verify_arc(world, arc):
    """
    Purpose: Check which samples of the arc fall inside an obstacle.
    Details: Iterates through the arc samples, converts (x, y) to cell coordinates,
    and checks if that cell is an obstacle.
    Inputs: world (World), arc (list of dicts).
    Outputs: list of colliding samples (dicts).
    Raises: None.
    """
    colliding = []
    for sample in arc:
        col, row = world.xy_to_cell(sample['x'], sample['y'])
        if world.is_obstacle(col, row):
            colliding.append(sample)
    return colliding


def build_trajectory(world, waypoints, total_time):
    """
    Purpose: Build the full trajectory by sampling arcs for each segment.
    Details: Allocates time to segments proportional to their length,
    samples each segment, and concatenates the results.
    Inputs: world (World), waypoints (list of tuples), total_time (float).
    Outputs: tuple (list of samples, list of colliding samples).
    Raises: ValueError if fewer than 2 waypoints.
    """
    if len(waypoints) < 2:
        raise ValueError("Need at least 2 waypoints")

    durations = allocate_times(waypoints, total_time, world)
    
    # Get samples per segment from config if available, default 64
    samples_per_segment = 64
    if hasattr(world, 'config') and 'arc' in world.config and 'samples_per_segment' in world.config['arc']:
        samples_per_segment = world.config['arc']['samples_per_segment']

    all_samples = []
    all_colliding = []
    current_t = 0.0

    for i in range(len(waypoints) - 1):
        cell_a = waypoints[i]
        cell_b = waypoints[i+1]
        duration = durations[i]
        
        arc = segment_arc(world, cell_a, cell_b, duration, samples_per_segment)
        
        # Skip the first sample of subsequent segments to avoid duplicate time points
        start_index = 1 if i > 0 else 0
        
        # Adjust t to be absolute
        for sample in arc[start_index:]:
            sample['t'] += current_t
            all_samples.append(sample)
            
        colliding = verify_arc(world, arc)
        all_colliding.extend(colliding)
        
        current_t += duration

    return all_samples, all_colliding
