
"""Independent geometry tests for Hashiwokakero graph construction."""

import json
from itertools import combinations
from pathlib import Path

from src.core.puzzle import Puzzle
from src.core.graph import build_graph, _edges_cross


DATA_PATH = Path("data/source/raw/Hashi_dataset_000.json")
CASE_INDEX = 2


def test_candidate_edges(puzzle, graph):
    """Verify candidate edges connect consecutive islands only."""

    island_lookup = {
        island.id: island
        for island in puzzle.islands
    }

    expected_pairs = set()

    rows = {}
    columns = {}

    for island in puzzle.islands:
        rows.setdefault(island.row, []).append(island)
        columns.setdefault(island.col, []).append(island)

    for row_islands in rows.values():
        row_islands.sort(key=lambda island: island.col)

        for first, second in zip(row_islands, row_islands[1:]):
            expected_pairs.add(
                tuple(sorted((first.id, second.id)))
            )

    for column_islands in columns.values():
        column_islands.sort(key=lambda island: island.row)

        for first, second in zip(
            column_islands,
            column_islands[1:],
        ):
            expected_pairs.add(
                tuple(sorted((first.id, second.id)))
            )

    actual_pairs = {
        edge.key
        for edge in graph.edges
    }

    missing = expected_pairs - actual_pairs
    unexpected = actual_pairs - expected_pairs

    print("\nCandidate Edge Test")
    print("-" * 45)
    print(f"Expected edges: {len(expected_pairs)}")
    print(f"Actual edges: {len(actual_pairs)}")
    print(f"Missing edges: {len(missing)}")
    print(f"Unexpected edges: {len(unexpected)}")

    return not missing and not unexpected


def test_crossing_pairs(graph):
    """Compare stored crossing pairs against independent geometry checks."""

    island_lookup = {
        island.id: island
        for island in graph.puzzle.islands
    }

    expected_crossings = set()

    for first, second in combinations(graph.edges, 2):
        if _edges_cross(first, second, island_lookup):
            expected_crossings.add(
                (first.id, second.id)
            )

    actual_crossings = set(graph.crossing_pairs)

    missing = expected_crossings - actual_crossings
    unexpected = actual_crossings - expected_crossings

    print("\nCrossing Pair Test")
    print("-" * 45)
    print(f"Expected crossing pairs: {len(expected_crossings)}")
    print(f"Actual crossing pairs: {len(actual_crossings)}")
    print(f"Missing crossing pairs: {len(missing)}")
    print(f"Unexpected crossing pairs: {len(unexpected)}")

    return not missing and not unexpected


def test_edge_geometry(puzzle, graph):
    """Check that every edge is straight and has no island in its interior."""

    island_lookup = {
        island.id: island
        for island in puzzle.islands
    }

    invalid_edges = []

    for edge in graph.edges:
        first = island_lookup[edge.island_a]
        second = island_lookup[edge.island_b]

        if edge.horizontal:
            if first.row != second.row:
                invalid_edges.append(edge.id)
                continue

            low = min(first.col, second.col)
            high = max(first.col, second.col)

            blocked = any(
                island.id not in (first.id, second.id)
                and island.row == first.row
                and low < island.col < high
                for island in puzzle.islands
            )

        else:
            if first.col != second.col:
                invalid_edges.append(edge.id)
                continue

            low = min(first.row, second.row)
            high = max(first.row, second.row)

            blocked = any(
                island.id not in (first.id, second.id)
                and island.col == first.col
                and low < island.row < high
                for island in puzzle.islands
            )

        if blocked:
            invalid_edges.append(edge.id)

    print("\nEdge Geometry Test")
    print("-" * 45)
    print(f"Invalid edges: {len(invalid_edges)}")

    if invalid_edges:
        print(f"Invalid edge IDs: {invalid_edges[:10]}")

    return not invalid_edges


def main():
    data = json.loads(
        DATA_PATH.read_text(encoding="utf-8")
    )

    case_id, record = list(
        data["data"].items()
    )[CASE_INDEX]

    puzzle = Puzzle.from_record(case_id, record)
    graph = build_graph(puzzle)

    print("Graph Geometry Diagnostic")
    print("=" * 45)
    print(f"Case: {case_id}")
    print(f"Islands: {len(puzzle.islands)}")
    print(f"Edges: {len(graph.edges)}")
    print(f"Crossing pairs: {len(graph.crossing_pairs)}")

    results = {
        "Candidate edges": test_candidate_edges(puzzle, graph),
        "Crossing pairs": test_crossing_pairs(graph),
        "Edge geometry": test_edge_geometry(puzzle, graph),
    }

    print("\nFinal Results")
    print("=" * 45)

    for name, passed in results.items():
        print(f"{name}: {'PASS' if passed else 'FAIL'}")

    print(
        "\nOverall:",
        "PASS" if all(results.values()) else "FAIL",
    )


if __name__ == "__main__":
    main()
