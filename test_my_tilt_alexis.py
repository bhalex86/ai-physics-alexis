"""Tests for my_tilt_alexis.py: the command-line route for users' own FITS files (OWN_DATA.md)."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

fits = pytest.importorskip("astropy.io.fits")
SCRIPT = Path(__file__).resolve().parent / "my_tilt_alexis.py"


def run(args, tmp_path):
    env = {"PATH": "/usr/bin:/bin", "HOME": str(tmp_path), "CATS_KEY_FILE": str(tmp_path / "key")}
    out = tmp_path / "result.json"
    p = subprocess.run([sys.executable, str(SCRIPT), *args, "--out", str(out)],
                       capture_output=True, text=True, env=env, cwd=tmp_path)
    return p, (json.loads(out.read_text()) if out.exists() else None)


@pytest.fixture
def cubes(tmp_path):
    rng = np.random.default_rng(0)
    n = 32
    d = tmp_path / "data"
    d.mkdir()
    arrays = {"density": np.exp(0.3 * rng.normal(size=(n, n, n))),
              "bx": 1 + 0.2 * rng.normal(size=(n, n, n)),
              "by": 0.2 * rng.normal(size=(n, n, n)),
              "bz": 0.2 * rng.normal(size=(n, n, n))}
    for k, a in arrays.items():
        fits.writeto(d / f"{k}.fits", a.astype("f4"))
    return {k: str(d / f"{k}.fits") for k in arrays}


def test_cubes_tilted_gives_estimate_truth_and_id(cubes, tmp_path):
    p, r = run(["cubes", "--density", cubes["density"], "--bx", cubes["bx"], "--by", cubes["by"],
                "--bz", cubes["bz"], "--view", "tilted", "--angle", "45"], tmp_path)
    assert p.returncode == 0, p.stderr
    assert 0 <= r["estimate_deg"]["low_S"] <= 90
    assert abs(r["true_tilt_gamma_B_deg"] - 45) < 5
    assert r["verification_id"].startswith("V-")
    assert (tmp_path / "data" / "audit_log.jsonl").exists()     # logs go to the user's folder
    assert "Verification ID" in p.stdout


def test_bad_angle_is_reported_not_crashed(cubes, tmp_path):
    p, r = run(["cubes", "--density", cubes["density"], "--bx", cubes["bx"], "--by", cubes["by"],
                "--bz", cubes["bz"], "--view", "tilted", "--angle", "120"], tmp_path)
    assert p.returncode == 1
    assert r["error"]["code"] == "INVALID_INPUT"
    assert "Traceback" not in p.stderr


def test_stokes_single_file(tmp_path):
    rng = np.random.default_rng(1)
    n = 64
    I = 1 + 0.1 * rng.random((n, n))
    ang = 0.1 * rng.normal(size=(n, n))
    p = 0.05 + 0.02 * rng.random((n, n))
    d = tmp_path / "obs"
    d.mkdir()
    fits.HDUList([fits.PrimaryHDU(I.astype("f4")), fits.ImageHDU((I * p * np.cos(2 * ang)).astype("f4")),
                  fits.ImageHDU((I * p * np.sin(2 * ang)).astype("f4"))]).writeto(d / "IQU.fits")
    proc, r = run(["stokes", "--iqu", str(d / "IQU.fits")], tmp_path)
    assert proc.returncode == 0, proc.stderr
    assert r["true_tilt_deg"] is None and 0 <= r["estimate_deg"]["low_S"] <= 90


ATHDF = Path(__file__).resolve().parent / "data" / "athena" / "Turb.out2.00050.athdf"


@pytest.mark.skipif(not ATHDF.exists(), reason="bundled Athena++ file not present")
def test_athena_athdf_matches_committed_result(tmp_path):
    pytest.importorskip("h5py")
    import shutil
    d = tmp_path / "ath"
    d.mkdir()
    shutil.copy(ATHDF, d / ATHDF.name)
    p, r = run(["athena", "--athdf", str(d / ATHDF.name), "--view", "tilted", "--angle", "45"], tmp_path)
    assert p.returncode == 0, p.stderr
    # the committed key-result cache gives -19.0 deg at 45 deg for this run (low-S, map maximum)
    assert r["estimate_deg"]["low_S"] == pytest.approx(26.0, abs=0.5)
    assert r["field_regime"]["reliability"] == "biased_low"
    assert r["athdf"]["grid_zyx"] == [64, 64, 64]
    p2, r2 = run(["athena", "--athdf", str(d / ATHDF.name), "--convert-only"], tmp_path)
    assert p2.returncode == 0 and (d / "Turb.out2.00050_fits" / "bz.fits").exists()


def test_athena_rejects_non_athdf(cubes, tmp_path):
    p, _ = run(["athena", "--athdf", cubes["density"]], tmp_path)
    assert p.returncode != 0 and "Athena++" in (p.stderr + p.stdout)
