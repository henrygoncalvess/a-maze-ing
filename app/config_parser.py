"""Read and validate the configuration file (KEY=VALUE lines).

Every invalid value becomes a ValueError with a clear message.
The main program catches this error and shows the message.
"""

MANDATORY_KEYS = ("WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT")
MAX_SIZE = 500


class Config:
    """Config values already converted to the right type."""

    def __init__(self, width: int, height: int, entry: tuple[int, int],
                 exit_cell: tuple[int, int], output_file: str,
                 perfect: bool, seed: int | None) -> None:
        """Store the values.

        Args:
            width: number of columns.
            height: number of rows.
            entry: entry cell (x, y).
            exit_cell: exit cell (x, y).
            output_file: name of the file where the maze is written.
            perfect: True = a single path. False = with loops.
            seed: number that sets the random choices, or None.
        """
        self.width: int = width
        self.height: int = height
        self.entry: tuple[int, int] = entry
        self.exit: tuple[int, int] = exit_cell
        self.output_file: str = output_file
        self.perfect: bool = perfect
        self.seed: int | None = seed


def read_config(filename: str) -> Config:
    """Read the file and validate the values.

    Args:
        filename: path of the configuration file.

    Returns:
        A Config with every value converted to the right type.

    Raises:
        OSError: if the file cannot be read.
        ValueError: if the content is invalid.
    """
    values = read_pairs(filename)
    for key in MANDATORY_KEYS:
        if key not in values:
            raise ValueError(f"missing mandatory key {key}")

    width = parse_size("WIDTH", values["WIDTH"])
    height = parse_size("HEIGHT", values["HEIGHT"])
    entry = parse_cell("ENTRY", values["ENTRY"], width, height)
    exit_cell = parse_cell("EXIT", values["EXIT"], width, height)
    if entry == exit_cell:
        raise ValueError("ENTRY and EXIT must be different")
    if not values["OUTPUT_FILE"]:
        raise ValueError("OUTPUT_FILE is empty")
    perfect = parse_bool("PERFECT", values["PERFECT"])
    seed = None
    if "SEED" in values:
        seed = parse_int("SEED", values["SEED"])

    return Config(width, height, entry, exit_cell,
                  values["OUTPUT_FILE"], perfect, seed)


def read_pairs(filename: str) -> dict[str, str]:
    """Split each KEY=VALUE line, without converting the values.

    Empty lines and lines that start with # are ignored.

    Args:
        filename: path of the configuration file.

    Returns:
        The values as text. Example: {"WIDTH": "20", "HEIGHT": "15"}.

    Raises:
        OSError: if the file cannot be read.
        ValueError: if a line has no "=".
    """
    values: dict[str, str] = {}
    with open(filename, encoding="utf-8") as file:
        for number, line in enumerate(file, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                raise ValueError(f"line {number}: expected KEY=VALUE, "
                                 f"got '{line}'")
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
    return values


def parse_int(key: str, text: str) -> int:
    """Convert text to an integer.

    Args:
        key: name of the key, used in the error message.
        text: value written in the file.

    Returns:
        The integer.

    Raises:
        ValueError: if the text is not an integer.
    """
    try:
        return int(text)
    except ValueError:
        raise ValueError(f"{key} must be an integer, got '{text}'")


def parse_size(key: str, text: str) -> int:
    """Convert WIDTH or HEIGHT and check the limit.

    Args:
        key: name of the key, used in the error message.
        text: value written in the file.

    Returns:
        The size, from 1 to MAX_SIZE.

    Raises:
        ValueError: if it is not an integer or is outside the limit.
    """
    size = parse_int(key, text)
    if not 1 <= size <= MAX_SIZE:
        raise ValueError(f"{key} must be between 1 and {MAX_SIZE}, got {size}")
    return size


def parse_cell(key: str, text: str,
               width: int, height: int) -> tuple[int, int]:
    """Convert "x,y" to (x, y) and check that it is inside the maze.

    Args:
        key: name of the key, used in the error message.
        text: value written in the file.
        width: number of columns of the maze.
        height: number of rows of the maze.

    Returns:
        The position (x, y).

    Raises:
        ValueError: if the format is wrong or the cell is outside the maze.
    """
    parts = text.split(",")
    if len(parts) != 2:
        raise ValueError(f"{key} must be written as x,y, got '{text}'")
    x = parse_int(key, parts[0])
    y = parse_int(key, parts[1])
    if not (0 <= x < width and 0 <= y < height):
        raise ValueError(f"{key} {x},{y} is outside the {width}x{height} maze")
    return (x, y)


def parse_bool(key: str, text: str) -> bool:
    """Convert "True" or "False" (upper or lower case does not matter).

    Args:
        key: name of the key, used in the error message.
        text: value written in the file.

    Returns:
        The value as a bool.

    Raises:
        ValueError: if the text is not "True" or "False".
    """
    if text.lower() not in ("true", "false"):
        raise ValueError(f"{key} must be True or False, got '{text}'")
    return text.lower() == "true"
