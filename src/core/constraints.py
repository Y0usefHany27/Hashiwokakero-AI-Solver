
"""Hashiwokakero constraint checks for partial and complete solutions."""

from src.core.graph import PuzzleGraph


def _calculate_assignment_state(
    graph: PuzzleGraph,
    assignments: dict[int, int],
) -> tuple[dict[int, int], dict[int, int]]:
    """
    Calculate island degrees and remaining bridge capacities
    in a single pass over candidate edges.
    """

    degrees = {
        island.id: 0
        for island in graph.puzzle.islands
    }

    remaining_capacity = {
        island.id: 0
        for island in graph.puzzle.islands
    }

    for edge in graph.edges:
        if edge.id not in assignments:
            remaining_capacity[edge.island_a] += 2
            remaining_capacity[edge.island_b] += 2
            continue

        bridge_count = assignments[edge.id]

        if type(bridge_count) is not int or bridge_count not in (0, 1, 2):
            raise ValueError(
                f"Invalid bridge count {bridge_count} for edge {edge.id}."
            )

        degrees[edge.island_a] += bridge_count
        degrees[edge.island_b] += bridge_count

    return degrees, remaining_capacity


def calculate_island_degrees(
    graph: PuzzleGraph,
    assignments: dict[int, int],
) -> dict[int, int]:
    """Calculate the current bridge degree of every island."""

    degrees, _ = _calculate_assignment_state(graph, assignments)
    return degrees


def check_degree_limits(
    graph: PuzzleGraph,
    assignments: dict[int, int],
) -> bool:
    """Check that no island exceeds its required bridge count."""

    degrees = calculate_island_degrees(graph, assignments)

    return all(
        degrees[island.id] <= island.required_bridges
        for island in graph.puzzle.islands
    )


def check_remaining_capacity(
    graph: PuzzleGraph,
    assignments: dict[int, int],
) -> bool:
    """Check whether every island can still reach its required degree."""

    degrees, remaining_capacity = _calculate_assignment_state(
        graph,
        assignments,
    )

    return all(
        degrees[island.id] + remaining_capacity[island.id]
        >= island.required_bridges
        for island in graph.puzzle.islands
    )


def check_crossing_constraints(
    graph: PuzzleGraph,
    assignments: dict[int, int],
) -> bool:
    """Ensure that two crossing edges are not both selected."""

    for edge_id, bridge_count in assignments.items():
        if type(bridge_count) is not int or bridge_count not in (0, 1, 2):
            return False

        if bridge_count == 0:
            continue

        for crossing_edge_id in graph.get_crossing_edges(edge_id):
            if assignments.get(crossing_edge_id, 0) > 0:
                return False

    return True


def is_partial_assignment_valid(
    graph: PuzzleGraph,
    assignments: dict[int, int],
) -> bool:
    """
    Check whether a partial assignment can still lead to a solution.

    An edge missing from assignments is considered undecided.
    """

    valid_edge_ids = {
        edge.id
        for edge in graph.edges
    }

    if not set(assignments).issubset(valid_edge_ids):
        return False

    degrees, remaining_capacity = _calculate_assignment_state(
        graph,
        assignments,
    )

    for island in graph.puzzle.islands:
        island_id = island.id
        current_degree = degrees[island_id]

        if current_degree > island.required_bridges:
            return False

        if (
            current_degree + remaining_capacity[island_id]
            < island.required_bridges
        ):
            return False

    return check_crossing_constraints(graph, assignments)


def is_complete_assignment_valid(
    graph: PuzzleGraph,
    assignments: dict[int, int],
) -> bool:
    """Check whether every edge is assigned and all island degrees match."""

    valid_edge_ids = {
        edge.id
        for edge in graph.edges
    }

    if set(assignments) != valid_edge_ids:
        return False

    try:
        degrees = calculate_island_degrees(graph, assignments)
    except ValueError:
        return False

    if not check_crossing_constraints(graph, assignments):
        return False

    return all(
        degrees[island.id] == island.required_bridges
        for island in graph.puzzle.islands
    )
