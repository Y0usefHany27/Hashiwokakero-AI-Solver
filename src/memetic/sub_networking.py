"""Sub-networking local search operator (merging isolated components) for Hashiwokakero."""

from src.core.graph import CandidateEdge, PuzzleGraph
from src.memetic.evaluation import (
    EvaluationResult,
    EvaluationWeights,
    evaluate_candidate,
    get_connected_components,
    validate_assignments_input,
)


def _other_endpoint(edge: CandidateEdge, island_id: int) -> int:
    """Return the neighbor island ID on the opposite end of edge."""
    return edge.island_b if edge.island_a == island_id else edge.island_a


def _build_edge_pair_lookup(graph: PuzzleGraph) -> dict[tuple[int, int], CandidateEdge]:
    """Map sorted island-pair keys (a, b) to their CandidateEdge."""
    return {edge.key: edge for edge in graph.edges}


def _find_best_merge_move(
    graph: PuzzleGraph,
    current: dict[int, int],
    current_eval: EvaluationResult,
    edge_by_pair: dict[tuple[int, int], CandidateEdge],
    weights: EvaluationWeights,
) -> tuple[dict[int, int], EvaluationResult] | None:
    """
    Search for the single best move that reduces penalty and merges components.

    Considers:
    1. Direct inter-component bridge additions (+1 on an edge between two
       different connected components).
    2. Degree-preserving 2-edge rewiring (4-island swap): decrement 1 bridge
       on an intra-component edge (u1, v1) in component C1 and 1 bridge on an
       intra-component edge (u2, v2) in component C2, while incrementing 1 bridge
       on two inter-component edges linking {u1, v1} to {u2, v2}.
    """
    components = get_connected_components(graph, current)
    if len(components) <= 1:
        return None

    component_of: dict[int, int] = {}
    for comp_idx, component in enumerate(components):
        for island_id in component:
            component_of[island_id] = comp_idx

    best_deltas: dict[int, int] | None = None
    best_eval = current_eval

    # 1. Direct inter-component bridge additions.
    for edge in graph.edges:
        if current[edge.id] >= 2:
            continue
        if component_of[edge.island_a] == component_of[edge.island_b]:
            continue

        current[edge.id] += 1
        candidate_eval = evaluate_candidate(graph, current, weights)
        current[edge.id] -= 1

        if candidate_eval.total_penalty < best_eval.total_penalty:
            best_eval = candidate_eval
            best_deltas = {edge.id: 1}

    # 2. Degree-preserving 2-edge rewiring between distinct components.
    for edge_a in graph.edges:
        if current[edge_a.id] == 0:
            continue

        u1, v1 = edge_a.island_a, edge_a.island_b
        comp_a = component_of[u1]
        if component_of[v1] != comp_a:
            continue

        for bridge_1 in graph.get_edges_for_island(u1):
            if bridge_1.id == edge_a.id or current[bridge_1.id] >= 2:
                continue

            x = _other_endpoint(bridge_1, u1)
            comp_b = component_of[x]
            if comp_b == comp_a:
                continue

            for bridge_2 in graph.get_edges_for_island(v1):
                if (
                    bridge_2.id == edge_a.id
                    or bridge_2.id == bridge_1.id
                    or current[bridge_2.id] >= 2
                ):
                    continue

                y = _other_endpoint(bridge_2, v1)
                if y == x or component_of[y] != comp_b:
                    continue

                pair_key = (x, y) if x < y else (y, x)
                edge_b = edge_by_pair.get(pair_key)
                if edge_b is None or current[edge_b.id] == 0:
                    continue

                deltas = {
                    edge_a.id: -1,
                    edge_b.id: -1,
                    bridge_1.id: 1,
                    bridge_2.id: 1,
                }
                for eid, delta in deltas.items():
                    current[eid] += delta

                candidate_eval = evaluate_candidate(graph, current, weights)

                for eid, delta in deltas.items():
                    current[eid] -= delta

                if candidate_eval.total_penalty < best_eval.total_penalty:
                    best_eval = candidate_eval
                    best_deltas = deltas

    if best_deltas is None:
        return None

    return best_deltas, best_eval


def merge_sub_networks(
    graph: PuzzleGraph,
    assignments: dict[int, int],
    max_iterations: int = 50,
    weights: EvaluationWeights | None = None,
) -> dict[int, int]:
    """
    Detect isolated sub-networks (disconnected components) and merge them.

    Applies direct inter-component bridge additions when beneficial and
    degree-preserving 4-island bridge rewiring (2-edge swaps) when all island
    degrees are already balanced. Moves are accepted strictly when they reduce
    total_penalty.

    Args:
        graph: The PuzzleGraph representing the puzzle and candidate edges.
        assignments: Complete bridge assignment mapping edge_id -> {0, 1, 2}.
        max_iterations: Maximum number of component-merging steps (>= 0).
        weights: Optional penalty weights for candidate evaluation.

    Returns:
        A new bridge assignment dictionary that is at least as good as the input.
    """
    if type(max_iterations) is not int or max_iterations < 0:
        raise ValueError("max_iterations must be a non-negative integer.")

    active_weights = weights if weights is not None else EvaluationWeights()
    current = validate_assignments_input(graph, assignments)

    if max_iterations == 0:
        return current

    current_eval = evaluate_candidate(graph, current, active_weights)
    if current_eval.is_valid or current_eval.component_count <= 1:
        return current

    edge_by_pair = _build_edge_pair_lookup(graph)

    for _ in range(max_iterations):
        if current_eval.component_count <= 1 or current_eval.is_valid:
            break

        move = _find_best_merge_move(
            graph,
            current,
            current_eval,
            edge_by_pair,
            active_weights,
        )
        if move is None:
            break

        best_deltas, best_eval = move
        for edge_id, delta in best_deltas.items():
            current[edge_id] += delta
        current_eval = best_eval

    return current
