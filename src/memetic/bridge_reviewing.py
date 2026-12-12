"""Bridge Reviewing local search operator (direction swapping) for Hashiwokakero."""

from src.core.graph import CandidateEdge, PuzzleGraph
from src.memetic.evaluation import (
    EvaluationWeights,
    evaluate_candidate,
    validate_assignments_input,
)


def review_bridges(
    graph: PuzzleGraph,
    assignments: dict[int, int],
    max_iterations: int = 50,
    weights: EvaluationWeights | None = None,
) -> dict[int, int]:
    """
    Review active bridges around each island and swap bridge directions.

    Transfers 1 (or 2, when moving a full double bridge onto an empty edge)
    bridge from one incident edge to another incident edge of the same island.
    This preserves the central island's degree while resolving wrong bridge
    directions, crossing conflicts, and neighbor degree imbalances.

    Args:
        graph: The PuzzleGraph representing the puzzle and candidate edges.
        assignments: Complete bridge assignment mapping edge_id -> {0, 1, 2}.
        max_iterations: Maximum number of full reviewing passes (>= 0).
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

        for island in graph.puzzle.islands:
            incident_edges = graph.get_edges_for_island(island.id)
            if len(incident_edges) < 2:
                continue

            best_swap: tuple[CandidateEdge, CandidateEdge, int] | None = None
            best_eval = current_eval

            for edge_from in incident_edges:
                count_from = current[edge_from.id]
                if count_from == 0:
                    continue

                for edge_to in incident_edges:
                    if edge_to.id == edge_from.id:
                        continue

                    count_to = current[edge_to.id]
                    if count_to == 2:
                        continue

                    max_transfer = min(count_from, 2 - count_to)
                    for transfer in range(1, max_transfer + 1):
                        current[edge_from.id] = count_from - transfer
                        current[edge_to.id] = count_to + transfer

                        candidate_eval = evaluate_candidate(
                            graph,
                            current,
                            active_weights,
                        )

                        current[edge_from.id] = count_from
                        current[edge_to.id] = count_to

                        if candidate_eval.total_penalty < best_eval.total_penalty:
                            best_eval = candidate_eval
                            best_swap = (edge_from, edge_to, transfer)

            if best_swap is not None:
                edge_from, edge_to, transfer = best_swap
                current[edge_from.id] -= transfer
                current[edge_to.id] += transfer
                current_eval = best_eval
                improved_in_pass = True

                if current_eval.is_valid:
                    return current

        if not improved_in_pass:
            break

    return current
