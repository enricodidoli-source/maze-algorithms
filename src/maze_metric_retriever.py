
def dead_ends(wall_dict):
        """Counts number of dead ends in the maze

        Returns:
            Number of dead ends of a given maze
        """
        if wall_dict is None:
            raise ValueError("Maze not generated yet. Generate maze first.")

        total_dead_ends = 0
        for key, value in wall_dict.items():
            closed_count = 0
            for sub_key, sub_value in value.items():

                if sub_value == 1:
                    closed_count += 1

                    if closed_count == 3:
                        total_dead_ends += 1

        return total_dead_ends

def intersections(wall_dict):
        """Counts number of intersections in the maze.

        Returns:
            Number of intersections of a given maze.
        """

        if wall_dict is None:
            raise ValueError("Maze not generated yet. Generate maze first.")

        total_intersections = 0
        for cell_walls in wall_dict.values():
            n_intersections = 0
            for value in cell_walls.values():
                if value == 1:
                    n_intersections += 1

            if n_intersections < 2:
                total_intersections += 1

        return total_intersections


