import sys, pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
src, out = sys.argv[1], sys.argv[2]
d = pd.read_csv(src)
plt.rcParams.update({"font.size":9,"axes.labelsize":9,"axes.titlesize":9,"legend.fontsize":8,
  "xtick.labelsize":7,"ytick.labelsize":7,"axes.spines.top":False,"axes.spines.right":False,
  "xtick.direction":"out","ytick.direction":"out","savefig.dpi":400,"savefig.bbox":"tight",
  "axes.titlelocation":"left","legend.frameon":False})
runs = [("S1_64","S1","#1f5fa8","ordered: tracks the tilt\n7 of 7 pass, slope 0.63"),
        ("S2_64","S2","#c26a00","in between: compressed\n3 of 4 pass, slope 0.36"),
        ("S4_64","S4","#7a1f5c","turbulent: flat\n0 of 4 pass, slope 0.02")]
fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.7), sharey=True)
fig.subplots_adjust(wspace=0.14)
t = np.arange(0, 91, 5)
for ax, (key, name, col, title) in zip(axes, runs):
    r = d[d.run == key]
    ax.fill_between(t, t-15, t+15, color="0.88", lw=0, zorder=0, label="±15° of true tilt")
    ax.plot([0, 90], [0, 90], ls="--", color="0.35", lw=0.9, zorder=1, label="perfect estimate")
    for _, s in r.groupby("snapshot"):
        s = s.sort_values("true_tilt_deg")
        ax.plot(s.true_tilt_deg, s.estimate_lowS_deg, color=col, lw=0.6, alpha=0.35, zorder=2)
    m = r.groupby("true_tilt_deg").estimate_lowS_deg.mean()
    ax.plot(m.index, m.values, color=col, lw=1.8, marker="o", ms=3, zorder=3, label="mean over snapshots")
    nsnap = r.snapshot.nunique(); lo, hi = r.dB_over_B0.min(), r.dB_over_B0.max()
    ax.set_title(f"{name}, {title}", fontsize=8)
    ax.text(0.97, 0.04, f"δB/B₀ = {lo:.2f}–{hi:.2f}\n{nsnap} snapshots × 19 tilts", transform=ax.transAxes,
            ha="right", va="bottom", fontsize=7, color="#4a4a4a")
    ax.set_xlim(-3, 93); ax.set_ylim(-3, 93)
    ax.set_xticks([0, 30, 60, 90]); ax.set_yticks([0, 30, 60, 90])
    ax.set_xlabel("true tilt (deg)")
axes[0].set_ylabel("estimated tilt, low-S (deg)")
h, l = axes[0].get_legend_handles_labels()
axes[0].legend(h[::-1], l[::-1], loc="upper left", fontsize=7, handlelength=1.6)
fig.savefig(out)
# checks
for ax, (key, *_ ) in zip(axes, runs):
    r = d[d.run == key]; assert r.estimate_lowS_deg.between(-3, 93).all()
print(d.groupby("run").agg(snaps=("snapshot","nunique"), rows=("snapshot","size")))
