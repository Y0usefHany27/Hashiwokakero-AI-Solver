"""Common interface and result type for all solvers."""

# TODO: Define a shared solver interface and normalized result structure.

"""Common solver interface and normalized result type."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from src.core.puzzle import Puzzle


@dataclass
class SolverResult:
    """Store the normalized result of any solving algorithm."""

    success: bool

    # Edge ID -> number of bridges (0, 1, or 2).
    solution: dict[int, int] = field(default_factory=dict)

    # Performance metrics.
    runtime_seconds: float = 0.0
    nodes_explored: int = 0
    backtracks: int = 0
    constraint_checks: int = 0

    # Additional information for different algorithms.
    message: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


class BaseSolver(ABC):
    """Abstract interface that all solving algorithms must implement."""

    @abstractmethod
    def solve(
        self,
        puzzle: Puzzle,
        config: dict[str, Any] | None = None,
    ) -> SolverResult:
        """
        Solve a Hashiwokakero puzzle.

        Args:
            puzzle: The puzzle instance to solve.
            config: Optional algorithm-specific configuration.

        Returns:
            A normalized SolverResult.
        """
        raise NotImplementedError(
            "Every solver must implement the solve() method."
        )
