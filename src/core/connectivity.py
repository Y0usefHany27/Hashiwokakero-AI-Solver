
"""Connectivity checks for Hashiwokakero bridge networks."""

from src.core.graph import PuzzleGraph


def get_connected_islands(
    graph: PuzzleGraph,
    assignments: dict[int, int],
    start_island_id: int | None = None,
) -> set[int]:
    """Return islands reachable through selected bridges."""

    if not graph.puzzle.islands:
        return set()

    island_ids = {
        island.id for island in graph.puzzle.islands
    }

    if start_island_id is None:
        start_island_id = next(iter(island_ids))

    if start_island_id not in island_ids:
        raise ValueError(f"Unknown island ID: {start_island_id}")

    edges_by_id = {
        edge.id: edge for edge in graph.edges
    }

    adjacency = {
        island_id: []
        for island_id in island_ids
    }

    for edge_id, bridge_count in assignments.items():
        if edge_id not in edges_by_id:
            raise ValueError(f"Unknown edge ID: {edge_id}")

        if type(bridge_count) is not int or bridge_count not in (0, 1, 2):
            raise ValueError(
                f"Invalid bridge count {bridge_count} for edge {edge_id}."
            )

        if bridge_count > 0:
            edge = edges_by_id[edge_id]
            adjacency[edge.island_a].append(edge.island_b)
            adjacency[edge.island_b].append(edge.island_a)

    visited = set()
    stack = [start_island_id]

    while stack:
        current_island = stack.pop()

        if current_island in visited:
            continue

        visited.add(current_island)

        for neighbor in adjacency[current_island]:
            if neighbor not in visited:
                stack.append(neighbor)

    return visited


def is_connected(
    graph: PuzzleGraph,
    assignments: dict[int, int],
) -> bool:
    """Check whether all islands belong to one connected network."""

    island_ids = {
        island.id for island in graph.puzzle.islands
    }

    if not island_ids:
        return False

    return get_connected_islands(graph, assignments) == island_ids


def is_potentially_connected(
    graph: PuzzleGraph,
    assignments: dict[int, int],
) -> bool:
    """
    Check whether all islands can still be connected.

    Selected edges and undecided edges are considered available.
    Edges assigned zero are excluded.
    """

    island_ids = {
        island.id for island in graph.puzzle.islands
    }

    if not island_ids:
        return False

    # Validate assignments.
    valid_edge_ids = {
        edge.id for edge in graph.edges
    }

    for edge_id, bridge_count in assignments.items():
        if edge_id not in valid_edge_ids:
            raise ValueError(f"Unknown edge ID: {edge_id}")

        if type(bridge_count) is not int or bridge_count not in (0, 1, 2):
            raise ValueError(
                f"Invalid bridge count {bridge_count} for edge {edge_id}."
            )

    # Build adjacency using all edges except assigned-zero edges.
    adjacency = {}

    for edge in graph.edges:
        if assignments.get(edge.id) == 0:
            continue

        adjacency.setdefault(edge.island_a, []).append(edge.island_b)
        adjacency.setdefault(edge.island_b, []).append(edge.island_a)

    # DFS traversal.
    start = next(iter(island_ids))
    visited = {start}
    stack = [start]

    while stack:
        current = stack.pop()

        for neighbor in adjacency.get(current, ()):
            if neighbor not in visited:
                visited.add(neighbor)
                stack.append(neighbor)

    return len(visited) == len(island_ids)
