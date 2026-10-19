import random
from src.maze_initializer import MazeInitializer

class Eller(MazeInitializer):
    """Contains all function about Aldous-Broder generation algorithm
    Takes MazeInitializer as parent from which obtains maze Initialization functions and parametes

    Attributes:
        rows (int): Number of rows in the maze.
        cols (int): Number of columns in the maze.
        cell (tuple): current cell
        next_cell (tuple): next step
        action (str):
            'a' = add the wall
            'r' = remove the wall
    """

    def __init__(self, rows, cols, step_by_step = None, visualizer = None,  plot_size = (3.5, 3.5)):
        """Gets all parameters from the parent
        Args:
            step_by_step (bool): visualize step by step the generation of the maze. Default is None.
            visualizer (class): class of visualizing functions
        """
        super().__init__(rows, cols, step_by_step, visualizer,  plot_size)
        self.set_id = 1
        self.row_sets = {}
        self.neighbour_caches = {}

    def assign_sets(self, row):
        """Assigns unique sets to each cell in the row if the cell is not already assigned.
        Arg:
            row (int): i-th row
        """
        new_row = {}
        for col in range(self.cols):
            cell = row, col
            if cell not in self.row_sets:
                new_row[cell] = self.set_id #assign a unique id to each cell
                self.set_id += 1
            else:
                new_row[cell] = self.row_sets[cell] # assign the same id to the same cell in the new dictionary

            if self.step_by_step:
                self.visualizer.represent_cell(self.rows, cell)
        return new_row

    def place_vertical_wall(self, cell, next_cell, action:str = 'a'):
        """Place or remove vertical walls both in maze map and in plot (is step_by_step is True)"""

        wall_dict = self.maze_map
        #updates maze map for both adiacent cells
        wall_dict = self.update_sub_dict(wall_dict, cell, (0, 1), action)
        wall_dict = self.update_sub_dict(wall_dict, next_cell, (0, -1), action)

        self.maze_map = wall_dict

        if self.step_by_step:
            self.visualizer.wall_plot((0, 1), self.rows, self.cols, cell, action = action) # places the wall in the plot
            self.visualizer.show_step(self.plot_size)

    def place_horizontal_wall(self, cell, next_cell, action:str = 'a'):
        """Place or remove horizontal walls both in maze map and in plot (is step_by_step is True)"""
        wall_dict = self.maze_map

        wall_dict = self.update_sub_dict(wall_dict, cell, (-1, 0))
        wall_dict = self.update_sub_dict(wall_dict, next_cell, (1, 0))

        self.maze_map = wall_dict
        if self.step_by_step:
            self.visualizer.wall_plot((1, 0), self.rows, self.cols, cell) # places the wall in the plot
            self.visualizer.show_step(self.plot_size)

    def merge_sets(self, row):
        """Randomly merges adjacent cells horizontally.
        Arg:
            row (int): determine in which row the generation is"""

        for col in range(self.cols - 1):
            cell = (row, col)
            next_cell = (row, col + 1)

            if self.step_by_step:
                self.visualizer.represent_cell(self.rows, cell, 'grey')
                self.visualizer.represent_cell(self.rows, next_cell, 'red')

            if self.row_sets[cell] != self.row_sets[next_cell]: #checks the two ids. If the two ids are equal no change is needed
                if random.choice([True, False]) == True: # randomly chooses if place a wall or not
                     self.merge_cells(cell, next_cell)

                else:
                    self.place_vertical_wall(cell, next_cell) # if false we do not merge and we set a wall in the middle

            else:
                self.place_vertical_wall(cell, next_cell) # if the ids are equal we do not merge and we add a wall in the middle

        if self.step_by_step:
            self.visualizer.represent_cell(self.rows, next_cell, 'lightgrey')

    def merge_cells(self, cell, next_cell):
        """Merges all cells with the set of cell2 into cell1's set."""
        set1 = self.row_sets[cell] # id1
        set2 = self.row_sets[next_cell] #id2
        self.row_sets[next_cell] = set1 # replace next_cell's id and merge it to cell placing the same id
        for c, set in self.row_sets.items(): # every other cell with the same set of next cell (i.e. have set2), replace its set with set1
            if set == set2:
                self.row_sets[c] = set1

    def group_cells_by_set_id(self, row_sets):
        """
        Groups cells in the current row by their set ID.

        This function takes the cells in the current row and organizes them
        into a dictionary where the keys are set IDs and the values are lists
        of cells that belong to each set.

        Arg:
            row_sets (dict): it contains all cells of a given row assignet to a set_id
        Returns:
            dict: A dictionary mapping set IDs to lists of cell coordinates.
                  Example: {1: [(2, 0), (2, 1)], 2: [(2, 2)]}
        """
        set_members = {}
        for member, set_id in row_sets.items():
            if set_id not in set_members.keys():
                set_members[set_id] = [] # create a list for every new set_id encountered

            set_members[set_id].append(member) # append all cells with the same id

        return set_members

    def _create_vertical_connections(self, row):
        """Ensures each set has at least one vertical connection."""

        set_members = self.group_cells_by_set_id(self.row_sets)

        new_row_sets = {}
        for set_id, members in set_members.items(): # for every set in the row
            if len(members) > 1: # at least one passage open
                k = random.randint(1, len(members) - 1) # number of elements have to be samoled in the set
            else:
                k = 1
            passages = random.sample(members, k) # sample which passages have to remain opened

            for cell in members:
                    r, c = cell

                    if cell not in passages: # place a wall
                        opposite_cell = (r + 1, c)
                        self.place_horizontal_wall(cell, opposite_cell)

                        new_row_sets[opposite_cell] = self.set_id # assignes a new set_id to the cell opposite to the wall
                        self.set_id += 1
                    else:
                        if row != self.rows - 1:  # if it is not the last row
                            new_row_sets[(r + 1, c)] = set_id  # assignes to the opposite passage cell the same set_id

                    if self.step_by_step:
                        self.visualizer.represent_cell(self.rows, cell, 'lightgrey')

        if row != self.rows - 1:
            self.row_sets = new_row_sets

    def final_merge(self):
        """Merge cells in the last row"""

        for col in range(self.cols - 1): # define pairs of cell horizontally
            cell = (self.rows - 1, col)
            next_cell = (self.rows - 1, col + 1)

            if self.row_sets[cell] != self.row_sets[next_cell]: # if set_id s are different, merge them and remove wall, else nothing changes
                self.merge_cells(cell, next_cell)
                self.place_vertical_wall(cell, next_cell, 'r')

            if self.step_by_step:
                self.visualizer.represent_cell(self.rows, cell, 'lightgrey')
                self.visualizer.represent_cell(self.rows, next_cell, 'red')

        if self.step_by_step:
            self.visualizer.represent_cell(self.rows, next_cell, 'lightgrey')

    def main(self):
        """Main function. It generates the maze using all other functions"""

        self.grid, self.maze_map, self.neighbour_caches = self.create_grid(self.step_by_step, self.visualizer)
        self.start = (0, 0)

        for row in range(self.rows):
            if row == 0:
                self.row_sets = self.assign_sets(row) # first set_id assignement

            self.merge_sets(row)

            if row < self.rows - 1: # until last row
                self._create_vertical_connections(row)

            else:
                self.final_merge()

        if self.step_by_step:
            self.visualizer.visualize_starting_point(self.rows, self.start, 'red')  # Start cell in green
        return



