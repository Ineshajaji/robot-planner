import math


class World:
    """
    Purpose: Represents the grid world, obstacle, and coordinate transformations.
    Details: The obstacle is centered on the grid. Its bounds are calculated
    such that it occupies the specified number of cells (e.g., 3x3) centered
    on the grid's center point.
    Inputs: config (dict) containing grid, obstacle, start, goal definitions.
    Outputs: None (state is in instance attributes).
    Raises: KeyError if required config keys are missing.
    """

    def __init__(self, config):
        self.config = config
        
        # Validate required config keys explicitly (Rule R3)
        required_keys = [
            ('grid', 'cols'),
            ('grid', 'rows'),
            ('grid', 'cell_size'),
            ('obstacle', 'center_cols'),
            ('obstacle', 'center_rows'),
        ]
        
        for section, key in required_keys:
            if section not in config or key not in config.get(section, {}):
                raise KeyError(f"Missing required configuration key: {section}.{key}")

        self.cols = config['grid']['cols']
        self.rows = config['grid']['rows']
        self.cell_size = config['grid']['cell_size']
        
        # Obstacle extent
        obs_cols = config['obstacle']['center_cols']
        obs_rows = config['obstacle']['center_rows']
        
        # Calculate obstacle bounds
        # For a grid of size N and obstacle extent E, the center is N/2.
        # We want E cells centered on N/2.
        # Example: N=64, E=3. Center=32. Cells: 31, 32, 33.
        # offset = E // 2 = 1.
        # min = 32 - 1 = 31.
        # max = 32 + 1 = 33.
        
        offset_col = obs_cols // 2
        offset_row = obs_rows // 2
        
        center_col_idx = self.cols // 2
        center_row_idx = self.rows // 2
        
        self.obs_min_col = center_col_idx - offset_col
        self.obs_max_col = center_col_idx + offset_col
        self.obs_min_row = center_row_idx - offset_row
        self.obs_max_row = center_row_idx + offset_row

    def is_obstacle(self, col, row):
        """
        Purpose: Check if a cell is part of the obstacle.
        Inputs: col (int), row (int).
        Outputs: bool.
        Raises: IndexError if col or row is out of bounds.
        """
        if col < 0 or col >= self.cols:
            raise IndexError(f"Column {col} is out of range [0, {self.cols - 1}]")
        if row < 0 or row >= self.rows:
            raise IndexError(f"Row {row} is out of range [0, {self.rows - 1}]")
            
        return (self.obs_min_col <= col <= self.obs_max_col and
                self.obs_min_row <= row <= self.obs_max_row)

    def cell_to_xy(self, col, row):
        """
        Purpose: Convert cell index to continuous Cartesian coordinates (center of cell).
        Inputs: col (int), row (int).
        Outputs: (x, y) tuple of floats.
        """
        x = (col + 0.5) * self.cell_size
        y = (row + 0.5) * self.cell_size
        return x, y

    def xy_to_cell(self, x, y):
        """
        Purpose: Convert continuous Cartesian coordinates to cell index.
        Inputs: x (float), y (float).
        Outputs: (col, row) tuple of ints.
        """
        col = int(x // self.cell_size)
        row = int(y // self.cell_size)
        return col, row

    def xy_to_polar(self, x, y):
        """
        Purpose: Convert Cartesian coordinates to polar coordinates (r, angle_rad).
        Origin is (0,0) which is the bottom-left corner of the grid.
        Inputs: x (float), y (float).
        Outputs: (r, angle_rad) tuple of floats.
        """
        r = math.sqrt(x**2 + y**2)
        angle = math.atan2(y, x)
        return r, angle

    def polar_to_xy(self, r, angle_rad):
        """
        Purpose: Convert polar coordinates to Cartesian coordinates.
        Inputs: r (float), angle_rad (float).
        Outputs: (x, y) tuple of floats.
        """
        x = r * math.cos(angle_rad)
        y = r * math.sin(angle_rad)
        return x, y
