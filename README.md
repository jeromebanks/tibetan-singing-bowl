# Tibetan Singing Bowl Synthesizer

A Jupyter notebook that physically models and synthesizes the sound of Tibetan singing bowls using thin-plate vibration theory.

## What it does

- Models a singing bowl as a **free circular plate** (Leissa 1969 eigenvalues)
- Computes inharmonic partial frequencies from physical dimensions and material properties
- Synthesizes audio as a sum of decaying sinusoids with a 5 ms attack ramp
- Renders inline playable audio via `IPython.display.Audio` (HTML5 — works in any browser including ChromeOS)
- Saves 16-bit mono WAV files using only Python's stdlib `wave` module (no `soundfile` / `sounddevice` needed)
- Provides interactive sliders and text-form widgets to explore the parameter space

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

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
jupyter lab singing_bowl.ipynb
```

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

## References

- Leissa, A.W. (1969). *Vibration of Plates*. NASA SP-160.
- Rossing, T.D. (1992). Acoustics of the glass harmonica. *JASA* 95(2).
- Inácio et al. (2006). Computational modelling of string–body interaction. *Acta Acustica* 92(6).
