"""Core physics and synthesis for Tibetan singing bowls.

A singing bowl is modelled as a free circular plate (Leissa 1969).
All physics is in SI units internally; the public API takes cm/mm to match
the notebook.  Depends on numpy only — no scipy, no audio libraries.
"""

import io
import wave

import numpy as np

SAMPLE_RATE = 44100
DURATION_S = 8.0      # default recording length
Q_DEFAULT = 1500.0    # quality factor for bell bronze (higher = longer sustain)

MATERIALS = {
    "Bell Bronze (78/22)": {"E": 100e9, "rho": 8700.0, "nu": 0.34},
    "Brass (70/30)":       {"E": 100e9, "rho": 8500.0, "nu": 0.37},
    "Crystal/Fused Quartz":{"E":  72e9, "rho": 2200.0, "nu": 0.17},
    "Cast Iron":           {"E": 170e9, "rho": 7200.0, "nu": 0.26},
}

# Short CLI-friendly aliases for the canonical MATERIALS keys
MATERIAL_ALIASES = {
    "bronze":  "Bell Bronze (78/22)",
    "brass":   "Brass (70/30)",
    "crystal": "Crystal/Fused Quartz",
    "quartz":  "Crystal/Fused Quartz",
    "iron":    "Cast Iron",
}

# (m, n, lambda_mn) — Leissa 1969 free circular plate eigenvalues
EIGENVALUES = [
    (2, 0, 5.253),
    (0, 1, 9.076),
    (3, 0, 12.23),
    (4, 0, 21.26),
    (5, 0, 32.33),
]

FREQ_MIN_HZ = 15.0      # floor, to accommodate very large (deep-toned) bowls
FREQ_MAX_HZ = 16000.0


def resolve_material(name: str) -> str:
    """Resolve a material alias or canonical key to a canonical MATERIALS key."""
    if name in MATERIALS:
        return name
    key = MATERIAL_ALIASES.get(name.strip().lower())
    if key is None:
        raise ValueError(
            f"Unknown material {name!r}. Choose one of: "
            + ", ".join(sorted(MATERIAL_ALIASES))
            + " (or a full name: " + "; ".join(MATERIALS) + ")"
        )
    return key


def compute_frequencies(R_cm: float, a_mm: float, material_name: str) -> list:
    """
    Compute the natural frequencies for the first few modes of a free circular plate.

    Parameters
    ----------
    R_cm : float  — plate radius in centimetres
    a_mm : float  — plate thickness in millimetres
    material_name : str  — key into MATERIALS (or a short alias)

    Returns
    -------
    list of dict with keys: m, n, lam, freq_hz, D
    """
    R = R_cm * 1e-2          # m
    a = a_mm * 1e-3          # m
    mat = MATERIALS[resolve_material(material_name)]
    E, rho, nu = mat["E"], mat["rho"], mat["nu"]

    # Flexural rigidity
    D = E * a**3 / (12.0 * (1.0 - nu**2))

    results = []
    for m, n, lam in EIGENVALUES:
        freq_hz = (lam**2 / (2.0 * np.pi * R**2)) * np.sqrt(D / (rho * a))
        if FREQ_MIN_HZ <= freq_hz <= FREQ_MAX_HZ:
            results.append({"m": m, "n": n, "lam": lam, "freq_hz": freq_hz, "D": D})

    return results


def height_mode_weight(H_cm: float, mode_index: int) -> float:
    """
    Heuristic amplitude weight based on bowl height and mode index.
    Taller bowls emphasise lower modes; shorter bowls are brighter.
    """
    height_norm = H_cm / 12.0
    rolloff = np.exp(-mode_index * (1.0 / height_norm) * 0.5)
    return float(rolloff)


def compute_decay_times(freqs: list, H_cm: float, Q: float = Q_DEFAULT) -> list:
    """
    Compute per-mode decay time constants τ = Q / (π·f).
    Taller bowls add a small air-damping correction for high modes.
    """
    height_damp = 1.0 + (H_cm - 12.0) * 0.01
    taus = []
    for entry in freqs:
        Q_eff = Q / height_damp
        tau = Q_eff / (np.pi * entry["freq_hz"])
        taus.append(tau)
    return taus


def synthesize_bowl(
    R_cm: float,
    a_mm: float,
    H_cm: float,
    material: str,
    strength: float,
    Q: float = Q_DEFAULT,
    duration_s: float = DURATION_S,
) -> tuple:
    """
    Synthesize a struck Tibetan singing bowl.

    Parameters
    ----------
    Q         : quality factor — higher values give longer sustain (τ = Q/π·f)
    duration_s: total audio length in seconds

    Returns
    -------
    audio : np.ndarray (float32) — normalised to ±1
    freq_data : list of dicts enriched with amplitude and tau
    """
    freq_data = compute_frequencies(R_cm, a_mm, material)
    if not freq_data:
        raise ValueError(
            "No audible modes (15–16000 Hz) for these parameters. "
            "Try a smaller radius, thicker walls, or stiffer material."
        )

    taus = compute_decay_times(freq_data, H_cm, Q)

    N = int(SAMPLE_RATE * duration_s)
    t = np.linspace(0.0, duration_s, N, endpoint=False)

    # 5 ms linear attack ramp to prevent clicks
    onset = np.minimum(t / 0.005, 1.0)

    audio = np.zeros(N, dtype=np.float64)

    for i, (entry, tau) in enumerate(zip(freq_data, taus)):
        f = entry["freq_hz"]
        base_amp = height_mode_weight(H_cm, i)
        bright = strength ** (1.0 + i * 0.5)
        A = base_amp * bright
        entry["amplitude"] = A
        entry["tau"] = tau

        partial = A * onset * np.exp(-t / tau) * np.sin(2.0 * np.pi * f * t)
        audio += partial

    peak = np.max(np.abs(audio))
    if peak > 0:
        audio /= peak
    audio = (audio * strength).astype(np.float32)
    audio = np.clip(audio, -1.0, 1.0)

    return audio, freq_data


def audio_to_wav_bytes(audio: np.ndarray, rate: int = SAMPLE_RATE) -> bytes:
    """Convert float32 audio (±1) to 16-bit mono WAV bytes via stdlib wave."""
    buf = io.BytesIO()
    pcm = (audio * 32767.0).astype(np.int16)
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        wf.writeframes(pcm.tobytes())
    return buf.getvalue()


def save_wav(audio: np.ndarray, filepath, rate: int = SAMPLE_RATE) -> int:
    """Write audio to a WAV file on disk; returns the number of bytes written."""
    wav_bytes = audio_to_wav_bytes(audio, rate)
    with open(filepath, "wb") as f:
        f.write(wav_bytes)
    return len(wav_bytes)
