# Claude Code Instructions

## Project
Jupyter notebook synthesizer for Tibetan singing bowls, using free circular plate physics.

## Key files
- `singing_bowl.ipynb` — 15-cell main notebook (all logic lives here)
- `requirements.txt` — Python dependencies
- `.venv/` — local virtualenv (not committed)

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

## Conventions
- All physics in SI units internally; user inputs in cm/mm
- Notebook must be run top-to-bottom (cells have dependencies)
- `.wav` output files are gitignored
- Do not add soundfile/sounddevice/pyaudio dependencies — IPython.display.Audio handles playback
