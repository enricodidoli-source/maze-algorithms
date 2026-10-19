import random
import time
import matplotlib.pyplot as plt
from src.wilson import Wilson
from src.aldous_broder import Aldous_Broder
from src.prim import Prim
from src.recursive_backtracking import Recursive_Backtracking
from src.eller import Eller
from maze_metric_retriever import dead_ends, intersections  

class MazeGenerator:
    """Contains all necessary functions to generate Mazes and data on the generated maze

    Attributes:
        rows (int): Number of rows in the maze.
        cols (int, optional): Number of columns. Defaults to rows
        algorithm (str): Name of the choosen algorithm. Defaults to Wilson
            algorithms allowed:
                    - Aldous_Broder
                    - Wilson
                    - Prim
                    - Recursive_Backtracking
                    - Eller
    """
    def __init__(self, visualizer, solver = None):

        if visualizer is None: # class to visualize Mazes
            raise ValueError("Missing Visualizer Class")

        if solver is None: # Class to solve Mazes
            print(f'Alert: missing Solver class')

        self.vis = visualizer
        self.sol = solver


    def maze_alg(self, algorithm='Wilson'):
        """Factory function to return the correct maze generator class."""
        if algorithm == 'Wilson':
            return Wilson

        elif algorithm == 'Aldous_Broder':
            return Aldous_Broder

        elif algorithm == 'Prim':
            return Prim

        elif algorithm == 'Recursive_Backtracking':
            return Recursive_Backtracking

        elif algorithm == 'Eller':
            return Eller

        else:
            raise ValueError(f"Unknown algorithm: {algorithm}")

    def maze_generation(self, rows: int = 10, cols: int = None, seed:int = None, step_by_step:bool = False,
                        algorithm: str = 'Wilson', plot_size: tuple = (3.5, 3.5), game = False):
        """Generates a maze and displays it visually unless step_by_step is True.

        Args:
            step_by_step (bool, optional): Whether to visualize each step. Defaults to False.
        """
        if cols is  None: # if number of columns is not defined, then the maze is NxN
            cols = rows
        if seed is not None:
            random.seed(seed)

        vis = self.vis # rename visualizer class

        MazeClass = self.maze_alg(algorithm) # returns the algorithm class

        maze = MazeClass(rows, cols, step_by_step = step_by_step, visualizer = vis, plot_size = plot_size)
        maze.main() #generate the maze

        if step_by_step == False: # if true shows the generation step by step else it plots only the final maze woking on maze_map
            if game: 
                fig, wall_dict = vis.show_maze(rows = rows, cols = cols, start = maze.start, wall_dict = maze.maze_map, game = True) # plots the maze using visualizer class functions
                # Get the current figure
                fig = vis.resize_plot(plot_size)
                return fig, wall_dict 

            else:
                fig = vis.show_maze(rows, cols, maze.start, maze.maze_map) # plots the maze using visualizer class functions
                # Get the current figure
                fig = vis.resize_plot(plot_size)
                plt.show()
                        
        return 


    def maze_and_solution(self, rows: int = 10, cols:int = None, seed: int = None, algorithm: str = 'Wilson',
                          show_solution:bool = True, plot_size: tuple = (3.5, 3.5)):
        """Generate maze and find solution using A* algorithm"""
        if cols is  None:
            cols = rows
        if seed is not None:
            random.seed(seed)

        # rename visualizer and solver classes
        vis = self.vis # needed to show the maze
        sol = self.sol # needed to find and to show the maze solution

        MazeClass = self.maze_alg(algorithm)

        maze = MazeClass(rows, cols, visualizer = vis)
        maze.main()

        if show_solution == False:
            vis.show_maze(rows, cols, maze.start, maze.maze_map)
            fig = vis.resize_plot(plot_size)
            plt.show()
            return
        # find solution path and retrieve metrics from the A* agent
        results = sol.find_solution(rows, cols, maze.maze_map, maze.movements)

        # shows the path
        sol.show_solution(rows, cols, maze.start, maze.maze_map, results, visualizer = vis)
        fig = vis.resize_plot(plot_size)
        plt.show()
        return


    def agent_metrics(self, rows: int = 10, cols:int = None, seed: int = None, algorithm: str = 'Wilson', visualization: bool = False, plot_size: tuple = (3.5, 3.5)):
        """Generate maze, find solution using A* algorithm and retrieve all data

        Args:
            visualization (bool): Shows the maze and the solution. Defaults to False.

        Returns:
            dict: A dictionary containing collected metrics:
                - 'steps' (int): Number of steps in the solution path.
                - 'intersections_visited' (int): Number of intersections visited during search.
                - 'dead_ends_visited' (int): Number of dead ends visited during search.
                - 'total_cells_visited' (int): Total number of unique cells visited.
        """
        if cols is  None:
            cols = rows

        if seed is not None:
            random.seed(seed)

        vis = self.vis
        sol = self.sol

        MazeClass = self.maze_alg(algorithm)

        maze = MazeClass(rows, cols, visualizer = vis)
        maze.main()
        results = sol.find_solution(rows, cols, maze.maze_map, maze.movements)

        if visualization == True:
            sol.show_solution(rows, cols, maze.start, maze.maze_map, results, visualizer = vis)
            fig = vis.resize_plot(plot_size)
            plt.show()

        results.pop('path') # removes path from metrics since it is not a metric

        return results


    def time_generation_maze(self, rows: int = 10, cols:int = None, seed: int = None, algorithm: str = 'Wilson', visualization: bool = False, plot_size: tuple = (3.5, 3.5)):
        """Generate the Maze and computes the Generation Time

        Args:
            visualization (bool): Shows the maze. Defaults to False.

        Return:
            Generation time (int)
        """
        if cols is  None:
            cols = rows
        if seed is not None:
            random.seed(seed)

        vis = self.vis
        sol = self.sol

        MazeClass = self.maze_alg(algorithm)
        maze = MazeClass(cols, rows, step_by_step = False)

        start = time.time() # store the starting time
        maze.main()
        generating_time = (time.time() - start)*1000 # compute the generation time in ms

        if visualization == True: # if True shows the final maze, else it only returns the generation time
            vis.show_maze(rows, cols, maze.start, maze.maze_map)
            fig = vis.resize_plot(plot_size)
            plt.show()

        return generating_time



    def closed_paths(self, rows: int = 10, cols:int = None, seed: int = None, algorithm: str = 'Wilson', visualization: bool = False, plot_size: tuple = (3.5, 3.5)):
        """Generates the Maze and computes the number Dead Ends

        Args:
            visualization (bool): Shows the maze. Defaults to False.

        Return:
            Number of Dead Ends (int)
        """
        if cols is  None:
            cols = rows
        if seed is not None:
            random.seed(seed)

        vis = self.vis

        MazeClass = self.maze_alg(algorithm)
        maze = MazeClass(rows, cols)

        maze.main()

        closed = dead_ends(maze.maze_map) # computes dead ends using maze_map
        if visualization == True:
            vis.show_maze(rows, cols, maze.start, maze.maze_map)
            fig = vis.resize_plot(plot_size)
            plt.show()

        return closed

    def junctions(self, rows: int = 10, cols:int = None, seed: int = None, algorithm: str = 'Wilson', visualization: bool = False, plot_size: tuple = (3.5, 3.5)):
        """Generates the Maze and computes the number Intersections

        Args:
            visualization (bool): Shows the maze. Defaults to False.

        Return:
            Number of Intersections (int)
        """
        if cols is  None:
            cols = rows
        if seed is not None:
            random.seed(seed)

        vis = self.vis

        MazeClass = self.maze_alg(algorithm)
        maze = MazeClass(rows, cols)

        maze.main()

        inters = intersections(maze.maze_map) # computes intersections using maze_map
        if visualization == True:
            vis.show_maze(rows, cols, maze.start, maze.maze_map)
            fig = vis.resize_plot(plot_size)
            plt.show()
        return inters
