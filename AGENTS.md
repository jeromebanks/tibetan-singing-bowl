# Agent Instructions

## Repository purpose
Jupyter notebook synthesizing Tibetan singing bowl acoustics via free circular plate physics.

## Setup (always do this first)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Running / testing
```bash
# Headless smoke-test of the physics and synthesis functions (no display needed)
source .venv/bin/activate
python3 - <<'EOF'
import sys; sys.path.insert(0, '.')
import json, types
# Load notebook source without executing markdown or display cells
nb = json.load(open("singing_bowl.ipynb"))
code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
# Execute cells 2–8 (indices 1–7) which define all functions
ns = {}
import io, wave, numpy as np
from scipy.special import jn
exec("import io, wave, numpy as np; from scipy.special import jn", ns)
for cell in code_cells[1:7]:   # cells 6-7-8 in 0-index
    try:
        exec("".join(cell["source"]), ns)
    except Exception as e:
        print(f"Cell error: {e}")
# Spot-check
freqs = ns["compute_frequencies"](12, 3.0, "Bell Bronze (78/22)")
assert len(freqs) > 0, "No frequencies computed"
audio, fd = ns["synthesize_bowl"](12, 3.0, 10.0, "Bell Bronze (78/22)", 0.8)
assert audio.shape[0] == 44100 * 8, f"Wrong audio length: {audio.shape}"
print(f"OK — {len(freqs)} modes, f0={freqs[0]['freq_hz']:.1f} Hz, audio {audio.shape}")
EOF
```

## What agents should know
- All physics and synthesis logic is in `singing_bowl.ipynb` cells 7–8
- Widget/UI logic is in cells 10–13; do not mix UI and physics logic
- Audio encoding uses only `wave` + `io.BytesIO` (stdlib) — do not introduce soundfile/sounddevice
- Generated `.wav` files are gitignored; do not commit them
- `CLAUDE.md` has the cell map and physics constants

## Editing guidelines
- Prefer `NotebookEdit` (cell_id-based) over rewriting the whole JSON
- Cell IDs: `cell-01` through `cell-15`
- Physics constants live in cells `cell-07` and `cell-08`
- Widget ranges live in cells `cell-10` (sliders) and `cell-13` (text forms) — keep them in sync
