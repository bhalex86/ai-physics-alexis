"""Draw Figure 2 of paper_final_alexis: estimated vs true tilt.

(a) Cho-ENO runs (no self-gravity), (b) AREPO runs at t = 0 (before self-gravity acts),
(c) the same AREPO runs at their later snapshot (after self-gravity acts).
Low-S estimate, p_max = map maximum, true tilts 0-90 deg in 5 deg steps.

Run from anywhere:  python paper/figures/make_tilt_recovery_alexis.py
Reads the committed result files of the repository (two folders above this file).
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]

pts = pd.read_csv(REPO / "results" / "tilt_recovery_points_alexis.csv")
ar = pd.read_csv(REPO / "results" / "arepo" / "arepo_results_alexis.csv")

cho = pts[(pts.pmax_rule == "max") & pts.run_id.str.startswith("cho:")].copy()
cho["name"] = cho.run_id.str.split(":").str[1]
t0 = {"AREPO_B100_snap000": "B100", "AREPO_B30_snap000": "B30", "AREPO_B10_snap000": "B10", "AREPO_B1_snap000": "B1"}
later = {"AREPO_B100_snap156": "B100", "AREPO_B30_snap073": "B30", "AREPO_B10_snap066": "B10", "AREPO_B1_snap051": "B1"}


def arepo(snaps):
    d = ar[ar.run.isin([k + "_pmax100" for k in snaps])].copy()   # _pmax100 = p_max is the map maximum
    d["name"] = d.run.str.replace("_pmax100", "").map(snaps)
    return d


dB0 = {"b1p1": 0.58, "b1p.01": 0.51, "b.1p1": 5.80, "b.1p.01": 4.44, "B100": 0.13, "B30": 0.65, "B10": 2.28, "B1": 7.88}
dBL = {"B100": 0.12, "B30": 0.65, "B10": 2.29, "B1": 8.04}
style = {"b1p.01": ("#1f5fa8", "o", "-"), "b1p1": ("#4c9be0", "s", "-"), "b.1p.01": ("#c2580a", "^", "--"),
         "b.1p1": ("#e08f3a", "v", "--"), "B100": ("#6a1f7a", "D", "-"), "B30": ("#0f8a7e", "o", "-"),
         "B10": ("#a8322d", "^", "--"), "B1": ("#d9a400", "v", "--")}
panels = [(cho, ["b1p.01", "b1p1", "b.1p.01", "b.1p1"], "(a) Cho-ENO (no gravity)", dB0),
          (arepo(t0), ["B100", "B30", "B10", "B1"], "(b) AREPO, $t=0$ (before gravity)", dB0),
          (arepo(later), ["B100", "B30", "B10", "B1"], "(c) AREPO, after gravity acts", dBL)]

plt.rcParams.update({"font.size": 9, "axes.labelsize": 9, "xtick.labelsize": 7, "ytick.labelsize": 7,
                     "legend.frameon": False, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlelocation": "left", "savefig.dpi": 400, "savefig.bbox": "tight"})
fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.9), sharey=True)
fig.subplots_adjust(wspace=0.08)
for i, (ax, (data, order, title, dd)) in enumerate(zip(axes, panels)):
    ax.fill_between([30, 60], [15, 45], [45, 75], color="0.88", lw=0, zorder=0)   # +-15 deg over 30-60 deg
    ax.plot([0, 90], [0, 90], ls=":", color="0.3", lw=1, zorder=1)
    handles = []
    for r in order:
        g = data[data.name == r].sort_values("gamma_B_true")
        c, m, ls = style[r]
        h, = ax.plot(g.gamma_B_true, g.gamma_obs_lowS, color=c, marker=m, ms=2.5, lw=1.2, ls=ls, zorder=3,
                     label=f"{r} ({dd[r]:.2f})")
        handles.append(h)
    ax.legend(handles=handles, loc="lower right" if i == 0 else "upper left", fontsize=7, handlelength=1.8,
              title="run (δB/B₀)", title_fontsize=7)
    ax.set_title(title, fontsize=8)
    ax.set_xlabel("true tilt (deg)")
    ax.set_xlim(-3, 93); ax.set_ylim(-3, 93)
    ax.set_xticks([0, 30, 60, 90]); ax.set_yticks([0, 30, 60, 90])
axes[0].set_ylabel("estimated tilt, low-S (deg)")
runs_legend = axes[0].get_legend()
axes[0].legend(handles=[Patch(color="0.88", label="pass region"),
                        Line2D([], [], ls=":", color="0.3", label="perfect estimate")], loc="upper left", fontsize=7)
axes[0].add_artist(runs_legend)
out = HERE / "tilt_recovery_alexis.png"
fig.savefig(out)
print("wrote", out)
