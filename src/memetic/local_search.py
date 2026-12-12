"""Coordinator for the Hashiwokakero Memetic Local Search pipeline."""

from dataclasses import dataclass

from src.core.graph import PuzzleGraph
from src.memetic.bridge_adjustment import adjust_bridges
from src.memetic.bridge_reviewing import review_bridges
from src.memetic.evaluation import (
    EvaluationResult,
    EvaluationWeights,
    evaluate_candidate,
    validate_assignments_input,
)
from src.memetic.sub_networking import merge_sub_networks


@dataclass(frozen=True)
class LocalSearchResult:
    """Detailed output returned by local_search_with_details()."""

    assignments: dict[int, int]
    initial_evaluation: EvaluationResult
    final_evaluation: EvaluationResult
    iterations: int


def local_search_with_details(
    graph: PuzzleGraph,
    assignments: dict[int, int],
    max_iterations: int = 20,
    operator_iterations: int = 50,
    weights: EvaluationWeights | None = None,
) -> LocalSearchResult:
    """
    Run the combined local search pipeline and return evaluation metadata.

    Each outer iteration applies the three local search operators in sequence:
    1. Bridge Adjustment (fix island degree imbalances)
    2. Bridge Reviewing (swap bridge directions to escape local optima/crossings)
    3. Sub-networking (merge isolated connected components)

    Iterations stop early when a valid complete solution is reached or when an
    entire cycle produces no further penalty reduction.

    Args:
        graph: The PuzzleGraph representing the puzzle and candidate edges.
        assignments: Complete bridge assignment mapping edge_id -> {0, 1, 2}.
        max_iterations: Maximum number of full 3-operator cycles (>= 0).
        operator_iterations: Maximum passes per individual operator (>= 0).
        weights: Optional penalty weights for candidate evaluation.

    Returns:
        A LocalSearchResult containing the improved assignments and metrics.
    """
    if type(max_iterations) is not int or max_iterations < 0:
        raise ValueError("max_iterations must be a non-negative integer.")

    if type(operator_iterations) is not int or operator_iterations < 0:
        raise ValueError("operator_iterations must be a non-negative integer.")

    active_weights = weights if weights is not None else EvaluationWeights()
    current = validate_assignments_input(graph, assignments)
    initial_eval = evaluate_candidate(graph, current, active_weights)
    current_eval = initial_eval

    if max_iterations == 0 or operator_iterations == 0 or current_eval.is_valid:
        return LocalSearchResult(
            assignments=current,
            initial_evaluation=initial_eval,
            final_evaluation=current_eval,
            iterations=0,
        )

    iterations_run = 0

    for iteration in range(1, max_iterations + 1):
        iterations_run = iteration

        after_adjust = adjust_bridges(
            graph,
            current,
            max_iterations=operator_iterations,
            weights=active_weights,
        )
        after_review = review_bridges(
            graph,
            after_adjust,
            max_iterations=operator_iterations,
            weights=active_weights,
        )
        after_merge = merge_sub_networks(
            graph,
            after_review,
            max_iterations=operator_iterations,
            weights=active_weights,
        )

        candidate_eval = evaluate_candidate(graph, after_merge, active_weights)
        if candidate_eval.total_penalty >= current_eval.total_penalty:
            break

        current = after_merge
        current_eval = candidate_eval

        if current_eval.is_valid:
            break

    return LocalSearchResult(
        assignments=current,
        initial_evaluation=initial_eval,
        final_evaluation=current_eval,
        iterations=iterations_run,
    )


def local_search(
    graph: PuzzleGraph,
    assignments: dict[int, int],
    max_iterations: int = 20,
    operator_iterations: int = 50,
    weights: EvaluationWeights | None = None,
) -> dict[int, int]:
    """
    Refine a candidate Hashiwokakero solution using the three local search operators.

    This is the primary public entry point designed for future integration with
    the Memetic Algorithm.

    Args:
        graph: The PuzzleGraph representing the puzzle and candidate edges.
        assignments: Complete bridge assignment mapping edge_id -> {0, 1, 2}.
        max_iterations: Maximum number of full 3-operator cycles (>= 0).
        operator_iterations: Maximum passes per individual operator (>= 0).
        weights: Optional penalty weights for candidate evaluation.

    Returns:
        A new bridge assignment dictionary that is at least as good as the input.
    """
    return local_search_with_details(
        graph=graph,
        assignments=assignments,
        max_iterations=max_iterations,
        operator_iterations=operator_iterations,
        weights=weights,
    ).assignments
