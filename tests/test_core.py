import math
import wave

import numpy as np
import pytest

from tibetan_bowl import (
    MATERIALS,
    SAMPLE_RATE,
    audio_to_wav_bytes,
    compute_decay_times,
    compute_frequencies,
    resolve_material,
    save_wav,
    synthesize_bowl,
)


def test_default_bowl_frequencies():
    modes = compute_frequencies(12, 3.0, "Bell Bronze (78/22)")
    # the (5,0) mode lands above the 16 kHz ceiling and is dropped
    assert len(modes) == 4
    f0 = modes[0]["freq_hz"]
    # f ratios follow lambda^2 for a free circular plate
    lam0 = modes[0]["lam"]
    for entry in modes:
        assert entry["freq_hz"] / f0 == pytest.approx(entry["lam"] ** 2 / lam0**2)


def test_frequency_scaling_laws():
    base = compute_frequencies(12, 3.0, "bronze")[0]["freq_hz"]
    # f is proportional to 1/R^2
    half_radius = compute_frequencies(6, 3.0, "bronze")[0]["freq_hz"]
    assert half_radius == pytest.approx(base * 4.0)
    # f is proportional to thickness
    double_thick = compute_frequencies(12, 6.0, "bronze")[0]["freq_hz"]
    assert double_thick == pytest.approx(base * 2.0)


def test_out_of_band_modes_are_dropped():
    # A very large, thin cast-iron bowl pushes low modes below the 15 Hz floor
    modes = compute_frequencies(100, 1.0, "iron")
    assert all(15.0 <= m["freq_hz"] <= 16000.0 for m in modes)
    assert len(modes) < 5


def test_resolve_material_aliases():
    assert resolve_material("bronze") == "Bell Bronze (78/22)"
    assert resolve_material("CRYSTAL") == "Crystal/Fused Quartz"
    for key in MATERIALS:
        assert resolve_material(key) == key
    with pytest.raises(ValueError):
        resolve_material("unobtainium")


def test_decay_times():
    modes = compute_frequencies(12, 3.0, "bronze")
    taus = compute_decay_times(modes, 12.0, Q=1500.0)
    for entry, tau in zip(modes, taus):
        assert tau == pytest.approx(1500.0 / (math.pi * entry["freq_hz"]))


def test_synthesize_shape_and_range():
    audio, modes = synthesize_bowl(12, 3.0, 10.0, "bronze", 0.8, duration_s=2.0)
    assert audio.dtype == np.float32
    assert audio.shape == (SAMPLE_RATE * 2,)
    assert np.max(np.abs(audio)) <= 1.0
    assert all("amplitude" in m and "tau" in m for m in modes)
    # 5 ms attack ramp: the first sample must be silent
    assert audio[0] == pytest.approx(0.0, abs=1e-6)
    # energy decays over the tail
    assert np.abs(audio[-SAMPLE_RATE:]).max() < np.abs(audio[:SAMPLE_RATE]).max()


def test_synthesize_rejects_silent_parameters():
    with pytest.raises(ValueError, match="No audible modes"):
        synthesize_bowl(2000, 0.5, 10.0, "iron", 0.8, duration_s=1.0)


def test_wav_container(tmp_path):
    audio, _ = synthesize_bowl(12, 3.0, 10.0, "bronze", 0.8, duration_s=1.5)
    path = tmp_path / "bowl.wav"
    nbytes = save_wav(audio, path)
    assert nbytes == path.stat().st_size

    with wave.open(str(path), "rb") as wf:
        assert wf.getnchannels() == 1
        assert wf.getsampwidth() == 2
        assert wf.getframerate() == SAMPLE_RATE
        assert wf.getnframes() == int(SAMPLE_RATE * 1.5)

    assert audio_to_wav_bytes(audio)[:4] == b"RIFF"
