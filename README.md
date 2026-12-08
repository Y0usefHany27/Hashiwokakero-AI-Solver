# Hashiwokakero AI Solver

A comparison of three approaches for solving Hashiwokakero (Hashi) puzzles:
- Backtracking
- Genetic Algorithm (GA)
- Memetic Algorithm (MA)

## Dataset

Source: [Puzzlekit Dataset – Hashi](https://github.com/SmilingWayne/puzzlekit-dataset/tree/main/assets/data/Hashi)

The project will use a reproducible sample of 50 instances (seed: 42).
The original dataset is not bundled in this repository. See `data/source/README.md`
for acquisition and attribution notes.

## Project status

Initial repository scaffold. Dataset parsing, puzzle validation, and solver
implementations are to be completed and tested against the actual source format.

## Setup

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Select the sample

After placing the downloaded Hashi JSON files in `data/source/raw/`, inspect
their actual schema and adapt `scripts/select_dataset.py` if needed:

```bash
python scripts/select_dataset.py
```

## License and attribution

Check the original dataset repository's license and attribution requirements
before redistributing any puzzle data or solutions.
