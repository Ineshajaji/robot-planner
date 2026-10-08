import json
import os
import math
import matplotlib.pyplot as plt
import matplotlib.widgets as widgets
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
    def __init__(self, config_path=None, world=None, plan_func=None, traj_func=None):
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

    def _setup_controls(self):
        """
        Purpose: Creates the button and text box controls at the bottom of the figure.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        # We use a simple layout with buttons and a text box
        # Since matplotlib widgets are limited, we'll place them using subplots or fixed positions
        # For simplicity in this implementation, we'll add them to a dedicated axes or use figure coordinates
        # However, the spec asks for a row along the bottom.
        
        # Let's create an axes for controls
        self.ax_controls = self.fig.add_axes([0.1, 0.05, 0.8, 0.05])
        self.ax_controls.axis('off')
        # Define limits to help matplotlib with widget positioning
        self.ax_controls.set_xlim(0, 1)
        self.ax_controls.set_ylim(0, 1)
        
        self.btn_compute = widgets.Button(self.ax_controls, (0.0, 0.1, 0.2, 0.8), 'Compute')
        self.btn_start = widgets.Button(self.ax_controls, (0.25, 0.1, 0.2, 0.8), 'Start')
        self.btn_stop = widgets.Button(self.ax_controls, (0.5, 0.1, 0.2, 0.8), 'Stop')
        
        # Clock display
        self.clock_text = self.ax_controls.text(0.75, 0.5, "t: 0.0 s", ha='center', va='center', 
                                               bbox=dict(boxstyle="round,pad=0.3", facecolor="wheat", alpha=0.5))
        
        # Final time input
        self.text_final_time = widgets.TextBox(self.ax_controls, (0.9, 0.1), 0.08, 0.8,
                                              label="", val=str(self.config['time']['default_final_s']))
        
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
            final_time = float(self.text_final_time.get_val())
            if final_time <= 0:
                raise ValueError("Final time must be positive")
        except ValueError as e:
            self._show_error(f"Invalid final time: {e}")
            return

        start = tuple(self.config['start']['cell'])
        goal = tuple(self.config['goal']['cell'])
        
        try:
            self.waypoints = self.plan_func(self.world, start, goal)
            self.trajectory = self.traj_func(self.world, self.waypoints, final_time)
        except Exception as e:
            self._show_error(f"Planning failed: {e}")
            return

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
        self._animate_step()

    def on_stop(self, event):
        """
        Purpose: Stops the animation.
        Inputs: event (button click).
        Outputs: None.
        Raises: None.
        """
        self.is_running = False
        self._show_info("Stopped.")

    def _animate_step(self):
        """
        Purpose: Advances the simulation by one step and updates the views.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        if not self.is_running or self.trajectory is None:
            return

        if self.current_index >= len(self.trajectory):
            self.is_running = False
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
            heading = record.get('angle', 0) # Fallback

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
