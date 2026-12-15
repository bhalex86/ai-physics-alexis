# Athena++ MHD turbulence cubes (64^3) and tilt-estimator sweep

Four driven, isothermal MHD turbulence runs made with Athena++ (S1-S4), their
validation reports, and a tilt-estimation sweep over 0-90 degrees.

## Runs

| Run | Sonic Mach | Alfven Mach | beta (mean field) | dB/B0 | Snapshots with data here |
|---|---|---|---|---|---|
| S1 | 3.37 | 0.75 | 0.1 | 0.349 | 16-40 |
| S2 | 5.96 | 1.33 | 0.1 | 0.838 | 8-20 |
| S3 | 5.54 | 2.77 | 0.5 | 1.849 | no .athdf files in this folder |
| S4 | 5.88 | 13.1 | 10 | 3.894 | 8-20 |

Mach numbers are volume-weighted 3-D values from `runs/*/validation.txt`.
Mean field B0 is along x. Setup (from `runs/*/athena_run_provenance.json`):
Athena++ commit `1395e2f`, problem generator `turb_mhd`, isothermal EOS, HLLD,
VL2 integrator, CFL 0.3, 64^3 cells in 32^3 meshblocks, t_lim 2.0, FFT-driven
turbulence, HDF5 output (single precision).

## Validation status

- Gate (`gate.json`): PASS for all four runs (finite values, positive density,
  non-zero field, mass conservation, timestep health, density floor, div B,
  mean-field conservation, statistically steady state).
- Full report (`validation.txt`): OVERALL **NOT VERIFIED**. The Athena++
  regression suite was not run, and the runs are single-resolution (64^3), so
  they show numerical health, not resolution convergence.

## Tilt sweep (`analysis/`)

Tilt estimates came from the cats-tilt tool (Chen et al. 2019 method), run on
every 4th snapshot (S1 16,20,...,40; S2 and S4 8,12,16,20) at true tilts of
0, 5, ..., 90 degrees: 15 snapshots x 19 tilts = 285 estimates
(`analysis/tilt_sweep/merged_0_90.csv`; the 30-60 degree part came from an
earlier sweep, `sweep_30_60_all_snapshots.csv`, which used all steady-state
snapshots). The low-S estimate is graded.
`python3 analysis/grade_0_90.py analysis/tilt_sweep/merged_0_90.csv` reproduces
the table below. PASS = median |error| < 15 degrees; slope is shown separately.

| Run | Pass (error only) | Pass if slope > 0.5 also | Pooled slope | Pooled median error |
|---|---|---|---|---|
| S1 | 7/7 | 6/7 | 0.63 | 9.3 deg |
| S2 | 3/4 | 0/4 | 0.36 | 13.9 deg |
| S4 | 0/4 | 0/4 | 0.02 | 22.4 deg |

The estimator was an external tool; its own validation is separate from the
simulation validation above.

## Not included

- The `.athdf` simulation cubes (about 8 MB each; see `data/README.md`).
- The Athena++ input file (`athinput.*`) and problem generator
  (`turb_mhd.cpp`): they were not in the run folders. The provenance files
  record their SHA-256 hashes; add them to `inputs/` if you want a fully
  reproducible repo.
