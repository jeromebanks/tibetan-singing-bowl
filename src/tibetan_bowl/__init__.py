"""Tibetan singing bowl synthesizer — physical modelling of a free circular plate.

Typical use from Python::

    from tibetan_bowl import synthesize_bowl, save_wav

    audio, modes = synthesize_bowl(R_cm=12, a_mm=3.0, H_cm=10.0,
                                   material="bronze", strength=0.8)
    save_wav(audio, "bowl.wav")
"""

from .core import (
    DURATION_S,
    EIGENVALUES,
    FREQ_MAX_HZ,
    FREQ_MIN_HZ,
    MATERIAL_ALIASES,
    MATERIALS,
    Q_DEFAULT,
    SAMPLE_RATE,
    audio_to_wav_bytes,
    compute_decay_times,
    compute_frequencies,
    height_mode_weight,
    resolve_material,
    save_wav,
    synthesize_bowl,
)

__version__ = "0.1.0"

__all__ = [
    "DURATION_S",
    "EIGENVALUES",
    "FREQ_MAX_HZ",
    "FREQ_MIN_HZ",
    "MATERIALS",
    "MATERIAL_ALIASES",
    "Q_DEFAULT",
    "SAMPLE_RATE",
    "__version__",
    "audio_to_wav_bytes",
    "compute_decay_times",
    "compute_frequencies",
    "height_mode_weight",
    "resolve_material",
    "save_wav",
    "synthesize_bowl",
]
