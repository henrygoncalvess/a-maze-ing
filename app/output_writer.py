"""Write the maze in the file format required by the subject."""


def write_output(filename: str, grid: list[list[int]], entry: tuple[int, int],
                 exit_cell: tuple[int, int], path: str) -> None:
    """Write the cells in hexadecimal, the entry, the exit and the path.

    Raises:
        OSError: if the file cannot be written.
    """
    with open(filename, "w", encoding="utf-8") as file:
        for row in grid:
            # f"{cell:x}" writes in hexadecimal: 9 -> "9", 10 -> "a"
            file.write("".join(f"{cell:x}" for cell in row) + "\n")
        file.write("\n")
        file.write(f"{entry[0]},{entry[1]}\n")
        file.write(f"{exit_cell[0]},{exit_cell[1]}\n")
        file.write(path + "\n")
