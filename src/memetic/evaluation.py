"""Shared evaluation and validation helpers for memetic local search."""

from dataclasses import dataclass

from src.core.constraints import calculate_island_degrees
from src.core.graph import PuzzleGraph
from src.core.validator import validate_solution


@dataclass(frozen=True)
class EvaluationWeights:
    """Penalty weights used to compare candidate Hashiwokakero solutions."""

    degree_weight: float = 2.0
    crossing_weight: float = 5.0
    component_weight: float = 3.0

    def __post_init__(self) -> None:
        for field_name, value in (
            ("degree_weight", self.degree_weight),
            ("crossing_weight", self.crossing_weight),
            ("component_weight", self.component_weight),
        ):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(f"{field_name} must be a positive number.")
            if value <= 0:
                raise ValueError(f"{field_name} must be greater than zero.")


@dataclass(frozen=True)
class EvaluationResult:
    """Structured constraint-violation summary for a candidate assignment."""

    total_penalty: float
    degree_error: int
    crossing_count: int
    component_count: int
    is_valid: bool


def validate_assignments_input(
    graph: PuzzleGraph,
    assignments: dict[int, int],
) -> dict[int, int]:
    """
    Validate graph and complete bridge assignments, returning a safe copy.

    Args:
        graph: The puzzle graph defining islands, candidate edges, and crossings.
        assignments: Mapping from every candidate edge ID to bridge count (0, 1, 2).

    Returns:
        A validated shallow copy of assignments.
    """
    if not isinstance(graph, PuzzleGraph):
        raise TypeError("graph must be a PuzzleGraph instance.")

    if not isinstance(assignments, dict):
        raise TypeError("assignments must be a dictionary mapping edge IDs to bridge counts.")

    expected_edge_ids = {edge.id for edge in graph.edges}
    provided_edge_ids = set(assignments)

    unknown_edges = provided_edge_ids - expected_edge_ids
    if unknown_edges:
        raise ValueError(f"Unknown edge IDs in assignments: {sorted(unknown_edges)}")

    missing_edges = expected_edge_ids - provided_edge_ids
    if missing_edges:
        raise ValueError(f"Missing assignments for candidate edges: {sorted(missing_edges)}")

    validated: dict[int, int] = {}
    for edge_id, bridge_count in assignments.items():
        if type(bridge_count) is not int or bridge_count not in (0, 1, 2):
            raise ValueError(
                f"Invalid bridge count {bridge_count!r} for edge {edge_id}. Expected 0, 1, or 2."
            )
        validated[edge_id] = bridge_count

    return validated


def count_crossings(
    graph: PuzzleGraph,
    assignments: dict[int, int],
) -> int:
    """Count active crossing edge pairs in the given assignment."""
    return sum(
        1
        for first_id, second_id in graph.crossing_pairs
        if assignments[first_id] > 0 and assignments[second_id] > 0
    )


def get_connected_components(
    graph: PuzzleGraph,
    assignments: dict[int, int],
) -> list[set[int]]:
    """
    Return all connected island components formed by active bridges (> 0).

    Runs in O(V + E) time over the graph islands and candidate edges.
    """
    island_ids = [island.id for island in graph.puzzle.islands]
    if not island_ids:
        return []

    adjacency: dict[int, list[int]] = {island_id: [] for island_id in island_ids}
    for edge in graph.edges:
        if assignments[edge.id] > 0:
            adjacency[edge.island_a].append(edge.island_b)
            adjacency[edge.island_b].append(edge.island_a)

    visited: set[int] = set()
    components: list[set[int]] = []

    for start_id in island_ids:
        if start_id in visited:
            continue

        component: set[int] = set()
        stack = [start_id]
        visited.add(start_id)

        while stack:
            current_id = stack.pop()
            component.add(current_id)

            for neighbor_id in adjacency[current_id]:
                if neighbor_id not in visited:
                    visited.add(neighbor_id)
                    stack.append(neighbor_id)

        components.append(component)

    return components


def evaluate_candidate(
    graph: PuzzleGraph,
    assignments: dict[int, int],
    weights: EvaluationWeights | None = None,
) -> EvaluationResult:
    """
    Evaluate constraint violations for a candidate bridge assignment.

    Lower total_penalty is better; 0.0 indicates a valid complete solution.
    """
    active_weights = weights if weights is not None else EvaluationWeights()

    degrees = calculate_island_degrees(graph, assignments)
    degree_error = sum(
        abs(degrees[island.id] - island.required_bridges)
        for island in graph.puzzle.islands
    )
    crossing_count = count_crossings(graph, assignments)
    components = get_connected_components(graph, assignments)
    component_count = len(components)
    disconnected_penalty = max(0, component_count - 1)

    total_penalty = (
        active_weights.degree_weight * degree_error
        + active_weights.crossing_weight * crossing_count
        + active_weights.component_weight * disconnected_penalty
    )

    is_valid = (
        degree_error == 0
        and crossing_count == 0
        and validate_solution(graph, assignments)
    )

    return EvaluationResult(
        total_penalty=float(total_penalty),
        degree_error=degree_error,
        crossing_count=crossing_count,
        component_count=component_count,
        is_valid=is_valid,
    )
