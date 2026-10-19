import time
import matplotlib.pyplot as plt
from IPython.display import display, clear_output

class MazeVisualizer:
    """Contains functions used to visualize and plot mazes

    Attributes:
        rows (int): Number of rows in the maze.
        cols (int): Number of columns in the maze.
    """
    def initialize_plot(self, rows, cols):
        """Initialize the figure"""

        plt.figure(figsize = (rows, cols))
        # show borders
        for row in (0, rows):
            plt.hlines(row, 0, cols, colors="0")
        for col in (0, cols):
            plt.vlines(col, 0, rows, colors="0")
        # Set limits and aspect ratio
        margins = 0.2
        plt.xlim(-margins, cols + margins)
        plt.ylim(-margins, rows + margins)

    def represent_cell(self, rows, cell, color='grey'):
        """Color a cell in the grid visualization"""
        x = cell[1]
        y = rows - cell[0] - 1
        plt.fill_between([x, x + 1], [y, y], [y + 1, y + 1], color=color)

    def visualize_starting_point(self, rows, cell, color='grey'):
        """Color a cell in the grid visualization"""
        margins = 0.2
        x = cell[1]
        y = rows - cell[0] - 1
        plt.fill_between([x + margins, x + 1 - margins], [y + margins, y + margins], [y + 1 - margins, y + 1 -  margins], color=color)

    def show_step(self, plot_size):
        """Shows the plot step by step"""

        fig = self.resize_plot(plot_size)
        display(fig)
        time.sleep(0.5)
        clear_output(wait=True)

    def wall_plot(self, move, rows, cols, position, action = 'a'):
        """Plots a horizontal or vertical wall segment between two cells.

        Args:
            position (tuple): Current cell's coordinates.
            action (str): 'a' to add wall, 'r' to remove it.
        """
        if action == 'r':
            color = 'lightgrey'
        else:
            color = 'black'

        if move in [(1,0), (-1,0)]:
            if move == (1,0): #up
                y = rows - position[0] - 1
            else: #down
                y = rows - position[0]
            x_min = position[1]
            plt.hlines(y, x_min, x_min + 1, color = color)

        else: #right
            if move == (0,1):
                x = position[1] + 1
            else: #left
                x = position[1]
            y_min = rows - position[0] - 1
            plt.vlines(x, y_min, y_min + 1, color = color)
        return

    def show_maze(self, rows, cols, start, wall_dict, game = False):
        """From Wall dictionaty, plots the entire maze

        Args:
            start (tuple): coordinates of the origin cell
            wall_dict (dict): dictionary containing cells and the directions where wall are placed
        """
        
        '''
        fig = plt.figure(figsize = (rows, cols))
        plt.fill_between([0, cols], [0,  0], [rows, rows], color = 'lightgrey')
        plt.hlines(0, 0, cols, color =  'black')
        plt.vlines(0, 0, rows, color =  'black')
        self.visualize_starting_point(rows, start, 'red')

        for key, value in wall_dict.items():
            for sub_key in value.keys():
                if value[sub_key] == 1: # if there is a wall

                    if  sub_key == (1, 0): #up
                            y = (rows - 1) - key[0] + sub_key[0]
                            x_min = key[1]
                            plt.hlines(y, x_min, x_min + 1, color =  'black')

                    if sub_key == (0, 1): # right
                            x = key[1] + 1
                            y_min = (rows - 1) - key[0] + sub_key[0]
                            plt.vlines(x, y_min, y_min + 1, color =  'black')
        # Set limits and aspect ratio
        margins = 0.2
        plt.xlim(-margins, cols + margins)
        plt.ylim(-margins, rows + margins)
        return fig
        '''
        
        fig = plt.figure(figsize = (cols, rows))
        plt.gca().set_aspect('equal')
        plt.fill_between([0, cols], [0,  0], [rows, rows], color = 'lightgrey')
        
        # Bordi esterni completi
        plt.hlines([0, rows], 0, cols, color = 'black')
        plt.vlines([0, cols], 0, rows, color = 'black')
        
        self.visualize_starting_point(rows, start, 'red')

        for key, value in wall_dict.items():
            for sub_key in value.keys():
                if value[sub_key] == 1: # if there is a wall

                    if  sub_key == (1, 0): #up
                            y = (rows - 1) - key[0] + sub_key[0]
                            x_min = key[1]
                            plt.hlines(y, x_min, x_min + 1, color =  'black')

                    if sub_key == (0, 1): # right
                            x = key[1] + 1
                            y_min = (rows - 1) - key[0] + sub_key[0]
                            plt.vlines(x, y_min, y_min + 1, color =  'black')
                            
        # Set limits and aspect ratio
        margins = 0.2
        plt.xlim(-margins, cols + margins)
        plt.ylim(-margins, rows + margins)
        
        if game:
            return fig, wall_dict

        
    def resize_plot(self, plot_size):
        """Reisize the plot beore dispayiing it
        Arg:
            plot_size (tuple): (width, height) in inches"""
        # Get the current figure
        fig = plt.gcf()
        # Resize it (in inches)
        fig.set_size_inches(plot_size)
        return fig