# Hashiwokakero AI Solver

A research project comparing three approaches for solving Hashiwokakero (Hashi) puzzles:

- **Backtracking**
- **Genetic Algorithm (GA)**
- **Memetic Algorithm (MA)**

The three solvers will share one puzzle representation and one validation layer so that their results can be compared fairly.

## Architecture

See [docs/architecture.md](docs/architecture.md) for the component diagram, responsibilities, and data flow.

## Dataset

The project uses the published **Hashi** dataset from [SmilingWayne/puzzlekit-dataset](https://github.com/SmilingWayne/puzzlekit-dataset/tree/main/assets/data/Hashi).

Download the complete upstream Hashi collection into `data/source/raw/`:

```bash
python scripts/download_dataset.py
```

Dataset structure, schema, provenance, and usage notes are documented in [data/source/README.md](data/source/README.md) and [docs/dataset.md](docs/dataset.md).

**No 50-instance subset is created by this repository setup.** Dataset selection and experimental sampling are intentionally left for a later project step.

## Setup

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Project status

- [x] Initial repository structure
- [x] Architecture and dataset documentation
- [x] Upstream dataset download script
- [ ] Puzzle parser and shared validator
- [ ] Backtracking solver
- [ ] Genetic Algorithm solver
- [ ] Memetic Algorithm solver
- [ ] Benchmarking and visualization

## Attribution

Dataset source: [Puzzlekit Dataset](https://github.com/SmilingWayne/puzzlekit-dataset). The download script retrieves files directly from the upstream repository; it does not modify or redistribute a bundled copy. Check the upstream repository for current license and attribution terms before redistributing downloaded data.
