# Hashiwokakero AI Solver --- Backtracking Work Summary

## 1. Project Overview

**Project:** Hashiwokakero (Bridges) Puzzle Solver\
**Repository:**
`abdelrahman1911-div/Hashiwokakero-AI-Solver-Abd-elrahman`\
**Working directory:**

``` text
D:\movies\Hashiwokakero-AI-Solver-Abd-elrahman\Hashiwokakero-AI-Solver-Abd-elrahman
```

**My responsibility:** Backtracking algorithm implementation,
correctness testing, performance investigation, and documentation of the
Backtracking work.

The puzzle is represented as a graph: - Islands are vertices. -
Candidate bridges are edges between consecutive islands in the same row
or column. - Each island must have exactly the number of bridges
specified by its clue. - Bridges cannot cross. - Each candidate edge can
contain zero, one, or two bridges. - All islands must belong to one
connected network in a valid final solution.

------------------------------------------------------------------------

## 2. Backtracking Algorithm Implemented

The solver uses an island-based Depth-First Search (DFS) strategy.

### 2.1 Search and branching

Instead of assigning every edge in a fixed order, the solver selects an
island and branches over feasible assignments for the undecided edges
connected to that island.

For each selected island, it generates local assignments that satisfy
the island's remaining bridge demand.

### 2.2 MRV --- Minimum Remaining Values

The solver uses an MRV-style selection strategy: - It counts the
feasible local assignments for candidate islands. - It selects the
island with the fewest feasible options. - Tie-breaking considers
constraint tightness, the number of remaining incident edges, the
island's required bridge count, and the island ID. - It counts options
first and generates the full option dictionaries only for the selected
island (`count_then_generate`).

This is intended to branch on the most constrained island first and
avoid generating full option lists for every candidate island.

### 2.3 Value ordering

The default bridge-count order is:

``` python
[2, 1, 0]
```

The solver also validates custom value orders to ensure that `0`, `1`,
and `2` are each present exactly once.

### 2.4 Constraint propagation

The solver applies forced assignments before branching.

**Degree-based propagation:** - If an island has no remaining bridge
demand, all its undecided incident edges are forced to `0`. - If its
remaining demand equals the maximum possible capacity of its undecided
incident edges, those edges are forced to `2`. - Impossible remaining
demand or insufficient remaining capacity causes the current branch to
fail.

**Crossing-based propagation:** - If an edge is assigned a positive
bridge count, all edges crossing it are forced to `0`. - Conflicting
forced assignments invalidate the current branch.

Forced assignments are tracked so they can be undone correctly when
backtracking.

### 2.5 Partial assignment validation

The solver checks partial assignments for: - Invalid edge IDs or bridge
counts. - Island degree limits. - Remaining island capacity. - Crossing
conflicts.

The constraints implementation was optimized so degree and
remaining-capacity information can be calculated together in one pass
over graph edges, avoiding duplicate work in partial validation.

### 2.6 Connectivity checking

The solver checks whether the remaining possible edges can still connect
all islands.

Connectivity pruning is scheduled when an edge becomes assigned `0`,
because that removes an edge from the potential network. The initial
state is also checked.

The final solution is independently checked with `validate_solution`.

### 2.7 Search limits and progress logging

The solver supports: - `max_nodes`: positive integer limit or `None` for
unlimited search. - `value_order`: permutation of `[0, 1, 2]`. -
`progress_interval`: non-negative integer; `0` disables progress output.

When progress logging is enabled, the solver reports explored nodes,
backtracks, connectivity checks and prunes, elapsed time, and search
speed.

### 2.8 Reported metrics

The solver reports: - `nodes_explored` - `backtracks` -
`constraint_checks` - `runtime_seconds` - `forced_assignments`

Its metadata also records information such as candidate-edge count,
island count, crossing-pair count, search strategy, propagation types,
connectivity checks/prunes, node limit, and value order.

------------------------------------------------------------------------

## 3. Core Files Worked On

The main files involved in the Backtracking implementation and its
supporting logic are:

``` text
src/
├── algorithms/
│   ├── base_solver.py
│   └── backtracking.py
└── core/
    ├── puzzle.py
    ├── graph.py
    ├── constraints.py
    ├── connectivity.py
    └── validator.py
```

### `src/algorithms/backtracking.py`

Contains the island-based DFS solver, MRV selection, local option
enumeration, forced propagation, connectivity pruning, search limits,
progress logging, and result metadata.

### `src/core/constraints.py`

Contains partial and complete assignment constraint checks. The
implementation was improved to calculate island degrees and remaining
capacities together for partial validation.

### `src/core/connectivity.py`

Contains graph connectivity helpers, including checking whether all
islands can still be connected using edges that have not been assigned
zero.

### `src/core/validator.py`

Performs final solution validation.

------------------------------------------------------------------------

## 4. Regression Testing

### 4.1 Earlier focused tests

The implementation was tested incrementally while developing the solver.

A focused regression run reported:

``` text
OPTIMIZED CONSTRAINTS REGRESSION TEST

[PASS] Empty partial assignment
[PASS] Backtracking solution found
[PASS] Complete assignment validation
[PASS] Final solution validation
[PASS] All island degrees match

Nodes: 18
Backtracks: 2
Runtime: 0.0052s

ALL REGRESSION TESTS PASSED
```

Additional tests checked: - Node-limit behavior at limits of 1, 2, and
5. - Complete assignment validation. - Island degree correctness. -
Final solution validation. - Progress logging on a large puzzle.

### 4.2 Final 200-case dataset regression test

A regression test was run against the first 200 cases encountered in
dataset shard order, across the six dataset JSON files.

**Configuration:** - Test cases: 200 - Maximum nodes per case: 100,000 -
Progress logging: disabled - Every successful result was checked for
complete edge assignments. - Every successful result was passed to
`validate_solution`.

**Final output:**

``` text
BACKTRACKING REGRESSION TEST SUMMARY

Tested: 200
Passed: 200
Failed: 0

ALL 200 REGRESSION TESTS PASSED
```

**Observed result:** 200/200 cases passed (100% on this selected test
set).

This result demonstrates correctness on the tested cases. It does not
establish that every puzzle in the full dataset can be solved within the
same node limit or runtime.

### 4.3 Examples from the 200-case run

  Case            Nodes explored   Runtime
  ------------- ---------------- ---------
  `01_9x9`                    18   0.0056s
  `03_15x25`                 351   0.4099s
  `73_17x17`                 615   0.5988s
  `100_13x22`              2,987   4.5003s
  `110_17x17`              2,091   2.5592s
  `140_17x17`              5,257   5.5739s
  `198_17x17`              2,855   3.3335s

The highest node count observed in the displayed 200-case output was
5,257, and the longest displayed runtime was 5.5739 seconds.

------------------------------------------------------------------------

## 5. Performance Experiments

Performance work was measured on fixed puzzle cases and node limits.
Results should be compared only when the puzzle, configuration, and
environment are the same.

### 5.1 Constraints calculation improvement

On puzzle `40x30_0001_2026-08-17` (360 islands, 650 candidate edges),
with `max_nodes=1000`:

  Version                                         Nodes   Backtracks   Runtime
  --------------------------------------------- ------- ------------ ---------
  Before combined degree/capacity calculation       786          849   6.1619s
  After combined calculation                        786          849   5.5652s

The search path remained the same, while the measured runtime decreased
by approximately 9.68% in this run.

### 5.2 MRV count-then-generate improvement

On the same puzzle and configuration:

  Version                            Nodes   Backtracks   Runtime
  -------------------------------- ------- ------------ ---------
  Before count-then-generate MRV       786          849   5.5652s
  After count-then-generate MRV        786          849   4.3536s

The measured runtime decreased by approximately 21.77% compared with the
immediately preceding version, and approximately 29.35% compared with
the original 6.1619s baseline. These are measurements from the recorded
runs, not a guarantee of the same speedup on every puzzle.

### 5.3 Large-puzzle node-limit experiments

Puzzle `890_40x60` (781 islands, 1,462 candidate edges) was used to
examine scaling.

Recorded runs included:

                                Node limit   Nodes explored   Backtracks    Runtime
  ---------------------------------------- ---------------- ------------ ----------
                                       100              100           78    3.6694s
                                       500              500          516   14.9617s
                                     1,000            1,000        1,149   32.9979s
    1,000, after later MRV/constraint work            1,000        1,149   17.8122s
    2,000, after later MRV/constraint work            2,000        2,493   35.4961s

The unlimited run was stopped after a long search. It was not recorded
as a solved puzzle.

### 5.4 Connectivity pruning experiments

On `890_40x60` with `max_nodes=1000`:

  -------------------------------------------------------------------------------
  Connectivity          Nodes   Backtracks       Checks       Prunes      Runtime
  strategy                                                           
  -------------- ------------ ------------ ------------ ------------ ------------
  Check at every        1,000        1,104          831           51     17.8122s
  search node                                                        

  Check on zero         1,000        1,104          557           51     18.0584s
  assignments                                                        
  -------------------------------------------------------------------------------

Scheduling checks only after zero assignments reduced the number of
connectivity checks while finding the same number of connectivity prunes
in this experiment. Runtime did not improve in that recorded comparison,
so no runtime improvement should be claimed from this change.

### 5.5 Another large puzzle

Puzzle `50x40_0001_2026-08-01` (600 islands) was tested with node
limits:

    Node limit   Nodes explored   Backtracks    Runtime
  ------------ ---------------- ------------ ----------
           100              100           14    2.7186s
           500              500          557   11.4063s
         1,000            1,000        1,165   18.3286s

Puzzle `50x40_0002_2026-09-01` (600 islands) was also tested with
`max_nodes=1000`:

``` text
Success: False
Nodes: 1000
Backtracks: 1191
Runtime: 24.0897s
Message: Search stopped because the node limit was reached.
```

These limited runs demonstrate that very large puzzles can require
substantially more search than the 200 regression cases. A node-limit
stop is not proof that a puzzle has no solution.

------------------------------------------------------------------------

## 6. Profiling Experiment

A temporary profiling build was used to measure the cost of key solver
operations on `890_40x60` with `max_nodes=1000`.

``` text
propagation_calls: 1,000
propagation_seconds: 2.686624s

enumeration_calls: 469,874
enumeration_seconds: 14.062127s

selection_calls: 780
selection_seconds: 14.949251s

connectivity_calls: 557
connectivity_seconds: 0.403129s

partial_validation_calls: 3,082
partial_validation_seconds: 1.585900s

Runtime: 19.0530s
Nodes: 1,000
Backtracks: 1,104
Success: False
```

The measurements showed that island option enumeration was called very
frequently and was the main measured hotspot. The selection time
includes enumeration time, and propagation time can include
partial-validation time. Therefore these timings overlap and must not be
added together.

**Important before publishing:** profiling instrumentation was
diagnostic. If it is not intended to be part of the final
implementation, remove the temporary profiling counters and wrappers,
then rerun the 200-case regression test on the exact clean version that
will be committed.

------------------------------------------------------------------------

## 7. Current Conclusions

1.  The Backtracking solver successfully solved and validated all 200
    selected regression cases.
2.  The implementation includes island-based DFS, MRV, forced
    degree/crossing propagation, partial validation, and final
    connectivity validation.
3.  The combined degree/capacity calculation and MRV count-then-generate
    changes showed measured runtime reductions on the same 360-island
    benchmark.
4.  Large puzzles such as `890_40x60` remain computationally expensive
    and were not demonstrated to completion in the recorded
    limited/unlimited runs.
5.  Connectivity-check scheduling reduced check counts in one experiment
    but did not produce a runtime improvement in that comparison.
6.  The profiling experiment identified local option enumeration as the
    largest measured cost in the tested large-puzzle run.

------------------------------------------------------------------------

## 8. Pre-Upload Checklist

Before pushing the final version to GitHub:

-   [ ] Decide whether temporary profiling instrumentation should be
    removed.
-   [ ] Keep the intended Backtracking features and metadata.
-   [ ] Run `python -m compileall -q src`.
-   [ ] Run `git diff --check`.
-   [ ] Rerun the 200-case regression test on the exact final code.
-   [ ] Confirm the output is `Tested: 200`, `Passed: 200`, `Failed: 0`.
-   [ ] Review `git status` and `git diff`.
-   [ ] Ensure virtual environments, cache files, temporary outputs, and
    unrelated files are not staged.
-   [ ] Commit and push the intended source and documentation files.

Useful commands:

``` powershell
python -m compileall -q src
git diff --check
git status
git diff --stat
git diff
```

Example commit:

``` powershell
git add src/algorithms/backtracking.py src/core/constraints.py src/core/connectivity.py
git commit -m "Finalize backtracking solver and regression tests"
git push -u origin HEAD
```

Only stage files that were intentionally changed and reviewed.

------------------------------------------------------------------------

## 9. Suggested Short Project Description

The Backtracking component solves Hashiwokakero puzzles using an
island-based depth-first search. It applies Minimum Remaining Values
(MRV) to select constrained islands, enumerates feasible local bridge
assignments, propagates forced degree and crossing constraints, prunes
invalid partial states, and validates the final connected bridge
network. The implementation passed all 200 selected dataset regression
cases with complete assignments and final solution validation.
