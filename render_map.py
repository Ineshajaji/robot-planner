import matplotlib.pyplot as plt
import matplotlib.patches as patches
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
        self.grid_cols = config['grid']['cols']
        self.grid_rows = config['grid']['rows']
        self.cell_size = config['grid']['cell_size']
        self.colors = config['colors']
        self._robot_pos = (0.0, 0.0)
        
        self._draw_grid()
        self._draw_obstacle()
        
        # Dynamic artists
        self.path_line, = self.ax.plot([], [], color=self.colors['path'], linewidth=2)
        self.trail_line, = self.ax.plot([], [], color=self.colors['trail'], linewidth=2)
        
        # Robot triangle
        # Use np.empty((0, 2)) to satisfy matplotlib's shape requirement (N, 2)
        # closed=False is used to ensure get_xy() returns exactly the vertices provided (3 for a triangle)
        # as closed=True appends the first vertex, resulting in 4 points.
        self.robot_triangle = patches.Polygon(np.empty((0, 2)), closed=False, facecolor=self.colors.get('robot', 'blue'), edgecolor='black')
        self.ax.add_patch(self.robot_triangle)
        
        # Readout text
        self.readout_text = self.ax.text(0, 0, '', ha='center', va='top', fontsize=10)
        
        # Resize handling
        self.ax.figure.canvas.mpl_connect('resize_event', self._on_resize)
        
        self._set_aspect()

    def _draw_grid(self):
        """Draws grid lines."""
        width = self.grid_cols * self.cell_size
        height = self.grid_rows * self.cell_size
        for i in range(self.grid_cols + 1):
            x = i * self.cell_size
            self.ax.axvline(x, color='lightgray', linewidth=0.5)
        for i in range(self.grid_rows + 1):
            y = i * self.cell_size
            self.ax.axhline(y, color='lightgray', linewidth=0.5)
        self.ax.set_xlim(0, width)
        self.ax.set_ylim(0, height)

    def _draw_obstacle(self):
        """Draws the obstacle as a filled black rectangle."""
        # Use center and size if available, else fallback to min/max
        if 'center' in self.config['obstacle'] and 'size' in self.config['obstacle']:
            c_col, c_row = self.config['obstacle']['center']
            size = self.config['obstacle']['size']
            
            cx = (c_col + 0.5) * self.cell_size
            cy = (c_row + 0.5) * self.cell_size
            half_w = (size / 2.0) * self.cell_size
            
            x_min = cx - half_w
            y_min = cy - half_w
            width = 2 * half_w
            height = 2 * half_w
        elif 'min_col' in self.config['obstacle']:
            x_min = self.config['obstacle']['min_col'] * self.cell_size
            x_max = (self.config['obstacle']['max_col'] + 1) * self.cell_size
            y_min = self.config['obstacle']['min_row'] * self.cell_size
            y_max = (self.config['obstacle']['max_row'] + 1) * self.cell_size
            
            width = x_max - x_min
            height = y_max - y_min
        else:
            raise KeyError("Obstacle configuration missing 'center'/'size' or 'min_col'/'max_col'")

        rect = plt.Rectangle((x_min, y_min), width, height, 
                             facecolor=self.colors['obstacle'], edgecolor='none')
        self.ax.add_patch(rect)

    def _set_aspect(self):
        """Ensures the aspect ratio is equal."""
        self.ax.set_aspect('equal')

    def _on_resize(self, event):
        """
        Purpose: Handles window resize to keep the grid square and limits stable.
        Details: Reapplies grid limits and aspect ratio instead of autoscaling,
        which could otherwise clip the grid or change the aspect.
        Inputs: event (matplotlib event, unused).
        Outputs: None.
        Raises: None.
        """
        width = self.grid_cols * self.cell_size
        height = self.grid_rows * self.cell_size
        self.ax.set_xlim(0, width)
        self.ax.set_ylim(0, height)
        self.ax.set_aspect('equal', adjustable='box')
        self.ax.figure.canvas.draw_idle()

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
        self._robot_pos = (x, y)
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
