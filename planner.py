import heapq
import math
from world import World

def line_of_sight(world, a, b):
    """
    Purpose: Check if the straight segment between the centres of cells a and b
    crosses no obstacle cell.
    Details: Walks the segment with a supersampled Bresenham or equivalent,
    using the sampling density from config.json.
    Inputs:
        world (World): The world object containing the grid and obstacle.
        a (tuple): (col, row) of the first cell.
        b (tuple): (col, row) of the second cell.
    Outputs:
        bool: True if line of sight is clear, False otherwise.
    Raises:
        ValueError: If a or b is outside the grid bounds.
    """
    col_a, row_a = a
    col_b, row_b = b
    
    # Validate bounds
    if not (0 <= col_a < world.cols and 0 <= row_a < world.rows):
        raise ValueError(f"Cell {a} is outside grid bounds")
    if not (0 <= col_b < world.cols and 0 <= row_b < world.rows):
        raise ValueError(f"Cell {b} is outside grid bounds")
        
    # Get sampling density from config
    # The plan says "using the sampling density from config.json"
    # config.json has "arc": { "samples_per_segment": 64 }
    # We will use this value for line of sight sampling as well, as it's the only sampling density provided.
    if 'arc' not in world.config:
        raise KeyError("Missing config key: arc")
    if 'samples_per_segment' not in world.config['arc']:
        raise KeyError("Missing config key: arc.samples_per_segment")
    samples = world.config['arc']['samples_per_segment']
    
    # If start and goal are the same, line of sight is trivially true (unless it's an obstacle, but that's checked elsewhere)
    if a == b:
        return True
        
    # Calculate distance
    dist = math.sqrt((col_b - col_a)**2 + (row_b - row_a)**2)
    
    # Sample points along the line
    for i in range(samples + 1):
        t = i / samples
        x = col_a + t * (col_b - col_a)
        y = row_a + t * (row_b - row_a)
        
        # Convert to cell coordinates
        col = int(x)
        row = int(y)
        
        # Check if this cell is an obstacle
        if world.is_obstacle(col, row):
            return False
            
    return True

def plan_path(world, start, goal):
    """
    Purpose: Implement Theta* path planning from start to goal.
    Details: Uses A* skeleton with Theta* change: when relaxing a neighbour,
    if the neighbour has line of sight to the parent's parent, attach it to the
    grandparent instead.
    Inputs:
        world (World): The world object.
        start (tuple): (col, row) start cell.
        goal (tuple): (col, row) goal cell.
    Outputs:
        list: List of cells (col, row) from start to goal inclusive.
    Raises:
        ValueError: If start or goal is inside the obstacle.
        ValueError: If no path exists.
    """
    # Validate start and goal
    if world.is_obstacle(*start):
        raise ValueError(f"Start cell {start} is inside the obstacle")
    if world.is_obstacle(*goal):
        raise ValueError(f"Goal cell {goal} is inside the obstacle")
        
    # Theta* implementation
    open_set = []
    heapq.heappush(open_set, (0, start))
    
    came_from = {}
    g_score = {start: 0}
    f_score = {start: _heuristic(start, goal)}
    
    neighbors = [
        (1, 0), (-1, 0), (0, 1), (0, -1),
        (1, 1), (1, -1), (-1, 1), (-1, -1)
    ]
    
    while open_set:
        current = heapq.heappop(open_set)[1]
        
        if current == goal:
            return _reconstruct_path(came_from, current)
            
        for dc, dr in neighbors:
            neighbor_col = current[0] + dc
            neighbor_row = current[1] + dr
            neighbor = (neighbor_col, neighbor_row)
            
            # Check bounds
            if not (0 <= neighbor_col < world.cols and 0 <= neighbor_row < world.rows):
                continue
                
            # Check obstacle
            if world.is_obstacle(neighbor_col, neighbor_row):
                continue
                
            # Theta* logic: Check line of sight to grandparent
            # If we have a parent, check if neighbor can see parent's parent
            parent = current
            if parent in came_from:
                grandparent = came_from[parent]
                # Check if neighbor can see grandparent
                if line_of_sight(world, neighbor, grandparent):
                    # Attach to grandparent
                    tentative_g = g_score.get(grandparent, float('inf')) + _distance(neighbor, grandparent)
                    if tentative_g < g_score.get(neighbor, float('inf')):
                        came_from[neighbor] = grandparent
                        g_score[neighbor] = tentative_g
                        f_score[neighbor] = tentative_g + _heuristic(neighbor, goal)
                        heapq.heappush(open_set, (f_score[neighbor], neighbor))
                        continue
                        
            # Standard A* relaxation if Theta* condition not met or no grandparent
            tentative_g = g_score[current] + _distance(neighbor, current)
            if tentative_g < g_score.get(neighbor, float('inf')):
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f_score[neighbor] = tentative_g + _heuristic(neighbor, goal)
                heapq.heappush(open_set, (f_score[neighbor], neighbor))
                
    raise ValueError(f"No path exists from {start} to {goal}")

def _heuristic(a, b):
    """
    Purpose: Calculate Euclidean heuristic distance between two cells.
    Inputs: a, b (tuple): Cell coordinates.
    Outputs: float: Distance.
    """
    return math.sqrt((a[0] - b[0])**2 + (a[1] - b[1])**2)

def _distance(a, b):
    """
    Purpose: Calculate Euclidean distance between two cells.
    Inputs: a, b (tuple): Cell coordinates.
    Outputs: float: Distance.
    """
    return math.sqrt((a[0] - b[0])**2 + (a[1] - b[1])**2)

def _reconstruct_path(came_from, current):
    """
    Purpose: Reconstruct the path from came_from dictionary.
    Inputs:
        came_from (dict): Mapping of cell to parent cell.
        current (tuple): Goal cell.
    Outputs:
        list: List of cells from start to goal.
    """
    path = [current]
    while current in came_from:
        current = came_from[current]
        path.append(current)
    path.reverse()
    return path
