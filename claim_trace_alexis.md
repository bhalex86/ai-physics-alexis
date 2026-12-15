# Claim trace: `paper_final_alexis.pdf`

PHYS 7440 final project, B. Alexis. Every number in the paper, with the file it comes from and how to check it. Paths are from the repository root. "Low-S" means the estimate from pixels with below-median polarization-angle dispersion; "p_max = max" means the map-maximum rule. Unless a row says otherwise, the grades use the planned tilts 30°, 45° and 60° (`analysis = pre-registered` in the grade CSVs).

To regenerate the files below: `make venv && make reproduce` (Stage A and B results, tables, figures); `python3 data/athena/cubes_64_tilt_sweep/analysis/grade_0_90.py data/athena/cubes_64_tilt_sweep/analysis/tilt_sweep/merged_0_90.csv` (Athena++ sweep); `cd hw8 && python score_desktop.py --corrections key_corrections_alexis.json` (Claude trials, needs the project data).

## Abstract and Introduction

| Claim in the paper | Value | Source | How to check |
|---|---|---|---|
| Simulations analysed | 11 (4 Cho-ENO, 4 AREPO, Athena++ S1, S2, S4) | Table I rows; `runs.json`, `results/arepo/arepo_runs_alexis.json`, `data/athena/cubes_64_tilt_sweep/README.md` | count |
| Working range, median absolute error | δB/B₀ ≈ 0.3–0.65 (S1 0.27–0.42 passes 7/7, Table III); median \|error\| 1.6–7.1° over 30–60° | `results/tilt_recovery_grades_alexis.csv` (b1p.01 2.0, b1p1 1.6); `results/arepo/arepo_grades_alexis.csv` (B30, gravity off, 7.1); S1: `grade_0_90.py` | low-S, p_max = max, pre-registered rows |
| Very ordered field reads low | about 15° (B100 at t = 0: −14.8°) | `results/arepo/arepo_grades_alexis.csv`, `AREPO_B100_snap000` | as above |
| Turbulent fields return about 50° | Cho-ENO 46–56°, AREPO 50–58° at every tilt | `results/tilt_recovery_points_alexis.csv`, `results/arepo/arepo_results_alexis.csv` (`*_pmax100` rows), column `gamma_obs_lowS` | min and max per run |
| Claude pass rate | 91.7 % (55/60), 95 % interval 81.9–96.4 %; corrected 96.7 % (58/60) | Claude's responses: `hw8/desktop_transcripts/` (the full chats, 3 trials; questions 1–18 in one chat, 19–20 in a second) and `hw8/desktop_answers_alexis.csv` (the 60 answers recorded from them); answer key: `hw8/ground_truth_alexis.json`; scores: `hw8/desktop_score_alexis.txt`; interval: Wilson, see "Derived numbers" | compare each answer in the transcripts with the key, or rerun `hw8/score_desktop.py` |
| No-data baseline | 10 % (2/20) | `hw8/evaluation_protocol_alexis.md` section (b); `hw8/baseline_alexis.ipynb` | |
| Chen et al. simulations | M_A = 1.04–1.45; accurate to 10–25°; Vela C ≈ 60° | Chen et al. 2019, MNRAS 485, 3499: Table 2, abstract | paper |

## Methods

| Claim | Value | Source | How to check |
|---|---|---|---|
| Equations (1)–(3) | | Chen et al. 2019, eqs. 7, 9, 10; `firstmap_b.py` (`stokes_maps`, `gamma_from_p`) | `make test` |
| Uniform tilted field recovered | to 10⁻¹⁰ | `test_physics_alexis.py::test_uniform_tilted_field_matches_eq7`; `PHYSICS_REVIEW_alexis.md` | `make test` |
| Monte Carlo reproduces Chen Table 1 | within 0.005 in p | `monte_carlo.py`; `PHYSICS_REVIEW_alexis.md` ("Verified correct") | `python monte_carlo.py` |
| Intrinsic polarization | p₀ = 0.15 | `firstmap_b.py`, `P0_TRUE = 0.15` | |
| AREPO time units | t in free-fall times since gravity is switched on | CATS AREPO README (linked from https://www.mhdturbulence.com/arepo) | |
| AREPO snapshots used | 156, 73, 66, 51 (B100, B30, B10, B1); t = 0 is `snap_000` | `results/arepo/arepo_runs_alexis.json`; `provenance_manual_alexis.json` | |
| Mocz et al. field strengths and first-core times | 1.2, 12, 36, 120 μG; 0.12, 0.16, 0.17, 0.37 t_ff | Mocz et al. 2017, ApJ 838, 40, Table 1 | paper |
| AREPO gridding | 512³ nearest-cell sampling, 2×2×2 block average to 256³ | `grid_arepo_alexis.py` (docstring) | |
| Athena++ setup | 64³, isothermal, HLLD, FFT driving, B₀ along x | `data/athena/cubes_64_tilt_sweep/README.md`; `runs/*/athena_run_provenance.json` | |
| Tilts | 0–90° in 5° steps (19 per snapshot) | `results/tilt_recovery_points_alexis.csv`, `results/arepo/arepo_results_alexis.csv`, `merged_0_90.csv` | |
| Grading rule | median error < 15° over 30–60° (pre-registered); slope > 0.5 (added after the proposal) | `evaluate.py` (`grade`); `docs/pipeline.md`, "Changes since the proposal" | |
| Bootstrap | 2000 resamples with replacement of the graded maps, fixed seed, central 95 %; draws with a single tilt skipped | `evaluate.py`, `grade_with_ci(n_boot=2000, seed=0, level=0.95)` | |
| 3 vs 7 graded tilts | same grade for every run; median errors differ by ≤ 0.5°, slopes by ≤ 0.08 | `results/tilt_recovery_grades_alexis.csv`, `results/arepo/arepo_grades_alexis.csv`: compare `pre-registered` with `extended` rows (low-S, p_max = max) | see "Derived numbers" |
| AI test design | 20 questions × 3 trials; 6 of 8 archive runs; 5 planted failures | `hw8/evaluation_protocol_alexis.md`; `hw8/desktop_questions_alexis.md`; `hw8/planted_failures_alexis.json` | |
| Success targets | ≥ 95 %, mean angle error < 0.5°, 0 invented numbers | `hw8/evaluation_protocol_alexis.md` section (d) | |
| Reproduction time | under two minutes (venv ≈ 24 s, `make reproduce` ≈ 54 s on a fresh clone) | timed on a fresh clone of `week13`, 15 Dec 2026 | `time make venv && time make reproduce` |
| Raw files identical, rebuild identical | | `results/full_rebuild_check_alexis.txt`; `download_manifest_alexis.tsv` | `make check-full-rebuild CATS_DATA=<folder>` |
| Tests | 148 (147 pass, 1 skipped) | `make test` output | `make test` |
| Bugs documented | 11 | `BUG_LOG.md` | |

## Results

| Claim | Value | Source | How to check |
|---|---|---|---|
| Table II, Cho-ENO rows | median error, median abs error [95 %], slope [95 %], P(pass), grade | `results/tilt_recovery_grades_alexis.csv` (`pre-registered`, low-S, `max`) | `make result` |
| Table II, AREPO rows (t = 0) | B100 −14.8°, 0.60, P 0.49; B30 −2.3°, 0.51, P 0.75; B10 +7.8°, −0.09; B1 +10.5°, 0.06 | `results/arepo/arepo_grades_alexis.csv` (`pre-registered`, low-S, `max`, gravity off) | `make arepo` |
| Turbulent Cho-ENO estimate range | 46–56° | `results/tilt_recovery_points_alexis.csv` (b.1p1 45.8–55.8, b.1p.01 49.6–56.3) | |
| Mean absolute error over 0–90° | 10–12° for the four passing archive runs (B100 9.8, B30 12.1 at t = 0; b1p.01 10.1, b1p1 11.5); 24–26° for the four turbulent runs (24.1, 25.7, 25.2, 25.2) | `results/tilt_recovery_points_alexis.csv`; `results/arepo/arepo_results_alexis.csv` (`snap000_pmax100`) | see "Derived numbers" |
| AREPO, t = 0 → later snapshot | δB/B₀ B100 0.13 → 0.12, B1 7.88 → 8.04; B100 median error −14.8° → −10.3°; B30 slope 0.51 → 0.78; no grade changes | `results/arepo/arepo_grades_alexis.csv` | `make arepo` |
| Fig. 2 | (a) Cho-ENO, (b) AREPO t = 0, (c) AREPO later snapshot | same two CSVs, column `gamma_obs_lowS` | `python paper/figures/make_tilt_recovery_alexis.py` |
| Athena++ δB/B₀ (snapshots swept) | S1 0.27–0.42, S2 0.74–0.86, S4 3.65–4.18 | `merged_0_90.csv`, column `dB_over_B0` | min and max per run |
| Athena++ Mach numbers | M_s 3.4, 6.0, 5.9; M_A 0.75, 1.33, 13.1 | `data/athena/cubes_64_tilt_sweep/README.md`; `runs/*/validation.txt` | |
| Athena++ grades | S1 7/7 (6/7 with slope), slope 0.63; S2 3/4 (0/4), 0.36; S4 0/4, 0.02 | `analysis/grade_0_90.py` output | command at top |
| S1 ends | +15° at 0°, −26° at 90° (mean over snapshots) | `merged_0_90.csv` | see "Derived numbers" |
| S2 compressed | true 0–90° → 30–58° on average | `merged_0_90.csv` (mean curve 29.8–58.7°) | |
| S4 flat | 39–53° | `merged_0_90.csv` (S4 estimates 38.8–52.5°) | |
| Tool uncertainty coverage | 50 %, 41 %, 20 % | `analysis/grade_0_90.py` output ("within tool +/-") | |
| Claude trials, Table IV | 0 invented numbers; 15/15 planted failures; 111/111 IDs valid; 17/20 (18/20) correct in all 3 trials | `hw8/desktop_score_alexis.txt` | |
| Mean angle error | 0.003° (worst 0.03°) | `hw8/desktop_score_alexis.txt` prints 0.00 (rounded); 0.003 = mean of the 30 per-answer errors | see "Derived numbers" |
| Five failed trials | Q15 × 3 (key corrected); Q3, Q10 trial 1 | `hw8/desktop_score_alexis.txt`; `hw8/key_corrections_alexis.json` | |
| Baseline angle error | 16.4° (10.2–23.3°) | `hw8/evaluation_protocol_alexis.md` section (b) | `hw8/baseline_alexis.ipynb` |

## Discussion

| Claim | Value | Source | How to check |
|---|---|---|---|
| B100 at t = 0, inferred p₀ | 0.131, 0.097, 0.062 at 30°, 45°, 60° | `results/arepo/arepo_results_alexis.csv`, rows `AREPO_B100_snap000_pmax100`, column `p0_derived` | |
| B100 errors | −5.9°, −14.8°, −17.8° | same rows, `err_lowS` | |
| With the true p₀ | 30.7°, 45.0°, 60.5° | same rows, `gamma_obs_truep0_lowS` | |
| Chen L1 errors | +3.5°, −3.6° at γ_B ≈ 30°, 60° | Chen et al. 2019, Table A1 (33.5° and 56.4°) | paper |
| Chen resolution, p₀ | 512³, p₀ = 0.1 | Chen et al. 2019, Secs. 4.1–4.2 | paper |

## Derived numbers

These are not printed by any repository script. Run from the repository root:

```python
import pandas as pd, numpy as np, re
from math import sqrt

def wilson(k, n, z=1.959963984540054):              # 95 % Wilson interval
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return round(100 * (c - h), 1), round(100 * (c + h), 1)
print(wilson(55, 60), wilson(58, 60), wilson(2, 20))  # (81.9, 96.4) (88.6, 99.1) (2.8, 30.1)

# mean angle error of Claude's 30 numerical answers (pre-registered score)
txt = open("hw8/desktop_score_alexis.txt").read().split("=== CORRECTED")[0]
errs = [float(m.group(1)) for line in txt.splitlines() if "degrees" in line
        for m in [re.match(r"^\S+\s+\d\s+\S+\s+\S+ degrees\s+([\d.]+)\s+PASS", line)] if m]
print(len(errs), np.mean(errs), max(errs))           # 30 0.003 0.03

# mean |error| over 0-90 deg, low-S, p_max = max
pts = pd.read_csv("results/tilt_recovery_points_alexis.csv")
cho = pts[(pts.pmax_rule == "max") & pts.run_id.str.startswith("cho:")]
print(cho.groupby("run_id").apply(lambda g: np.mean(abs(g.gamma_obs_lowS - g.gamma_B_true))))
ar = pd.read_csv("results/arepo/arepo_results_alexis.csv")
t0 = ar[ar.run.str.endswith("snap000_pmax100")]
print(t0.groupby("run").apply(lambda g: np.mean(abs(g.gamma_obs_lowS - g.gamma_B_true))))

# Athena++ S1 error at 0 and 90 deg (mean over snapshots)
m = pd.read_csv("data/athena/cubes_64_tilt_sweep/analysis/tilt_sweep/merged_0_90.csv")
s1 = m[m.run == "S1_64"].groupby("true_tilt_deg").estimate_lowS_deg.mean()
print(s1.loc[0] - 0, s1.loc[90] - 90)                # +15.4 -25.7

# 3 vs 7 graded tilts: largest change in median error and slope
for f in ["results/tilt_recovery_grades_alexis.csv", "results/arepo/arepo_grades_alexis.csv"]:
    g = pd.read_csv(f); g = g[g.estimator.str.startswith("low") & (g.pmax_rule == "max")]
    keys = ["run"] + (["gravity"] if "gravity" in g else [])
    w = g.pivot_table(index=keys, columns="analysis", values=["median_signed_err_deg", "slope"])
    print(f, (w.xs("pre-registered", 1, 1) - w.xs("extended", 1, 1)).abs().max().round(2).to_dict())
```

## Not used in the paper

The single Athena++ run `Turb.out2.00050` (δB/B₀ = 0.21) is still in `results/tilt_recovery_grades_alexis.csv` and in the README's key-result figure, but it was removed from the paper because it was not reviewed rigorously.
