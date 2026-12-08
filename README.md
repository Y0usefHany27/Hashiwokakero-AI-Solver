# Hashiwokakero AI Solver

A research project comparing three approaches for solving Hashiwokakero (Hashi) puzzles:

- **Backtracking**
- **Genetic Algorithm (GA)**
- **Memetic Algorithm (MA)**

The three solvers share one puzzle representation and validation layer so their results can be compared fairly.

## Repository structure

```text
Hashiwokakero-AI-Solver/
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── source/
│   │   └── README.md
│   └── selected/
│       └── .gitkeep
├── scripts/
│   ├── download_dataset.py
│   └── select_dataset.py
├── src/
│   ├── core/
│   ├── algorithms/
│   ├── genetic/
│   ├── evaluation/
│   └── visualization/
├── app/
│   ├── main.py
│   └── components/
├── experiments/
│   ├── compare_algorithms.py
│   └── results/
├── tests/
└── docs/
    ├── architecture.md
    ├── algorithms.md
    └── dataset.md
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
