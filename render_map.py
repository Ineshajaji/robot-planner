import matplotlib.pyplot as plt
import numpy as np
from world import World

class MapView:
    """
    Purpose: Renders the grid, obstacle, path, trail, robot, and polar readout.
    Details: Uses matplotlib artists to draw the scene. Handles resizing to keep
    the grid square and content visible.
    Inputs: ax (matplotlib.axes.Axes), world (World), config (dict).
    Outputs: None (state is in instance attributes and the axes).
    Raises: None
    """
    def __init__(self, ax, world, config):
        self.ax = ax
        self.world = world
        self.config = config
        
        # Extract config values
        self.grid_size = config['grid']['size']
        self.cell_size = config['grid']['cell_size']
        self.obstacle_size = config['obstacle']['size']
        self.obstacle_center = config['obstacle']['center']
        self.colors = config['colors']
        
        self._draw_grid()
        self._draw_obstacle()
        
        # Dynamic artists
        self.path_line, = self.ax.plot([], [], color=self.colors['path'], linewidth=2)
        self.trail_line, = self.ax.plot([], [], color=self.colors['trail'], linewidth=2)
        
        # Robot triangle
        self.robot_triangle = self.ax.Polygon([], closed=True, color=self.colors['robot'])
        
        # Readout text
        self.readout_text = self.ax.text(0, 0, '', ha='center', va='top', fontsize=10)
        
        # Resize handling
        self.ax.figure.canvas.mpl_connect('resize_event', self._on_resize)
        
        self._set_aspect()

    def _draw_grid(self):
        """Draws grid lines."""
        size = self.grid_size * self.cell_size
        for i in range(self.grid_size + 1):
            x = i * self.cell_size
            self.ax.axvline(x, color='lightgray', linewidth=0.5)
            self.ax.axhline(x, color='lightgray', linewidth=0.5)
        self.ax.set_xlim(0, size)
        self.ax.set_ylim(0, size)

    def _draw_obstacle(self):
        """Draws the obstacle as a filled black rectangle."""
        # Calculate obstacle bounds based on center and size in cells
        # World handles the exact geometry, but we need the rectangle for rendering
        # Assuming obstacle is centered at obstacle_center (col, row)
        # and has size obstacle_size x obstacle_size
        c_col, c_row = self.obstacle_center
        size = self.obstacle_size
        
        # Center of the center cell
        cx = (c_col + 0.5) * self.cell_size
        cy = (c_row + 0.5) * self.cell_size
        
        # Half-width/height
        half_w = (size / 2.0) * self.cell_size
        
        rect = plt.Rectangle((cx - half_w, cy - half_w), 2*half_w, 2*half_w, 
                             facecolor=self.colors['obstacle'], edgecolor='none')
        self.ax.add_patch(rect)

    def _set_aspect(self):
        """Ensures the aspect ratio is equal."""
        self.ax.set_aspect('equal')

    def _on_resize(self, event):
        """Handles window resize to keep grid square."""
        self._set_aspect()
        self.ax.relim()
        self.ax.autoscale_view()

    def draw_path(self, cells):
        """
        Purpose: Draws the planned path as a green polyline through cell centers.
        Inputs: cells (list of tuples (col, row)).
        Outputs: None.
        Raises: ValueError if fewer than 2 cells.
        """
        if len(cells) < 2:
            raise ValueError("Path must have at least 2 waypoints")
        
        xs, ys = [], []
        for col, row in cells:
            x, y = self.world.cell_to_xy(col, row)
            xs.append(x)
            ys.append(y)
            
        self.path_line.set_data(xs, ys)
        self.ax.figure.canvas.draw_idle()

    def set_robot(self, x, y, heading_rad):
        """
        Purpose: Places the robot triangle at (x, y) oriented by heading.
        Inputs: x (float), y (float), heading_rad (float).
        Outputs: None.
        Raises: None.
        """
        size = self.cell_size
        # Triangle vertices relative to center, pointing along +x initially
        # Inscribed in cell: height = size, base = size
        # Vertices: (size/2, 0), (-size/4, size/2), (-size/4, -size/2)
        verts = [
            (size / 2, 0),
            (-size / 4, size / 2),
            (-size / 4, -size / 2)
        ]
        
        theta = np.deg2rad(heading_rad)
        c, s = np.cos(theta), np.sin(theta)
        rot_matrix = np.array([[c, -s], [s, c]])
        
        verts_arr = np.array(verts)
        rotated = verts_arr @ rot_matrix.T + np.array([x, y])
        
        self.robot_triangle.set_xy(rotated)
        self.ax.figure.canvas.draw_idle()

    def append_trail(self, x, y):
        """
        Purpose: Extends the red trail by one point.
        Inputs: x (float), y (float).
        Outputs: None.
        Raises: None.
        """
        xs, ys = self.trail_line.get_data()
        xs = np.append(xs, x)
        ys = np.append(ys, y)
        self.trail_line.set_data(xs, ys)
        self.ax.figure.canvas.draw_idle()

    def reset_trail(self):
        """
        Purpose: Clears the red trail.
        Inputs: None.
        Outputs: None.
        Raises: None.
        """
        self.trail_line.set_data([], [])
        self.ax.figure.canvas.draw_idle()

    def set_readout(self, r, angle_rad):
        """
        Purpose: Updates the polar readout text below the robot.
        Inputs: r (float), angle_rad (float).
        Outputs: None.
        Raises: None.
        """
        angle_deg = np.rad2deg(angle_rad)
        text = f"r: {r:.2f}\nθ: {angle_deg:.1f}°"
        self.readout_text.set_text(text)
        
        # Position below the robot
        # We need the robot position. We can infer it from the triangle or store it.
        # For now, let's assume we update the position in set_robot and store it.
        if hasattr(self, '_robot_pos'):
            x, y = self._robot_pos
            offset = self.cell_size * 0.8
            self.readout_text.set_position((x, y - offset))
            
        self.ax.figure.canvas.draw_idle()

    def set_robot_pos(self, x, y):
        """Helper to store robot position for readout."""
        self._robot_pos = (x, y)
