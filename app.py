import json
import os
import math
import matplotlib.pyplot as plt
import matplotlib.widgets as widgets
import matplotlib.animation as animation
from world import World
from planner import plan_path
from arcs import build_trajectory
from render_map import MapView
from render_velocity import VelocityView

class RobotApp:
    """
    Purpose: Manages the matplotlib UI, controls, and animation loop for the robot simulator.
    Details: Loads config, initializes views, and handles button callbacks for Compute, Start, Stop.
    Inputs: config_path (str, optional), world (World, optional), plan_func (callable, optional), traj_func (callable, optional).
    Outputs: None (UI state).
    Raises: FileNotFoundError if config.json is missing.
    """
    def __init__(self, config_path=None, world=None, plan_func=None, traj_func=None, config_dict=None):
        if config_dict is not None:
            self.config = config_dict
        else:
            if config_path is None:
                config_path = os.path.join(os.path.dirname(__file__), 'config.json')
            with open(config_path, 'r') as f:
                self.config = json.load(f)
        
        self.world = world if world else World(self.config)
        self.plan_func = plan_func if plan_func else plan_path
        self.traj_func = traj_func if traj_func else build_trajectory
        
        self.waypoints = None
        self.trajectory = None
        self.colliding_samples = 0
        
        fig_w = self.config.get('figure', {}).get('width_in', 10)
        fig_h = self.config.get('figure', {}).get('height_in', 8)
        self.fig = plt.figure(figsize=(fig_w, fig_h))
        
        # Layout: Map (top), Velocity (bottom), Controls (strip)
        self.ax_map = self.fig.add_subplot(2, 1, 1)
        self.ax_vel = self.fig.add_subplot(2, 1, 2)
        
        self.map_view = MapView(self.ax_map, self.world, self.config)
        self.vel_view = VelocityView(self.ax_vel, self.config)
        
        self._setup_controls()
        
        self.sim_time = 0.0
        self.is_running = False
        self.current_index = 0
        
        self.fig.canvas.mpl_connect('resize_event', self._on_resize)
        
        # Setup timer for animation
        frame_interval_ms = self.config['time']['frame_interval_ms']
        self.timer = self.fig.canvas.new_timer(interval=frame_interval_ms)
        self.timer.add_callback(self._animate_step)

    def _setup_controls(self):
        """
        Purpose: Creates the button and text box controls at the bottom of the figure.
        Inputs: None.
        Outputs: None.
        Raises: KeyError if 'controls' config section is missing or incomplete.
        """
        controls_config = self.config['controls']
        
        # Compute button
        ax_compute = self.fig.add_axes(controls_config['compute'])
        self.btn_compute = widgets.Button(ax_compute, 'Compute')
        
        # Start button
        ax_start = self.fig.add_axes(controls_config['start'])
        self.btn_start = widgets.Button(ax_start, 'Start')
        
        # Stop button
        ax_stop = self.fig.add_axes(controls_config['stop'])
        self.btn_stop = widgets.Button(ax_stop, 'Stop')
        
        # Clock display
        ax_clock = self.fig.add_axes(controls_config['clock'])
        ax_clock.axis('off')
        self.clock_text = ax_clock.text(0.5, 0.5, "t: 0.0 s", ha='center', va='center', 
                                       bbox=dict(boxstyle="round,pad=0.3", facecolor="wheat", alpha=0.5))
        
        # Final time input
        ax_final = self.fig.add_axes(controls_config['final_time'])
        default_time = str(self.config['time']['default_final_s'])
        self.text_final_time = widgets.TextBox(ax_final, 'Final time (s)', initial=default_time)
        
        self.btn_compute.on_clicked(self.on_compute)
        self.btn_start.on_clicked(self.on_start)
        self.btn_stop.on_clicked(self.on_stop)

    def _on_resize(self, event):
        """
        Purpose: Handles window resize to keep content fitted.
        Inputs: event (matplotlib event).
        Outputs: None.
        Raises: None.
        """
        self.map_view._on_resize(event)

    def on_compute(self, event):
        """
        Purpose: Computes the path and trajectory based on the final time input.
        Inputs: event (button click).
        Outputs: None.
        Raises: None.
        """
        try:
            text_obj = self.text_final_time.text
            if hasattr(text_obj, 'get_text'):
                final_time = float(text_obj.get_text())
            else:
                final_time = float(text_obj)
            if final_time <= 0:
                raise ValueError("Final time must be positive")
        except ValueError as e:
            self._show_error(f"Invalid final time: {e}")
            return

        start = tuple(self.config['start']['cell'])
        goal = tuple(self.config['goal']['cell'])
        
        try:
            self.waypoints = self.plan_func(self.world, start, goal)
            result = self.traj_func(self.world, self.waypoints, final_time)
        except Exception as e:
            self._show_error(f"Planning failed: {e}")
            return

        # arcs.build_trajectory renvoie (echantillons, echantillons_en_collision)
        if isinstance(result, tuple):
            self.trajectory, colliding = result
            self.colliding_samples = len(colliding)
        else:
            self.trajectory = result
            self.colliding_samples = sum(1 for rec in self.trajectory if rec.get('collision', False))
        
        if self.colliding_samples > 0:
            msg = f"WARNING: {self.colliding_samples} samples collide with obstacle!"
            print(msg)
            self._show_warning(msg)
        else:
            self._clear_message()

        self.map_view.draw_path(self.waypoints)
        self.map_view.reset_trail()
        self.vel_view.reset()
        self.sim_time = 0.0
        self.current_index = 0
        self.btn_start.set_active(True)
        self._update_clock()
        self.fig.canvas.draw_idle()

    def on_start(self, event):
        """
        Purpose: Starts or resumes the animation.
        Inputs: event (button click).
        Outputs: None.
        Raises: None.
        """
        if self.trajectory is None:
            self._show_error("Compute a path first.")
            return
        
        if self.current_index >= len(self.trajectory):
            self._show_info("Simulation complete.")
            return

        self.is_running = True
        self.timer.start()

    def on_stop(self, event):
        """
        Purpose: Stops the animation.
        Inputs: event (button click).
        Outputs: None.
        Raises: None.
        """
        self.is_running = False
        self.timer.stop()
        self._show_info("Stopped.")

    def _animate_step(self):
        """
        Purpose: Advances the simulation by one step and updates the views.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        if not self.is_running:
            return

        if self.trajectory is None or len(self.trajectory) == 0:
            self.is_running = False
            self.timer.stop()
            return

        if self.current_index >= len(self.trajectory):
            self.is_running = False
            self.timer.stop()
            self._show_info("Finished.")
            return

        record = self.trajectory[self.current_index]
        
        x, y = self.world.polar_to_xy(record['r'], record['angle'])
        
        # Determine heading for robot orientation
        if self.current_index > 0:
            prev = self.trajectory[self.current_index - 1]
            px, py = self.world.polar_to_xy(prev['r'], prev['angle'])
            heading = math.atan2(y - py, x - px)
        else:
            # Use the initial angle from the record if available, otherwise 0
            heading = record.get('angle', 0.0)

        self.map_view.set_robot(x, y, heading)
        self.map_view.append_trail(x, y)
        self.map_view.set_readout(record['r'], record['angle'])
        
        self.vel_view.append(record)
        
        self.sim_time = record['t']
        self._update_clock()
        
        self.current_index += 1
        self.fig.canvas.draw_idle()

    def _update_clock(self):
        """
        Purpose: Updates the clock display text.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        resolution = self.config['time']['clock_resolution_s']
        t_display = round(self.sim_time / resolution) * resolution
        self.clock_text.set_text(f"t: {t_display:.1f} s")

    def _show_error(self, msg):
        """
        Purpose: Displays an error message in the UI.
        Inputs: msg (str).
        Outputs: None.
        Raises: None.
        """
        self.ax_map.text(0.5, 0.95, msg, transform=self.ax_map.transAxes, 
                         color='red', weight='bold', ha='center', va='top')
        self.fig.canvas.draw_idle()

    def _show_warning(self, msg):
        """
        Purpose: Displays a warning message in the UI.
        Inputs: msg (str).
        Outputs: None.
        Raises: None.
        """
        self.ax_map.text(0.5, 0.95, msg, transform=self.ax_map.transAxes, 
                         color='orange', weight='bold', ha='center', va='top')
        self.fig.canvas.draw_idle()

    def _show_info(self, msg):
        """
        Purpose: Displays an info message in the UI.
        Inputs: msg (str).
        Outputs: None.
        Raises: None.
        """
        self.ax_map.text(0.5, 0.95, msg, transform=self.ax_map.transAxes, 
                         color='blue', weight='bold', ha='center', va='top')
        self.fig.canvas.draw_idle()

    def _clear_message(self):
        """
        Purpose: Clears any message displayed on the map axes.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        for text in self.ax_map.texts:
            text.set_text("")
        self.fig.canvas.draw_idle()

def main():
    """
    Purpose: Entry point for the application.
    Inputs: None.
    Outputs: None.
    Raises: None.
    """
    app = RobotApp()
    plt.show()

if __name__ == "__main__":
    main()
