## Pre-registered analysis (proposal, 15 Oct 2026)

Seven viewing angles (0-90 deg in 15 deg steps), the primary snapshot of each run, p_max = map maximum. Pre-registered success: median error < 15 deg over true tilts 30-60 deg. PASS (added in Week 7) also requires slope > 0.5. 95 % intervals and P(pass) from 2000 bootstrap resamples of the maps.

| run | snapshots | tilt step | dB/B0 | regime | estimator | median error (deg) | median abs error (deg) [95 %] | slope [95 %] | P(pass) | pre-registered test (median error < 15) | grade |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Athena++ (own run) | Turb.out2.00050 | 15 | 0.21 | very ordered (biased low) | low-S | -19.0 | 19.0 [11.5-23.1] | 0.61 [0.50-0.73] | 0.12 | fail | FAIL |
| Athena++ (own run) | Turb.out2.00050 | 15 | 0.21 | very ordered (biased low) | all pixels | -17.4 | 17.4 [4.8-22.4] | 0.41 [0.16-0.67] | 0.00 | fail | FAIL |
| CATS b.1p.01 | t750 | 15 | 4.44 | turbulent | low-S | +9.2 | 9.2 [7.0-21.9] | 0.04 [-0.08-0.15] | 0.00 | pass | FAIL |
| CATS b.1p.01 | t750 | 15 | 4.44 | turbulent | all pixels | +11.7 | 11.7 [1.7-27.6] | 0.02 [-0.06-0.11] | 0.00 | pass | FAIL |
| CATS b.1p1 | t900 | 15 | 5.80 | turbulent | low-S | +5.8 | 7.1 [5.8-21.7] | 0.04 [-0.06-0.14] | 0.00 | pass | FAIL |
| CATS b.1p1 | t900 | 15 | 5.80 | turbulent | all pixels | +12.1 | 12.1 [3.2-25.9] | 0.03 [-0.02-0.08] | 0.00 | pass | FAIL |
| CATS b1p.01 | t900 | 15 | 0.51 | moderate | low-S | -2.0 | 2.0 [0.9-6.7] | 0.75 [0.69-0.81] | 1.00 | pass | PASS |
| CATS b1p.01 | t900 | 15 | 0.51 | moderate | all pixels | -1.4 | 1.4 [1.2-2.1] | 0.89 [0.83-0.95] | 1.00 | pass | PASS |
| CATS b1p1 | t900 | 15 | 0.58 | moderate | low-S | -1.6 | 1.6 [0.7-4.6] | 0.82 [0.80-0.85] | 1.00 | pass | PASS |
| CATS b1p1 | t900 | 15 | 0.58 | moderate | all pixels | +2.8 | 3.0 [2.8-7.0] | 0.81 [0.33-1.28] | 0.75 | pass | PASS |

## Extension (HW10 review, not pre-registered)

Every stored tilt (5 deg steps after the HW10 rebuild) and every snapshot of each run, pooled. Snapshot spread (CSV) = range of the per-snapshot median signed error. Identical to the table above until the cache is rebuilt with the HW10 method.

| run | snapshots | tilt step | dB/B0 | regime | estimator | median error (deg) | median abs error (deg) [95 %] | slope [95 %] | P(pass) | pre-registered test (median error < 15) | grade |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Athena++ (own run) | Turb.out2.00050 | 5 | 0.21 | very ordered (biased low) | low-S | -18.7 | 18.7 [13.5-19.8] | 0.64 [0.56-0.73] | 0.10 | fail | FAIL |
| Athena++ (own run) | Turb.out2.00050 | 5 | 0.21 | very ordered (biased low) | all pixels | -17.4 | 17.4 [12.8-19.5] | 0.52 [0.29-0.72] | 0.02 | fail | FAIL |
| CATS b.1p.01 | t750 | 5 | 4.44 | turbulent | low-S | +9.2 | 9.2 [0.9-16.9] | 0.04 [-0.11-0.15] | 0.00 | pass | FAIL |
| CATS b.1p.01 | t750 | 5 | 4.44 | turbulent | all pixels | +11.7 | 11.7 [2.8-24.1] | -0.01 [-0.10-0.04] | 0.00 | pass | FAIL |
| CATS b.1p1 | t900 | 5 | 5.80 | turbulent | low-S | +5.8 | 7.1 [4.3-17.8] | -0.04 [-0.21-0.05] | 0.00 | pass | FAIL |
| CATS b.1p1 | t900 | 5 | 5.80 | turbulent | all pixels | +12.1 | 12.1 [3.2-24.6] | -0.05 [-0.21-0.03] | 0.00 | pass | FAIL |
| CATS b1p.01 | t900 | 5 | 0.51 | moderate | low-S | -2.0 | 2.0 [0.5-6.7] | 0.70 [0.59-0.76] | 1.00 | pass | PASS |
| CATS b1p.01 | t900 | 5 | 0.51 | moderate | all pixels | +0.0 | 1.2 [0.1-2.1] | 0.89 [0.83-0.95] | 1.00 | pass | PASS |
| CATS b1p1 | t900 | 5 | 0.58 | moderate | low-S | -1.1 | 1.6 [0.8-4.5] | 0.78 [0.57-0.91] | 1.00 | pass | PASS |
| CATS b1p1 | t900 | 5 | 0.58 | moderate | all pixels | +2.8 | 3.1 [2.8-4.7] | 0.81 [0.44-1.22] | 0.96 | pass | PASS |
