"""Grade the cats-tilt sweep from merged_0_90.csv.

Per snapshot: median |error| over the 19 true tilts (0,5,...,90 deg) and the
least-squares slope of estimate vs true tilt. PASS = median |error| < 15 deg.
Slope is reported separately (slope > 0.5 shown as a caveat, not graded).
Uses the low-S estimate. Usage: python3 grade_0_90.py [path/to/merged_0_90.csv]
"""
import csv, sys, statistics as st
path = sys.argv[1] if len(sys.argv) > 1 else "tilt_sweep/merged_0_90.csv"

def slope(x, y):
    mx, my = st.fmean(x), st.fmean(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x)

snaps = {}
for r in csv.DictReader(open(path)):
    snaps.setdefault((r["run"], int(r["snapshot"])), []).append(
        (float(r["true_tilt_deg"]), float(r["estimate_lowS_deg"]), float(r["rough_uncertainty_lowS_deg"])))

runs = {}
for (run, snap), v in sorted(snaps.items()):
    v.sort()
    t = [a for a, _, _ in v]; e = [b for _, b, _ in v]
    med = st.median(abs(b - a) for a, b in zip(t, e)); sl = slope(t, e)
    runs.setdefault(run, []).append((snap, med, sl, v))
    print(f"{run} snap {snap:2d}: n={len(v)} median|err|={med:5.1f} slope={sl:5.2f} "
          f"{'PASS' if med < 15 else 'fail'}{'' if sl > 0.5 else ' (slope<=0.5)'}")
print()
for run, L in runs.items():
    allv = [x for *_, v in L for x in v]
    t = [a for a, _, _ in allv]; e = [b for _, b, _ in allv]
    print(f"{run}: pass {sum(m < 15 for _, m, _, _ in L)}/{len(L)} (error only), "
          f"{sum(m < 15 and s > 0.5 for _, m, s, _ in L)}/{len(L)} (slope also > 0.5); "
          f"pooled slope {slope(t, e):.2f}, pooled median|err| {st.median(abs(b - a) for a, b in zip(t, e)):.1f}; "
          f"within tool +/-: {100 * sum(abs(b - a) <= u for a, b, u in allv) / len(allv):.0f}%, "
          f"within 15 deg: {100 * sum(abs(b - a) <= 15 for a, b, u in allv) / len(allv):.0f}%")
