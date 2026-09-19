# Claude Code Instructions

## Project
Tibetan singing bowl synthesizer using free circular plate physics, shipped three ways:
an importable package, a `tibetan-bowl` CLI, and a Jupyter notebook.

## Key files
- `src/tibetan_bowl/core.py` — **canonical** physics + synthesis (numpy only)
- `src/tibetan_bowl/cli.py` — argparse CLI, entry point `tibetan-bowl`
- `src/tibetan_bowl/__init__.py` — public API re-exports
- `pyproject.toml` — wheel metadata; runtime dep is numpy alone
- `tests/` — core, CLI, and notebook-parity tests
- `singing_bowl.ipynb` — 15-cell notebook (keeps its own copy of the physics so it runs standalone)
- `requirements.txt` — notebook dependencies
- `.venv/` — local virtualenv (not committed)

## Two copies of the physics — keep them in sync
`core.py` is the source of truth. Cells 7–8 of the notebook carry their own copy of the
same formulas so the notebook runs without installing the package (the copies differ only
in packaging details: `core.save_wav()` returns a byte count where the notebook prints). `tests/test_notebook_parity.py`
execs those cells and asserts identical frequencies, amplitudes, decay times and
audio samples. **Change one side, change the other, and run `pytest`.**

## Notebook cell map
| Cell | Type | Purpose |
|------|------|---------|
| 1 | md | Title + run instructions |
| 2 | code | Dependency check / auto-install |
| 3 | code | Imports |
| 4 | md | Cultural background |
| 5 | md | Physics model (LaTeX) |
| 6 | code | Eigenvalue table validation |
| 7 | code | `MATERIALS`, `EIGENVALUES`, `compute_frequencies()` |
| 8 | code | `synthesize_bowl()`, `audio_to_wav_bytes()`, `save_wav()` |
| 9 | code | All visualization functions + `make_figure()` |
| 10 | code | Slider widget definitions |
| 11 | code | Slider callbacks (`on_strike`, `on_save`, `update_info`) |
| 12 | code | Render slider panel |
| 13 | code | Standalone text-form synthesizer (self-contained) |
| 14 | md | Further exploration + references |
| 15 | md | Appendix: free-edge boundary condition math |

## Physics constants (Cell 7–8)
- Eigenvalues: Leissa 1969, free circular plate, modes (2,0),(0,1),(3,0),(4,0),(5,0)
- Frequency floor: 15 Hz (to allow very large bowls)
- Default Q: 1500 (bell bronze); τ = Q/(π·f)
- WAV: 44100 Hz, 16-bit mono, stdlib `wave` only (no soundfile)

## CLI / package
- Entry point: `tibetan-bowl` (also `python -m tibetan_bowl`)
- Material aliases (`bronze`, `brass`, `crystal`/`quartz`, `iron`) map to the canonical
  `MATERIALS` keys via `resolve_material()`; keep both in sync when adding a material
- Exit codes: 0 ok, 1 synthesis/IO failure (one-line stderr message), 2 bad arguments
- `--json` emits the rendered mode table; `-o -` streams the WAV to stdout and moves
  all reporting to stderr
- Library functions never print — `save_wav()` returns the byte count and the CLI reports

## Conventions
- All physics in SI units internally; user inputs in cm/mm
- Package runtime deps: numpy only — matplotlib/scipy/ipywidgets belong in the `notebook` extra
- Notebook must be run top-to-bottom (cells have dependencies)
- `.wav` output files are gitignored
- Do not add soundfile/sounddevice/pyaudio dependencies — IPython.display.Audio handles playback
