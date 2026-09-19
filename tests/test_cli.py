import json
import subprocess
import sys
import wave

import pytest

from tibetan_bowl import SAMPLE_RATE
from tibetan_bowl.cli import main


def test_cli_writes_wav(tmp_path, capsys):
    out = tmp_path / "bowl.wav"
    rc = main(["-o", str(out), "-d", "1"])
    assert rc == 0
    with wave.open(str(out), "rb") as wf:
        assert wf.getnframes() == SAMPLE_RATE
    assert "Saved:" in capsys.readouterr().out


def test_cli_json_output(tmp_path, capsys):
    out = tmp_path / "bowl.wav"
    rc = main(["-o", str(out), "-d", "1", "-R", "15", "-m", "crystal", "--json"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["material"] == "Crystal/Fused Quartz"
    assert payload["radius_cm"] == 15.0
    assert payload["bytes"] == out.stat().st_size
    assert payload["modes"] and payload["modes"][0]["freq_hz"] > 0


def test_cli_quiet(tmp_path, capsys):
    rc = main(["-o", str(tmp_path / "b.wav"), "-d", "1", "--quiet"])
    assert rc == 0
    assert capsys.readouterr().out == ""


def test_cli_stdout_stream(tmp_path, capsysbinary):
    rc = main(["-o", "-", "-d", "1", "--quiet"])
    assert rc == 0
    assert capsysbinary.readouterr().out[:4] == b"RIFF"


def test_cli_bad_material_exits_nonzero(tmp_path, capsys):
    rc = main(["-o", str(tmp_path / "b.wav"), "-m", "unobtainium", "-d", "1"])
    assert rc == 1
    assert "Unknown material" in capsys.readouterr().err


def test_cli_no_audible_modes_exits_nonzero(tmp_path, capsys):
    rc = main(["-o", str(tmp_path / "b.wav"), "-R", "2000", "-a", "0.5", "-m", "iron", "-d", "1"])
    assert rc == 1
    assert "No audible modes" in capsys.readouterr().err


@pytest.mark.parametrize("bad", [["-H", "0"], ["-R", "-5"], ["-s", "1.5"], ["-d", "0"]])
def test_cli_rejects_invalid_values(bad, tmp_path):
    with pytest.raises(SystemExit) as exc:
        main(["-o", str(tmp_path / "b.wav")] + bad)
    assert exc.value.code == 2


def test_cli_list_materials(capsys):
    assert main(["--list-materials"]) == 0
    out = capsys.readouterr().out
    assert "Bell Bronze (78/22)" in out
    assert "bronze" in out


def test_module_entry_point(tmp_path):
    """`python -m tibetan_bowl` must work in a real subprocess, not just in-process."""
    out = tmp_path / "sub.wav"
    proc = subprocess.run(
        [sys.executable, "-m", "tibetan_bowl", "-o", str(out), "-d", "1", "--json"],
        capture_output=True, text=True,
    )
    assert proc.returncode == 0, proc.stderr
    assert json.loads(proc.stdout)["bytes"] == out.stat().st_size

    bad = subprocess.run(
        [sys.executable, "-m", "tibetan_bowl", "-m", "bogus", "-o", str(tmp_path / "x.wav")],
        capture_output=True, text=True,
    )
    assert bad.returncode == 1
    assert "Unknown material" in bad.stderr
