"""Tests for Stage B (AREPO, gravity off vs on): the gridding of raw AREPO snapshots, the
grading, and the two bugs found while running it (BUG_LOG.md, bugs 10 and 11)."""

import csv
import json
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import grade_arepo_alexis as ga          # noqa: E402
import grid_arepo_alexis as gr           # noqa: E402

RESULTS = HERE / "results" / "arepo"


def test_grid_arepo_selftest():
    gr.selftest()


def test_grid_snapshot_end_to_end(tmp_path):
    """A small fake AREPO snapshot: mass is conserved, labels confirmed, FITS + info written."""
    h5py = pytest.importorskip("h5py")
    import firstmap_b as fm
    n = 32
    rho, B = fm.fake_cube(n=n, b0=1.0, db=0.3, seed=1)
    c = (np.arange(n) + 0.5) / n
    z, y, x = np.meshgrid(c, c, c, indexing="ij")
    rng = np.random.default_rng(0)
    coords = np.column_stack([x.ravel(), y.ravel(), z.ravel()]) + rng.uniform(-0.2, 0.2, (n**3, 3)) / n
    snap = tmp_path / "snap_000.hdf5"
    with h5py.File(snap, "w") as f:
        f.create_group("Header").attrs.update({"BoxSize": 1.0, "Time": 0.0})
        g = f.create_group("PartType0")
        g["Coordinates"] = coords.astype(np.float32)
        g["Density"] = rho.ravel().astype(np.float32)
        g["MagneticField"] = np.column_stack([B[k].ravel() for k in "xyz"]).astype(np.float32)
        g["Masses"] = (rho.ravel() / n**3).astype(np.float32)
    info = gr.grid_snapshot(str(snap), str(tmp_path / "grid"), n=n, sub=2, verbose=False)
    assert abs(info["checks"]["mass"]["relative_difference"]) < 1e-3
    assert info["checks"]["divB"]["labels_confirmed"]
    assert info["gravity"].startswith("off")
    for name in ("dens", "magx", "magy", "magz"):
        assert (tmp_path / "grid" / f"{name}.fits").exists()
    on_disk = json.loads((tmp_path / "grid" / "grid_info_alexis.json").read_text())
    assert on_disk["source_sha256"] == info["source_sha256"]


def test_grade_arepo_reproduces_committed_tables(tmp_path):
    """make arepo, from the committed estimates, gives the committed tables byte for byte."""
    ga.main(["--out", str(tmp_path)])
    for name in ("arepo_grades_alexis.csv", "arepo_grades_alexis.md"):
        assert (tmp_path / name).read_bytes() == (RESULTS / name).read_bytes(), name
    assert (tmp_path / "arepo_gravity_alexis.png").exists()


def test_grade_arepo_window_uses_applied_tilt():
    """Bug 10: the AREPO B10 mean field is 0.69 deg off the box axis, so its 60 deg map has a
    true tilt of 60.69 deg.  The window must still hold the 30, 45 and 60 deg maps."""
    with open(RESULTS / "arepo_grades_alexis.csv", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["analysis"] == "pre-registered"]
    assert rows and all(r["n_maps_30_60"] == "3" for r in rows)
    runs, est = ga.load(RESULTS / "arepo_results_alexis.csv", RESULTS / "arepo_runs_alexis.json")
    t60 = next(r["gamma_B_true"] for r in est
               if r["run"] == "AREPO_B10_snap000" and r["angle"] == 60)
    assert t60 > 60.5          # the case the old window (true tilt, 0.5 deg slack) dropped


def test_grade_arepo_gravity_pairs():
    """Every field strength has exactly one gravity-off (snap_000) and one gravity-on run."""
    runs = json.loads((RESULTS / "arepo_runs_alexis.json").read_text())["runs"]
    for b in ga.FIELDS:
        mine = {k: v for k, v in runs.items() if k.startswith(f"AREPO_B{b}_")}
        assert sorted(v["gravity"] for v in mine.values()) == [False, True]
        assert next(v for v in mine.values() if not v["gravity"])["snapshot"] == "000"


def test_rebuild_arepo_step_creates_cache_folder(tmp_path):
    """Bug 11: in a fresh project folder (no cache/ yet) the AREPO step crashed after all
    its work, when writing cache/arepo_results.csv."""
    import rebuild_alexis as rb
    (tmp_path / "runs.json").write_text(json.dumps({"runs": {}}))
    out = rb.step_arepo(tmp_path)
    assert Path(out["csv"]).exists()
