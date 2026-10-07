import numpy as np
from arcs import cartesian_speed

class VelocityView:
    """
    Purpose: Renders the velocity and speed profiles against time.
    Details: Plots dr/dt, d(angle)/dt, and Cartesian speed.
    Inputs: ax (matplotlib.axes.Axes), config (dict).
    Outputs: None.
    Raises: KeyError if required config keys are missing.
    """
    def __init__(self, ax, config):
        self.ax = ax
        self.config = config
        
        if 'colors' not in config:
            raise KeyError("Missing config key: colors")
        colors = config['colors']
        self.color_rdot = colors['velocity_rdot']
        self.color_adot = colors['velocity_angle']
        self.color_speed = colors['velocity_speed']
        
        if 'display' not in config:
            raise KeyError("Missing config key: display")
        display = config['display']
        self.margin = display['velocity_margin']

        self.line_rdot, = ax.plot([], [], label=r'$dr/dt$ (cells/s)', color=self.color_rdot)
        self.line_adot, = ax.plot([], [], label=r'$d\theta/dt$ (rad/s)', color=self.color_adot)
        self.line_speed, = ax.plot([], [], label=r'$v$ (cells/s)', color=self.color_speed)

        ax.set_xlabel('Time (s)')
        ax.set_ylabel('Velocity / Speed')
        ax.legend()
        
        self._t_data = []
        self._rdot_data = []
        self._adot_data = []
        self._speed_data = []

    def append(self, record):
        """
        Purpose: Appends a sample record to the velocity plots.
        Inputs: record (dict) with keys t, r_dot, angle_dot.
        Outputs: None.
        Raises: KeyError if required keys are missing.
        """
        t = record['t']
        r_dot = record['r_dot']
        angle_dot = record['angle_dot']
        
        # Calculate Cartesian speed
        # We need 'r' for the speed calculation
        if 'r' not in record:
            raise KeyError("Record missing 'r' key for speed calculation")
        speed = cartesian_speed(record)

        self._t_data.append(t)
        self._rdot_data.append(r_dot)
        self._adot_data.append(angle_dot)
        self._speed_data.append(speed)

        # Update lines
        self.line_rdot.set_data(self._t_data, self._rdot_data)
        self.line_adot.set_data(self._t_data, self._adot_data)
        self.line_speed.set_data(self._t_data, self._speed_data)
        
        self.autoscale()
        self.ax.figure.canvas.draw_idle()

    def reset(self):
        """
        Purpose: Clears the velocity plots.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        self._t_data = []
        self._rdot_data = []
        self._adot_data = []
        self._speed_data = []
        
        self.line_rdot.set_data([], [])
        self.line_adot.set_data([], [])
        self.line_speed.set_data([], [])
        
        self.ax.figure.canvas.draw_idle()

    def autoscale(self):
        """
        Purpose: Adjusts the axes limits to fit the current data.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        if not self._t_data:
            return

        t_min = min(self._t_data)
        t_max = max(self._t_data)
        
        all_vals = self._rdot_data + self._adot_data + self._speed_data
        v_min = min(all_vals)
        v_max = max(all_vals)
        
        # Add margin
        t_range = t_max - t_min
        v_range = v_max - v_min
        
        t_margin = t_range * self.margin if t_range > 0 else 1.0
        v_margin = v_range * self.margin if v_range > 0 else 1.0

        self.ax.set_xlim(t_min - t_margin, t_max + t_margin)
        self.ax.set_ylim(v_min - v_margin, v_max + v_margin)
