# Stage B: AREPO, self-gravity off vs on

Raw CATS AREPO snapshots (snap_000 = gravity off, t = 0; the other snapshot = gravity on), gridded to 256^3 by `grid_arepo_alexis.py`, estimated by `rebuild_alexis.py --steps arepo` with the same method as the Cho-ENO runs, graded by `evaluate.grade_with_ci` over true tilts 30-60 deg. Pre-registered success: median error < 15 deg; PASS (added in Week 7) also requires slope > 0.5. 95 % intervals and P(pass) from 2000 bootstrap resamples. p_max = map maximum unless stated.

## Effect of gravity (pre-registered tilts, low-S estimator)

| run | dB/B0 off / on | median error off -> on (deg) | slope off -> on | grade off -> on |
|---|---|---|---|---|
| AREPO B100 | 0.13 / 0.12 | -14.8 -> -10.3 | 0.60 -> 0.75 | PASS -> PASS |
| AREPO B30 | 0.65 / 0.65 | -2.3 -> -1.7 | 0.51 -> 0.78 | PASS -> PASS |
| AREPO B10 | 2.28 / 2.29 | +7.8 -> +7.6 | -0.09 -> -0.05 | FAIL -> FAIL |
| AREPO B1 | 7.88 / 8.04 | +10.5 -> +12.3 | 0.06 -> 0.03 | FAIL -> FAIL |

## Pre-registered analysis (15 deg tilt steps)

| run | gravity | dB/B0 | regime | estimator | median error (deg) | median abs error (deg) [95 %] | slope [95 %] | P(pass) | pre-registered test (median error < 15) | grade |
|---|---|---|---|---|---|---|---|---|---|---|
| AREPO B100 | off (snap 000) | 0.13 | very ordered | low-S | -14.8 | 14.8 [5.9-17.8] | 0.60 [0.41-0.80] | 0.49 | pass | PASS |
| AREPO B100 | off (snap 000) | 0.13 | very ordered | all pixels | -14.7 | 14.7 [5.9-17.8] | 0.60 [0.41-0.79] | 0.49 | pass | PASS |
| AREPO B100 | on (snap 156) | 0.12 | very ordered | low-S | -10.3 | 10.3 [4.7-12.3] | 0.75 [0.63-0.87] | 1.00 | pass | PASS |
| AREPO B100 | on (snap 156) | 0.12 | very ordered | all pixels | -10.2 | 10.2 [4.9-12.2] | 0.76 [0.65-0.87] | 1.00 | pass | PASS |
| AREPO B30 | off (snap 000) | 0.65 | moderate | low-S | -2.3 | 7.1 [2.3-7.5] | 0.51 [0.35-0.68] | 0.75 | pass | PASS |
| AREPO B30 | off (snap 000) | 0.65 | moderate | all pixels | +5.7 | 5.7 [2.4-8.9] | 0.62 [0.46-0.79] | 0.75 | pass | PASS |
| AREPO B30 | on (snap 073) | 0.65 | moderate | low-S | -1.7 | 2.1 [1.7-4.8] | 0.78 [0.54-1.03] | 1.00 | pass | PASS |
| AREPO B30 | on (snap 073) | 0.65 | moderate | all pixels | +5.2 | 5.2 [0.4-10.8] | 0.63 [0.63-0.63] | 1.00 | pass | PASS |
| AREPO B10 | off (snap 000) | 2.28 | turbulent | low-S | +7.8 | 9.6 [7.8-23.1] | -0.09 [-0.16--0.02] | 0.00 | pass | FAIL |
| AREPO B10 | off (snap 000) | 2.28 | turbulent | all pixels | +13.4 | 13.4 [3.5-26.5] | 0.00 [-0.13-0.13] | 0.00 | pass | FAIL |
| AREPO B10 | on (snap 066) | 2.29 | turbulent | low-S | +7.6 | 9.4 [7.6-22.0] | -0.05 [-0.13-0.04] | 0.00 | pass | FAIL |
| AREPO B10 | on (snap 066) | 2.29 | turbulent | all pixels | +12.6 | 12.6 [3.4-27.6] | -0.03 [-0.07-0.00] | 0.00 | pass | FAIL |
| AREPO B1 | off (snap 000) | 7.88 | turbulent | low-S | +10.5 | 10.5 [2.3-25.7] | 0.06 [-0.01-0.14] | 0.00 | pass | FAIL |
| AREPO B1 | off (snap 000) | 7.88 | turbulent | all pixels | +16.2 | 16.2 [2.7-30.1] | 0.08 [0.07-0.09] | 0.00 | fail | FAIL |
| AREPO B1 | on (snap 051) | 8.04 | turbulent | low-S | +12.3 | 12.3 [2.3-26.6] | 0.03 [0.02-0.04] | 0.00 | pass | FAIL |
| AREPO B1 | on (snap 051) | 8.04 | turbulent | all pixels | +15.7 | 15.7 [1.8-30.8] | 0.03 [-0.01-0.07] | 0.00 | fail | FAIL |

## Extension (every 5 deg tilt, not pre-registered)

| run | gravity | dB/B0 | regime | estimator | median error (deg) | median abs error (deg) [95 %] | slope [95 %] | P(pass) | pre-registered test (median error < 15) | grade |
|---|---|---|---|---|---|---|---|---|---|---|
| AREPO B100 | off (snap 000) | 0.13 | very ordered | low-S | -14.7 | 14.7 [7.9-15.9] | 0.60 [0.48-0.72] | 0.86 | pass | PASS |
| AREPO B100 | off (snap 000) | 0.13 | very ordered | all pixels | -14.5 | 14.5 [7.9-15.2] | 0.61 [0.49-0.73] | 0.87 | pass | PASS |
| AREPO B100 | on (snap 156) | 0.12 | very ordered | low-S | -10.3 | 10.3 [5.6-12.3] | 0.70 [0.60-0.83] | 1.00 | pass | PASS |
| AREPO B100 | on (snap 156) | 0.12 | very ordered | all pixels | -10.2 | 10.2 [5.7-12.2] | 0.72 [0.63-0.83] | 1.00 | pass | PASS |
| AREPO B30 | off (snap 000) | 0.65 | moderate | low-S | -1.8 | 4.5 [1.8-7.1] | 0.52 [0.43-0.62] | 0.77 | pass | PASS |
| AREPO B30 | off (snap 000) | 0.65 | moderate | all pixels | +5.4 | 5.4 [2.5-7.5] | 0.68 [0.58-0.79] | 0.99 | pass | PASS |
| AREPO B30 | on (snap 073) | 0.65 | moderate | low-S | -1.7 | 2.1 [1.7-4.7] | 0.76 [0.57-1.01] | 0.98 | pass | PASS |
| AREPO B30 | on (snap 073) | 0.65 | moderate | all pixels | +5.2 | 5.2 [1.8-6.1] | 0.68 [0.61-0.78] | 1.00 | pass | PASS |
| AREPO B10 | off (snap 000) | 2.28 | turbulent | low-S | +7.8 | 9.6 [3.1-15.8] | -0.04 [-0.15-0.08] | 0.00 | pass | FAIL |
| AREPO B10 | off (snap 000) | 2.28 | turbulent | all pixels | +13.4 | 13.4 [3.8-23.5] | 0.01 [-0.08-0.12] | 0.00 | pass | FAIL |
| AREPO B10 | on (snap 066) | 2.29 | turbulent | low-S | +7.6 | 9.4 [4.3-17.2] | -0.05 [-0.10-0.02] | 0.00 | pass | FAIL |
| AREPO B10 | on (snap 066) | 2.29 | turbulent | all pixels | +12.6 | 12.6 [3.4-22.9] | -0.05 [-0.12--0.00] | 0.00 | pass | FAIL |
| AREPO B1 | off (snap 000) | 7.88 | turbulent | low-S | +10.5 | 10.5 [2.7-21.3] | 0.04 [-0.06-0.09] | 0.00 | pass | FAIL |
| AREPO B1 | off (snap 000) | 7.88 | turbulent | all pixels | +16.2 | 16.2 [5.5-25.3] | 0.05 [-0.03-0.09] | 0.00 | fail | FAIL |
| AREPO B1 | on (snap 051) | 8.04 | turbulent | low-S | +12.3 | 12.3 [2.3-23.2] | -0.03 [-0.14-0.03] | 0.00 | pass | FAIL |
| AREPO B1 | on (snap 051) | 8.04 | turbulent | all pixels | +15.7 | 15.7 [6.0-26.4] | 0.01 [-0.05-0.03] | 0.00 | fail | FAIL |

The p_max = 99.5th-percentile rule is in `arepo_grades_alexis.csv`.
