# mazegen

Maze generator in pure Python (3.10+), with no dependencies.

## Install

```sh
pip install mazegen-1.0.0.tar.gz
```

## Usage

```python
from mazegen import MazeGenerator

maze = MazeGenerator(width=20, height=15, seed=42, perfect=True)

print(maze.grid[0][0])                # walls of the cell x=0, y=0
print(maze.solve((0, 0), (19, 14)))   # shortest path, "EESEN..."

maze.generate()                       # replaces it with a new maze
```

## Parameters

| Parameter | Meaning | Default |
|---|---|---|
| `width`, `height` | size in cells | required |
| `seed` | same seed = same maze | `None` (always different) |
| `perfect` | `True`: a single path. `False`: with loops and no dead ends | `False` |

## Generated structure

- `maze.grid[y][x]`: sum of the closed walls of the cell.
  North = 1, East = 2, South = 4, West = 8. Example: 9 = 1 + 8 = North and West.
- `maze.pattern`: cells of the "42". Empty if the maze is smaller than 9x9.
- `maze.corridors`: all the other cells.
- `maze.solve(start, goal)`: shortest path as letters `N`, `E`, `S`, `W`.

Impossible parameters raise `ValueError`.
