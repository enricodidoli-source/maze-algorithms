import random

class MazeInitializer:
    """Contains all functions needed to generate the maze"""

    def __init__(self, rows, cols, step_by_step, visualizer, plot_size):
        if rows <= 0:
            raise ValueError("Rows must be positive")

        self.rows = rows
        self.cols = cols if cols is not None else rows

        if self.cols <= 0:
            raise ValueError("Columns must be positive")

        self.step_by_step = bool(step_by_step)
        self.visualizer = visualizer

        self.movements = [
            (-1, 0),  # UP
            (1, 0),   # DOWN
            (0, -1),  # LEFT
            (0, 1)    # RIGHT
        ]

        self.maze_map = {}
        self.neighbour_caches = {}
        self.visited_cells = set()
        self.plot_size = plot_size

    def create_grid(self, visualization, visualizer):
        """Generate the set of cells of the maze, borders and initial wall_dict

        Args:
            visualization (bool): Whether visualization is wanted. Set to True to show progress
            visualizer: class used to visualize plots

        Returns:
            grid (set): set of all cells present in the maze
            wall_dict (dict): dict of
            neighbours_dict (dict): contains all grid cells as keys and all neighbours of the key as values

        """
        grid = set()
        for i in range(self.rows):
            for j in range(self.cols):
                cell = (i, j)
                grid.add(cell)

        borders = set() # stores which cells are in the border of the maze
        for cell in grid:
            if cell[0] in (0, self.rows - 1) or cell[1] in (0, self.cols - 1):
                borders.add(cell)

        if visualization == True:
            visualizer.initialize_plot(self.rows, self.cols) # initialization of the plot from visualizer class

        wall_dict = self.dict_wall_initializer(grid, borders) # initializes wall dict

        neighbour_caches = self.precompute_neighbours(grid) #precompiute neighbours for every cell in the grid to avoid neighbour computation each time
        return grid, wall_dict, neighbour_caches


    def dict_wall_initializer(self, grid_list, borders):
        """Initialize wall_dict creating a wall provfile for every cell in the grid and placing border walls

        Args:
            grid_list (set): set of all cells
            borders: (set): set of all border cells

        Returns:
            wall_dict: initial wall dictionary
        """

        grid = grid_list.copy()
        base_wall = {(1,0): 0, (-1,0): 0, (0, 1): 0, (0, -1): 0} #up, down, right, left

        wall_dict = {}

        for cell in grid: # for every cell we assign the dictionary of moves
            wall_dict[cell] = base_wall.copy()

        for border_cell in borders: #the elements in self borders have by default some wall
            move_list = set()
            if border_cell[0] == 0: # Top edge
                move = (1,0)
                move_list.add(move)

            if border_cell[0] == self.rows - 1:  # bottom edge
                move = (-1,0)
                move_list.add(move)

            if border_cell[1] == 0:  # left edge
                move = (0, -1)
                move_list.add(move)

            if border_cell[1] == self.cols - 1: # right edge
                move = (0, 1)
                move_list.add(move)


            for move in move_list:
                wall_dict = self.update_sub_dict(wall_dict, border_cell, move) # return the updated sub dictionary with the directions of the wall
        return wall_dict

    def precompute_neighbours(self, grid):
        """Pre-compute all valid neighbors for each cell in the grid

        Returns:
            neighbour_caches (dict): each key is a cell. Each value is the list of neighbours linked to the key
        """
        neighbour_caches = {}

        for cell in grid:
            neighbours = []
            for move in self.movements:
                neighbour = (cell[0] + move[0], cell[1] + move[1])

                # Check bounds instead of using 'in available_squares'
                if neighbour in grid:
                        neighbours.append(neighbour)
            neighbour_caches[cell] = neighbours
        return neighbour_caches

    def neighbourhood(self, cell, set):
        """Retrives neighbours of a cell

        Args:
            cell (tuple): (x,y) coordinates of the cell
            set (set): set of cells

        Returns:
            neighbours of the cell that are already in the second argument
        """

        neighbours = []
        for neigh in self.neighbour_caches[cell]: # retrieves neighbours set from neighbours list
            if neigh in set:
                neighbours.append(neigh)
        return neighbours

       # removes from the available cells the visited cells
    def free_cells(self, current_free_cells, visited_cells):
        """Retrieves cells that are still not visited

        Args:
            current_free_cells: current not not visited cells
            visited_cells: already visited_cells

        Returns:
            free_cells: not visited cells
        """
        current_free_cells = set(current_free_cells)
        visited_cells = set(visited_cells)
        return current_free_cells - visited_cells

    def start_position(self, free_positions, color: str = 'grey'):
        """Chooses new starting position and removes the chosen cell from the free position set
        Arg:
            free_position (list or set): contains all not visited positions
        Returns:
            starting_position (tuple): new start coordinates
            available_list (set): set of no visited cells
        """
        # Choose random index instead of random element
        available_list = list(free_positions)

        #remove the chosen position from the free position. This is done to avoid sampling already visited cells
        random_index = random.randint(0, len(available_list) - 1)
        starting_position = available_list.pop(random_index)

        if self.step_by_step == True:
            self.visualizer.represent_cell(self.rows, starting_position, color) #color the cell
        return starting_position, set(available_list)

    def retrieve_move(self, cell, current_position):
        """Retrieves direction needed to move from cell to current cell"""
        row = current_position[0] - cell[0]
        col = current_position[1] - cell[1]
        return (row, col)

    def update_sub_dict(self, wall_dict, position, move, action:str = 'a'):
        """Updating function. Place or remove a wall from a cell direction

        Args:
            position (tuple): coordinates of the current cell
            move (tuple): Direction of wall ('up', 'down', etc.) as a tuple.
            action (str): remove ('r') or add ('a') a wall. Default add ('a')

        Returns:
            wall_dict: updated wall dictionary
        """
        if action == 'r': #remove
            place = 0
        else:
            place = 1

        # Get the current cell's wall dictionary and make a copy
        if position in wall_dict.keys():
            cell_walls = wall_dict[position].copy()

            # Set wall for this movement direction
            if move in cell_walls:
                cell_walls[move] = place  # Add wall

            wall_dict[position] = cell_walls #replace updated cell_walls into wall_dict
            return wall_dict

    def update_maze_map(self, position, neigh, move, maze_map):
        """Update wall_dict function depending on the move
        Args:
            position (tuple): coordinates of the current cell
            neigh (tupple): coordinates of the neighbour cell
            move (tuple): Direction of wall ('up', 'down', etc.) as a tuple.
        """
        inverse_move = (-move[0], -move[1]) #compute incerse move
        wall_dict = maze_map
        if move[1] == 0: #if the move is up or down
            # current position point of view
            wall_dict = self.update_sub_dict(wall_dict, position, inverse_move) # return the updated sub dictionary with the directions of the wall
            # neigh point of view
            wall_dict = self.update_sub_dict(wall_dict, neigh, move) # return the updated sub dictionary with the directions of the wall

        else: # if the move is left or right
            # current position point of view
            wall_dict = self.update_sub_dict(wall_dict, position, move) # return the updated sub dictionary with the directions of the wall
            # neigh point of view
            wall_dict = self.update_sub_dict(wall_dict, neigh, inverse_move) # return the updated sub dictionary with the directions of the wall

        if self.step_by_step == True:
            self.visualizer.wall_plot(move, self.rows, self.cols, position, action = 'a') # show the change in wall on the plot
        return wall_dict

