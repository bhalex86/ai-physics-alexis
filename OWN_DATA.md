# Get the magnetic-field tilt from your own data

This guide is for anyone who wants to run this project's method on **their own files** (FITS cubes, Stokes maps or Athena++ `.athdf` output), either from the command line or by asking Claude. You do not need to know the rest of the project.

**What you get back:**
- the estimated tilt of the magnetic field out of the sky plane, in degrees (0° = the field lies flat across the sky, 90° = it points straight at you);
- a rough uncertainty;
- for simulations, the true tilt and the error;
- a reliability warning when the field is too tangled or too ordered for the method;
- a **verification ID** that proves which file and settings produced the number.

The method is Chen et al. (2019, MNRAS 485, 3499). The results in [`README.md`](README.md) show where it works: when the field is fairly ordered (δB/B₀ ≈ 0.1–0.65), and not when it is tangled (δB/B₀ ≥ 2.3).

---

## Step 1. Check that your data are one of the two kinds this code reads

| You have | Files needed | Command |
|---|---|---|
| **A simulation** (you know the field in every cell) | four **3-D** FITS cubes of the same size n × n × n: gas density, and the magnetic field's x, y and z components | `cubes` |
| **An Athena++ MHD run** | one `.athdf` output file (uniform mesh, cubic n × n × n grid, built with magnetic fields, `-b`). Density `rho` and the cell-centred field `Bcc1–3` are read from it | `athena` |
| **An observation or a synthetic map** (only what a telescope sees) | three **2-D** FITS maps of the same size: Stokes I, Q and U. They can be three files, or one file with I, Q, U as HDUs 0, 1, 2 or as a 3 × ny × nx array | `stokes` |

**Rules for the files:**
- **File types:** `.fits`, `.fits.gz`, `.fit`, `.fit.gz` or `.fts`.
- **Cube axis order:** stored as FITS axes (z, y, x), the usual order when numpy writes FITS.
- **Density:** must be positive everywhere.
- **Stokes maps:** need at least 100 usable pixels (finite, with I > 0), and the polarization fraction √(Q² + U²)/I must stay below 1.

**Data in another format?** Convert it to FITS first. For example, for numpy arrays or HDF5:
```python
import h5py, numpy as np
from astropy.io import fits
with h5py.File("my_snapshot.h5") as f:               # change the dataset names to yours
    for name, key in [("density", "rho"), ("bx", "Bx"), ("by", "By"), ("bz", "Bz")]:
        fits.writeto(f"{name}.fits", np.asarray(f[key], dtype="float32"), overwrite=True)
```
For AREPO moving-mesh snapshots, use `grid_arepo_alexis.py`, which grids the Voronoi cells onto a cube.

## Step 2. Set up the code (once)

You need Python 3.13 and git. In a terminal:
```bash
git clone https://github.com/bhalex86/ai-physics-alexis.git
cd ai-physics-alexis
git checkout week13
python3.13 -m venv .venv
source .venv/bin/activate          # on Windows: .venv\Scripts\activate
pip install -r requirements-lock.txt
```
Each time you open a new terminal, go back into the folder and run `source .venv/bin/activate` again.

## Step 3. Put your files in one folder

For example `~/my_tilt_data/`. The code only reads the files you name. It writes two small log files into that folder: `audit_log.jsonl` and `logs/`.

## Step 4. Check what each file holds

```bash
python my_tilt_alexis.py inspect ~/my_tilt_data/density.fits
```
This prints each HDU's shape and data type, and tells you which command to use: `Looks like: 3-D cube …` or `Looks like: 2-D map …`.

## Step 5. Get the tilt

**From simulation cubes:**
```bash
python my_tilt_alexis.py cubes \
  --density ~/my_tilt_data/density.fits \
  --bx ~/my_tilt_data/bx.fits --by ~/my_tilt_data/by.fits --bz ~/my_tilt_data/bz.fits
```
This views the cube straight down its z axis, as it is stored. To choose the viewing direction:

| Option | What it does |
|---|---|
| `--view x`, `--view y`, `--view z` | look straight down that box axis (default `z`) |
| `--view tilted --angle 45` | turn the cloud so that its mean field is tilted 45° toward you (any angle from 0 to 90) |
| `--pmax-percentile 99.5` | how the brightest spot is found. The default, 100, is the single brightest pixel; 99.5 ignores the brightest 0.5 % of pixels, which is safer if a few pixels are unusually bright |
| `--out result.json` | where to save the full result (default `my_tilt_result.json`) |

**From Stokes maps:**
```bash
python my_tilt_alexis.py stokes --i ~/my_tilt_data/I.fits --q ~/my_tilt_data/Q.fits --u ~/my_tilt_data/U.fits
# or, with one file that holds all three:
python my_tilt_alexis.py stokes --iqu ~/my_tilt_data/IQU.fits
```

**From an Athena++ `.athdf` file:**
```bash
python my_tilt_alexis.py athena --athdf ~/my_tilt_data/Turb.out2.00050.athdf --view tilted --angle 45
```
The file is read directly: density `rho` and the field `Bcc1–3`, then the same estimate as `cubes`. The options are the same as for `cubes`. Only a uniform, cubic mesh is supported, not mesh refinement. If you also want the data as FITS cubes, add `--convert-only` (and optionally `--fits-dir FOLDER`).

To try it straight away, the repository includes one Athena++ output (64³):
```bash
python my_tilt_alexis.py athena --athdf data/athena/Turb.out2.00050.athdf --view tilted --angle 45
```
This should give a low-S estimate of 26.0° at a true tilt of 45.0°, with reliability `biased_low`, because this run's field is very ordered (δB/B₀ = 0.21).

**Several viewing angles in one go** (simulations):
```bash
for a in 0 15 30 45 60 75 90; do
  python my_tilt_alexis.py cubes --density d.fits --bx bx.fits --by by.fits --bz bz.fits \
    --view tilted --angle $a --out tilt_$a.json
done
```

## Step 6. Read the result

An example, from a made-up test cube tilted to 45°:
```
Estimated tilt, low-S (recommended): 25.7 deg
Estimated tilt, all pixels:          36.8 deg
Rough uncertainty (low-S):           +/- 15.0 deg
True tilt of the mean field:         44.44 deg (known for simulations)
Error (estimate - true), low-S:      -18.74 deg
Field dB/B0 = 0.259: reliability = biased_low
  note: the field is very ordered ... Treat the estimate as a lower bound on the tilt
p_max = 0.1073, derived p0 = 0.1036, median S = 1.513 deg, pixels = 2304
Verification ID: V-f1e6-001-a449d5562e81
```

| Line | Meaning |
|---|---|
| **low-S** | uses only the half of the pixels whose polarization direction changes least from their 8 neighbours (calmer patches). Chen et al. found it more accurate, so report this one |
| **all pixels** | uses every pixel; the gap between the two is part of the uncertainty |
| **Rough uncertainty** | combines how much the answer moves with the p_max rule and with the pixel choice. It is indicative only |
| **True tilt / Error** | simulations only: the tilt of the box-averaged field, and estimate − true |
| **reliability** | simulations only, from δB/B₀ (field wiggles ÷ steady field): **reliable** for 0.35–1; **unreliable** for ≥ 1, because a tangled field gives about 45–58° whatever the true tilt; **biased_low** for < 0.35, where the estimate is a lower bound |
| **caveat** lines | Stokes maps only: what the code does not model |
| **Verification ID** | proof of the run. Check it with `python verify.py <ID>` (Step 8) |

The full result, including the comparison with Chen et al. (2019), is in the JSON file.

## Step 7 (optional). Share a folder with Claude and ask in plain words

You can give Claude Desktop a folder of simulations, including Athena++ `.athdf` files, and let it find and analyse them through the cats-tilt tools. Claude chooses the tools and settings; the tools do the calculation; every number comes with a verification ID.

1. **Connect the server** to Claude Desktop as in the [README section "Connect the MCP server"](README.md#connect-the-mcp-server-and-the-data-to-claude-desktop).
2. **Share your folder.** Open Claude Desktop's config file:
   - macOS: `open -e "$HOME/Library/Application Support/Claude/claude_desktop_config.json"`
   - Windows: `%APPDATA%\Claude\claude_desktop_config.json`

   In the `cats-tilt` entry, add your folder to `"env"`:
   ```json
   "env": {
     "CATS_PROJECT_DIR": "/Users/you/CATS_fresh",
     "CATS_ALLOWED_DIRS": "/Users/you/my_athena_runs"
   }
   ```
   To share several folders, separate them with `:` (on Windows `;`). The server reads only FITS and `.athdf` files inside the shared folders, and never writes to them. Only the logs go to the project folder.
3. **Restart Claude Desktop completely** (Cmd+Q, then reopen). The tools menu should now list cats-tilt with 15 tools.
4. **Allow the tools.** In Claude Desktop's tool settings for cats-tilt, set **List data files**, **Inspect fits**, **Estimate tilt from athdf**, **Estimate tilt from cubes** and **Estimate tilt from stokes** to **Needs approval**. If you blocked tools for the project's own trials, switch them back afterwards when you repeat those trials.
5. **Ask**, for example:
   > Using only the cats-tilt tools, list my data files. Then, for each Athena++ file in /Users/you/my_athena_runs, estimate the tilt viewed tilted at 30, 45 and 60 degrees. Make a table of the low-S estimate, the true tilt, the error, the reliability and the verification_id.

Claude calls `list_data_files` to find the files, then `estimate_tilt_from_athdf` once for each file and angle. Check its numbers as in Step 8.

## Step 8. Check a result

```bash
export CATS_PROJECT_DIR=~/my_tilt_data        # the folder whose audit_log.jsonl holds the call
python verify.py V-f1e6-001-a449d5562e81 --expect estimate_deg.low_S=25.7
python verify.py --list                      # every call in the latest session, in order
```
`VALID` means the ID is in the signed log. `MATCH` means the number is the one the tool produced. `python verify.py --files <ID>` also re-checks that your files have not changed since.

## Limits

- **Observations:** the code models no noise and no telescope beam. Before using real data, cut pixels by signal-to-noise and de-bias p, or p_max will be wrong. There is no reliability flag for observations, because δB/B₀ is unknown.
- **The method itself** assumes one field direction along each sightline and that all dust grains align equally well. It cannot tell a field pointing toward you from a tangled field.
- **Angle dispersion S depends on pixel size,** so median S from your map is not directly comparable with the simulations here.

## If something goes wrong

| Message | Fix |
|---|---|
| `PATH_NOT_ALLOWED` | with Claude: add the folder to `CATS_ALLOWED_DIRS` (Step 7) and restart Claude Desktop; the command-line script does this for you |
| `FILE_NOT_FOUND` | check the path; `~` works, and relative paths are taken from the folder you are in |
| `INVALID_INPUT … equal n x n x n cubes` | all four cubes must be 3-D, cubic and the same size |
| `INVALID_INPUT … density must be positive` | replace zeros or negatives (for example with a small floor value) |
| `INVALID_INPUT … p >= 1` | the files are probably not I, Q, U, or are in the wrong order |
| `INVALID_INPUT … usable pixels` | fewer than 100 pixels have finite values with I > 0 |
| `angle must be … 0 to 90` | use `--angle` between 0 and 90 |
| `could not read … as an Athena++ .athdf file` | the file is not Athena++ HDF5 output (`.athdf`), or it is damaged |
| `refined mesh (several levels) is not supported` | the run used mesh refinement; output a uniform-mesh file, or regrid it first |
| `has no magnetic field (Bcc1, Bcc2, Bcc3)` | the run is hydrodynamic only; Athena++ must be built with `-b` |

**Please cite** Chen et al. (2019, MNRAS 485, 3499) for the method, and this repository.
