import random
from src.maze_initializer import MazeInitializer

class Aldous_Broder(MazeInitializer):
    """Contains all function about Aldous-Broder generation algorithm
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
        super().__init__(rows, cols, step_by_step, visualizer,  plot_size)


    def next_cell(self, current_cell):
        """Chooses a cell from the grid.
        Args:
            current_cell (tuple): current cell
        Return:
            next_cell (tuple): coodinates of the next cell
        """
        neighbours = self.neighbourhood(current_cell, self.grid) # retrieves neighbours present in the given set or list
        next_cell = random.choice(neighbours) # randomly chooses the cell

        if self.step_by_step:
            self.visualizer.represent_cell(self.rows, next_cell, 'lightgrey') # show the cell in the plot
            self.visualizer.show_step(self.plot_size)

        return next_cell

    def place_wall(self, position, previous_position):
        """Places the wall where it finds already visited neighbours
        Args:
            current_path (list): list of all mined path
        """

        neighbours = self.neighbourhood(position, self.grid) # define neighbourhood
        random.shuffle(neighbours) # shuffle the neighbours to not start always the same direction

        for neigh in neighbours:
            if neigh != previous_position: # leaves opened the passage
                if neigh in self.visited_cells:
                    move = self.retrieve_move(position, neigh) # retrives the necessaty move to go from position to the neighbour
                    self.maze_map = self.update_maze_map(position, neigh, move, self.maze_map) # update the maze_map

        if self.step_by_step:
            self.visualizer.show_step(self.plot_size)

    def main(self):
        """Main function. It generates the maze using all other functions"""

        # Generated all necessary lists and dictionaries
        self.grid, self.maze_map, self.neighbour_caches = self.create_grid(self.step_by_step, self.visualizer)

        self.start = random.choice(list(self.grid))
        previous_position = self.start # leaves open the passage of the step before

        total_cells = len(self.grid)
        while len(self.visited_cells) < total_cells:

            next_position = self.next_cell(previous_position)
            if next_position not in self.visited_cells:
                self.visited_cells.add(next_position) # if next cell is not visited, it marks the cell as visited
                self.place_wall(next_position, previous_position)

                if self.step_by_step:
                    self.visualizer.represent_cell(self.rows, next_position, 'lightgrey') # show the cell in the plot

            else:
                if self.step_by_step:
                    self.visualizer.represent_cell(self.rows, next_position, color = 'red') # show the step
                    self.visualizer.show_step(self.plot_size)
                    self.visualizer.represent_cell(self.rows, next_position, 'lightgrey') # shows the visited cell

            previous_position = next_position
        if self.step_by_step:
            self.visualizer.visualize_starting_point(self.rows, self.start, 'red')
        return

