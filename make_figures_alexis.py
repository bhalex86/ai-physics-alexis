"""
make_figures_alexis.py -- the two figures that were only made inside lab_notebook_alexis.ipynb.

    comparison_baseline_alexis.png   estimator vs. true tilt, with the Week 8 baseline
                                     (from the committed cache; notebook section 4)
    athena_p0_diagnosis_alexis.png   why the Athena++ box fails
                                     (from data/athena/*.athdf; notebook section 5b)

Run with `make figures`.  The plotting code is the notebook's.  Matplotlib is reset to its
defaults first, so local settings cannot change the figures.  The cache is opened read-only.
"""

import json
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
matplotlib.rcdefaults()
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import data_pipeline_alexis as pl
import firstmap_b as fm
import rotate_maps as rm

HERE = Path(__file__).resolve().parent
DB = HERE / "cache" / "pipeline_cache_alexis.db"
ATHDF = HERE / "data" / "athena" / "Turb.out2.00050.athdf"
CATS_ID = "cho:b.1p.01:t750"


def save(fig, name):
    fig.tight_layout()
    fig.savefig(HERE / name, dpi=150, metadata={"Software": None})
    plt.close(fig)
    print("wrote", name)


def comparison_baseline():
    prov = json.loads((HERE / "provenance_alexis.json").read_text())
    athena_id = next((k for k in prov["datasets"] if k.startswith("athenapp:")), None)
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    est = pd.read_sql(
        "SELECT d.run_id, d.dB_over_B0, d.M_A, e.angle, e.status, e.gamma_B_true, e.gamma_obs, "
        "e.gamma_obs_lowS FROM estimates e JOIN datasets d USING(run_id) WHERE e.rule = ? "
        "ORDER BY d.run_id, e.angle", con, params=("max",))
    con.close()
    ok = est[est.status == "ok"]
    assert len(ok), "no run produced numbers: nothing to plot"

    colour = {CATS_ID: "#d55e00", athena_id: "#0072b2"}
    fig, ax = plt.subplots(figsize=(7.5, 7.5))
    ax.fill_between([30, 60], [15, 45], [45, 75], color="0.9", label="true ±15° (30–60° window)")
    ax.plot([0, 90], [0, 90], "k-", lw=1, label="1:1 (perfect)")
    ax.axhline(30, color="0.3", ls="--", lw=1.5, label="Week 8 baseline: always 30°")
    for r in ok.run_id.unique():
        d = ok[ok.run_id == r]
        ma = d.M_A.iloc[0]
        lab = f"{r}\n(dB/B0={d.dB_over_B0.iloc[0]:.2f}" + (f", M_A={ma:.2f})" if pd.notna(ma) else ")")
        ax.plot(d.gamma_B_true, d.gamma_obs_lowS, "o-", color=colour.get(r, "C2"), label=lab + ", low-S")
        ax.plot(d.gamma_B_true, d.gamma_obs, "s:", mfc="none", color=colour.get(r, "C2"), alpha=0.8,
                label=lab + ", all pixels")
    ax.set_xlabel("true tilt γ_B of the mean field (degrees)")
    ax.set_ylabel("estimated tilt (degrees)")
    ax.set_xlim(-2, 92)
    ax.set_ylim(-2, 92)
    ax.set_aspect("equal")
    ax.set_title("Chen et al. (2019) estimator vs. true tilt, p_max = map maximum")
    ax.legend(fontsize=7.5, loc="upper left")
    ax.grid(alpha=0.25)
    save(fig, "comparison_baseline_alexis.png")


def eq7(gamma_deg, p0=fm.P0_TRUE):
    """Chen et al. (2019) eq. 7: polarization fraction of a uniform field tilted by gamma."""
    c = np.cos(np.radians(gamma_deg)) ** 2
    return p0 * c / (1 - p0 * (c - 2 / 3))


def athena_p0_diagnosis():
    rho, B, _, _ = pl.read_athdf(ATHDF)
    field_ax, perp_ax, mean = rm.choose_axes(B)
    rows = []
    for th in (0, 15, 30, 45, 60, 75, 90):
        _, Q, U, p, c = rm.rotated_maps(rho, B, th, field_ax, perp_ax)
        t = rm.true_gamma(mean, th, field_ax, perp_ax)
        r = fm.estimate_from_maps(Q, U, p, c, t, mask_border=True, pmax_percentile=100.0)
        rows.append({"true_tilt": t, "p_max": r["p_max"],
                     "derived": r["gamma_obs_lowS"], "oracle": r["gamma_obs_truep0_lowS"]})
    diag = pd.DataFrame(rows)

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.6))
    g = np.linspace(0, 90, 200)
    a1.plot(g, eq7(g), "k-", lw=1, label="eq. 7: uniform field at that tilt")
    a1.plot(diag.true_tilt, diag.p_max, "o-", color="#0072b2", label="p_max found in the map")
    a1.axhline(eq7(0), color="0.5", ls="--", label=f"{eq7(0):.3f}: p_max assumed by eq. 9")
    a1.set_xlabel("true tilt of the mean field (degrees)")
    a1.set_ylabel("polarization fraction")
    a1.set_title("p_max falls with tilt: no flat sightline in an ordered box")
    a1.legend(fontsize=8, loc="lower left")
    a1.grid(alpha=0.25)
    a2.plot([0, 90], [0, 90], "k-", lw=1, label="1:1 (perfect)")
    a2.plot(diag.true_tilt, diag.derived, "o-", color="#d55e00", label="p0 derived from p_max")
    a2.plot(diag.true_tilt, diag.oracle, "s-", color="#009e73", label="oracle: true p0 = 0.15")
    a2.set_xlabel("true tilt of the mean field (degrees)")
    a2.set_ylabel("low-S estimated tilt (degrees)")
    a2.set_title("the tilt formula is fine; p0 is the problem")
    a2.set_aspect("equal")
    a2.legend(fontsize=8, loc="upper left")
    a2.grid(alpha=0.25)
    save(fig, "athena_p0_diagnosis_alexis.png")


if __name__ == "__main__":
    comparison_baseline()
    athena_p0_diagnosis()
