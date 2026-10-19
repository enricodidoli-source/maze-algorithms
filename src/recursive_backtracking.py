import random
from maze_initializer import MazeInitializer

class Recursive_Backtracking(MazeInitializer):
    """Contains all function about Aldous-Broder generation algorithm
    Takes MazeInitializer as parent from which obtains maze Initialization functions and parametes

    Attributes:
        rows (int): Number of rows in the maze.
        cols (int): Number of columns in the maze.
    """
    def __init__(self, rows, cols, step_by_step = None,  visualizer = None,  plot_size = (3.5, 3.5)):
        """Gets all parameters from the parent
        Args:
            step_by_step (bool): visualize step by step the generation of the maze. Default is None.
            visualizer (class): class of visualizing functions
            """
        super().__init__(rows, cols, step_by_step, visualizer,  plot_size)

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

    def place_wall(self, position, previous_position):
        """Places the wall where it finds already visited neighbours
        Args:
            position (tuple): current cell
            previous_position (tuple): cell from which maintain open the passage
        """
        neighbours = self.neighbourhood(position, self.visited_cells) # define neighbourhood

        for neigh in set(neighbours):
            if neigh != previous_position: # leaves opened the passage
                if neigh in self.visited_cells:
                    move = self.retrieve_move(position, neigh) # retrives the necessaty move to go from position to the neighbour
                    self.maze_map = self.update_maze_map(position, neigh, move, self.maze_map)

        if self.step_by_step:
            self.visualizer.show_step(self.plot_size)
        return

    def main(self):
        """Main function. It generates the maze using all other functions"""

        self.grid, self.maze_map, self.neighbour_caches = self.create_grid(self.step_by_step, self.visualizer)
        free_positions = self.grid.copy()

        self.start, free_cells = self.start_position(free_positions, color = 'red') # Choose starting positin

        stack = [self.start]  # Stack for backtracking
        self.visited_cells.add(self.start)

        while len(stack) != 0:
            current_cell = stack[-1]  # Peek at top of stack
            neighbours = self.neighbourhood(current_cell, free_positions) # get unvisited neighbors
            unvisited_neighbours = []

            for neigh in neighbours:
                if neigh not in self.visited_cells:
                    unvisited_neighbours.append(neigh)

            if len(unvisited_neighbours) != 0:
                next_cell = self.next_cell(current_cell, unvisited_neighbours) # choose random unvisited neighbor
                self.place_wall(next_cell, current_cell)
                stack.append(next_cell) # add to stack and mark as visited
                self.visited_cells.add(next_cell) # adds the cell to visited cells
                free_positions.remove(next_cell) # remove next cell from the free positions

            else: # if there are no free neighbours available
                backtrack_cell = stack.pop() # Dead end - backtrack

                if self.step_by_step: # Visualize backtracking
                    self.visualizer.represent_cell(self.rows, backtrack_cell, 'red')
                    self.visualizer.show_step(self.plot_size)
                    self.visualizer.represent_cell(self.rows, backtrack_cell, 'lightgrey') # Change back to show it's part of the maze

        if self.step_by_step:
            self.visualizer.visualize_starting_point(self.rows, self.start, 'red')  # Start cell in green
        return
