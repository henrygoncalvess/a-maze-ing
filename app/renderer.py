"""Draw the maze in the terminal with colored blocks.

The walls also take up blocks. So, a maze that is 3 cells wide uses
7 blocks: wall, cell, wall, cell, wall, cell, wall.
The cell (x, y) is in the block at column 2 * x + 1 and row 2 * y + 1.
"""

from mazegen import WALL_E, WALL_S, MazeGenerator

FLOOR = 40
PATTERN = 100
PATH = 46
ENTRY = 45
EXIT = 41
WALL_COLORS = (47, 43, 44, 42)

STEPS = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}


def draw(maze: MazeGenerator, entry: tuple[int, int],
         exit_cell: tuple[int, int], path: str, wall_color: int) -> None:
    """Build the color table of the maze and print it.

    Args:
        maze: the maze.
        entry: entry cell (x, y).
        exit_cell: exit cell (x, y).
        path: letters of the path, or "" to hide it.
        wall_color: ANSI code of the wall color.
    """
    canvas = [[wall_color] * (2 * maze.width + 1)
              for _ in range(2 * maze.height + 1)]

    for x, y in maze.corridors:
        column, line = 2 * x + 1, 2 * y + 1
        canvas[line][column] = FLOOR
        if (maze.grid[y][x] & WALL_E) == 0:
            canvas[line][column + 1] = FLOOR
        if (maze.grid[y][x] & WALL_S) == 0:
            canvas[line + 1][column] = FLOOR
    for x, y in maze.pattern:
        canvas[2 * y + 1][2 * x + 1] = PATTERN

    column, line = 2 * entry[0] + 1, 2 * entry[1] + 1
    for letter in path:
        step_x, step_y = STEPS[letter]
        for _ in range(2):
            column, line = column + step_x, line + step_y
            canvas[line][column] = PATH

    canvas[2 * entry[1] + 1][2 * entry[0] + 1] = ENTRY
    canvas[2 * exit_cell[1] + 1][2 * exit_cell[0] + 1] = EXIT

    for row in canvas:
        print("".join(f"\033[{color}m  " for color in row) + "\033[0m")
