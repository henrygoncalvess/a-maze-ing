"""Generate and solve mazes. It does not read config, write files or print.

Each cell is a number from 0 to 15: the sum of its CLOSED walls.
    North = 1, East = 2, South = 4, West = 8
Example: North and West closed -> 1 + 8 = 9.
"""

import random

Cell = tuple[int, int]

WALL_N, WALL_E, WALL_S, WALL_W = 1, 2, 4, 8
ALL_CLOSED = 15

STEPS = {WALL_N: (0, -1), WALL_E: (1, 0), WALL_S: (0, 1), WALL_W: (-1, 0)}
OPPOSITE_WALL = {WALL_N: WALL_S, WALL_S: WALL_N,
                 WALL_E: WALL_W, WALL_W: WALL_E}
LETTER = {WALL_N: "N", WALL_E: "E", WALL_S: "S", WALL_W: "W"}

DEAD_ENDS = (7, 11, 13, 14)

PATTERN_42 = (
    "#...###",
    "#.....#",
    "#.....#",
    "###.###",
    "..#.#..",
    "..#.#..",
    "..#.###",
)
PATTERN_SIZE = 7


class MazeGenerator:
    """Random maze, ready to use as soon as the object is created.

    Attributes:
        grid: walls of each cell, accessed as grid[y][x].
        pattern: cells of the "42" (empty if the maze is too small).
        corridors: all the cells that are not part of the "42".
    """

    def __init__(self, width: int, height: int, seed: int | None = None,
                 perfect: bool = False) -> None:
        """Store the parameters and generate the first maze.

        Args:
            width: number of columns.
            height: number of rows.
            seed: number that sets the random choices. Same seed = same maze.
            perfect: True = a single path. False = with loops, no dead ends.

        Raises:
            ValueError: if the size does not allow the requested maze.
        """
        if width < 1 or height < 1:
            raise ValueError("maze width and height must be at least 1")
        if not perfect and (width - 1) * (height - 1) < 2:
            raise ValueError("maze is too small to have two independent "
                             "routes: use at least 2x3 or a perfect maze")
        self.width: int = width
        self.height: int = height
        self.perfect: bool = perfect
        self.rng: random.Random = random.Random(seed)
        self.pattern: set[Cell] = self._find_pattern_cells()
        self.corridors: list[Cell] = [
            (x, y) for y in range(height) for x in range(width)
            if (x, y) not in self.pattern
        ]
        self.grid: list[list[int]] = []
        self.generate()

    def generate(self) -> None:
        """Generate a new maze and replace the previous one."""
        self._build()
        while self._has_open_area():
            self._build()

    def solve(self, start: Cell, goal: Cell) -> str:
        """Find the shortest path with BFS (breadth-first search).

        Args:
            start: starting cell (x, y).
            goal: final cell (x, y).

        Returns:
            The steps as letters. Example: "EES" = East, East, South.

        Raises:
            ValueError: if start or goal is not a corridor cell.
        """
        for cell in (start, goal):
            if cell not in self.corridors:
                raise ValueError(f"cell {cell} is outside the maze or "
                                 "inside the '42' pattern")
        queue: list[tuple[Cell, str]] = [(start, "")]
        visited: set[Cell] = {start}
        while queue:
            cell, path = queue.pop(0)
            if cell == goal:
                return path
            x, y = cell
            for wall, neighbor in self._neighbors(cell):
                is_open = (self.grid[y][x] & wall) == 0
                if is_open and neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + LETTER[wall]))
        return ""

    def _find_pattern_cells(self) -> set[Cell]:
        """Compute the cells of the "42", centered in the maze.

        Returns:
            The cells of the pattern, or an empty set if it does not fit
            with a margin of one cell on each side.
        """
        if min(self.width, self.height) < PATTERN_SIZE + 2:
            return set()
        left = self.width // 2 - PATTERN_SIZE // 2
        top = self.height // 2 - PATTERN_SIZE // 2
        cells: set[Cell] = set()
        for y, row in enumerate(PATTERN_42):
            for x, char in enumerate(row):
                if char == "#":
                    cells.add((left + x, top + y))
        return cells

    def _neighbors(self, cell: Cell) -> list[tuple[int, Cell]]:
        """List the neighbors that exist and are not part of the "42".

        Args:
            cell: position (x, y).

        Returns:
            Pairs (wall between the two cells, neighbor cell).
        """
        x, y = cell
        result: list[tuple[int, Cell]] = []
        for wall, (step_x, step_y) in STEPS.items():
            next_x, next_y = x + step_x, y + step_y
            inside = 0 <= next_x < self.width and 0 <= next_y < self.height
            if inside and (next_x, next_y) not in self.pattern:
                result.append((wall, (next_x, next_y)))
        return result

    def _open_wall(self, cell: Cell, wall: int) -> None:
        """Open a wall on both sides: in the cell and in its neighbor.

        Args:
            cell: position (x, y).
            wall: wall to open (WALL_N, WALL_E, WALL_S or WALL_W).
        """
        x, y = cell
        step_x, step_y = STEPS[wall]
        self.grid[y][x] -= wall
        self.grid[y + step_y][x + step_x] -= OPPOSITE_WALL[wall]

    def _build(self) -> None:
        """Build a complete maze, starting with everything closed."""
        self.grid = [[ALL_CLOSED] * self.width for _ in range(self.height)]
        self._carve()
        if not self.perfect:
            self._braid()

    def _carve(self) -> None:
        """Create a perfect maze (recursive backtracker, with a stack).

        Move to a random neighbor not visited yet and open the wall. If there
        is no new neighbor, go back one cell. Stop when the stack is empty.
        """
        start: Cell = (0, 0)
        stack: list[Cell] = [start]
        visited: set[Cell] = {start}
        while stack:
            cell = stack[-1]
            options = [(wall, neighbor)
                       for wall, neighbor in self._neighbors(cell)
                       if neighbor not in visited]
            if options:
                wall, neighbor = self.rng.choice(options)
                self._open_wall(cell, wall)
                visited.add(neighbor)
                stack.append(neighbor)
            else:
                stack.pop()

    def _braid(self) -> None:
        """Open one wall in each dead end.

        In the perfect maze there is already a path between any two cells.
        So each wall opened here creates a loop.
        """
        loops = 0
        for x, y in self.corridors:
            if self.grid[y][x] in DEAD_ENDS:
                self._open_random_wall((x, y))
                loops += 1
        while loops < 2:
            if self._open_random_wall(self.rng.choice(self.corridors)):
                loops += 1

    def _open_random_wall(self, cell: Cell) -> bool:
        """Open a random closed wall of the cell.

        Args:
            cell: position (x, y).

        Returns:
            True if a wall was opened. False if the cell had no wall that
            could be opened.
        """
        x, y = cell
        closed = [wall for wall, _ in self._neighbors(cell)
                  if self.grid[y][x] & wall]
        if not closed:
            return False
        self._open_wall(cell, self.rng.choice(closed))
        return True

    def _has_open_area(self) -> bool:
        """Look for an open 3x3 area, which the subject forbids.

        A 3x3 block has 12 internal walls: 6 "East" and 6 "South".
        If their sum is 0, all of them are open.

        Returns:
            True if there is at least one open 3x3 area.
        """
        for y in range(self.height - 2):
            for x in range(self.width - 2):
                walls = 0
                for i in range(3):
                    for j in range(2):
                        walls += self.grid[y + i][x + j] & WALL_E
                        walls += self.grid[y + j][x + i] & WALL_S
                if walls == 0:
                    return True
        return False
