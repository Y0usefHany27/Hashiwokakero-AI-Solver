# System Architecture

## Goals

The project compares Backtracking, Genetic Algorithm (GA), and Memetic Algorithm (MA) on the same Hashiwokakero instances. All algorithms must use the same puzzle model, legal-move rules, and final-solution validator.

## High-level architecture

```mermaid
flowchart TD
    UI[Streamlit UI] --> APP[Application Controller]
    APP --> SOLVERS[Solver Interface]
    SOLVERS --> BT[Backtracking]
    SOLVERS --> GA[Genetic Algorithm]
    SOLVERS --> MA[Memetic Algorithm]
    BT --> CORE[Shared Core Engine]
    GA --> CORE
    MA --> CORE
    CORE --> MODEL[Puzzle Model and Island Graph]
    CORE --> RULES[Constraint and Move Validation]
    CORE --> CROSS[Bridge Crossing Detection]
    CORE --> CONN[Connectivity Validation]
    APP --> DATA[Dataset Loader]
    DATA --> MODEL
    SOLVERS --> EVAL[Evaluation and Metrics]
    EVAL --> VIZ[Charts and Result Views]
    VIZ --> UI
```

## Components and responsibilities

### 1. Presentation layer — `app/`

- Streamlit pages and reusable UI components.
- Puzzle selection and display.
- Solver configuration and execution controls.
- Visualization of islands, bridges, and solver progress.
- Comparison of benchmark results.

The UI should not contain algorithm-specific constraint logic.

### 2. Application layer — `app/` or an application service module

- Receives UI requests.
- Loads a puzzle and constructs the shared model.
- Selects and runs the requested solver.
- Sends solver output to the common validator.
- Passes results and metrics to the UI.

### 3. Solver layer — `src/algorithms/`

All solvers implement a common interface, for example:

- `solve(puzzle, config) -> SolverResult`

**Backtracking**
- Builds a partial bridge assignment.
- Chooses the next unresolved decision.
- Checks constraints during search and backtracks when a partial assignment cannot lead to a valid solution.

**Genetic Algorithm**
- Encodes candidate bridge assignments as chromosomes.
- Uses a fitness function based on constraint satisfaction.
- Applies selection, crossover, and mutation to evolve a population.

**Memetic Algorithm**
- Uses the GA population-based search.
- Adds a local-improvement phase to selected candidate solutions.

Algorithm-specific operators belong in their own modules; shared puzzle rules stay in the Core Engine.

### 4. Shared Core Engine — `src/core/`

- **Puzzle model:** grid dimensions, island coordinates, and required island degrees.
- **Graph builder:** creates the island graph and candidate horizontal/vertical links.
- **Constraint validator:** checks island degree limits and bridge multiplicity.
- **Crossing detector:** rejects intersecting bridges.
- **Connectivity checker:** verifies that all islands belong to one connected component.
- **Solution validator:** performs the complete final validity check.

The final validator is the authority for whether a solver result is accepted.

### 5. Evaluation — `src/evaluation/` and `experiments/`

Record, where applicable:

- Success rate across the evaluated instances.
- Wall-clock execution time.
- Number of explored nodes (Backtracking).
- Generations and fitness evaluations (GA/MA).
- Constraint violations for incomplete candidates.
- Peak memory usage, when measured consistently.

Use the same machine, puzzle inputs, stopping conditions, and validation rules when comparing algorithms. Report stochastic-run settings and random seeds for GA and MA.

### 6. Data and visualization

- `data/source/raw/`: downloaded upstream dataset files.
- `data/selected/`: reserved for a later, explicitly chosen experimental subset.
- `src/visualization/`: board rendering and charts.
- `experiments/results/`: machine-readable benchmark outputs.

No experimental subset is generated as part of the initial repository setup.

## Suggested source layout

```text
src/
  core/
    puzzle.py
    graph.py
    constraints.py
    validator.py
    connectivity.py
  algorithms/
    base_solver.py
    backtracking.py
    genetic_algorithm.py
    memetic_algorithm.py
  genetic/
    chromosome.py
    population.py
    fitness.py
    crossover.py
    mutation.py
    selection.py
  evaluation/
    benchmark.py
    metrics.py
  visualization/
    board_renderer.py
    performance_charts.py
app/
  main.py
  components/
data/
  source/
    raw/
  selected/
experiments/
  results/
tests/
  test_validator.py
  test_backtracking.py
  test_genetic.py
  test_memetic.py
docs/
  architecture.md
  dataset.md
```

This is the intended architecture; modules can be introduced incrementally as implementation progresses.
