import random
from maze_initializer import MazeInitializer

class Wilson(MazeInitializer):
    """Contains all function about Wilson generation algorithm
    Takes MazeInitializer as parent from which obtains maze Initialization functions and parametes

    Attributes:
        rows (int): Number of rows in the maze.
        cols (int): Number of columns in the maze.
    """

    def __init__(self, rows, cols, step_by_step = None, visualizer = None,  plot_size = (3.5, 3.5)):
        """Gets all parameters from the parent
        Args:
            step_by_step (bool): visualize step by step the generation of the maze. Default is None.
            visualizer (class): class of visualizing functions
            """
        super().__init__(rows, cols, step_by_step, visualizer, plot_size) # all parent parameters became class parameters
        self.path_mined = []



    def next_cell(self, current_cell, available_squares):
        """Chooses a cell from a given set or list of cells
        Args:
            current_cell (tuple): current cell
            available_squares (list or set): list or set of cells from which choose the next cell
        Return:
            next_cell (tuple): coodinated of the next cell
        """
        cells_choice = self.neighbourhood(current_cell, available_squares) # retrieves neighbours present in the given set or list
        next_cell = random.choice(cells_choice) # randomly chooses the cell

        if self.step_by_step:
                self.visualizer.represent_cell(self.rows, next_cell) # show the cell in the plot
                self.visualizer.show_step(self.plot_size)

        return next_cell

    def cycle_hunter(self, next_cell, path):
        """Wheter a cycle is generated, it removes it
        Args:
            next_cell (tuple): coordinates of the next step
            path (list): list of all steps made until here from the path miner function
        Returns:
            path (list): list of the path after cycle is removed"""

        if next_cell in path:
            path_index = path.index(next_cell) # retirives the index in the path
            if self.step_by_step:
                for step in path[path_index + 1:]:
                    self.visualizer.represent_cell(self.rows, step, color = 'white') # recolor all elements until the root of the cycle

            path = path[:path_index] # removes all elements until the root of the cycle
        return path


    def path_miner(self, start):
        """Created a path from the start cell until it reaches any other cell altrady visited (not in the creating path)
        Arg:
            start (tuple): coordinates of the starting cell chosen using starting_position function
        Return:
            path (list): list of mined path
        """
        if self.step_by_step == True:
            self.visualizer.represent_cell(self.rows, start, 'lightgrey')

        next_step = self.next_cell(start, self.grid) # defines the next step
        path = [start, next_step] # initializes the path list

        while next_step not in self.visited_cells: #until we get a visited cell
            start = next_step
            next_step = self.next_cell(start, self.grid) #randomly choice a new position in the neighbourhood of start

            #check if cicles are present
            path = self.cycle_hunter(next_step, path) # checks and remove any cycle
            path.append(next_step) # append the root of the cycle

        if self.step_by_step == True:
            for cell in path:
                self.visualizer.represent_cell(self.rows, cell, 'lightgrey')
        return path

    def place_wall(self, current_path):
        """Places the wall where it finds already visited neighbours
        Args:
            current_path (list): list of all mined path
        """

        path = current_path
        previous_step = path[-1] #sets the previous step as the last position found to maintain a passage open

        path = path[:-1] # removes the last element which is the cell that connects the mined path with the visited cells

        for position in path[::-1]: # inverts the path to start from the origin of the mined path
            if position not in self.visited_cells:
                self.visited_cells.add(position)  #if the position is not visited yet, mark it as visited

            neighbours = self.neighbourhood(position, self.visited_cells) # define neighbourhood
            random.shuffle(neighbours) # shuffle the neighbours to not start always the same direction (this avoids horizontal or vertical bias)

            for neigh in neighbours:
                if neigh != previous_step: # leaves opened the passage
                    move = self.retrieve_move(position, neigh) # retrives the necessaty move to go from position to the neighbour
                    self.maze_map = self.update_maze_map(position, neigh, move, self.maze_map) #update maze_map

            previous_step = position # it considers the last step as the previous of the next one

        if self.step_by_step == True:
            self.visualizer.show_step(self.plot_size)

    def main(self):
        """Main function. It generate the maze using all other functions"""

        # Generated all necessary lists and dictionaries
        self.grid, self.maze_map, self.neighbour_caches = self.create_grid(self.step_by_step, self.visualizer)

        free_positions = self.grid.copy()
        end, free_positions = self.start_position(free_positions) # extract origin and remove it from the next possible choices
        self.visited_cells.add(end)

        # define end and include it in the final path
        if self.step_by_step:
            self.visualizer.represent_cell(self.rows, end, 'lightgrey')

        self.start, free_positions = self.start_position(free_positions) # first cell from which start mining
        current_path = self.path_miner(self.start) # return the new path that have to be inclused in the visited list
        self.place_wall(current_path) # place walls

        free_positions =self.free_cells(free_positions, current_path) # retrieve remaining free cells

        total_cells = len(self.grid)
        while len(self.visited_cells) != total_cells:

            next_cell, free_positions = self.start_position(free_positions) # define starting position of new mining path
            current_path = self.path_miner(next_cell) # finds new mining path
            self.place_wall(current_path) # places walls
            free_positions = self.free_cells(free_positions, current_path) # finds not visited cells

        if self.step_by_step:
            self.visualizer.visualize_starting_point(self.rows, self.start, 'red') # visualize origin of the maze
        return

