"""Write the maze in the file format required by the subject."""


def write_output(filename: str, grid: list[list[int]], entry: tuple[int, int],
                 exit_cell: tuple[int, int], path: str) -> None:
    """Write the cells in hexadecimal, the entry, the exit and the path.

    Args:
        filename: path of the output file.
        grid: walls of each cell, accessed as grid[y][x].
        entry: entry cell (x, y).
        exit_cell: exit cell (x, y).
        path: shortest path as letters.

    Raises:
        OSError: if the file cannot be written.
    """
    with open(filename, "w", encoding="utf-8", newline="\n") as file:
        for row in grid:
            file.write("".join(f"{cell:x}" for cell in row) + "\n")
        file.write("\n")
        file.write(f"{entry[0]},{entry[1]}\n")
        file.write(f"{exit_cell[0]},{exit_cell[1]}\n")
        file.write(path + "\n")
