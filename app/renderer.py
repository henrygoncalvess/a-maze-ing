"""Draw the maze in the terminal with colored blocks.

The walls also take up blocks. So, a maze that is 3 cells wide uses
7 blocks: wall, cell, wall, cell, wall, cell, wall.
The cell (x, y) is in the block at column 2 * x + 1 and row 2 * y + 1.
"""

from mazegen import WALL_E, WALL_S, MazeGenerator

# ANSI background color codes. The terminal paints what comes after them.
FLOOR = 40  # black
PATTERN = 100  # gray
PATH = 46  # cyan
ENTRY = 45  # magenta
EXIT = 41  # red
WALL_COLORS = (47, 43, 44, 42)  # white, yellow, blue, green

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
    # 1. Everything starts as a wall.
    canvas = [[wall_color] * (2 * maze.width + 1)
              for _ in range(2 * maze.height + 1)]

    # 2. Paint each cell. If the East or South wall is open, paint the block
    #    of that wall too. North and West are the neighbors' South and East.
    for x, y in maze.corridors:
        column, line = 2 * x + 1, 2 * y + 1
        canvas[line][column] = FLOOR
        if (maze.grid[y][x] & WALL_E) == 0:
            canvas[line][column + 1] = FLOOR
        if (maze.grid[y][x] & WALL_S) == 0:
            canvas[line + 1][column] = FLOOR
    for x, y in maze.pattern:
        canvas[2 * y + 1][2 * x + 1] = PATTERN

    # 3. Follow the letters of the path. The next cell is 2 blocks away.
    column, line = 2 * entry[0] + 1, 2 * entry[1] + 1
    for letter in path:
        dx, dy = STEPS[letter]
        for _ in range(2):
            column, line = column + dx, line + dy
            canvas[line][column] = PATH

    # 4. Entry and exit come last, so they stay on top of the path.
    canvas[2 * entry[1] + 1][2 * entry[0] + 1] = ENTRY
    canvas[2 * exit_cell[1] + 1][2 * exit_cell[0] + 1] = EXIT

    # Each block is 2 spaces with a background color. "\033[0m" turns it off.
    for row in canvas:
        print("".join(f"\033[{color}m  " for color in row) + "\033[0m")
