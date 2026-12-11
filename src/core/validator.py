"""Validate complete Hashiwokakero solutions."""

# TODO: Combine degree, crossing, and connectivity checks.

"""Validate complete Hashiwokakero solutions."""

from src.core.graph import PuzzleGraph
from src.core.constraints import is_complete_assignment_valid
from src.core.connectivity import is_connected


def validate_solution(
    graph: PuzzleGraph,
    assignments: dict[int, int],
) -> bool:
    """
    Validate a complete Hashiwokakero solution.

    Checks:
    1. Every candidate edge has an assignment.
    2. Every island has its exact required degree.
    3. No two selected bridges cross.
    4. All islands belong to one connected network.
    """

    # Check edge assignments, island degrees, and crossings.
    if not is_complete_assignment_valid(graph, assignments):
        return False

    # Check that all islands are connected.
    if not is_connected(graph, assignments):
        return False

    return True


def get_validation_errors(
    graph: PuzzleGraph,
    assignments: dict[int, int],
) -> list[str]:
    """Return descriptive errors for an invalid solution."""

    errors = []

    expected_edge_ids = {
        edge.id
        for edge in graph.edges
    }

    assigned_edge_ids = set(assignments)

    # Check missing and unknown edge assignments.
    missing_edges = expected_edge_ids - assigned_edge_ids
    unknown_edges = assigned_edge_ids - expected_edge_ids

    if missing_edges:
        errors.append(
            f"Missing assignments for edges: {sorted(missing_edges)}"
        )

    if unknown_edges:
        errors.append(
            f"Unknown edge IDs: {sorted(unknown_edges)}"
        )

    # Stop further checks if assignments are incomplete or invalid.
    if missing_edges or unknown_edges:
        return errors

    # Check bridge counts.
    invalid_counts = [
        edge_id
        for edge_id, count in assignments.items()
        if count not in (0, 1, 2)
    ]

    if invalid_counts:
        errors.append(
            f"Invalid bridge counts on edges: {sorted(invalid_counts)}"
        )
        return errors

    # Check exact island degrees and crossing constraints.
    if not is_complete_assignment_valid(graph, assignments):
        errors.append(
            "Island degree requirements or crossing constraints are violated."
        )

    # Check network connectivity.
    if not is_connected(graph, assignments):
        errors.append(
            "Not all islands are connected in one network."
        )

    return errors
