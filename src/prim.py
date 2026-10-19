import random
from maze_initializer import MazeInitializer

class Prim(MazeInitializer):
    """Contains all function about Prim generation algorithm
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
        super().__init__(rows, cols, step_by_step, visualizer, plot_size)


    def place_wall(self, position, previous_position):
        """Places the wall where it finds already visited neighbours
        Args:
            position (tuple): current cell
            previous_position (tuple): cell from which maintain open the passage
        """
       #if the position is not visited yet, mark it as visited
        neighbours = self.neighbourhood(position, self.grid )# define neighbourhood
        random.shuffle(neighbours) # shuffle the neighbours to not start always the same direction

        for neigh in neighbours:
            if neigh != previous_position: # leaves opened the passage
                if neigh in self.visited_cells:
                    move = self.retrieve_move(position, neigh) # retrives the necessaty move to go from position to the neighbour
                    self.maze_map = self.update_maze_map(position, neigh, move, self.maze_map)
        return

    def check_frontier(self, frontier, neighbours):
        """Retrieve which cells have to be included in frontier set
        Args:
            frontier (set): set of cells that are neighours of a visited cell
            neighbours (set or list): set or list of all neighbour of a given cell
        Returns:
            frontier (set): updated frontier
            """
        for neigh in neighbours:
            if neigh not in self.visited_cells:
                frontier.add(neigh)

                if self.step_by_step:
                    self.visualizer.represent_cell(self.rows, neigh, color = 'grey')
                    self.visualizer.show_step(self.plot_size)
        return frontier

    def main(self):
        """Main function. It generates the maze using all other functions"""

        frontier = set()
        self.grid, self.maze_map, self.neighbour_caches = self.create_grid(self.step_by_step, self.visualizer)
        free_positions = self.grid.copy() # set the initial non visited positions

        self.start, free_positions = self.start_position(free_positions, color = 'lightgrey') # extract origin and remove it from the next possible choices
        self.visited_cells.add(self.start)

        if self.step_by_step:
            self.visualizer.show_step(self.plot_size)

        neighbours = self.neighbourhood(self.start, free_positions) # find neighbours of the origin
        frontier = self.check_frontier(frontier, neighbours) # updates the frontier

        while len(frontier) != 0: # until the frontier is empty

            next_position, frontier = self.start_position(frontier, color = 'lightgrey') # new step
            self.visited_cells.add(next_position)
            visited_neighbours = self.neighbourhood(next_position, self.visited_cells)

            passage = random.choice(visited_neighbours) # randomly chooses a cell from which maintain open the passage
            self.place_wall(next_position, passage) # places walls

            neighbours = self.neighbourhood(next_position, self.grid) # find neighbours of the current cell
            frontier = self.check_frontier(frontier, neighbours) # updates the frontier

        if self.step_by_step:
            self.visualizer.visualize_starting_point(self.rows, self.start, 'red')
        return

