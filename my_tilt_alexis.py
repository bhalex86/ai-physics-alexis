"""Estimate the magnetic-field tilt from YOUR OWN FITS files, without Claude.

Runs the same code as the cats-tilt MCP server (mcp_server_alexis.py), so every result
carries a verification ID and is written to the signed audit log in your data folder.

    python my_tilt_alexis.py inspect  my_data/density.fits
    python my_tilt_alexis.py cubes    --density d.fits --bx bx.fits --by by.fits --bz bz.fits
    python my_tilt_alexis.py cubes    ... --view tilted --angle 45
    python my_tilt_alexis.py stokes   --i I.fits --q Q.fits --u U.fits
    python my_tilt_alexis.py stokes   --iqu IQU.fits          # one file holding I, Q, U
    python my_tilt_alexis.py athena   --athdf Turb.out2.00050.athdf --view tilted --angle 45
    python my_tilt_alexis.py athena   --athdf Turb.out2.00050.athdf --convert-only

The full result is saved as JSON (default: my_tilt_result.json in the current folder).
See OWN_DATA.md for a step-by-step guide.
"""
import argparse
import json
import os
import sys
from pathlib import Path


def _setup(files, project):
    """Allow the server code to read the user's files, and keep its logs in their folder."""
    folders = sorted({str(Path(f).expanduser().resolve().parent) for f in files})
    os.environ["CATS_ALLOWED_DIRS"] = os.pathsep.join(
        [d for d in os.environ.get("CATS_ALLOWED_DIRS", "").split(os.pathsep) if d] + folders)
    os.environ.setdefault("CATS_PROJECT_DIR", str(Path(project).expanduser().resolve() if project else folders[0]))
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import mcp_server_alexis as server
    return server


def athdf_to_fits(athdf, outdir=None):
    """Write an Athena++ .athdf file's density and cell-centred field (Bcc1-3) as four FITS
    cubes, in FITS axis order (z, y, x). Returns {density, bx, by, bz: path} and metadata."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import numpy as np
    from astropy.io import fits
    from data_pipeline_alexis import read_athdf
    athdf = Path(athdf).expanduser().resolve()
    if not athdf.exists():
        raise SystemExit(f"file not found: {athdf}")
    try:
        rho, B, _vel, meta = read_athdf(athdf)
    except (KeyError, ValueError, OSError) as e:
        raise SystemExit(f"could not read {athdf.name} as an Athena++ .athdf file: {e}")
    if rho is None:
        raise SystemExit(f"{athdf.name} has no density variable 'rho'")
    if B is None:
        raise SystemExit(f"{athdf.name} has no magnetic field (Bcc1, Bcc2, Bcc3): was Athena++ built with -b?")
    outdir = Path(outdir).expanduser().resolve() if outdir else athdf.parent / f"{athdf.stem}_fits"
    outdir.mkdir(parents=True, exist_ok=True)
    paths = {}
    for name, a in (("density", rho), ("bx", B["x"]), ("by", B["y"]), ("bz", B["z"])):
        hdu = fits.PrimaryHDU(np.asarray(a, dtype=np.float32))
        hdu.header["ORIGIN"] = "my_tilt_alexis.py from Athena++ .athdf"
        hdu.header["SRCFILE"] = athdf.name[:68]
        hdu.header["SIMTIME"] = meta.get("time")
        paths[name] = outdir / f"{name}.fits"
        hdu.writeto(paths[name], overwrite=True)
    return {k: str(v) for k, v in paths.items()}, {"athdf": str(athdf), "shape_zyx": list(rho.shape),
                                                    "time": meta.get("time"), "fits_folder": str(outdir)}


def _abs(f):
    return str(Path(f).expanduser().resolve())


def _summary(r):
    if "error" in r and r.get("error"):
        err = r["error"]
        return f"ERROR {err.get('code', '')}: {err.get('message', err)}" if isinstance(err, dict) else f"ERROR: {err}"
    lines = []
    est = r.get("estimate_deg", {})
    if est:
        lines.append(f"Estimated tilt, low-S (recommended): {est.get('low_S')} deg")
        lines.append(f"Estimated tilt, all pixels:          {est.get('all_pixels')} deg")
    unc = r.get("uncertainty", {}).get("low_S", {}).get("rough_combined_deg", r.get("uncertainty_deg_low_S"))
    if unc is not None:
        lines.append(f"Rough uncertainty (low-S):           +/- {unc} deg")
    if r.get("true_tilt_gamma_B_deg") is not None:
        lines.append(f"True tilt of the mean field:         {r['true_tilt_gamma_B_deg']} deg (known for simulations)")
        e = r.get("error_deg", {})
        lines.append(f"Error (estimate - true), low-S:      {e.get('low_S')} deg")
    reg = r.get("field_regime")
    if reg:
        lines.append(f"Field dB/B0 = {reg.get('dB_over_B0')}: reliability = {reg.get('reliability')}")
        if reg.get("note"):
            lines.append(f"  note: {reg['note']}")
    for c in r.get("observation_caveats", []):
        lines.append(f"  caveat: {c}")
    ms = r.get("map_statistics", {})
    if ms:
        lines.append(f"p_max = {ms.get('p_max')}, derived p0 = {ms.get('p0_derived')}, "
                     f"median S = {ms.get('median_S_deg')} deg, pixels = {ms.get('n_pixels')}")
    if r.get("looks_like"):
        lines.append(f"Looks like: {r['looks_like']}")
        for h in r.get("hdus", []):
            lines.append(f"  HDU {h['index']} {h['name']}: shape {h['shape']}, {h['dtype']}")
    if r.get("athdf"):
        m = r["athdf"]
        lines.append(f"Athena++ file: {m['file']['path']} (grid z, y, x = {m['grid_zyx']}, time {m['time']})")
    if r.get("converted_from_athdf"):
        m = r["converted_from_athdf"]
        lines.append(f"Athena++ file: {m['athdf']} (grid z, y, x = {m['shape_zyx']}, time {m['time']})")
        lines.append(f"FITS cubes written to: {m['fits_folder']}")
    if r.get("fits_files"):
        for k, v in r["fits_files"].items():
            lines.append(f"  --{k} {v}")
        return "\n".join(lines)
    lines.append(f"Verification ID: {r.get('verification_id')}")
    return "\n".join(lines)


def main():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--project", help="folder for the audit and tool logs (default: your data folder)")
    common.add_argument("--out", default="my_tilt_result.json", help="where to save the full result")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    pi = sub.add_parser("inspect", parents=[common], help="describe a FITS file: is it a 3-D cube or a 2-D map?")
    pi.add_argument("file")

    pc = sub.add_parser("cubes", parents=[common], help="tilt from simulation cubes: density and Bx, By, Bz (3-D FITS)")
    for k in ("density", "bx", "by", "bz"):
        pc.add_argument(f"--{k}", required=True)
    pc.add_argument("--view", default="z", choices=["x", "y", "z", "tilted"],
                    help="look straight down this box axis, or 'tilted' to tilt the mean field by --angle")
    pc.add_argument("--angle", type=float, default=0.0, help="tilt in degrees for --view tilted (0 to 90)")
    pc.add_argument("--pmax-percentile", type=float, default=100.0,
                    help="100 = brightest pixel (default, pre-registered); e.g. 99.5 ignores the brightest 0.5 %%")

    ps = sub.add_parser("stokes", parents=[common], help="tilt from 2-D Stokes I, Q, U maps (e.g. observations)")
    ps.add_argument("--i"); ps.add_argument("--q"); ps.add_argument("--u")
    ps.add_argument("--iqu", help="one file holding I, Q, U (HDUs 0, 1, 2, or a 3 x ny x nx array)")
    ps.add_argument("--pmax-percentile", type=float, default=100.0)
    pa = sub.add_parser("athena", parents=[common], help="tilt from an Athena++ .athdf file (density and Bcc1-3)")
    pa.add_argument("--athdf", required=True, help="Athena++ HDF5 output (uniform mesh, MHD)")
    pa.add_argument("--convert-only", action="store_true",
                    help="instead of estimating, write the four FITS cubes (density, bx, by, bz)")
    pa.add_argument("--fits-dir", help="with --convert-only: where to write them (default: <file>_fits next to it)")
    pa.add_argument("--view", default="z", choices=["x", "y", "z", "tilted"])
    pa.add_argument("--angle", type=float, default=0.0)
    pa.add_argument("--pmax-percentile", type=float, default=100.0)
    a = ap.parse_args()

    try:
        r = _run(a, ap)
    except Exception as e:                      # the server reports bad input as a ToolError with JSON
        try:
            r = json.loads(str(e))
        except ValueError:
            raise e
    Path(a.out).write_text(json.dumps(r, indent=2, default=str))
    print(_summary(r))
    if r.get("error", {}).get("verification_id"):
        print(f"Verification ID: {r['error']['verification_id']}")
    print(f"Full result saved to {a.out}")
    return 1 if r.get("error") else 0


def _run(a, ap):
    if a.cmd == "athena":
        if not a.convert_only:                  # read the .athdf directly, as the MCP tool does
            server = _setup([a.athdf], a.project)
            return server.estimate_tilt_from_athdf(_abs(a.athdf), line_of_sight=a.view, angle=a.angle,
                                                   pmax_percentile=a.pmax_percentile)
        paths, meta = athdf_to_fits(a.athdf, a.fits_dir)
        if a.convert_only:
            return {"converted_from_athdf": meta, "fits_files": paths,
                    "next": "estimate with: python my_tilt_alexis.py cubes --density ... --bx ... --by ... --bz ..."}
        raise AssertionError("unreachable")
    if a.cmd == "inspect":
        server = _setup([a.file], a.project)
        r = server.inspect_fits(_abs(a.file))
    elif a.cmd == "cubes":
        files = [a.density, a.bx, a.by, a.bz]
        server = _setup(files, a.project)
        r = server.estimate_tilt_from_cubes(*map(_abs, files), line_of_sight=a.view, angle=a.angle,
                                            pmax_percentile=a.pmax_percentile)
    else:
        if a.iqu:
            files = [a.iqu] * 3
        elif a.i and a.q and a.u:
            files = [a.i, a.q, a.u]
        else:
            ap.error("stokes needs --iqu FILE, or all of --i, --q and --u")
        server = _setup(files, a.project)
        r = server.estimate_tilt_from_stokes(*map(_abs, files), pmax_percentile=a.pmax_percentile)
    return r


if __name__ == "__main__":
    sys.exit(main())
