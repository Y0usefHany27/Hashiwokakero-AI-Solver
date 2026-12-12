
"""Diagnostic solver: check island degrees without crossing/connectivity."""

import argparse
import json
from pathlib import Path
from time import perf_counter

from src.core.puzzle import Puzzle
from src.core.graph import build_graph


def solve_degree_only(graph, max_nodes=100_000):
    islands = graph.puzzle.islands
    island_lookup = {island.id: island for island in islands}

    # Each island starts with zero assigned bridges.
    degrees = {island.id: 0 for island in islands}

    # Number of edges that have not been assigned yet.
    remaining = {
        island.id: len(graph.get_edges_for_island(island.id))
        for island in islands
    }

    # Static ordering: prioritize edges connected to islands
    # with higher bridge requirements and fewer available edges.
    ordered_edges = sorted(
        graph.edges,
        key=lambda edge: (
            min(
                len(graph.get_edges_for_island(edge.island_a)),
                len(graph.get_edges_for_island(edge.island_b)),
            ),
            -(
                island_lookup[edge.island_a].required_bridges
                + island_lookup[edge.island_b].required_bridges
            ),
            edge.id,
        ),
    )

    assignments = {}
    nodes_explored = 0
    backtracks = 0
    stopped_by_limit = False
    solution = None

    def search(index):
        nonlocal nodes_explored
        nonlocal backtracks
        nonlocal stopped_by_limit
        nonlocal solution

        if nodes_explored >= max_nodes:
            stopped_by_limit = True
            return False

        nodes_explored += 1

        if index == len(ordered_edges):
            if all(
                degrees[island.id] == island.required_bridges
                for island in islands
            ):
                solution = assignments.copy()
                return True

            return False

        edge = ordered_edges[index]
        a = edge.island_a
        b = edge.island_b

        # Remove this edge from the remaining capacity of both endpoints.
        remaining[a] -= 1
        remaining[b] -= 1

        island_a = island_lookup[a]
        island_b = island_lookup[b]

        demand_a = island_a.required_bridges - degrees[a]
        demand_b = island_b.required_bridges - degrees[b]

        # An edge cannot provide more bridges than either endpoint needs.
        max_value = min(2, demand_a, demand_b)

        # Try larger bridge counts first.
        for value in range(max_value, -1, -1):
            degrees[a] += value
            degrees[b] += value
            assignments[edge.id] = value

            # Check whether both endpoints can still reach their targets.
            valid = (
                degrees[a] <= island_a.required_bridges
                and degrees[b] <= island_b.required_bridges
                and degrees[a] + 2 * remaining[a]
                >= island_a.required_bridges
                and degrees[b] + 2 * remaining[b]
                >= island_b.required_bridges
            )

            if valid and search(index + 1):
                return True

            if stopped_by_limit:
                assignments.pop(edge.id, None)
                degrees[a] -= value
                degrees[b] -= value
                remaining[a] += 1
                remaining[b] += 1
                return False

            assignments.pop(edge.id, None)
            degrees[a] -= value
            degrees[b] -= value
            backtracks += 1

        # Restore remaining capacities before returning.
        remaining[a] += 1
        remaining[b] += 1

        return False

    start_time = perf_counter()

    # A necessary condition for any degree assignment.
    total_demand = sum(
        island.required_bridges for island in islands
    )

    if total_demand % 2 != 0:
        success = False
    else:
        success = search(0)

    runtime = perf_counter() - start_time

    return {
        "success": success,
        "solution": solution or {},
        "nodes": nodes_explored,
        "backtracks": backtracks,
        "runtime": runtime,
        "stopped_by_limit": stopped_by_limit,
        "total_demand": total_demand,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--case-index", type=int, default=2)
    parser.add_argument("--max-nodes", type=int, default=100_000)
    args = parser.parse_args()

    dataset_path = Path("data/source/raw/Hashi_dataset_000.json")
    data = json.loads(dataset_path.read_text(encoding="utf-8"))

    cases = list(data["data"].items())

    if not 0 <= args.case_index < len(cases):
        raise ValueError("Case index is outside the dataset range.")

    case_id, record = cases[args.case_index]
    puzzle = Puzzle.from_record(case_id, record)
    graph = build_graph(puzzle)

    print("Degree-Only Diagnostic")
    print("-" * 45)
    print("Case:", case_id)
    print("Islands:", len(puzzle.islands))
    print("Edges:", len(graph.edges))
    print(
        "Crossing constraints: DISABLED"
    )
    print(
        "Connectivity constraint: DISABLED"
    )
    print("Node limit:", args.max_nodes)
    print("-" * 45)

    result = solve_degree_only(
        graph,
        max_nodes=args.max_nodes,
    )

    print("Success:", result["success"])
    print("Total demand:", result["total_demand"])
    print("Runtime:", round(result["runtime"], 4))
    print("Nodes:", result["nodes"])
    print("Backtracks:", result["backtracks"])

    if result["stopped_by_limit"]:
        print("Message: Node limit reached; result is inconclusive.")
    elif result["success"]:
        print("Message: A degree-valid assignment was found.")
        print("Solution edges:", len(result["solution"]))
    else:
        print("Message: No degree-valid assignment exists.")


if __name__ == "__main__":
    main()
