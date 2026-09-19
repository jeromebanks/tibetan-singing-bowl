# Tibetan Singing Bowl Synthesizer

A Python package, CLI and Jupyter notebook that physically model and synthesize the sound of Tibetan singing bowls using thin-plate vibration theory.

## What it does

- Models a singing bowl as a **free circular plate** (Leissa 1969 eigenvalues)
- Computes inharmonic partial frequencies from physical dimensions and material properties
- Synthesizes audio as a sum of decaying sinusoids with a 5 ms attack ramp
- Renders inline playable audio via `IPython.display.Audio` (HTML5 — works in any browser including ChromeOS)
- Saves 16-bit mono WAV files using only Python's stdlib `wave` module (no `soundfile` / `sounddevice` needed)
- Provides interactive sliders and text-form widgets to explore the parameter space
- Ships as a `tibetan-bowl` CLI and an importable Python package, so scripts and agents can generate WAVs without Jupyter

## Physics

Frequencies follow the free circular plate formula:

```
f_mn = (λ_mn² / 2πR²) · √(D / ρa)
```

where `D = Ea³ / 12(1−ν²)` is the flexural rigidity.

Decay time per mode:

```
τ = Q / (π · f)
```

A high Q factor (e.g. 5000+) produces the long, shimmering sustain of a crystal singing bowl.

## CLI / Python package

The physics and synthesis live in the `tibetan_bowl` package (`src/tibetan_bowl/`),
which depends on **numpy only** — no Jupyter, no audio libraries.

### Install

```bash
pip install .                # from a checkout
# or build a wheel and install that anywhere
python -m build --wheel && pip install dist/tibetan_bowl-0.1.0-py3-none-any.whl
```

### Command line

```bash
tibetan-bowl -o bowl.wav                              # 12 cm bell-bronze bowl, 8 s
tibetan-bowl -R 15 -a 3.5 -m crystal -Q 6000 -d 12 -o crystal.wav
tibetan-bowl --list-materials
tibetan-bowl -o - -d 4 --quiet | aplay                # stream WAV to stdout
```

| Flag | Default | Meaning |
|------|---------|---------|
| `-o, --output` | `bowl.wav` | output path, or `-` for stdout |
| `-R, --radius` | 12 | bowl radius (cm) |
| `-a, --thickness` | 3.0 | wall thickness (mm) |
| `-H, --height` | 10 | bowl height (cm) |
| `-m, --material` | `bronze` | `bronze`, `brass`, `crystal`/`quartz`, `iron`, or a full name |
| `-s, --strength` | 0.8 | strike strength, 0–1 |
| `-Q, --quality` | 1500 | quality factor; τ = Q/(π·f) |
| `-d, --duration` | 8 | recording length (s) |
| `--json` | off | emit the mode table as JSON |
| `-q, --quiet` | off | no summary output |

For agents: invalid parameters exit `2`, synthesis failures (bad material, no
audible modes) print one line to stderr and exit `1`, and `--json` gives the
per-mode frequency, amplitude and decay time of what was actually rendered.
When `-o -` is used, all reporting goes to stderr so stdout stays a clean WAV.

### As a library

```python
from tibetan_bowl import synthesize_bowl, save_wav, audio_to_wav_bytes

audio, modes = synthesize_bowl(R_cm=12, a_mm=3.0, H_cm=10.0,
                               material="bronze", strength=0.8,
                               Q=1500.0, duration_s=8.0)
save_wav(audio, "bowl.wav")                  # returns bytes written
wav = audio_to_wav_bytes(audio)              # 16-bit mono WAV in memory
print([m["freq_hz"] for m in modes])
```

The notebook keeps its own copy of these functions so it still runs standalone;
`tests/test_notebook_parity.py` asserts the two stay numerically identical.

## Notebook quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt      # = pip install -e ".[notebook]"
jupyter lab singing_bowl.ipynb
```

Dependency lists are canonical in `pyproject.toml`; `requirements.txt` just points at
the `notebook` extra. Add `dev` (`pip install -e ".[notebook,dev]"`) to also get pytest.

Then: **Kernel → Restart Kernel and Run All Cells**, adjust the sliders, and click **Strike Bowl**.

## Parameters

| Parameter | Range | Effect on sound |
|-----------|-------|-----------------|
| Radius R | 5–100 cm | pitch ∝ 1/R² — larger = much lower and slower decaying |
| Thickness a | 1–10 mm | thicker = higher pitch |
| Height H | 5–80 cm | shapes tone colour — taller suppresses overtones |
| Material | 4 choices | affects E (stiffness) and ρ (density) |
| Strike strength | 0.1–1.0 | harder = brighter, more overtone energy |
| Q (sustain) | 100–30 000 | higher = longer ring; τ = Q/(π·f) |
| Duration | 2–120 s | recording length |

## Materials

| Material | E (GPa) | ρ (kg/m³) | Character |
|----------|---------|-----------|-----------|
| Bell Bronze (78/22) | 100 | 8700 | warm, medium sustain |
| Brass (70/30) | 100 | 8500 | similar to bronze, slightly brighter |
| Crystal/Fused Quartz | 72 | 2200 | very bright, high frequencies |
| Cast Iron | 170 | 7200 | dark, deep fundamental |

## Tests

```bash
pip install -e ".[dev]"
pytest
```

## References

- Leissa, A.W. (1969). *Vibration of Plates*. NASA SP-160.
- Rossing, T.D. (1992). Acoustics of the glass harmonica. *JASA* 95(2).
- Inácio et al. (2006). Computational modelling of string–body interaction. *Acta Acustica* 92(6).
