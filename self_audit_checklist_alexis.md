# Self-audit: reproducibility checklist

PHYS 7440, Bianca Alexis. The Week 12 five-item checklist, run on my own repository.

- **Audited:** tag `v1.0-final` (commit `d7c192d`, the tip of `week13`), fresh clone.
- **Machine:** Linux, Python 3.13.18.
- **Commands:** `git clone -b week13`, `make venv`, `make reproduce`, `make test`, a rebuild of the paper with `pdflatex`, plus the history searches below.

| # | Item | Rating |
|---|---|---|
| 1 | Clone-and-reproduce test | PARTIAL |
| 2 | Figure provenance | PASS |
| 3 | Data provenance | PASS |
| 4 | Secret hygiene | PASS |
| 5 | Output stability | PASS |

---

## 1. Clone-and-reproduce test: PARTIAL

**Evidence.**
- On `week13`, `make venv` and then `make reproduce` (52 s) finished with exit code 0.
- The key-result tables (`tilt_recovery_grades_alexis.csv`, `.md`, `tilt_recovery_points_alexis.csv`) were byte-identical to the committed files.
- The key figure differed in 54 pixels (0.005 %, anti-aliasing), inside the stated 0.1 % tolerance.
- `make test`: 147 passed, 1 skipped, as the paper states.
- The paper compiles from source (`pdflatex`, twice) with no errors, undefined references or overfull boxes, to 6 pages, and its text matches the committed PDF.

**Why not PASS.** A plain `git clone` checks out the default branch, `main`, which is still at `78d8b7f` and holds neither the paper nor `claim_trace_alexis.md`. The reproduction works only after `git checkout v1.0-final` (or `week13`).

**Remediation.** Merge `week13` into `main` and push, so that a plain clone gets the final version. Then repeat this test from a plain clone with no checkout.

## 2. Figure provenance: PASS

**Evidence.**
- `make reproduce` now runs `make paper-figures`, which redraws the paper's Figure 2 (`paper/figures/make_tilt_recovery_alexis.py`) and Figure 3 (`paper/figures/make_athena64_sweep_alexis.py`, with its input CSV and output path given in the Makefile).
- It also regenerates `results/tilt_recovery_alexis.png`, `results/arepo/arepo_gravity_alexis.png` and the two diagnostic figures (`make_figures_alexis.py`).
- `make architecture` redraws the architecture diagram from its `.dot` file.
- The README names the script and command for each figure.

**Note.** On Linux, the redrawn Figure 2 is a few pixels larger than the committed one made on macOS (2476 × 1190 against 2472 × 1187), because the tight bounding box depends on font rendering. `make check-reproducible` compares only the key-result figure, not this one.

## 3. Data provenance: PASS

**Evidence.**
- `download_data_alexis.sh` downloads every raw file and records its URL, time and SHA-256 in `download_manifest_alexis.tsv`.
- `make check-full-rebuild` rebuilt the cache from those files twice, with identical results and the same SHA-256 as the earlier cache (`results/full_rebuild_check_alexis.txt`).
- `provenance_alexis.json` (pipeline) and `provenance_manual_alexis.json` (AREPO snapshots, `stageAB_results.csv`) cover the remaining inputs.
- The Athena++ 64³ runs record each run's provenance, validation report and snapshot SHA-256 in `data/athena/cubes_64_tilt_sweep/`.

**Note.** The course checklist names `provenance.json`. Mine is `provenance_alexis.json`, following the Week 9 naming. The README should say so in one line.

## 4. Secret hygiene: PASS

**Evidence.**
- `.env` and the signing key (`.cats_mcp_key`) are git-ignored.
- `.env.example` lists `ANTHROPIC_API_KEY` and `GITHUB_TOKEN`, empty, with what needs each and where to get one.
- A search of the full history (`git log --all -p`) for Anthropic, GitHub and AWS key patterns finds only the deliberately fake keys in the logging test (`sk-ant-api03-THIS-IS-A-FAKE-KEY…`, `ghp_abcdefghij…`), which check that the logger redacts them.
- No key was given to an AI tool (`AI_USE.md`).

## 5. Output stability: PASS

**Evidence.**
- `make check-reproducible` (part of `make reproduce`) ran the key result twice on this machine. All four outputs were byte-identical between runs, and identical to the committed files (the figure to 0.005 % of pixels).
- Every main script calls `seed_everything(42)`, and the Makefile sets `PYTHONHASHSEED=0` (`REPRODUCIBILITY.md`).

**Note.** `make reproduce` rewrites the tracked `results/key_result_run_alexis.jsonl`, `results/tilt_recovery_alexis.png` and `paper/figures/tilt_recovery_alexis.png`, so `git status` shows them as modified afterwards. The README mentions the first two; it should add the third.
