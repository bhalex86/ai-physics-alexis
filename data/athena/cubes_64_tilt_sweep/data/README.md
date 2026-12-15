# Simulation data

The `.athdf` cubes are not stored in git (about 8 MB per snapshot; GitHub
rejects files over 100 MB and discourages repos over about 1 GB).

Put them in one of:
- Git LFS (`git lfs track "*.athdf"`; remove `*.athdf` from `.gitignore`), or
- a data host such as Zenodo or Figshare, then add the link here.

Data location: _(add link or path here)_

`snapshot_sha256.txt` lists SHA-256 checksums of the 51 snapshots used in the
tilt sweep (S1 16-40, S2 8-20, S4 8-20), so downloaded copies can be checked
with `sha256sum -c snapshot_sha256.txt`.
