# Agent Instructions

## Repository purpose
Tibetan singing bowl acoustics via free circular plate physics, available as a Python
package (`tibetan_bowl`), a `tibetan-bowl` CLI, and a Jupyter notebook.

## Setup (always do this first)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"          # package + pytest; add ",notebook" for Jupyter
```

## Generating a WAV (no Jupyter needed)
```bash
tibetan-bowl -o bowl.wav                                 # defaults: R=12cm, a=3mm, bronze, 8s
tibetan-bowl -R 15 -a 3.5 -m crystal -Q 6000 -d 12 -o crystal.wav --json
tibetan-bowl --list-materials
```
Exit 0 on success, 1 on synthesis/IO failure, 2 on bad arguments. `--json` prints the
rendered mode table (freq/amplitude/tau). `-o -` writes the WAV to stdout.

From Python:
```python
from tibetan_bowl import synthesize_bowl, save_wav
audio, modes = synthesize_bowl(12, 3.0, 10.0, "bronze", 0.8, Q=1500.0, duration_s=8.0)
save_wav(audio, "bowl.wav")
```

## Running / testing
```bash
source .venv/bin/activate
pytest                 # core physics, CLI, and notebook-parity tests
```

## What agents should know
- Canonical physics and synthesis logic is `src/tibetan_bowl/core.py`
- `singing_bowl.ipynb` cells 7–8 hold their own copy of the same formulas so it runs standalone;
  `tests/test_notebook_parity.py` fails if the two drift — edit both together
- Widget/UI logic is in cells 10–13; do not mix UI and physics logic
- Audio encoding uses only `wave` + `io.BytesIO` (stdlib) — do not introduce soundfile/sounddevice
- Generated `.wav` files are gitignored; do not commit them
- Package runtime dependency is numpy only; matplotlib/scipy/ipywidgets go in the `notebook` extra
- Build artifacts (`dist/`, `build/`, `*.egg-info/`) and `.wav` files are gitignored
- `CLAUDE.md` has the cell map and physics constants

## Editing guidelines
- Physics changes start in `src/tibetan_bowl/core.py`, then mirror into notebook cells 7–8
- Prefer `NotebookEdit` (cell_id-based) over rewriting the whole JSON
- Cell IDs: `cell-01` through `cell-15`
- Physics constants live in cells `cell-07` and `cell-08`
- Widget ranges live in cells `cell-10` (sliders) and `cell-13` (text forms) — keep them in sync
