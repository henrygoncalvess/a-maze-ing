"""Check the rules of the subject on many mazes. Run with: make test"""

from pathlib import Path

import pytest

from app.config_parser import read_config
from app.output_writer import write_output
from mazegen import MazeGenerator

SIZES = [(2, 3), (3, 2), (3, 3), (5, 5), (8, 20), (9, 9), (10, 10), (19, 13),
         (20, 15), (25, 20)]
SEEDS = range(50)
STEPS = {"N": (0, -1, 1), "E": (1, 0, 2), "S": (0, 1, 4), "W": (-1, 0, 8)}

GOOD_CONFIG = {"WIDTH": "20", "HEIGHT": "15", "ENTRY": "0,0", "EXIT": "19,14",
               "OUTPUT_FILE": "maze.txt", "PERFECT": "True"}


def all_mazes(perfect: bool) -> list[MazeGenerator]:
    """Return one maze for each size and seed."""
    return [MazeGenerator(width, height, seed, perfect)
            for width, height in SIZES for seed in SEEDS]


def count_open_walls(maze: MazeGenerator) -> int:
    """Count passages between cells (only East and South, to avoid repeats)."""
    return sum((cell & 2 == 0) + (cell & 4 == 0)
               for row in maze.grid for cell in row)


def distances(maze: MazeGenerator, start: tuple[int, int]
              ) -> dict[tuple[int, int], int]:
    """Return the distance from start to each reachable cell."""
    found = {start: 0}
    to_visit = [start]
    # The for loop also goes through the cells added while it runs.
    for x, y in to_visit:
        for dx, dy, wall in STEPS.values():
            cell = (x + dx, y + dy)
            if maze.grid[y][x] & wall == 0 and cell not in found:
                found[cell] = found[(x, y)] + 1
                to_visit.append(cell)
    return found


@pytest.mark.parametrize("perfect", [True, False])
def test_rules_for_both_modes(perfect: bool) -> None:
    """Check: closed borders, coherent walls, all connected, no 3x3 area."""
    for maze in all_mazes(perfect):
        grid, width, height = maze.grid, maze.width, maze.height
        assert all(cell & 1 for cell in grid[0])
        assert all(cell & 4 for cell in grid[-1])
        assert all(row[0] & 8 and row[-1] & 2 for row in grid)
        for y in range(height):
            for x in range(width):
                if x + 1 < width:
                    assert bool(grid[y][x] & 2) == bool(grid[y][x + 1] & 8)
                if y + 1 < height:
                    assert bool(grid[y][x] & 4) == bool(grid[y + 1][x] & 1)
        assert set(distances(maze, (0, 0))) == set(maze.corridors)
        assert all(grid[y][x] == 15 for x, y in maze.pattern)
        assert bool(maze.pattern) == (width >= 9 and height >= 9)
        for y in range(height - 2):
            for x in range(width - 2):
                right = [grid[y + i][x + j] & 2
                         for i in range(3) for j in range(2)]
                below = [grid[y + j][x + i] & 4
                         for i in range(3) for j in range(2)]
                assert any(right + below)


def test_perfect_has_no_loops() -> None:
    """Check that there are no loops: passages = cells - 1."""
    for maze in all_mazes(True):
        assert count_open_walls(maze) == len(maze.corridors) - 1


def test_not_perfect_is_playable() -> None:
    """Check for at least 2 loops, no dead ends, free corners and center."""
    for maze in all_mazes(False):
        assert count_open_walls(maze) >= len(maze.corridors) + 1
        assert not any(cell in (7, 11, 13, 14)
                       for row in maze.grid for cell in row)
        right, bottom = maze.width - 1, maze.height - 1
        for cell in [(0, 0), (right, 0), (0, bottom), (right, bottom),
                     (maze.width // 2, maze.height // 2)]:
            assert cell in maze.corridors


@pytest.mark.parametrize("perfect", [True, False])
def test_path_is_valid_and_shortest(perfect: bool) -> None:
    """Check that the path crosses no walls and is as short as possible."""
    for maze in all_mazes(perfect):
        goal = (maze.width - 1, maze.height - 1)
        path = maze.solve((0, 0), goal)
        x, y = 0, 0
        for letter in path:
            dx, dy, wall = STEPS[letter]
            assert maze.grid[y][x] & wall == 0
            x, y = x + dx, y + dy
        assert (x, y) == goal
        assert len(path) == distances(maze, (0, 0))[goal]


def test_seed() -> None:
    """Check: same seed, same maze. Generating again gives a new one."""
    first = MazeGenerator(20, 15, seed=42)
    second = MazeGenerator(20, 15, seed=42)
    assert first.grid == second.grid
    second.generate()
    assert first.grid != second.grid


def test_impossible_mazes() -> None:
    """Check that impossible sizes and forbidden cells raise ValueError."""
    for width, height in [(0, 5), (5, -1), (2, 2), (1, 10)]:
        with pytest.raises(ValueError):
            MazeGenerator(width, height)
    maze = MazeGenerator(20, 15)
    with pytest.raises(ValueError):
        maze.solve((0, 0), next(iter(maze.pattern)))
    with pytest.raises(ValueError):
        maze.solve((0, 0), (20, 0))


def test_output_file(tmp_path: Path) -> None:
    """Check the format: hexadecimal rows, empty line, entry, exit, path."""
    file = tmp_path / "maze.txt"
    write_output(str(file), [[9, 3], [12, 6]], (0, 0), (1, 1), "ES")
    assert file.read_text() == "93\nc6\n\n0,0\n1,1\nES\n"


def write_config(path: Path, changes: dict[str, str | None]) -> str:
    """Write a valid config with changes (None removes the key)."""
    values = GOOD_CONFIG | changes
    lines = [f"{key}={value}" for key, value in values.items()
             if value is not None]
    file = path / "config.txt"
    file.write_text("# comment\n\n" + "\n".join(lines) + "\n")
    return str(file)


def test_good_config(tmp_path: Path) -> None:
    """Check that a correct config becomes a Config with the right types."""
    config = read_config(write_config(tmp_path, {"SEED": "7"}))
    assert (config.width, config.height) == (20, 15)
    assert (config.entry, config.exit) == ((0, 0), (19, 14))
    assert config.perfect is True
    assert config.seed == 7


@pytest.mark.parametrize("changes", [
    {"WIDTH": None}, {"WIDTH": "abc"}, {"WIDTH": "0"}, {"HEIGHT": "-3"},
    {"WIDTH": "999999999"}, {"ENTRY": "5"}, {"ENTRY": "a,b"},
    {"EXIT": "20,14"}, {"EXIT": "0,0"}, {"PERFECT": "maybe"},
    {"OUTPUT_FILE": ""}, {"SEED": "x"}, {"WIDTH": "20\njunk"},
])
def test_bad_config(tmp_path: Path, changes: dict[str, str | None]) -> None:
    """Check that each error in the config raises a ValueError."""
    with pytest.raises(ValueError):
        read_config(write_config(tmp_path, changes))
