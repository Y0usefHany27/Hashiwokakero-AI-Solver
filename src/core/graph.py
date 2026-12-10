
"""Build graph representations from Hashiwokakero puzzles."""

from dataclasses import dataclass, field

from src.core.puzzle import Puzzle


@dataclass(frozen=True)
class CandidateEdge:
    id: int
    island_a: int
    island_b: int
    horizontal: bool

    @property
    def key(self) -> tuple[int, int]:
        return tuple(sorted((self.island_a, self.island_b)))


@dataclass(frozen=True)
class PuzzleGraph:
    puzzle: Puzzle
    edges: tuple[CandidateEdge, ...]
    crossing_pairs: frozenset[tuple[int, int]]

    incident_edges: dict[int, tuple[CandidateEdge, ...]] = field(
        default_factory=dict
    )

    crossing_edges_by_edge: dict[int, tuple[int, ...]] = field(
        default_factory=dict
    )

    def get_edges_for_island(
        self,
        island_id: int,
    ) -> tuple[CandidateEdge, ...]:
        return self.incident_edges.get(island_id, ())

    def get_crossing_edges(self, edge_id: int) -> tuple[int, ...]:
        return self.crossing_edges_by_edge.get(edge_id, ())


def _find_candidate_edges(puzzle: Puzzle) -> list[CandidateEdge]:
    islands_by_row: dict[int, list] = {}
    islands_by_col: dict[int, list] = {}

    for island in puzzle.islands:
        islands_by_row.setdefault(island.row, []).append(island)
        islands_by_col.setdefault(island.col, []).append(island)

    candidate_pairs: set[tuple[int, int]] = set()

    for row_islands in islands_by_row.values():
        row_islands.sort(key=lambda island: island.col)

        for first, second in zip(row_islands, row_islands[1:]):
            candidate_pairs.add(
                tuple(sorted((first.id, second.id)))
            )

    for col_islands in islands_by_col.values():
        col_islands.sort(key=lambda island: island.row)

        for first, second in zip(col_islands, col_islands[1:]):
            candidate_pairs.add(
                tuple(sorted((first.id, second.id)))
            )

    island_lookup = {
        island.id: island
        for island in puzzle.islands
    }

    edges = []

    for edge_id, (first_id, second_id) in enumerate(
        sorted(candidate_pairs)
    ):
        first = island_lookup[first_id]
        second = island_lookup[second_id]

        edges.append(
            CandidateEdge(
                id=edge_id,
                island_a=first_id,
                island_b=second_id,
                horizontal=first.row == second.row,
            )
        )

    return edges


def _edges_cross(first, second, island_lookup):
    if first.horizontal == second.horizontal:
        return False

    horizontal_edge = first if first.horizontal else second
    vertical_edge = second if first.horizontal else first

    h_a = island_lookup[horizontal_edge.island_a]
    h_b = island_lookup[horizontal_edge.island_b]

    v_a = island_lookup[vertical_edge.island_a]
    v_b = island_lookup[vertical_edge.island_b]

    horizontal_row = h_a.row

    horizontal_min_col = min(h_a.col, h_b.col)
    horizontal_max_col = max(h_a.col, h_b.col)

    vertical_col = v_a.col

    vertical_min_row = min(v_a.row, v_b.row)
    vertical_max_row = max(v_a.row, v_b.row)

    return (
        horizontal_min_col < vertical_col < horizontal_max_col
        and vertical_min_row < horizontal_row < vertical_max_row
    )


def build_graph(puzzle: Puzzle) -> PuzzleGraph:
    edges = _find_candidate_edges(puzzle)

    island_lookup = {
        island.id: island
        for island in puzzle.islands
    }

    # Build incident-edge lookup.
    incident_edges: dict[int, list[CandidateEdge]] = {
        island.id: []
        for island in puzzle.islands
    }

    for edge in edges:
        incident_edges[edge.island_a].append(edge)
        incident_edges[edge.island_b].append(edge)

    # Detect crossing pairs.
    crossing_pairs = set()

    for index, first in enumerate(edges):
        for second in edges[index + 1:]:
            if _edges_cross(first, second, island_lookup):
                crossing_pairs.add((first.id, second.id))

    # Build crossing-edge lookup once.
    crossing_edges_by_edge: dict[int, list[int]] = {
        edge.id: []
        for edge in edges
    }

    for first_id, second_id in crossing_pairs:
        crossing_edges_by_edge[first_id].append(second_id)
        crossing_edges_by_edge[second_id].append(first_id)

    return PuzzleGraph(
        puzzle=puzzle,
        edges=tuple(edges),
        crossing_pairs=frozenset(crossing_pairs),

        incident_edges={
            island_id: tuple(island_edges)
            for island_id, island_edges in incident_edges.items()
        },

        crossing_edges_by_edge={
            edge_id: tuple(crossing_ids)
            for edge_id, crossing_ids in crossing_edges_by_edge.items()
        },
    )
