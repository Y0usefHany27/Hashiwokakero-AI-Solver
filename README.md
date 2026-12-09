# Hashiwokakero AI Solver

A research project comparing three approaches for solving Hashiwokakero (Hashi) puzzles:

- **Backtracking**
- **Genetic Algorithm (GA)**
- **Memetic Algorithm (MA)**

The three solvers share one puzzle representation and validation layer so their results can be compared fairly.
## Repository structure
```
hashi_solver/
├── requirements.txt
├── core/
│   ├── __init__.py
│   ├── models.py               # Island, CandidateEdge, ValidationReport, SolveStep, SolverResult
│   ├── puzzle_graph.py         # Matrix -> Candidate Graph G=(V,E) + crossing conflict precomputation
│   ├── validator.py            # Pre-solve feasibility checker + Tarjan Union-Find rule evaluator
│   └── generator.py            # Solvable puzzle generator (Spanning Tree + non-crossing bridges)
├── solvers/
│   ├── __init__.py
│   ├── base_solver.py          # Abstract interface with live on_step callback
│   ├── backtracking_solver.py  # Exact DFS Backtracking + domain/capacity/crossing pruning
│   ├── genetic_solver.py       # Pure GA (configurable selection, crossover, mutation, survivors)
│   └── memetic_solver.py       # MA (inherits GA + Lamarckian local search refinement)
└── ui/
    ├── __init__.py
    ├── renderer.py             # Live SVG board renderer (color-coded islands, double bridges, crossings)
    └── app.py                  # 3-Tab Streamlit application (Interactive, Compare, Operator Lab)
```

See [docs/architecture.md](docs/architecture.md) for the component diagram, responsibilities, and data flow. See [docs/algorithms.md](docs/algorithms.md) for the planned solver descriptions.

> The source modules and tests are currently scaffolds. The solver logic and test cases will be implemented in subsequent development steps.

## Dataset

The project uses the published **Hashi** dataset from [SmilingWayne/puzzlekit-dataset](https://github.com/SmilingWayne/puzzlekit-dataset/tree/main/assets/data/Hash).

Download the complete upstream Hashi collection into `data/source/raw/`:

```bash
python scripts/download_dataset.py
```

Dataset structure, schema, provenance, and usage notes are documented in [data/source/README.md](data/source/README.md) and [docs/dataset.md](docs/dataset.md).

**No 50-instance subset is created by this repository setup.** Dataset selection is intentionally left for the project owner. The `data/selected/` directory is present but contains no selected puzzle file yet.

## Setup

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Project status

- [x] Repository architecture scaffold
- [x] Architecture and dataset documentation
- [x] Upstream dataset download script
- [ ] Puzzle parser and shared validator
- [ ] Backtracking solver
- [ ] Genetic Algorithm solver
- [ ] Memetic Algorithm solver
- [ ] Benchmarking and visualization

## Attribution

Dataset source: [Puzzlekit Dataset](https://github.com/SmilingWayne/puzzlekit-dataset). The download script retrieves files directly from the upstream repository; it does not modify or bundle a copy of the dataset. Check the upstream repository for current license and attribution terms before redistributing downloaded data.
