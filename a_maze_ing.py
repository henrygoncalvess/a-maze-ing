"""Main program. Run it with: python3 a_maze_ing.py config.txt.

Order: read the config -> generate the maze -> write the file -> open the menu.
"""

import sys

from app.config_parser import Config, read_config
from app.output_writer import write_output
from app.renderer import WALL_COLORS, draw
from mazegen import MazeGenerator

MENU = """=== A-Maze-ing ===
1. Re-generate a new maze
2. Show / Hide the shortest path
3. Rotate the wall colours
4. Quit"""


def solve_and_save(maze: MazeGenerator, config: Config) -> str:
    """Find the shortest path and write the output file.

    Args:
        maze: the maze to solve.
        config: gives the entry, the exit and the output file name.

    Returns:
        The shortest path as letters.

    Raises:
        OSError: if the file cannot be written.
        ValueError: if the entry or the exit is inside the "42".
    """
    path = maze.solve(config.entry, config.exit)
    write_output(config.output_file, maze.grid, config.entry, config.exit,
                 path)
    return path


def run_menu(maze: MazeGenerator, config: Config) -> None:
    """Show the maze and respond to the choices until the user quits.

    Args:
        maze: the maze to show. Choice 1 replaces its content.
        config: gives the entry, the exit and the output file name.
    """
    path = solve_and_save(maze, config)
    show_path = False
    color = 0
    while True:
        draw(maze, config.entry, config.exit, path if show_path else "",
             WALL_COLORS[color])
        print(MENU)
        choice = input("Choice? (1-4): ").strip()
        if choice == "1":
            maze.generate()
            path = solve_and_save(maze, config)
        elif choice == "2":
            show_path = not show_path
        elif choice == "3":
            color = (color + 1) % len(WALL_COLORS)
        elif choice == "4":
            return
        else:
            input("Invalid choice: type 1, 2, 3 or 4. Press Enter.")


def main() -> None:
    """Put all the parts together and turn errors into clear messages."""
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt", file=sys.stderr)
        sys.exit(1)
    try:
        config = read_config(sys.argv[1])
        maze = MazeGenerator(config.width, config.height, config.seed,
                             config.perfect)
        if not maze.pattern:
            print("Error: maze is too small to show the '42' pattern "
                  "(minimum 9x9)", file=sys.stderr)
        run_menu(maze, config)
    except (ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)
    except (KeyboardInterrupt, EOFError):
        print("\nBye!")


if __name__ == "__main__":
    main()
