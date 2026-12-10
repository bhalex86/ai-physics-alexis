"""
grade_arepo_alexis.py  --  Stage B of the proposal: does turning self-gravity on change how
well the tilt is recovered?  Grades the AREPO runs, gravity off (snap_000) and on.

Input (committed, so this runs from a fresh clone):
    results/arepo/arepo_results_alexis.csv   rebuild_alexis.py --steps arepo, on the cubes made
                                             by grid_arepo_alexis.py from the raw CATS snapshots
    results/arepo/arepo_runs_alexis.json     the 8 runs: gravity flag, dB/B0, input SHA-256

Grade: the same function as the key result (evaluate.grade_with_ci): true tilts 30-60 deg,
pre-registered median error < 15 deg, PASS also needs slope > 0.5, 95 % bootstrap intervals.
"pre-registered" = 15 deg tilt steps, p_max = map maximum (as in the proposal);
"extended" = every 5 deg tilt.

Writes results/arepo/arepo_grades_alexis.csv, .md and arepo_gravity_alexis.png.
Deterministic: no random numbers beyond the fixed bootstrap seed; pinned rendering settings.

    python grade_arepo_alexis.py            (also: make arepo)
"""

import argparse
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np                                         # noqa: E402
from evaluate import ERR_LIMIT, SLOPE_MIN, TILT_MAX, TILT_MIN, grade_with_ci   # noqa: E402

ESTIMATORS = {"gamma_obs_lowS": "low-S", "gamma_obs": "all pixels"}
RULES = {"max": "_pmax100", "p99.5": ""}           # run-name suffix used by rebuild_alexis.py
FIELDS = ["100", "30", "10", "1"]                  # mhd256GB{b}M10, strongest field first
COLORS = {"100": "#257de0", "30": "#00b894", "10": "#f2a600", "1": "#ee7fac"}
TEXT, TEXT2, GRID = "#1a1a1a", "#5c5c5c", "#e3e3e3"


def regime(db):
    # same three-way rule as make_key_result_alexis.regime_label / mcp_server_alexis.regime
    if db < 0.35:
        return "very ordered"
    return "moderate" if db < 1.0 else "turbulent"


def load(csv_path, runs_path):
    runs = json.loads(Path(runs_path).read_text())["runs"]
    rows = []
    with open(csv_path, newline="") as f:
        for r in csv.DictReader(f):
            name = r["run"]
            rule = "max" if name.endswith("_pmax100") else "p99.5"
            base = name.removesuffix("_pmax100")
            rows.append({"run": base, "rule": rule, "angle": int(r["angle"]),
                         **{k: float(r[k]) for k in ["gamma_B_true", *ESTIMATORS]}})
    return runs, rows


def grade_all(runs, rows):
    out = []
    for analysis, keep in [("pre-registered", lambda a: a % 15 == 0),
                           ("extended", lambda a: True)]:
        for b in FIELDS:
            for grav in (False, True):
                name = next(k for k, v in runs.items()
                            if k.startswith(f"AREPO_B{b}_") and v["gravity"] == grav)
                info = runs[name]
                for rule in RULES:
                    # the 30-60 deg window is applied to the tilt the cube was rotated by
                    # (BUG_LOG.md, bug 10): the AREPO mean field is up to 0.7 deg off the box
                    # axis, so a window on the true tilt with evaluate.TOL = 0.5 deg would drop
                    # the 30 or 60 deg map of some runs.  Errors are still vs the true tilt.
                    pts = [r for r in rows if r["run"] == name and r["rule"] == rule
                           and keep(r["angle"]) and TILT_MIN <= r["angle"] <= TILT_MAX]
                    for col, label in ESTIMATORS.items():
                        g = grade_with_ci([p["gamma_B_true"] for p in pts],
                                          [p[col] for p in pts], tmin=0.0, tmax=90.0)
                        out.append({
                            "analysis": analysis, "run": name, "field_strength": f"B{b}",
                            "gravity": "on" if grav else "off", "snapshot": info["snapshot"],
                            "dB_over_B0": round(info["dB_over_B0"], 3),
                            "regime": regime(info["dB_over_B0"]),
                            "pmax_rule": rule, "estimator": label, "n_maps_30_60": g["n_maps"],
                            "median_signed_err_deg": round(g["median_signed_err"], 2),
                            "median_abs_err_deg": round(g["median_abs_err"], 2),
                            "median_abs_err_ci95": "{:.1f}-{:.1f}".format(*g["median_abs_err_ci"]),
                            "slope": round(g["slope"], 3),
                            "slope_ci95": "{:.2f}-{:.2f}".format(*g["slope_ci"]),
                            "p_pass": round(g["p_pass"], 3),
                            "pass_preregistered": g["pass_preregistered"], "PASS": g["PASS"],
                            "input_sha256": info["source_sha256"]})
    return out


def write_tables(grades, out):
    keys = list(grades[0])
    with open(out / "arepo_grades_alexis.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        w.writerows(grades)

    def table(analysis, rule="max"):
        lines = ["| run | gravity | dB/B0 | regime | estimator | median error (deg) | "
                 "median abs error (deg) [95 %] | slope [95 %] | P(pass) | "
                 "pre-registered test (median error < 15) | grade |",
                 "|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in grades:
            if r["analysis"] != analysis or r["pmax_rule"] != rule:
                continue
            lines.append(
                f"| AREPO {r['field_strength']} | {r['gravity']} (snap {r['snapshot']}) | "
                f"{r['dB_over_B0']:.2f} | {r['regime']} | {r['estimator']} | "
                f"{r['median_signed_err_deg']:+.1f} | {r['median_abs_err_deg']:.1f} "
                f"[{r['median_abs_err_ci95']}] | {r['slope']:.2f} [{r['slope_ci95']}] | "
                f"{r['p_pass']:.2f} | {'pass' if r['pass_preregistered'] else 'fail'} | "
                f"{'PASS' if r['PASS'] else 'FAIL'} |")
        return lines

    def effect(analysis="pre-registered", est="low-S", rule="max"):
        lines = ["| run | dB/B0 off / on | median error off -> on (deg) | slope off -> on | "
                 "grade off -> on |", "|---|---|---|---|---|"]
        for b in FIELDS:
            pair = {r["gravity"]: r for r in grades if r["analysis"] == analysis
                    and r["field_strength"] == f"B{b}" and r["estimator"] == est
                    and r["pmax_rule"] == rule}
            off, on = pair["off"], pair["on"]
            lines.append(
                f"| AREPO B{b} | {off['dB_over_B0']:.2f} / {on['dB_over_B0']:.2f} | "
                f"{off['median_signed_err_deg']:+.1f} -> {on['median_signed_err_deg']:+.1f} | "
                f"{off['slope']:.2f} -> {on['slope']:.2f} | "
                f"{'PASS' if off['PASS'] else 'FAIL'} -> {'PASS' if on['PASS'] else 'FAIL'} |")
        return lines

    md = ["# Stage B: AREPO, self-gravity off vs on", "",
          "Raw CATS AREPO snapshots (snap_000 = gravity off, t = 0; the other snapshot = gravity "
          "on), gridded to 256^3 by `grid_arepo_alexis.py`, estimated by `rebuild_alexis.py "
          "--steps arepo` with the same method as the Cho-ENO runs, graded by "
          f"`evaluate.grade_with_ci` over true tilts {TILT_MIN:g}-{TILT_MAX:g} deg. "
          f"Pre-registered success: median error < {ERR_LIMIT:g} deg; PASS (added in Week 7) "
          f"also requires slope > {SLOPE_MIN:g}. 95 % intervals and P(pass) from 2000 "
          "bootstrap resamples. p_max = map maximum unless stated.", "",
          "## Effect of gravity (pre-registered tilts, low-S estimator)", ""] + effect() + [
          "", "## Pre-registered analysis (15 deg tilt steps)", ""] + table("pre-registered") + [
          "", "## Extension (every 5 deg tilt, not pre-registered)", ""] + table("extended") + [
          "", "The p_max = 99.5th-percentile rule is in `arepo_grades_alexis.csv`.", ""]
    (out / "arepo_grades_alexis.md").write_text("\n".join(md))


def make_figure(rows, runs, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    matplotlib.rcdefaults()
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "text.hinting": "auto",
                         "svg.hashsalt": "alexis"})
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True, dpi=150)
    for ax, grav in zip(axes, (False, True)):
        ax.axvspan(TILT_MIN, TILT_MAX, color=GRID, alpha=0.6, lw=0)
        ax.plot([0, 90], [0, 90], color=TEXT, lw=1)
        ax.fill_between([0, 90], [-ERR_LIMIT, 90 - ERR_LIMIT], [ERR_LIMIT, 90 + ERR_LIMIT],
                        color=TEXT2, alpha=0.08, lw=0)
        for b in FIELDS:
            name = next(k for k, v in runs.items()
                        if k.startswith(f"AREPO_B{b}_") and v["gravity"] == grav)
            pts = sorted((r for r in rows if r["run"] == name and r["rule"] == "max"),
                         key=lambda r: r["angle"])
            ax.plot([p["gamma_B_true"] for p in pts], [p["gamma_obs_lowS"] for p in pts],
                    "-o", ms=3, lw=1.4, color=COLORS[b],
                    label=f"B{b}  (dB/B0 = {runs[name]['dB_over_B0']:.2f})")
        ax.set_title(f"gravity {'on' if grav else 'off'}", color=TEXT)
        ax.set_xlabel("true tilt of the field (deg)", color=TEXT)
        ax.set_xlim(0, 90)
        ax.set_ylim(0, 90)
        ax.set_aspect("equal")
        ax.tick_params(colors=TEXT2)
        for s in ax.spines.values():
            s.set_color(GRID)
    axes[0].set_ylabel("estimated tilt, low-S estimator (deg)", color=TEXT)
    axes[1].legend(loc="upper left", frameon=False, fontsize=8)
    fig.suptitle("AREPO: the tilt is recovered at weak dispersion (B100, B30), not at strong "
                 "(B10, B1);\nturning self-gravity on changes no grade", color=TEXT, fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "arepo_gravity_alexis.png", metadata={"Software": None})
    plt.close(fig)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--csv", default=str(HERE / "results/arepo/arepo_results_alexis.csv"))
    ap.add_argument("--runs", default=str(HERE / "results/arepo/arepo_runs_alexis.json"))
    ap.add_argument("--out", default=str(HERE / "results/arepo"))
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    runs, rows = load(a.csv, a.runs)
    grades = grade_all(runs, rows)
    write_tables(grades, out)
    make_figure(rows, runs, out)
    for r in grades:
        if r["analysis"] == "pre-registered" and r["pmax_rule"] == "max":
            print(f"AREPO {r['field_strength']:>4} gravity {r['gravity']:3}  "
                  f"dB/B0={r['dB_over_B0']:5.2f}  {r['estimator']:10} "
                  f"median err={r['median_signed_err_deg']:+6.1f} "
                  f"|err|={r['median_abs_err_deg']:5.1f} [{r['median_abs_err_ci95']}] "
                  f"slope={r['slope']:5.2f} [{r['slope_ci95']}] P(pass)={r['p_pass']:.2f} "
                  f"{'PASS' if r['PASS'] else 'FAIL'}")
    print(f"wrote {out}/arepo_grades_alexis.csv, .md, arepo_gravity_alexis.png")


if __name__ == "__main__":
    main()
