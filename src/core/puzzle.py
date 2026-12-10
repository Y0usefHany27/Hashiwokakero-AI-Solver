"""Data model for a Hashiwokakero puzzle."""

# TODO: Define island and puzzle data structures after validating the source schema.


"""Data models and parsing for Hashiwokakero puzzles."""

from dataclasses import dataclass
@dataclass(frozen=True)
class Island:
    """Represent one island on the puzzle grid."""
    id: int
    row: int
    col: int
    required_bridges: int


@dataclass(frozen=True)
class Puzzle:
    """Represent a complete Hashiwokakero puzzle instance."""

    rows: int
    cols: int
    islands: tuple[Island, ...]

    case_id: str = ""
    source: str = ""
    info: str = ""
    puzzlink_url: str | None = None

    # Keep the original solution without decoding it.
    reference_solution: str | None = None

    # Keep the original problem text for reference.
    raw_problem: str = ""

    @classmethod
    def from_problem(
        cls,
        problem: str,
        case_id: str = "",
        source: str = "",
        info: str = "",
        puzzlink_url: str | None = None,
        reference_solution: str | None = None,
    ) -> "Puzzle":
        """Parse a puzzle from its multiline grid representation."""

        if not isinstance(problem, str) or not problem.strip():
            raise ValueError("Problem must be a non-empty string.")

        lines = [
            line.strip()
            for line in problem.strip().splitlines()
            if line.strip()
        ]

        # Read grid dimensions.
        try:
            dimensions = lines[0].split()

            if len(dimensions) != 2:
                raise ValueError

            rows, cols = map(int, dimensions)

        except ValueError:
            raise ValueError(
                "The first line must contain exactly two integers: rows and columns."
            )

        if rows <= 0 or cols <= 0:
            raise ValueError("Grid dimensions must be positive.")

        grid_lines = lines[1:]

        if len(grid_lines) != rows:
            raise ValueError(
                f"Expected {rows} grid rows, but found {len(grid_lines)}."
            )

        islands = []
        island_id = 0

        for row_index, line in enumerate(grid_lines):
            tokens = line.split()

            if len(tokens) != cols:
                raise ValueError(
                    f"Row {row_index} must contain {cols} cells, "
                    f"but found {len(tokens)}."
                )

            for col_index, token in enumerate(tokens):

                if token == "-":
                    continue

                try:
                    required_bridges = int(token)
                except ValueError:
                    raise ValueError(
                        f"Invalid cell value '{token}' "
                        f"at row {row_index}, column {col_index}."
                    )

                if not 1 <= required_bridges <= 8:
                    raise ValueError(
                        f"Island clue must be between 1 and 8, "
                        f"found {required_bridges} "
                        f"at row {row_index}, column {col_index}."
                    )

                islands.append(
                    Island(
                        id=island_id,
                        row=row_index,
                        col=col_index,
                        required_bridges=required_bridges,
                    )
                )

                island_id += 1

        if not islands:
            raise ValueError("Puzzle must contain at least one island.")

        return cls(
            rows=rows,
            cols=cols,
            islands=tuple(islands),
            case_id=case_id,
            source=source,
            info=info,
            puzzlink_url=puzzlink_url,
            reference_solution=reference_solution,
            raw_problem=problem,
        )

    @classmethod
    def from_record(
        cls,
        case_id: str,
        record: dict,
    ) -> "Puzzle":
        """Create a Puzzle from one dataset record."""

        if not isinstance(record, dict):
            raise ValueError("Dataset record must be a dictionary.")

        problem = record.get("problem")

        if not isinstance(problem, str):
            raise ValueError(
                f"Record '{case_id}' has no valid problem field."
            )

        solution = record.get("solution")

        if solution is not None and not isinstance(solution, str):
            raise ValueError(
                f"Record '{case_id}' has an invalid solution field."
            )

        return cls.from_problem(
            problem=problem,
            case_id=case_id,
            source=record.get("source", ""),
            info=record.get("info", ""),
            puzzlink_url=record.get("puzzlink_url"),
            reference_solution=solution,
        )
