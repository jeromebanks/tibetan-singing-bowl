"""The package is the source of truth; this asserts the notebook has not drifted.

The notebook still carries its own copies of the physics functions so it runs
standalone.  If either side changes, this test fails.
"""

import json
from pathlib import Path

import numpy as np
import pytest

NOTEBOOK = Path(__file__).resolve().parents[1] / "singing_bowl.ipynb"


@pytest.fixture(scope="module")
def notebook_ns():
    if not NOTEBOOK.exists():
        pytest.skip("notebook not present")
    nb = json.loads(NOTEBOOK.read_text())
    sources = [
        "".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"
    ]
    wanted = [s for s in sources if "def compute_frequencies" in s or "def synthesize_bowl" in s]
    assert len(wanted) == 2, "expected the physics and synthesis cells in the notebook"

    ns = {}
    exec("import io, wave\nimport numpy as np", ns)
    for src in wanted:
        exec(src, ns)
    return ns


PARAMS = (12, 3.0, 10.0, "Bell Bronze (78/22)", 0.8)

# Geometries that pin both ends of the 15-16000 Hz audible band:
#  - (12, 3.0) bronze:  top mode at 15596 Hz, just under the ceiling
#  - (400, 1.0) iron:   sole mode at 15.1 Hz, just above the floor
# Moving either band edge on one side only changes a mode count here.
BAND_PROBES = [
    (12, 3.0, "Bell Bronze (78/22)"),
    (400, 1.0, "Cast Iron"),
    (100, 1.0, "Cast Iron"),
]


@pytest.mark.parametrize("R_cm,a_mm,material", BAND_PROBES)
def test_frequencies_match_notebook(notebook_ns, R_cm, a_mm, material):
    from tibetan_bowl import compute_frequencies

    nb_modes = notebook_ns["compute_frequencies"](R_cm, a_mm, material)
    pkg_modes = compute_frequencies(R_cm, a_mm, material)
    assert len(nb_modes) == len(pkg_modes)
    for a, b in zip(nb_modes, pkg_modes):
        assert (a["m"], a["n"], a["lam"]) == (b["m"], b["n"], b["lam"])
        assert a["freq_hz"] == pytest.approx(b["freq_hz"], rel=0, abs=0)
        assert a["D"] == pytest.approx(b["D"], rel=0, abs=0)


def test_audio_matches_notebook(notebook_ns):
    from tibetan_bowl import synthesize_bowl

    nb_audio, nb_modes = notebook_ns["synthesize_bowl"](*PARAMS, duration_s=2.0)
    pkg_audio, pkg_modes = synthesize_bowl(*PARAMS, duration_s=2.0)
    assert np.array_equal(nb_audio, pkg_audio)
    for a, b in zip(nb_modes, pkg_modes):
        assert a["amplitude"] == pytest.approx(b["amplitude"], rel=0, abs=0)
        assert a["tau"] == pytest.approx(b["tau"], rel=0, abs=0)


def test_constants_match_notebook(notebook_ns):
    from tibetan_bowl import EIGENVALUES, MATERIALS, Q_DEFAULT, SAMPLE_RATE

    assert notebook_ns["MATERIALS"] == MATERIALS
    assert notebook_ns["EIGENVALUES"] == EIGENVALUES
    assert notebook_ns["SAMPLE_RATE"] == SAMPLE_RATE
    assert notebook_ns["Q_DEFAULT"] == Q_DEFAULT
