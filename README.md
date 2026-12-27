*This project has been created as part of the 42 curriculum by hegoncal, TODO_TEAMMATE_LOGIN.*

# A-Maze-ing

## Description

A maze generator in Python. The program reads a configuration file, generates a
random maze with a "42" in the center, writes the result in hexadecimal and
shows the maze in the terminal with a menu.

There are two modes:

- `PERFECT=True`: there is a single path between any two cells.
- `PERFECT=False`: a Pac-Man style board, with several paths and no dead ends.

To understand how the code works inside, read [GUIA.md](GUIA.md) (the guide is
in Portuguese).

## Instructions

Requirement: Python 3.10 or higher. The program has no dependencies.

```sh
python3 a_maze_ing.py config.txt    # or: make run
```

Menu: `1` generates another maze, `2` shows or hides the shortest path,
`3` changes the wall color, `4` quits.

| Command | What it does |
|---|---|
| `make install` | creates the `.venv` and installs the tools (run it before the next ones) |
| `make lint` | runs flake8 and mypy |
| `make lint-strict` | runs flake8 and mypy in strict mode |
| `make test` | runs the tests |
| `make package` | builds the `mazegen` `.tar.gz` in the project root |
| `make debug` | runs the program in the `pdb` debugger |
| `make clean` | deletes caches |

## Config file

One `KEY=VALUE` per line. Empty lines and lines that start with `#` are ignored.
The default file is `config.txt`.

| Key | Required | Meaning | Example |
|---|---|---|---|
| `WIDTH` | yes | number of columns, from 1 to 500 | `WIDTH=20` |
| `HEIGHT` | yes | number of rows, from 1 to 500 | `HEIGHT=15` |
| `ENTRY` | yes | entry as `x,y` (`0,0` = top left corner) | `ENTRY=0,0` |
| `EXIT` | yes | exit as `x,y`, different from the entry | `EXIT=19,14` |
| `OUTPUT_FILE` | yes | file where the maze is written | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | yes | `True` or `False` | `PERFECT=True` |
| `SEED` | no | integer; the same seed generates the same maze | `SEED=42` |

The entry and the exit cannot be inside the "42". In mazes smaller than 9x9 the
"42" does not fit: the program warns you and continues without it.

## Output file

One hexadecimal digit per cell, one line per row. The digit is the sum of the
closed walls: North = 1, East = 2, South = 4, West = 8. After an empty line come
the entry, the exit and the shortest path.

## Maze generation algorithm

**Recursive backtracker**, implemented with a stack:

1. All walls start closed.
2. From a cell, pick an unvisited neighbor at random and open the wall.
3. If there is no new neighbor, go back one cell.
4. Stop after going all the way back to the start.

The result is a perfect maze. With `PERFECT=False`, the program then opens one
wall in each dead end. Each wall opened this way creates a loop.

The shortest path is found with **BFS** (breadth-first search).

### Why this algorithm

- It is short and easy to explain.
- It enters each new cell only once and connects all of them.
- It creates long corridors.
- It uses a stack, not recursion, because Python limits recursion to about 1000
  calls. A 50x50 maze already has 2500 cells.

## Reusable module

The `mazegen/` folder contains the `MazeGenerator` class. It only generates and
solves: it does not read a config, write files or print. This is why it can be
used in another project. The ready-made package is in the project root
(`mazegen-1.0.0.tar.gz`).

```sh
pip install mazegen-1.0.0.tar.gz
```

```python
from mazegen import MazeGenerator

# Size and seed are parameters. The maze is generated on creation.
maze = MazeGenerator(width=20, height=15, seed=42, perfect=True)

maze.grid[0][0]                 # structure: walls of the cell x=0, y=0
maze.solve((0, 0), (19, 14))    # solution: "EESEN..."
maze.generate()                 # generates another maze
```

To rebuild the package from the source code:

```sh
make install
make package
```

License: [MIT](LICENSE.md). It allows you to use, modify and distribute the
code, as long as the copyright notice is kept.

## Bonus

- With `PERFECT=False`, the maze has no dead ends.

## Team and project management

- **Roles:** TODO (who did which part)
- **Planning and how it changed:** TODO
- **What worked well:** TODO
- **What could be improved:** TODO
- **Tools:** Git, flake8, mypy, pytest, build, Claude Code. TODO others

## Resources

- [Maze generation algorithm (Wikipedia)](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- [Breadth-first search (Wikipedia)](https://en.wikipedia.org/wiki/Breadth-first_search)
- [random module](https://docs.python.org/3/library/random.html)
- [Python Packaging User Guide](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [ANSI color codes](https://en.wikipedia.org/wiki/ANSI_escape_code#Colors)

**AI usage:** Claude (Claude Code) wrote the first version of the code, the
tests and the documentation, based on the subject, and also a study guide.
TODO: what the team reviewed, tested and changed.
