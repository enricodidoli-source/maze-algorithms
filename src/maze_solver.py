import time
import matplotlib.pyplot as plt
from queue import PriorityQueue
from maze_metric_retriever import dead_ends, intersections         

class MazeSolver:
    """Contains all functions needed to solve and show the solution of a maze

    Attributes:
        rows (int): Number of rows in the maze.
        cols (int): Number of columns in the maze.
        movements: one step directions:
                (1, 0): UP
                (-1, 0): DOWN
                (0, 1): RIGHT
                (0,-1): LEFT
    """


    def find_solution(self, rows, cols, maze_map, movements):
        """Finds the solution path using A* algorithm and compute metrics about Agent solution

        Args:
            maze_map (dict of dict): Each key is a cell (a coordinate tuple (row, col)), and its value is another dictionary
                that shows whether there's a wall or passage in each direction.
                Example: {(0, 0): {(-1, 0): 1, (1, 0): 0, (0, -1): 1, (0, 1): 0},...}  Cell at (0, 0)

        Returns:
            results (dict):
                'path': solution path
                'steps': steps needed to find solution
                'intersections_visited': visited_intersections
                'ratio_intersections': percentage of intersections visited over the total intersections
                'dead_ends_visited': visited_dead_ends
                'ratio_dead_ends': percentage of dead ends visited over the total dead ends
                'ratio_cells_visited': number of visited cells over the total number of cells in the maze
        """

        def h(cell, goal):
            """Manhattan distance between the current cell and the goal cell

            Args:
                cell (touple): current cell coordinates
                goal (touple): goal cell coordinates

            Returns:
                Manhattan distance (int)
            """
            x, y = cell
            x1, y1 = goal
            return abs(x - x1) + abs(y - y1)

        def count_neighbors(cell, maze_map, movements):
            """Count the number of valid neighbours (open passages) for a cell

            Returns (int): number of valid neighbours
            """
            count = 0
            for d in movements:
                if maze_map[cell][d] == 0:  # if cell has an open passage
                    count += 1
            return count

        def classify_cell(cell, maze_map, movements):
            """Classify a cell as corridor, intersection, or dead end"""
            neighbor_count = count_neighbors(cell, maze_map, movements) # number of valid neighbours
            if neighbor_count == 1:
                return 'dead_end'
            elif neighbor_count == 2:
                return 'corridor'
            elif neighbor_count >= 3:
                return 'intersection'


        def a_star(rows, cols, maze_map, movements):
            """Finds the solution path and computes the metrics of the solution"""

            starting_time = time.time()
            steps = 0
            goal = (rows - 1, cols - 1) # goal cell is the bottom right corner of the maze
            start = (0, 0) # Start cell is the top left corner of the maze
            grid = maze_map.keys() # set of all cells in the maze

            # Tracking variables for intersections and dead ends
            visited_intersections = 0
            visited_dead_ends = 0
            visited_cells = set()

            # Initialize g_score and f_score for each cell in the maze
            g_score = {}
            for cell in grid:
                g_score[cell] = float('inf') # represents the cost from the start node to the current cell
            g_score[start] = 0

            f_score = {}
            for cell in grid:
                f_score[cell] = float('inf') # estimates the total cost of the cheapest path through a cell
            f_score[start] = h(start, goal)

            # Priority queue to store open cells, ordered by f_score
            open_set = PriorityQueue() # track which node to explore next. It prioritizes nodes with the lowest f-score
            open_set.put((f_score[start], h(start, goal), start))

            aPath = {}

            while not open_set.empty():
                steps += 1
                currCell = open_set.get()[2] # currCell = start

                # Track visited cells and classify them
                if currCell not in visited_cells:
                    visited_cells.add(currCell)
                    cell_type = classify_cell(currCell, maze_map, movements) # classifies the cell to update the metrics

                    if cell_type == 'intersection':
                        visited_intersections += 1
                    elif cell_type == 'dead_end':
                        visited_dead_ends += 1

                if currCell == goal:
                    break

                # Check adjacent cells
                for d in movements:
                    if maze_map[currCell][d] == 0: # if thee is a passage
                        if d == (0, 1):
                            childCell = (currCell[0], currCell[1] + 1)
                        elif d == (0, -1):
                            childCell = (currCell[0], currCell[1] - 1)
                        elif d == (1, 0):
                            childCell = (currCell[0] - 1, currCell[1])
                        elif d == (-1, 0):
                            childCell = (currCell[0] + 1, currCell[1])

                        temp_g_score = g_score[currCell] + 1
                        temp_f_score = temp_g_score + h(childCell, goal)

                        # Check if the new path of the adjacent cell is better
                        if temp_f_score < f_score[childCell]:
                            g_score[childCell] = temp_g_score
                            f_score[childCell] = temp_f_score
                            open_set.put((temp_f_score, h(childCell, goal), childCell))
                            aPath[childCell] = currCell

            # Reconstruct the forward path from start to target
            fwdPath = {}
            cell = goal
            while cell != start:
                fwdPath[aPath[cell]] = cell # dict of current_cell: next_cell
                cell = aPath[cell]

            solution_time = (time.time() - starting_time)*1000

            total_dead_ends = dead_ends(maze_map)
            total_intersections = intersections(maze_map)
            
            # Return additional statistics
            return {
                'path': fwdPath,
                'steps': steps,
                'intersections_visited': visited_intersections,
                'total_intersections': total_intersections,
                'dead_ends_visited': visited_dead_ends,
                'total_dead_ends': total_dead_ends,
                'ratio_cells_visited': (len(visited_cells)/(rows*cols))*100,
                'solution_time': solution_time
            }

        results = a_star(rows, cols, maze_map, movements)
        return results

        # plot the solution line
    def show_solution(self, rows, cols, start, maze_map, results, visualizer):
        """Shows the maze and the solution path

        Args:
            start (tuple): coordinate of the origin if the maze generation
            maze_map (dict of dict): Each key is a cell (a coordinate tuple (row, col)), and its value is another dictionary
                that shows whether there's a wall or passage in each direction.
                Example: {(0, 0): {(-1, 0): 1, (1, 0): 0, (0, -1): 1, (0, 1): 0},...}  Cell at (0, 0)
            results (dict): contains all data obtainded from the agent
                'path': solution path is the only key needed here

            visualizer (class): class of visualizing functions

        """

        def retrieve_move(cell, current_position):
            """Retrieves direction is needed from cell to current cell"""
            row = current_position[0] - cell[0]
            col = current_position[1] - cell[1]

            return (row, col)

        path = results.get('path') # retrieves path from result dict
        visualizer.show_maze(rows, cols, start, maze_map) # shows maze stored in maze_map

        # marks entrance and exit in white
        plt.vlines(0, rows - 1, rows, color = 'white', linewidth = 2)
        plt.vlines(cols, 0, 1, color = 'white', linewidth = 2)

        # plots entrance and exit solution (valid only if the entrance and the exit are (0,0),(row, col))
        y = rows - 1 + 0.5
        plt.hlines(y, -0.2, 0.5)
        y = 0.5
        x_min = cols -0.5
        plt.hlines(y, x_min, x_min + 0.7)

        # extracts keys and values
        for key, value in path.items():
            move = retrieve_move(value, key) #find move
            if move in [(0, 1),(0, -1)]:

                # y doesn't change for both right and left. setted at mid cell
                y = rows - value[0] + 0.5 - 1
                if move == (0, 1): #right
                    x_min = value[1] + 0.5
                else: #left
                    x_min = value[1] - 0.5 # + 0.5 - 1

                plt.hlines(y, x_min, x_min + 1)

            else:
                x = value[1] + 0.5
                if move == (1, 0): #goes up
                    y_min = (rows - 1) - (value[0] + 1) + 0.5
                else: # goes down
                    y_min = (rows - 1) - value[0] - 0.5 + 1

                plt.vlines(x, y_min, y_min + 1)
