import time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import clear_output

class MazeAnalysis:
    """Contains all functions to Generate and Analyse Maze data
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

    def __init__(self, generator):
        self.generator = generator # imports generator class

    def analyse_process_time(self, max_dimension: int = 50, algorithm: str = 'Wilson', plot_results: bool = True, plot_size: tuple = (10, 6)):
        """Analyze generation time for mazes from 2×2 to max_dimension×max_dimension

        Args:
            maze_dimension (int): highest maze dimension (N x N) the function have to generate
            plot_results (bool): Whether to show the data retrieved in a plot

        Returns:
            list of generation times for each maze dimension up to max_dimension
        """

        generator = self.generator
        time_list = []
        benchmark = list(range(max_dimension + 1))[0::25] # benchmarks used for process information

        for dim in range(2, max_dimension):
            generation_time = generator.time_generation_maze(dim, algorithm = algorithm) # generate the maze and retrieves generation time
            time_list.append(generation_time)

            if dim in benchmark:
                  print(f'Progress: {dim}x{dim} maze: -> {generation_time:.2f}')

        x_axis = list(range(2, max_dimension))

        clear_output() # clears process information

        if plot_results: # plots the generation data retrieved
            plt.figure(figsize=(10, 6))
            plt.scatter(x_axis, time_list, alpha=0.7)
            plt.xlabel('Maze Dimension ({nxn)')
            plt.ylabel('Generation Time (ms)')
            plt.title(f'{algorithm} Algorithm: Generation Time over Maze Size')
            plt.grid(True, alpha=0.3)

            plt.tight_layout()
            fig = plt.gcf()
            fig.set_size_inches(plot_size)
            plt.show()
        return time_list



    def time_data_generation(self, dimension: int = 50, iterations: int = 10, algorithms: list = None):
        """Measures generation time across maze sizes 2x2 to dimension x dimension,
            averages over multiple runs, and returns mean times per algorithm.

        Args:
            maze_dimension (int): highest maze dimension (N x N) the function have to generate
            plot_results (bool): Whether to show the data retrieved in a plot

        Returns:
            dict: A dictionary containing collected metrics of the form:
                - 'algorithm_name' (str): list of mean generation times per dimension
        """
        if algorithms is None:
            algorithms = ['Aldous_Broder', 'Wilson', 'Prim',  'Recursive_Backtracking', 'Eller']

        data_dictionary = dict()

        for _, alg in enumerate(algorithms): # for each algorithm specified

            print(f"Processing {alg}...")
            iteration_list = []
            for j in range(iterations): # for K iterations
                print(f'Iteration: {j + 1}')
                iteration_time = self.analyse_process_time(dimension, alg, plot_results=False) # generates data for each iteration
                iteration_list.append(iteration_time) # append the data to a list

            mean_time_list = np.mean(iteration_list, axis=0).tolist()  # Compute mean generation time per maze size across iterations
            data_dictionary[alg] = mean_time_list # assign data retrieved to its algorithm in a dictionary


            print(f'{alg} done!\n')
            time.sleep(1)
            clear_output()
        return data_dictionary

    def comprehensive_algorithm_analysis(self, data_dictionary, plot_size: tuple = (18, 12)):
        """Create both individual plots and combined comparison

        Args:
            data_dictionary (dict): dictonary containing data of time generation of algorithms
        """
        # Create subplot layout: 2x3 (5 individual + 1 combined)
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        fig.suptitle('Comprehensive Maze Algorithm Analysis', fontsize=16)

        colors = ['blue', 'red', 'green', 'orange', 'Black']

        all_data = {}

        # Individual plots
        for alg, mean_data_list in data_dictionary.items():
            i = list(data_dictionary.keys()).index(alg) #retrives index of alg in data_dictionary

            row, col = i // 3, i % 3 # assign to the i-th algorithm a row and a col in the plot
            ax = axes[row, col]

            x_axis = list(range(2, len(mean_data_list) + 2))
            all_data[alg] = (x_axis, mean_data_list) # assign to the list of data its x_axis element list

            ax.scatter(x_axis, mean_data_list, alpha=0.7, color=colors[i], s=20) # alpha=0.7 makes points slightly transparent and Sets point size (small in this case)
            ax.plot(x_axis, mean_data_list, alpha=0.5, color=colors[i], linewidth=1) # linewith modify the thickness of the line
            ax.set_title(f'{alg} Algorithm')
            ax.set_xlabel('Maze Dimension (n×n)')
            ax.set_ylabel('Generation Time (ms)')
            ax.grid(True, alpha=0.3)

        # Combined linear plot
        ax_combined = axes[1, 2]
        for i, (alg, (x_axis, time_list)) in enumerate(all_data.items()):
            x = np.array(x_axis)
            y = np.array(time_list)

            # Scatter plot of actual data
            ax_combined.plot(x, y, alpha=0.8, color=colors[i], linewidth = 2, label=alg)

        ax_combined.set_title('All Algorithms Comparison')
        ax_combined.set_xlabel('Maze Dimension (n×n)')
        ax_combined.set_ylabel('Generation Time (ms)')
        ax_combined.legend()
        ax_combined.grid(True, alpha=0.3)

        plt.xlim(2, len(x_axis) + 1) # from dimension 2 to maximum dimension
        plt.ylim(0, 1000) # from origin to 1 second
        plt.tight_layout()
        fig = plt.gcf()
        fig.set_size_inches(plot_size)
        plt.show()


    def paths_analysis(self, maze_dimension:int = 10 , iterations:int = 10 , analysis = None, algorithm: str = 'Wilson'):
        """Generate Mazes of the same size multiple times and compute metrics

        Args:
            maze_dimension (int): dimension of the maze have to be generated. Defaults is 10
            iterations (int): number of times the maze have to be generated. Defaults is 10
            analysis (str, optional): type of analysis have to be done.
                types of analysisi:
                    - 'd': dead ends
                    - 'x': intersections
                    - 't': generation time
                    - if None: all analysis
        Returns:
            tuple of integers: dead_ends, intersections, time_generation
        or
            integer: analysis result
        """
        
        gen = self.generator # rename the generator class

        if maze_dimension is None or maze_dimension < 2:
            raise ValueError("Maze dimension have to be positive and > 1")

        if analysis is not None:
            results = []
            if analysis == 'd':
                for i in range(iterations):

                    closed_paths_i =  gen.closed_paths(maze_dimension, algorithm = algorithm, visualization=False) # computes dead ends for each iteration
                    results.append(closed_paths_i)

            elif analysis == 'x':
                for i in range(iterations):

                    intersections_i = gen.junctions(maze_dimension, algorithm = algorithm, visualization=False) # computes intersections for each iteration
                    results.append(intersections_i)

            elif analysis == 't':
                for i in range(iterations):

                    time_generation_maze_i = gen.time_generation_maze(maze_dimension, algorithm = algorithm) # computes time generation for each iteration
                    results.append(time_generation_maze_i)

            return results

        else:

            dead_ends = []
            intersections = []
            time_generation = []


            for i in range(iterations):
                closed_paths_i =  gen.closed_paths(maze_dimension, algorithm = algorithm, visualization=False)
                dead_ends.append(closed_paths_i)
                intersections_i = gen.junctions(maze_dimension, algorithm = algorithm, visualization=False)
                intersections.append(intersections_i)
                time_generation_i = gen.time_generation_maze(maze_dimension, algorithm = algorithm)
                time_generation.append(time_generation_i)

            return dead_ends, intersections, time_generation



    def plot_analysis_results(self, results, maze_dimension: int = 100, iterations: int = 100, analysis_type: str = "multiple", plot_size: tuple = (14, 4)):
        """Plot results from batch analysis

        Args:
            results (tuple of integer or integer): contains data of batch analysis (dead_ends, intersections, time_generation)
            maze_dimension (int): dimension of the maze used for the analysis
            iteractions (int): number of iterations used for the analysis
            analysis_type (str):
                - "multiple": analyses all three types of data. Default type
                - None: analyses only one type of data

        """
        if len(results) > 1 and analysis_type is None:
            raise ValueError("Switch analysis_type to 'multiple'.")

        if analysis_type == "multiple" and isinstance(results, (tuple, list)):
            dead_ends, intersections, generation_times = results

            fig, axes = plt.subplots(1, 3, figsize=(14, 4))
            fig.suptitle(f'Maze Analysis: {iterations} iterations of {maze_dimension}×{maze_dimension} mazes')

            # Dead ends histogram
            axes[0].hist(dead_ends, bins=20, alpha=0.7, color='red')
            axes[0].set_title(f'Dead Ends Distribution\nMean: {np.mean(dead_ends):.1f} ± {np.std(dead_ends):.1f}') # compute mean and standard deviation of the Dead Ends list
            axes[0].set_xlabel('Number of Dead Ends')
            axes[0].set_ylabel('Frequency')

            # Intersections histogram
            axes[1].hist(intersections, bins=20, alpha=0.7, color='blue')
            axes[1].set_title(f'Intersections Distribution\nMean: {np.mean(intersections):.1f} ± {np.std(intersections):.1f}')
            axes[1].set_xlabel('Number of Intersections')
            axes[1].set_ylabel('Frequency')

            # Generation time histogram
            axes[2].hist(generation_times, bins=20, alpha=0.7, color='green')
            axes[2].set_title(f'Generation Time Distribution\nMean: {np.mean(generation_times):.1f} ± {np.std(generation_times):.1f} ms')
            axes[2].set_xlabel('Generation Time (ms)')
            axes[2].set_ylabel('Frequency')


        else:

            # Single analysis type
            plt.figure(figsize=(14, 4))
            plt.hist(results, bins=20, alpha=0.7)
            plt.title(f'{analysis_type.title()} Distribution\nMean: {np.mean(results):.2f} ± {np.std(results):.2f}')
            plt.xlabel(analysis_type.title())
            plt.ylabel('Frequency')
            plt.grid(True, alpha=0.3)
            # Adjust layout to prevent overlap

        plt.subplots_adjust(top=0.80, hspace=0.4)
        fig = plt.gcf()
        fig.set_size_inches(plot_size)
        plt.show()


    def path_data_retriever(self, dimension, iterations, algorithms: list = None):
        """Generated M times Mazes of dimension N and computes Dead Ends, Intersections and Generation Time each
        time and for each algorithm. It stores these data in a dictionary

        Args:
            dimension (int): number of rows and cols of the maze (N)
            iterations (int): number of times the maze have to be generated (M)
            algorithms (list): list of algorithms have to be used
        Returns:
            dict: a dictionary containing data retrieved
        """

        all_algorithms = ['Aldous_Broder', 'Wilson','Prim', 'Recursive_Backtracking', 'Eller']

        if algorithms is None:
            algorithms = all_algorithms
        else:
            if set(algorithms).issubset(set(all_algorithms)) :
                raise ValueError ("Some algorithm is unknown. Please choose: 'Aldous_Broder', 'Wilson','Prim', 'Recursive_Backtracking', 'Eller'. ")

        data = {}
        data['dimension'] = dimension #store dimension for future analysis
        for alg in algorithms:
            print(f"Processing {alg}...")
            path_data = self.paths_analysis(dimension, iterations, algorithm = alg) #generate the data for M iteractions
            data[alg] = path_data

            print(f'{alg} done!\n')
            time.sleep(1)
            clear_output()
        return data

    def agent_data_retriever(self, dimension, iterations, algorithms: list = None):
        """Generates M mazes of dimension N×N and solves each one, recording key metrics.

        For each generated maze, the function computes:
            - Number of visited dead ends
            - Number of visited intersections
            - Time taken to generate the maze

        Args:
            dimension (int): Size of the maze (number of rows and columns, N).
            iterations (int): Number of times each algorithm should generate a maze (M).
            algorithms (list): List of maze generation algorithms to evaluate.

        Returns:
            dict: A dictionary containing the collected metrics for each algorithm.
        """

        gen = self.generator
        all_algorithms = ['Aldous_Broder', 'Wilson','Prim', 'Recursive_Backtracking', 'Eller']

        if algorithms is None:
            algorithms = all_algorithms
        else:
            if set(algorithms).issubset(set(all_algorithms)) :
                raise ValueError ("Some algorithm is unknown. Please choose: 'Aldous_Broder', 'Wilson','Prim', 'Recursive_Backtracking', 'Eller'. ")

        data = {}
        data['dimension'] = dimension

        for alg in algorithms:
            print(f"Processing {alg}...")

            alg_data = [[] for i in range(7)] # created a list of empty list. one for each metric
            for i in range(iterations):
                print(f'Iteration: {i + 1}')

                alg_agent_data_i = gen.agent_metrics(dimension, algorithm = alg, visualization = False) #returns a dict with all necessary metrics

                id = 0
                for value in alg_agent_data_i.values():
                    alg_data[id].append(value) # for each metric, append the retrived values from generated maze to the list associated to the algoritm
                    id += 1

            data[alg] = alg_data # each algorithm has its own list metrics. Each metric has length = number of iteration

            print(f'{alg} done!\n')
            time.sleep(1)
            clear_output()

        return data

    def elaborate_metrics_data(self, data, type: str = 'path'):
        """Extract and compute summary metrics from the results of path or agent data retriever functions.

        Args:
            data (dict): Dictionary containing metrics such as dead ends, intersections, and generation time.
            type (str): Source of the data. Must be one of:
                - 'path': if the data is from the path data retriever.
                - 'agent': if the data is from the agent data retriever.

        Returns:
            DataFrame: A dataframe containing the mean values of the metrics.
        """

        if type == 'agent':
            metrics = ['steps', 'intersections_visited', 'total_intersections', 'dead_ends_visited','total_dead_ends', 'ratio_cells_visited', 'solution_time']
        else:
            metrics = ['dead_ends', 'junctions', 'time_generation']

        data = data.copy()
        mean_metric_data = {}
        dimension = data.get('dimension')
        data.pop('dimension')

        for alg, retrived_data in data.items(): # list of metrics
            alg_data_mean = {}
            id = 0

            for metric in retrived_data:

                data_mean = round(np.mean(metric), 2)  # compute mean of each metric list
                alg_data_mean[metrics[id]] = data_mean # assign the name of the metric to the mean value

                id += 1

            if type == 'path':
                alg_data_mean['total_nodes'] = alg_data_mean['dead_ends'] + alg_data_mean['junctions']
                alg_data_mean['efficiency_score'] = alg_data_mean['total_nodes'] / alg_data_mean['time_generation']
                alg_data_mean['complexity_ratio'] = alg_data_mean['dead_ends'] / alg_data_mean['junctions']

            else:
                total_nodes = alg_data_mean['total_intersections'] + alg_data_mean['total_dead_ends']
                alg_data_mean['total_visited_nodes'] = alg_data_mean['dead_ends_visited'] + alg_data_mean['intersections_visited']
                alg_data_mean['nodes_coverage'] = (alg_data_mean['total_visited_nodes'] / total_nodes)*100
                alg_data_mean['efficiency_score'] = (alg_data_mean['nodes_coverage'] / alg_data_mean['solution_time'])*100
                alg_data_mean['steps/s'] = alg_data_mean['steps'] / (alg_data_mean['solution_time'])
                alg_data_mean['steps/visited_node'] = alg_data_mean['steps'] / alg_data_mean['total_visited_nodes']

                alg_data_mean.pop('total_intersections')
                alg_data_mean.pop('total_dead_ends')
                alg_data_mean.pop('intersections_visited')
                alg_data_mean.pop('dead_ends_visited')


            mean_metric_data[alg] = alg_data_mean # assign the dictionaty of mean metrics to its algorithm name

        return pd.DataFrame(mean_metric_data)

    def plot_elaborated_metrics(self, df, analysis_type = 'path', plot_size = (18, 10)):
        """Elaborate the dataframe of  metrics and plots the results

        Args:
            Dataframe: contains metrics about path or agent
            Analysis_type:determines which structure have the final plot depending on the type of analysis (path or agent analysis)"""

        metrics = list(df.T.keys())
        algorithms = list(df.keys())
        colors = [plt.cm.Pastel1(i) for i in range(5)]  # Blu chiaro, Arancione chiaro, Verde chiaro, Beige, Rosa salmone

        if analysis_type == 'agent':
            fig, axes = plt.subplots(3, 3, figsize = plot_size)
        else:
            fig, axes = plt.subplots(2, 3, figsize = plot_size)

        axes = axes.flatten()

        for i, metric in enumerate(metrics):

            ax = axes[i]
            values = df.loc[metric] #retreives the column of values from the specified metric

            ax.bar(algorithms, values, color=colors)
            ax.set_title(metric.replace('_', ' ').title())
            ax.tick_params(axis='x', rotation=45)

        if analysis_type == 'agent':
            fig.delaxes(axes[-1]) #remove the empty subplot
        plt.tight_layout()
        plt.show()
