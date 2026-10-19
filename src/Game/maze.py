import os
import matplotlib.pyplot as plt
import numpy as np
import random
import pandas as pd
import sys

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, '..', '..'))
src_dir = os.path.join(project_root, 'src')

for path in [project_root, src_dir]:
    if path not in sys.path:
        sys.path.append(path)

from src.maze_generator import MazeGenerator 
from src.maze_visualizer import MazeVisualizer 


class MazeGame:
    def __init__(self, rows, cols, algorithm, plot_size):
        self.rows = rows
        self.cols = cols
        self.start = (self.rows - 1, 0)
        self.end = (0, cols - 1)
        self.play_movements = {'up': (1, 0), 'down': (-1, 0) , 'right': (0, 1), 'left': (0, -1)}
        self.fig, self.ax, self.wall_dict = None, None, None
        
        self._generate_maze(algorithm, plot_size)
        self.previous_cell = self.start
        self.corridors, self.dead_ends, self.intersection, self.visited_cells = 0, 0, 0, 0
        self.unique_cells = set()
        
    def _generate_maze(self, algorithm, plot_size):
        vis = MazeVisualizer()
        gen = MazeGenerator(visualizer = vis)
        self.fig, self.wall_dict = gen.maze_generation(self.rows, self.cols, step_by_step=False, algorithm = algorithm, plot_size = plot_size, game = True)
        self.ax = self.fig.gca()
        self._show_character(self.start, color = 'blue')
        self._show_cell(self.end, color = 'yellow')

    def _count_walls(self, position_walls):
        c = 0
        for move, is_wall in position_walls.items():
            if is_wall == 1:
                c += 1
        return c
    
    def _classify_cell(self, position_walls):
        c = self._count_walls(position_walls)
        if c == 2:
            self.corridors += 1
        elif c == 3:
            self.dead_ends += 1
        else:
            self.intersection += 1
            
    def _reverse_cell(self, cell):
        return (self.rows - cell[0] - 1, cell[1])

    def _show_character(self, cell, color = 'lightgrey'):
        x = cell[1]
        y = cell[0]
        self.ax.fill_between(x = [x + 0.2, x + 0.8], y1 = [y + 0.8, y + 0.8], y2 = [y + 0.2, y + 0.2], color = color)

    def _show_cell(self, starting_cell, color = 'lightgrey'):
        old_x = starting_cell[1]
        old_y = starting_cell[0]
        self.ax.fill_between( x = [old_x + 0.15, old_x + 0.85], y1 = [old_y + 0.85, old_y + 0.85],  y2 = [old_y + 0.15, old_y + 0.15] , color = color)

    def show_stats(self):
        print(f'You played {self.visited_cells} moves')
        print(f'- Unique cells visited: {len(self.unique_cells)}\n- Corridors: {self.corridors}\n- Intersections: {self.intersection}\n- Dead Ends: {self.dead_ends}')
        
    def play_move(self, next_move):
        starting_cell = self.previous_cell
        
        if starting_cell == self.end:
            print('You already completed the game. Start new trial!')
            return self.fig

        move = self.play_movements[next_move]
                   
        next_position = (int(starting_cell[0]) + int(move[0]) , int(starting_cell[1]) + int(move[1]))

        possible_cells =  self.wall_dict.keys()
        reversed_cell = self._reverse_cell(starting_cell)
        position_walls = self.wall_dict[reversed_cell]
              
        wall = bool(position_walls[move])
        if wall:
            print('There is a Wall in that direction. Try Again!')
            return self.fig

        self._show_character(next_position, color = 'blue')

        if starting_cell == self.start:
            color = 'pink'
        else:
            color = 'lightgrey'
            
        self._show_cell(starting_cell, color = color)
        
        self.previous_cell = next_position
        self.visited_cells += 1

        if next_position not in self.unique_cells:
            self.unique_cells.add(next_position)
    
            reversed_next = self._reverse_cell(next_position)
            position_walls_next = self.wall_dict[reversed_next]
            self._classify_cell(position_walls_next)
        
        if next_position == self.end:
            self._show_character(self.end, color = 'green')
            self.show_stats()
            print('Awesome! You beat the maze')
        else:
            self.show_stats()
        return self.fig

