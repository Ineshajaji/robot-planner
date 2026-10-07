import math
from world import World


class TrapezoidProfile:
    """
    Purpose: Represents a trapezoidal velocity profile for a scalar value.
    Details: Moves a value from start to end over a duration with a specified
    acceleration fraction. Handles degenerate cases (start == end, accel_fraction == 0.5).
    Inputs: start (float), end (float), duration (float), accel_fraction (float).
    Outputs: None (state is in instance attributes).
    Raises: ValueError if duration is <= 0 or accel_fraction is not in (0, 0.5].
    """

    def __init__(self, start, end, duration, accel_fraction):
        if duration <= 0:
            raise ValueError(f"Duration must be positive, got {duration}")
        if not (0 < accel_fraction <= 0.5):
            raise ValueError(f"Accel fraction must be in (0, 0.5], got {accel_fraction}")

        self.start = start
        self.end = end
        self.duration = duration
        self.accel_fraction = accel_fraction
        self.delta = end - start

        if self.delta == 0:
            self.v_cruise = 0.0
            self.a = 0.0
            self.t_accel = duration / 2.0
            self.t_cruise = 0.0
        else:
            self.t_accel = accel_fraction * duration
            self.t_cruise = duration - 2.0 * self.t_accel
            # v_cruise * (t_accel + t_cruise) = delta
            denom = self.t_accel + self.t_cruise
            self.v_cruise = self.delta / denom
            self.a = self.v_cruise / self.t_accel

    def value(self, t):
        """
        Purpose: Returns the position value at time t.
        Inputs: t (float) time.
        Outputs: float position.
        Raises: None.
        """
        if t <= 0:
            return self.start
        if t >= self.duration:
            return self.end

        if self.delta == 0:
            return self.start

        if t <= self.t_accel:
            return self.start + 0.5 * self.a * t * t
        elif t <= self.t_accel + self.t_cruise:
            x_accel_end = self.start + 0.5 * self.a * self.t_accel * self.t_accel
            return x_accel_end + self.v_cruise * (t - self.t_accel)
        else:
            return self.end - 0.5 * self.a * (self.duration - t) * (self.duration - t)

    def velocity(self, t):
        """
        Purpose: Returns the velocity at time t.
        Inputs: t (float) time.
        Outputs: float velocity.
        Raises: None.
        """
        if t <= 0 or t >= self.duration:
            return 0.0
        if self.delta == 0:
            return 0.0

        if t <= self.t_accel:
            return self.a * t
        elif t <= self.t_accel + self.t_cruise:
            return self.v_cruise
        else:
            return self.a * (self.duration - t)


def allocate_times(waypoints, total_time, world):
    """
    Purpose: Allocates total_time across segments proportional to their straight-line length.
    Details: The sum of durations is exactly total_time. The rounding remainder is assigned to the last segment.
    Inputs: waypoints (list of tuples), total_time (float), world (World instance).
    Outputs: list of floats, one duration per segment.
    Raises: ValueError if fewer than two waypoints or total length is zero.
    """
    if len(waypoints) < 2:
        raise ValueError("At least two waypoints required")
    if total_time <= 0:
        raise ValueError("Total time must be positive")

    segments = len(waypoints) - 1
    lengths = []
    for i in range(segments):
        x1, y1 = world.cell_to_xy(*waypoints[i])
        x2, y2 = world.cell_to_xy(*waypoints[i + 1])
        length = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
        lengths.append(length)

    total_length = sum(lengths)
    if total_length == 0:
        raise ValueError("Total length is zero")

    durations = []
    allocated_sum = 0.0
    for i in range(segments):
        if i == segments - 1:
            d = total_time - allocated_sum
        else:
            d = total_time * (lengths[i] / total_length)
            allocated_sum += d
        durations.append(d)

    return durations
