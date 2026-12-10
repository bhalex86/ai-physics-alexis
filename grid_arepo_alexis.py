"""
grid_arepo_alexis.py  --  put a raw CATS AREPO snapshot (snap_XXX.hdf5) on a regular grid.

The raw AREPO snapshots in the CATS archive (arepo/mhd256GB*M10/snap_XXX.hdf5) store the
moving Voronoi mesh: one row per cell, with the cell's generating point (Coordinates),
Density and MagneticField.  The value at any point of the box is the value of the cell
that contains it, and in a Voronoi mesh that is the cell whose generating point is
nearest (periodic box).  This script samples that field exactly:

  1. builds a periodic k-d tree of the generating points;
  2. samples the field at sub^3 points inside every cell of an n^3 grid (default n = 256,
     sub = 2, i.e. a 512^3 sampling block-averaged by 2, as prepare_arepo.py did with the
     CATS 512^3 uniform files);
  3. writes dens.fits, magx.fits, magy.fits, magz.fits (float32) in --out, with the
     convention of firstmap_b.py (array axis 2 = x, axis 1 = y, axis 0 = z), and
     grid_info_alexis.json (input SHA-256, snapshot time, checks).

Checks printed and stored:
  - mass: the grid's mean density vs total mass / box volume;
  - div B: the component labels give the smallest mean |div B| of all 6 pairings
    (the labels are known here; this confirms the axis convention);
  - optional --compare-with DIR: correlation with an older grid of the same snapshot
    (e.g. the one prepare_arepo.py made from the CATS 512^3 uniform files).

Why this exists: the CATS uniform 512^3 files exist only for the gravity-on snapshot of
each run.  The gravity-off snapshot (snap_000) exists only as a raw snapshot.  Gridding
both snapshots with this one script makes the gravity off/on comparison like for like.

Usage:
    python grid_arepo_alexis.py --snap ~/CATS_fresh/arepo/mhd256GB100M10/snap_000.hdf5 \
        --out ~/CATS_fresh/arepo/mhd256GB100M10/grid256_snap000
    python grid_arepo_alexis.py --selftest
"""

import argparse
import hashlib
import json
import os
import time

import numpy as np

AXIS_LABEL = {0: "z", 1: "y", 2: "x"}          # same convention as firstmap_b.py


def sha256_file(path, chunk=1 << 24):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def periodic_tree(coords, box):
    from scipy.spatial import cKDTree
    pts = np.mod(np.asarray(coords, dtype=np.float64), box)
    pts[pts >= box] = 0.0                       # np.mod can round up to exactly `box`
    return cKDTree(pts, boxsize=box)


def sample_grid(tree, values, box, n, sub=2, planes_per_block=8, workers=-1, verbose=True):
    """Volume-average of each column of `values` over the cells of an n^3 grid.

    values: (ncells, k) array.  Returns k arrays of shape (n, n, n), indexed [z, y, x].
    Each grid cell is sampled at sub^3 evenly spaced points; each point takes the value
    of the Voronoi cell whose generating point is nearest.
    """
    m = n * sub
    h = box / m
    centres = (np.arange(m) + 0.5) * h
    k = values.shape[1]
    out = np.empty((k, n, n, n), dtype=np.float64)
    yy, xx = np.meshgrid(centres, centres, indexing="ij")
    t0 = time.time()
    for iz0 in range(0, n, planes_per_block):
        iz1 = min(n, iz0 + planes_per_block)
        zf = centres[iz0 * sub: iz1 * sub]                     # fine z planes
        nz = len(zf)
        pts = np.empty((nz, m, m, 3))
        pts[..., 0] = xx[None]
        pts[..., 1] = yy[None]
        pts[..., 2] = zf[:, None, None]
        _, idx = tree.query(pts.reshape(-1, 3), workers=workers)
        v = values[idx].reshape(nz, m, m, k)
        v = v.reshape(nz // sub, sub, n, sub, n, sub, k).mean(axis=(1, 3, 5))
        out[:, iz0:iz1] = np.moveaxis(v, -1, 0)
        if verbose and (iz1 == n or iz0 % (planes_per_block * 8) == 0):
            print(f"   z planes {iz1:4d}/{n}  ({time.time() - t0:.0f} s)", flush=True)
    return list(out)


def divb_check(B):
    """mean |div B| for the given labels vs every other pairing (uses prepare_arepo)."""
    from prepare_arepo import match_components
    comps = [B["x"], B["y"], B["z"]]
    perm, best, second, scores = match_components(comps)
    expected = (2, 1, 0)                        # x -> array axis 2, y -> 1, z -> 0
    return {"chosen_pairing": list(perm), "expected_pairing": list(expected),
            "labels_confirmed": tuple(perm) == expected,
            "best_over_next": float(second / best) if best > 0 else 1e12,
            "scores": [[float(s), list(p)] for s, p in scores]}


def compare_with(old_dir, rho, B):
    from astropy.io import fits
    res = {}
    for name, new in [("dens", rho), ("magx", B["x"]), ("magy", B["y"]), ("magz", B["z"])]:
        old = fits.getdata(os.path.join(old_dir, f"{name}.fits")).astype(np.float64)
        if old.shape != new.shape:
            res[name] = {"error": f"shape {old.shape} vs {new.shape}"}
            continue
        res[name] = {"corr": float(np.corrcoef(old.ravel(), new.ravel())[0, 1]),
                     "mean_old": float(old.mean()), "mean_new": float(new.mean()),
                     "std_old": float(old.std()), "std_new": float(new.std())}
    return res


def grid_snapshot(snap, out_dir, n=256, sub=2, compare_dir=None, verbose=True):
    import h5py
    from astropy.io import fits

    t0 = time.time()
    if verbose:
        print(f"input: {snap}")
    sha = sha256_file(snap)
    with h5py.File(snap, "r") as f:
        hdr = dict(f["Header"].attrs)
        box = float(hdr["BoxSize"])
        snap_time = float(hdr["Time"])
        g = f["PartType0"]
        coords = g["Coordinates"][...]
        rho_c = g["Density"][...].astype(np.float64)
        B_c = g["MagneticField"][...].astype(np.float64)
        mass_total = float(np.sum(g["Masses"][...], dtype=np.float64))
    ncells = len(rho_c)
    if verbose:
        print(f"   {ncells} cells, box {box}, time {snap_time:.6g}  ({time.time() - t0:.0f} s)")
        print(f"   sha256 {sha}")

    tree = periodic_tree(coords, box)
    del coords
    if verbose:
        print(f"   k-d tree built ({time.time() - t0:.0f} s); sampling {n}^3 x {sub}^3 points")
    values = np.column_stack([rho_c, B_c])
    del rho_c, B_c
    rho, bx, by, bz = sample_grid(tree, values, box, n, sub, verbose=verbose)
    del tree, values
    B = {"x": bx, "y": by, "z": bz}

    mean_from_mass = mass_total / box**3
    checks = {
        "mass": {"grid_mean_density": float(rho.mean()), "total_mass_over_volume": mean_from_mass,
                 "relative_difference": float(rho.mean() / mean_from_mass - 1.0)},
        "divB": divb_check(B),
    }
    if compare_dir:
        checks["compare_with"] = {"dir": str(compare_dir), **compare_with(compare_dir, rho, B)}

    os.makedirs(out_dir, exist_ok=True)
    for name, arr in [("dens", rho), ("magx", bx), ("magy", by), ("magz", bz)]:
        hdu = fits.PrimaryHDU(arr.astype(np.float32))
        hdu.header["SRCFILE"] = os.path.basename(snap)
        hdu.header["SRCSHA"] = sha[:64]
        hdu.header["SNAPTIME"] = snap_time
        hdu.header["NCELLS"] = ncells
        hdu.header["HISTORY"] = (f"grid_arepo_alexis.py: nearest Voronoi cell, "
                                 f"{sub}^3 samples per cell, n={n}")
        hdu.writeto(os.path.join(out_dir, f"{name}.fits"), overwrite=True)

    mean = {k: float(B[k].mean()) for k in "xyz"}
    rms = {k: float(B[k].std()) for k in "xyz"}
    b0 = float(np.sqrt(sum(v * v for v in mean.values())))
    db = float(np.sqrt(sum(v * v for v in rms.values())))
    info = {"script": "grid_arepo_alexis.py", "source_file": os.path.abspath(snap),
            "source_sha256": sha, "snapshot_time": snap_time,
            "gravity": "off (t = 0)" if snap_time == 0 else "on (t > 0)",
            "n_cells": ncells, "grid_n": n, "samples_per_axis": sub, "box_size": box,
            "mean_field": mean, "rms_field": rms, "dB_over_B0": db / b0 if b0 else None,
            "density_sigma_over_mean": float(rho.std() / rho.mean()),
            "checks": checks, "seconds": round(time.time() - t0, 1)}
    with open(os.path.join(out_dir, "grid_info_alexis.json"), "w") as f:
        json.dump(info, f, indent=1)

    if verbose:
        m = checks["mass"]
        d = checks["divB"]
        print(f"\nmass check: grid mean density {m['grid_mean_density']:.6g} vs "
              f"M/V {m['total_mass_over_volume']:.6g} ({100 * m['relative_difference']:+.2f} %)")
        print(f"div B check: labels {'CONFIRMED' if d['labels_confirmed'] else 'NOT confirmed'} "
              f"(best pairing {d['best_over_next']:.1f}x smaller than the next)")
        print("mean field:  " + "  ".join(f"<B{k}> = {mean[k]:+.4g}" for k in "xyz"))
        print(f"dB/B0 = {info['dB_over_B0']:.3g}   density sigma/mean = "
              f"{info['density_sigma_over_mean']:.3g}   gravity {info['gravity']}")
        if compare_dir:
            print(f"compared with {compare_dir}:")
            for name in ("dens", "magx", "magy", "magz"):
                c = checks["compare_with"][name]
                if "error" in c:
                    print(f"   {name}: {c['error']}")
                else:
                    print(f"   {name}: correlation {c['corr']:.4f}  mean {c['mean_old']:+.4g} -> "
                          f"{c['mean_new']:+.4g}  std {c['std_old']:.4g} -> {c['std_new']:.4g}")
        print(f"\nwrote dens/magx/magy/magz.fits and grid_info_alexis.json to {out_dir} "
              f"({info['seconds']:.0f} s)")
    return info


# ---------------------------------------------------------------- self-test
def selftest():
    rng = np.random.default_rng(1)
    box = 1.0

    # 1. generators exactly at the centres of a 16^3 grid: sampling returns the values.
    n = 16
    c = (np.arange(n) + 0.5) / n
    z, y, x = np.meshgrid(c, c, c, indexing="ij")
    coords = np.column_stack([x.ravel(), y.ravel(), z.ravel()])
    vals = rng.normal(size=(n**3, 2))
    tree = periodic_tree(coords, box)
    for sub in (1, 2, 3):
        a, b = sample_grid(tree, vals, box, n, sub, verbose=False)
        assert np.allclose(a.ravel(), vals[:, 0]) and np.allclose(b.ravel(), vals[:, 1]), sub
    print("ok  generators on the grid centres are returned exactly (sub = 1, 2, 3)")

    # 2. random generators: every sample equals the brute-force periodic nearest cell.
    pts = rng.random((500, 3))
    vals = rng.normal(size=(500, 1))
    tree = periodic_tree(pts, box)
    n = 8
    (g,) = sample_grid(tree, vals, box, n, 1, verbose=False)
    cc = (np.arange(n) + 0.5) / n
    for iz, iy, ix in rng.integers(0, n, size=(60, 3)):
        p = np.array([cc[ix], cc[iy], cc[iz]])
        d = np.abs(pts - p)
        d = np.minimum(d, box - d)
        j = np.argmin((d**2).sum(1))
        assert np.isclose(g[iz, iy, ix], vals[j, 0])
    print("ok  random generators: each sample is the nearest cell, periodic distance")

    # 3. coordinates outside [0, box) are wrapped.
    tree = periodic_tree(np.array([[1.0, 0.5, 0.5], [-0.25, 0.5, 0.5]]), box)
    assert tree.query([0.75, 0.5, 0.5])[1] == 1 and tree.query([0.05, 0.5, 0.5])[1] == 0
    print("ok  coordinates outside the box are wrapped")

    # 4. axis convention: a field that varies only with x lands along array axis 2,
    #    and a divergence-free field has its labels confirmed by the div B check.
    n = 32
    c = (np.arange(n) + 0.5) / n
    z, y, x = np.meshgrid(c, c, c, indexing="ij")
    coords = np.column_stack([x.ravel(), y.ravel(), z.ravel()])
    k = 2 * np.pi
    bx = 1.0 + 0.3 * np.sin(k * y.ravel()) + 0.2 * np.cos(k * z.ravel())
    by = 0.3 * np.sin(k * z.ravel()) + 0.25 * np.cos(k * x.ravel())
    bz = 0.3 * np.sin(k * x.ravel()) + 0.2 * np.cos(k * y.ravel())
    tree = periodic_tree(coords, box)
    gx, gy, gz = sample_grid(tree, np.column_stack([bx, by, bz]), box, n, 1, verbose=False)
    assert gy.std(axis=2).mean() > 0.1                  # by varies along x = array axis 2
    assert np.allclose(np.ptp(gz, axis=0), 0.0)         # bz does not vary along z = axis 0
    assert np.allclose(np.ptp(gx, axis=2), 0.0)         # bx does not vary along x = axis 2
    d = divb_check({"x": gx, "y": gy, "z": gz})
    assert d["labels_confirmed"], d
    print(f"ok  axis convention [z, y, x]; div B confirms the labels "
          f"({d['best_over_next']:.0f}x margin)")
    print("selftest passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--snap", help="raw AREPO snapshot, snap_XXX.hdf5")
    ap.add_argument("--out", help="output folder for dens/magx/magy/magz.fits")
    ap.add_argument("--n", type=int, default=256)
    ap.add_argument("--sub", type=int, default=2, help="samples per axis inside each grid cell")
    ap.add_argument("--compare-with", help="folder of an older grid of the same snapshot")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return
    if not (a.snap and a.out):
        ap.error("--snap and --out are required (or --selftest)")
    grid_snapshot(os.path.expanduser(a.snap), os.path.expanduser(a.out), a.n, a.sub,
                  a.compare_with and os.path.expanduser(a.compare_with))


if __name__ == "__main__":
    main()
