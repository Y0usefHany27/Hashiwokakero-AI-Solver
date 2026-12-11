
"""Test degree-only feasibility using constraint propagation."""

import json
import time
from collections import deque
from pathlib import Path

from src.core.puzzle import Puzzle
from src.core.graph import build_graph
from src.core.constraints import (
    calculate_island_degrees,
    check_crossing_constraints,
)
from src.core.connectivity import is_connected
from src.core.validator import (
    validate_solution,
    get_validation_errors,
)


DATA_PATH = Path("data/source/raw/Hashi_dataset_000.json")
CASE_INDEX = 2
MAX_NODES = 1_000_000


def solve_degree_only(graph, max_nodes):
    """Find an assignment satisfying island degrees only."""

    islands = graph.puzzle.islands
    edges = graph.edges

    incident = {
        island.id: [
            edge.id
            for edge in graph.get_edges_for_island(island.id)
        ]
        for island in islands
    }

    required = {
        island.id: island.required_bridges
        for island in islands
    }

    nodes = 0
    backtracks = 0
    forced_assignments = 0
    stopped = False

    def propagate(assignments):
        nonlocal forced_assignments

        while True:
            degrees = {
                island.id: 0
                for island in islands
            }

            for edge_id, value in assignments.items():
                edge = edges[edge_id]
                degrees[edge.island_a] += value
                degrees[edge.island_b] += value

            forced = {}

            for island in islands:
                island_id = island.id

                remaining_edges = [
                    edge_id
                    for edge_id in incident[island_id]
                    if edge_id not in assignments
                ]

                remaining_demand = (
                    required[island_id] - degrees[island_id]
                )

                capacity = 2 * len(remaining_edges)

                if remaining_demand < 0:
                    return None

                if remaining_demand > capacity:
                    return None

                if not remaining_edges:
                    if remaining_demand != 0:
                        return None
                    continue

                if remaining_demand == 0:
                    value = 0
                elif remaining_demand == capacity:
                    value = 2
                else:
                    continue

                for edge_id in remaining_edges:
                    if (
                        edge_id in forced
                        and forced[edge_id] != value
                    ):
                        return None

                    forced[edge_id] = value

            if not forced:
                return assignments

            for edge_id, value in forced.items():
                assignments[edge_id] = value

            forced_assignments += len(forced)

    def search(assignments):
        nonlocal nodes, backtracks, stopped

        if nodes >= max_nodes:
            stopped = True
            return None

        nodes += 1

        assignments = propagate(assignments)

        if assignments is None:
            backtracks += 1
            return None

        if len(assignments) == len(edges):
            return assignments

        degrees = {
            island.id: 0
            for island in islands
        }

        for edge_id, value in assignments.items():
            edge = edges[edge_id]
            degrees[edge.island_a] += value
            degrees[edge.island_b] += value

        remaining_counts = {}
        remaining_demands = {}

        for island in islands:
            island_id = island.id

            remaining = [
                edge_id
                for edge_id in incident[island_id]
                if edge_id not in assignments
            ]

            remaining_counts[island_id] = len(remaining)

            remaining_demands[island_id] = (
                required[island_id] - degrees[island_id]
            )

        unassigned = [
            edge
            for edge in edges
            if edge.id not in assignments
        ]

        def edge_priority(edge):
            a = edge.island_a
            b = edge.island_b

            return (
                min(
                    remaining_counts[a],
                    remaining_counts[b],
                ),
                -max(
                    remaining_demands[a],
                    remaining_demands[b],
                ),
                -(
                    remaining_demands[a]
                    + remaining_demands[b]
                ),
            )

        selected = min(
            unassigned,
            key=edge_priority,
        )

        for value in (0, 1, 2):
            child = dict(assignments)
            child[selected.id] = value

            result = search(child)

            if result is not None:
                return result

            if stopped:
                return None

        backtracks += 1
        return None

    start = time.perf_counter()
    solution = search({})
    runtime = time.perf_counter() - start

    if solution is not None:
        status = "SOLUTION FOUND"
    elif stopped:
        status = "NODE LIMIT REACHED - INCONCLUSIVE"
    else:
        status = "SEARCH EXHAUSTED - NO DEGREE-ONLY SOLUTION"

    return {
        "status": status,
        "success": solution is not None,
        "solution": solution,
        "nodes": nodes,
        "backtracks": backtracks,
        "forced_assignments": forced_assignments,
        "runtime": runtime,
    }


def analyze_solution_structure(graph, assignments):
    """Analyze crossings and connected components."""

    # Find selected crossing pairs.
    selected_crossings = []

    for first_id, second_id in graph.crossing_pairs:
        if (
            assignments.get(first_id, 0) > 0
            and assignments.get(second_id, 0) > 0
        ):
            selected_crossings.append(
                (first_id, second_id)
            )

    # Build adjacency using selected bridges.
    adjacency = {
        island.id: []
        for island in graph.puzzle.islands
    }

    for edge in graph.edges:
        if assignments.get(edge.id, 0) > 0:
            adjacency[edge.island_a].append(edge.island_b)
            adjacency[edge.island_b].append(edge.island_a)

    # Find connected components.
    visited = set()
    components = []

    for island_id in adjacency:
        if island_id in visited:
            continue

        component = []
        queue = deque([island_id])
        visited.add(island_id)

        while queue:
            current = queue.popleft()
            component.append(current)

            for neighbor in adjacency[current]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)

        components.append(component)

    components.sort(key=len, reverse=True)

    print("\nSolution Structure Analysis")
    print("-" * 45)

    print(
        f"Selected crossing pairs: {len(selected_crossings)}"
    )

    for pair in selected_crossings[:10]:
        print(f"Crossing edges: {pair}")

    print(
        f"\nConnected components: {len(components)}"
    )

    for index, component in enumerate(components, start=1):
        print(
            f"Component {index}: "
            f"{len(component)} islands"
        )

    print(
        "\nLargest component:",
        len(components[0]) if components else 0,
    )

    print(
        "Smallest component:",
        len(components[-1]) if components else 0,
    )


def main():
    data = json.loads(
        DATA_PATH.read_text(encoding="utf-8")
    )

    case_id, record = list(
        data["data"].items()
    )[CASE_INDEX]

    puzzle = Puzzle.from_record(case_id, record)
    graph = build_graph(puzzle)

    print("Degree-Only Propagation Diagnostic")
    print("-" * 45)
    print(f"Case: {case_id}")
    print(f"Islands: {len(puzzle.islands)}")
    print(f"Edges: {len(graph.edges)}")
    print("Crossing constraints: DISABLED")
    print("Connectivity constraint: DISABLED")
    print(f"Node limit: {MAX_NODES:,}")
    print("-" * 45)

    result = solve_degree_only(graph, MAX_NODES)

    print(f"Status: {result['status']}")
    print(f"Success: {result['success']}")
    print(
        f"Runtime: {result['runtime']:.4f} seconds"
    )
    print(f"Nodes: {result['nodes']:,}")
    print(f"Backtracks: {result['backtracks']:,}")
    print(
        f"Forced assignments: "
        f"{result['forced_assignments']:,}"
    )

    if result["solution"] is None:
        return

    solution = result["solution"]

    print("\nDetailed Constraint Diagnostics")
    print("-" * 45)

    # 1. Check exact island degrees independently.
    actual_degrees = calculate_island_degrees(
        graph,
        solution,
    )

    degree_errors = []

    for island in puzzle.islands:
        actual = actual_degrees[island.id]
        expected = island.required_bridges

        if actual != expected:
            degree_errors.append(
                f"Island {island.id}: "
                f"expected {expected}, got {actual}"
            )

    print(f"Degree constraints: {not degree_errors}")

    for error in degree_errors[:10]:
        print(f"- {error}")

    # 2. Check crossing constraints.
    crossing_valid = check_crossing_constraints(
        graph,
        solution,
    )

    print(f"Crossing constraints: {crossing_valid}")

    # 3. Check connectivity.
    connectivity_valid = is_connected(
        graph,
        solution,
    )

    print(f"Connectivity: {connectivity_valid}")

    # 4. Analyze crossings and connected components.
    analyze_solution_structure(
        graph,
        solution,
    )

    # 5. Full validation.
    print("\nFull Validation")
    print("-" * 45)

    print(
        "Full solution valid:",
        validate_solution(graph, solution),
    )

    errors = get_validation_errors(
        graph,
        solution,
    )

    if errors:
        print("\nValidation Errors:")
        for error in errors:
            print(f"- {error}")
    else:
        print("No validation errors.")


if __name__ == "__main__":
    main()
