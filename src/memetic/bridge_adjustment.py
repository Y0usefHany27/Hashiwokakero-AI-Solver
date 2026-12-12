"""Bridge Adjustment local search operator for Hashiwokakero."""

from src.core.constraints import calculate_island_degrees
from src.core.graph import CandidateEdge, PuzzleGraph
from src.memetic.evaluation import (
    EvaluationWeights,
    evaluate_candidate,
    validate_assignments_input,
)


def adjust_bridges(
    graph: PuzzleGraph,
    assignments: dict[int, int],
    max_iterations: int = 50,
    weights: EvaluationWeights | None = None,
) -> dict[int, int]:
    """
    Adjust bridge counts (0, 1, or 2) on edges incident to unbalanced islands.

    For islands with fewer bridges than required, tries incrementing (+1)
    incident edges. For islands with more bridges than required, tries
    decrementing (-1) incident edges. Moves are accepted strictly when they
    reduce the total constraint-violation penalty.

    Args:
        graph: The PuzzleGraph representing the puzzle and candidate edges.
        assignments: Complete bridge assignment mapping edge_id -> {0, 1, 2}.
        max_iterations: Maximum number of full improvement passes (>= 0).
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
    if current_eval.is_valid:
        return current

    for _ in range(max_iterations):
        improved_in_pass = False
        degrees = calculate_island_degrees(graph, current)

        for island in graph.puzzle.islands:
            current_degree = degrees[island.id]
            required = island.required_bridges

            if current_degree == required:
                continue

            delta = 1 if current_degree < required else -1
            best_edge: CandidateEdge | None = None
            best_eval = current_eval

            for edge in graph.get_edges_for_island(island.id):
                old_count = current[edge.id]
                new_count = old_count + delta
                if new_count not in (0, 1, 2):
                    continue

                current[edge.id] = new_count
                candidate_eval = evaluate_candidate(graph, current, active_weights)
                current[edge.id] = old_count

                if candidate_eval.total_penalty < best_eval.total_penalty:
                    best_eval = candidate_eval
                    best_edge = edge

            if best_edge is not None:
                current[best_edge.id] += delta
                degrees[best_edge.island_a] += delta
                degrees[best_edge.island_b] += delta
                current_eval = best_eval
                improved_in_pass = True

                if current_eval.is_valid:
                    return current

        if not improved_in_pass:
            break

    return current
