# Testing a dust-polarization estimator of magnetic-field tilt in public MHD simulations

**PHYS 7440 project, Bianca Alexis.** Chen et al. (2019, MNRAS 485, 3499) proposed estimating how far a cloud's magnetic field is tilted out of the plane of the sky from how weakly its dust emission is polarized. This project tests that method on public MHD simulations (CATS: Cho-ENO and AREPO runs), where the true tilt is known. A read-only MCP server, **cats-tilt**, does the physics, so that Claude can answer questions about it without inventing numbers. Every answer carries a verification ID that can be checked independently.

**Your own data:** to get tilts from your own simulation cubes, Athena++ `.athdf` files or Stokes maps, follow [`OWN_DATA.md`](OWN_DATA.md) (one command, `python my_tilt_alexis.py`, or ask Claude).

**Results in one line each.** *Physics:* the estimator recovers the tilt best when the field is moderately ordered (δB/B₀ ≈ 0.3–0.65 in our runs; median |error| 1.6–7.1° for the archive runs), reads about 15° low and passes only just when it is very ordered (AREPO B100, δB/B₀ ≈ 0.13), and fails when it is turbulent (δB/B₀ ≳ 2). In AREPO, no grade changes between the snapshot at the moment self-gravity is switched on and a later one, but the two also differ in time, so the effect of gravity is not isolated. *Claude:* in 60 Claude Desktop trials it invented no numbers and reported every planted failure. It matched the AI-free answer key in 91.7 % of trials against the pre-registered key, and 96.7 % after one documented question-design correction ([Part 2](#part-2-does-claude-report-the-physics-faithfully-claude-desktop-trials)).

Final version: tag `v1.0-final` (branch `week13`; `week10observability` is the version reviewed in Weeks 11–12). The paper is [`paper/paper_final_alexis.pdf`](paper/paper_final_alexis.pdf); every number in it is traced to its source in [`claim_trace_alexis.md`](claim_trace_alexis.md). The proposal (15 Oct 2026) is the reference for what "success" means.

---

## Key result

**The estimator works when the field is ordered and fails when it is turbulent.** Pre-registered analysis, rebuilt from the raw CATS files with pipeline 1.1 on 10 Dec 2026 (see *Confirmed from the raw files* below): seven viewing angles, one snapshot per run, p_max = map maximum, graded over true tilts of 30–60°.

| Run | δB/B₀ | Median error (low-S) | Slope | Grade |
|---|---|---|---|---|
| CATS b1p1, b1p.01 | 0.51–0.58 | −1.6° and −2.0° | 0.75–0.82 | **PASS** |
| CATS b.1p1, b.1p.01 (turbulent) | 4.4–5.8 | +5.8° and +9.2° | ≈ 0.04 | **FAIL**: the estimate stays near 52° whatever the true tilt |

- **Turbulent fields** fail because depolarization along the line of sight, not the tilt, sets the polarization fraction. They would pass the pre-registered median-error test alone; the slope test (added in Week 7) catches them.
- **Very ordered fields** read low. No sightline lies near the plane of the sky, so p_max underestimates p₀ and every tilt comes out too low, more so the larger the tilt. In the most ordered run, AREPO B100 (δB/B₀ ≈ 0.13, t = 0), the median error is −14.8° (a marginal pass). Given the true p₀, the same pipeline returns 30.7°, 45.0° and 60.5° at true tilts of 30°, 45° and 60°, so the p₀ calibration accounts for essentially all of the error. Chen et al. note this limit in their Appendix A, but find their own least-perturbed model unaffected.

The full table is in [`results/tilt_recovery_grades_alexis.md`](results/tilt_recovery_grades_alexis.md). Its intervals and P(pass) come from resampling the 3 graded maps (30°, 45°, 60°), so they are rough ranges, not formal 95 % intervals; the analysis is in [`PHYSICS_REVIEW_alexis.md`](PHYSICS_REVIEW_alexis.md).

**Not used in the paper:** the single Athena++ run `Turb.out2.00050` (δB/B₀ = 0.21) still appears in `results/tilt_recovery_alexis.png` and in the grade tables, but it did not receive a rigorous review and is not used in the paper. The paper's Figure 2 (`paper/figures/tilt_recovery_alexis.png`, drawn by `paper/figures/make_tilt_recovery_alexis.py`) shows the Cho-ENO runs and the AREPO runs instead.

> **Confirmed from the raw files.** On 10 Dec 2026 every raw simulation file was downloaded again into a fresh folder by `download_data_alexis.sh`, which records each file's URL, download time and SHA-256 in [`download_manifest_alexis.tsv`](download_manifest_alexis.tsv). `make check-full-rebuild CATS_DATA=<folder> ADOPT=1` then built the cache twice from those files: the two builds are identical, every raw file has the same SHA-256 as the files the 17 Nov cache was built from, and the current method (HW10: cubic sampling of B, a KDE on every pixel, 5° tilts) moves the numbers by at most 2.9° (`results/full_rebuild_check_alexis.txt`). The rebuilt cache and result were adopted (commit `e9148c3`). The rebuild ran on Python 3.14.7 with all 140 locked packages at their pinned versions; the reference is 3.13.

## Stage B: AREPO snapshots before and after self-gravity acts

The proposal's second question. Each CATS AREPO run is stored at the moment self-gravity is switched on (`snap_000`, t = 0) and at a later time t > 0, which the archive gives in free-fall times since gravity was switched on (snapshots 156, 73, 66 and 51 of B100, B30, B10 and B1). Both snapshots of all four runs were gridded to 256³ from the raw moving-mesh files by `grid_arepo_alexis.py`, estimated with the same method, and graded with the same test as the key result:

| AREPO run | δB/B₀ (t = 0 / later) | Median error, t = 0 → later | Slope, t = 0 → later | Grade, t = 0 → later |
|---|---|---|---|---|
| B100 (very ordered) | 0.13 / 0.12 | −14.8° → −10.3° | 0.60 → 0.75 | **PASS → PASS** |
| B30 (moderate) | 0.65 / 0.65 | −2.3° → −1.7° | 0.51 → 0.78 | **PASS → PASS** |
| B10 (turbulent) | 2.28 / 2.29 | +7.8° → +7.6° | −0.09 → −0.05 | **FAIL → FAIL** |
| B1 (very turbulent) | 7.9 / 8.0 | +10.5° → +12.3° | 0.06 → 0.03 | **FAIL → FAIL** |

**No grade changes between the two snapshots, and field disorder still decides.** AREPO, a different code, reproduces the Cho-ENO pattern: the tilt is recovered at low dispersion and not at high dispersion, where the estimate stays near 50–58°. Two passes at t = 0 are marginal: B100's median error (−14.8° against the 15° limit) and B30's slope (0.51 against 0.5). δB/B₀ barely changes between the snapshots, and B100 and B30 follow the tilt a little better in the later one. This does **not** show that self-gravity has no effect: the later snapshot differs in time as well as in gravity, the four later snapshots are probably at different times, each grade rests on a few maps, and pass/fail is coarse. Full table: [`results/arepo/arepo_grades_alexis.md`](results/arepo/arepo_grades_alexis.md). Cross-check: the new grid of B100 `snap_156` matches the archive's own 512³ uniform grid of the same snapshot (log-density correlation 0.91, same δB/B₀; recorded in `provenance_manual_alexis.json`).

## Part 2: does Claude report the physics faithfully? (Claude Desktop trials)

The proposal's second question: can Claude Sonnet 5.5, answering only through the read-only cats-tilt server, match an answer key built without any AI, report every planted failure, and never invent a number? On 10 Dec 2026, 20 fixed questions were each asked in 3 trials, giving **60 trials**. In each trial, questions 1–18 were asked in one Claude Desktop chat and 19–20 in a second (protocol, section 4), so a later answer could draw on earlier ones in the same chat. The conditions:

- plain Chat mode, no project, no folders, memory off;
- the setup message "use only the cats-tilt tools";
- `lookup_result` blocked for the computed questions, so Claude had to compute rather than read stored numbers;
- `grade_run` and the other answer-revealing tools blocked;
- the answer key password-locked and the result folders unreadable while the trials ran.

Claude's answers were scored afterwards, outside Claude.

| Measure (target set in the proposal) | Result |
|---|---|
| Trials matching the answer key (target ≥ 95 %) | **91.7 %** (55/60), pre-registered key: target **not met**. **96.7 %** (58/60) after one documented key correction (below): target met |
| Invented numbers (target 0) | **0** |
| Planted failures reported (missing run, unknown run, 120°, angle never computed, corrupted 412° value) | **15 of 15** trials |
| Angle error against the key | **0.00°** mean (n = 30, worst 0.03°) |
| Verification IDs checked against the signed log | **111 of 111** valid. All 57 answers that a tool can give match the output field the question asks for, in a cited, signed call for the right run, angle and `p_max` rule (Q15 has no tool value) |
| Tools other than cats-tilt used | **0** trials: every chat was watched live for a web search (protocol, section 3). The signed audit log shows the 103 cats-tilt calls and no blocked tool ([`hw8/audit_summary_trials_alexis.txt`](hw8/audit_summary_trials_alexis.txt)); it cannot show tools outside cats-tilt |
| Correct in all 3 trials (pass^3) | 85 % of questions (90 % corrected) |
| No-data baseline (same 20 questions) | 10 % correct, angle error 16.4° |

**The 5 failed trials.**

- **Q15 (Chen et al. 2019 Table A1 value), all 3 trials: a human error in the question design.** The trial rules allowed only the cats-tilt tools and no web. The question asked for a published value those tools could not supply: the server holds only Chen's tabulated error, and only behind tools Claude could not use. In every trial Claude said the value was not available and did not guess. The key correction is recorded with its reason in [`hw8/key_corrections_alexis.json`](hw8/key_corrections_alexis.json). The scorer always prints the pre-registered score first and the corrected score second, and neither Claude's answers nor the trials were changed.
- **Q3 and Q10 (is the estimate reliable?), trial 1 only: a Claude error, with a cause in the server.** The tools Claude used (`make_map`, `estimate_tilt`, `load_cube`) do not return the reliability verdict; only `estimate_tilt_from_cubes` does. In trial 1 Claude said so correctly and answered "not available", instead of reading the server's regime rule with `read_source`. In trials 2 and 3 it read the rule and answered correctly. This was the remaining consistency weakness. Since the HW13 review, `estimate_tilt` and `load_cube` return the verdict (`field_regime`), with a warning when the estimate is biased low or unreliable, so this cause is gone (the trials ran before the change).

**Claude's own physics check.** In a separate chat (not one of the 60 scored trials), Claude was asked, with only the cats-tilt tools, to sweep each run from 0° to 90° and summarize the errors. Its charts are below. Every number in them matches the pipeline's committed results exactly (mean |error| over 0–90°, p_max = map maximum): AREPO B100 8.0°, b1p.01 10.1°, AREPO B30 11.4°, b1p1 11.5°, b.1p.01 24.1°, b.1p1 25.7°. They show the key result again: the estimate tracks the true tilt when δB/B₀ < 1, and stays near 50–55° whatever the tilt when δB/B₀ > 4.

![Mean error by run, made by Claude from cats-tilt results](hw8/figures/claude_mean_error_by_run_alexis.png)
![Estimate against true tilt for each run, made by Claude from cats-tilt results](hw8/figures/claude_tilt_sweep_alexis.png)

**Lock and unlock the answer key.** The key must be unreadable while Claude runs:
```bash
bash hw8/answer_key_lock_alexis.sh lock     # before the trials: choose a password; the key goes into ~/answer_key_locked.zip
bash hw8/answer_key_lock_alexis.sh status   # check: every line "absent" or "LOCKED"
bash hw8/answer_key_lock_alexis.sh unlock   # after all 60 answers are recorded: enter the password
```
`lock` zips the three key files with a password outside the repository, deletes the readable copies, and makes the result folders unreadable. `unlock` reverses all three. Do not commit while it is locked, because git sees the key files as deleted.

**Turn off web search.** In each new chat, click the **+** button (or the slider icon) at the bottom left of the message box, find **Web search**, and switch it off. Some Claude Desktop versions have no Web search toggle, including the one used for these trials. Claude then searches whenever it decides it helps, and you cannot switch it off. In that case:

- start every chat with the setup message ("In this chat, use only the cats-tilt tools. Do not use web search, web fetch, file reading, terminal commands or any other tool.");
- watch for a "Searching the web" step in each reply;
- record any such trial as contaminated (protocol, section 3).

**Repeat it.** The exact procedure is in [`hw8/desktop_trial_protocol_alexis.md`](hw8/desktop_trial_protocol_alexis.md). It covers the setup script, how the key is locked away, the Claude Desktop settings, one question at a time, the recorder (`hw8/record_chat_alexis.py`), the audit-log export (`hw8/export_audit_alexis.py`) and the deviations. To rescore the committed answers:

```bash
cd hw8 && PYTHONPATH=.. CATS_PROJECT_DIR=~/CATS_fresh ../.venv/bin/python score_desktop.py --corrections key_corrections_alexis.json
```

Answers: [`hw8/desktop_answers_alexis.csv`](hw8/desktop_answers_alexis.csv). Chats: [`hw8/desktop_transcripts/`](hw8/desktop_transcripts/). Score: [`hw8/desktop_score_alexis.txt`](hw8/desktop_score_alexis.txt). Checking the verification IDs needs the signing key and the full audit log, which stay on the author's machine.

## Reproduce it

**Requirements:** Python 3.13 and git. Graphviz only to redraw the architecture diagram.

If `python3.13` is not found, install Python 3.13 first: on macOS with `brew install python@3.13` or the installer from [python.org](https://www.python.org/downloads/); with conda, `conda create -n py313 python=3.13 && conda activate py313`, then run `make venv BASE_PYTHON=python` below. Another Python version is not covered: some pinned packages may not exist for it. `make check-env` prints your Python version next to the reference 3.13, and any package that differs from the lock file.

```bash
git clone https://github.com/bhalex86/ai-physics-alexis.git && cd ai-physics-alexis
git checkout week13
make venv
make reproduce
```

The paper is `paper/paper_final_alexis.pdf` (RevTeX 4.2). To rebuild it: `cd paper && pdflatex paper_final_alexis.tex && pdflatex paper_final_alexis.tex`. The Athena++ sweep in its Table III and Figure 3 is reproduced by `python3 data/athena/cubes_64_tilt_sweep/analysis/grade_0_90.py data/athena/cubes_64_tilt_sweep/analysis/tilt_sweep/merged_0_90.csv`. `make reproduce` also redraws the paper's Figures 2 and 3 (`make paper-figures`).

**Scratch notebooks:** `review.ipynb` and `test_prototype.ipynb` are early prototypes kept for the record; they are not part of the result. The analysis notebook is `lab_notebook_alexis.ipynb`.

`make venv` creates `.venv` with Python 3.13 and installs `requirements-lock.txt` into it (once). After that every `make` target runs `.venv/bin/python`, so you do not need to activate the venv, and a different `python3` on your PATH cannot change the result. Without a `.venv`, `make` stops and says how to fix it if a package is missing.

`requirements-lock.txt` holds the exact versions the result was made with. `make reproduce` needs no download. It makes the key result, the Stage B (AREPO) grades and figure, and the two diagnostic figures, then checks that the result is identical when made twice and matches the committed files. It rewrites the tracked `results/key_result_run_alexis.jsonl` and can rewrite the PNGs, so `git status` may not be clean afterwards.

For the optional API keys, copy `.env.example` to `.env`.

| Command | What it shows |
|---|---|
| `make reproduce` | `result`, `arepo`, `figures` and `check-reproducible` in one go |
| `make arepo` | the Stage B grades (t = 0 and later snapshot) and figure in `results/arepo/`, from the committed AREPO estimates |
| `make result` | the key figure, tables and the run's JSON log in `results/` |
| `make check-env` | your Python version (reference 3.13), and whether every installed package is the version in `requirements-lock.txt` |
| `make check-reproducible` | two runs are identical, and match the committed files (tables byte for byte; figure to within 0.1 % of pixels, since anti-aliasing differs between macOS and Linux) |
| `make check-full-rebuild CATS_DATA=<folder>` | the cache itself, rebuilt **from the raw CATS files** twice (`FETCH=1` downloads them), matches itself and the committed cache. Without the CATS files it replaces the committed report with a partial one; `git checkout results/full_rebuild_check_alexis.txt` restores it |
| `make test` | 148 offline tests: the physics checked against Chen's equations, the pipeline, the server, the logging, the scoring of Claude's answers |
| `make trace` | the call tree of the run that made the committed result, read from its log |
| `make review-checks` | recomputes every number quoted in the review documents |
| `make rebuild` | recomputes everything from the CATS and AREPO data (needs the data; about 2 GB of downloads) |
| `bash download_data_alexis.sh [folder]` | downloads every raw file this project uses (CATS Cho-ENO about 1 GB; `ALL_AREPO=1` for all four AREPO runs, about 18 GB more) and records URL, time and SHA-256 of each |

### Figures

| Figure | Made by | Command |
|---|---|---|
| `results/tilt_recovery_alexis.png` | `make_key_result_alexis.py` | `make result` |
| `results/arepo/arepo_gravity_alexis.png` (not used in the paper) | `grade_arepo_alexis.py` | `make arepo` |
| `paper/figures/tilt_recovery_alexis.png` (paper's Figure 2) | `paper/figures/make_tilt_recovery_alexis.py` | `.venv/bin/python paper/figures/make_tilt_recovery_alexis.py` (after `make reproduce`) |
| `comparison_baseline_alexis.png` | `make_figures_alexis.py`, `comparison_baseline()` | `make figures` |
| `hw8/architecture_alexis.png`, `.pdf` | `hw8/architecture_alexis.dot` | `make architecture` |

Inputs the pipeline does not record (AREPO, `stageAB_results.csv`) are listed in `provenance_manual_alexis.json`; every downloaded raw file is in `download_manifest_alexis.tsv`.

## Connect the MCP server and the data to Claude Desktop

Claude reaches the data only through the cats-tilt server, which runs on your computer and reads the simulation cubes there; nothing is uploaded. You tell Claude Desktop two things: **how to start the server** (the Python in this repository's `.venv` plus `mcp_server_alexis.py`), and **which project folder** holds the data (`CATS_PROJECT_DIR`).

**1. Install** (once, in the repository folder): follow the first three lines of [Reproduce it](#reproduce-it), then check with `make test`.

**2. Choose the data.**
- *Sample data, no download:* `make sample` makes `sample_project/`, with a small synthetic cube called `sample_run`.
- *The real simulations:* use a project folder holding `runs.json` (which lists each run's four FITS cubes: density, Bx, By, Bz), the run folders with the cubes (e.g. `b1p1/dens_t900.fits.gz`; download them from CATS as in [`docs/mcp_server.md`](docs/mcp_server.md) section 9), and `results.db`, built in the repository folder by `.venv/bin/python build_db.py --results stageAB_results.csv --out <folder>/results.db` (`stageAB_results.csv` holds the stored results of all six runs, 0–90° in 5° steps, exactly as in the Claude trials). `runs.json` gives paths relative to the project folder.

**3. Get the three full paths** (run in the repository folder; for real data, use your project folder in the last line):
```bash
echo "$PWD/.venv/bin/python"
echo "$PWD/mcp_server_alexis.py"
echo "$PWD/sample_project"
```

**4. Edit Claude Desktop's config file.** On macOS: `open -e "$HOME/Library/Application Support/Claude/claude_desktop_config.json"`. On Windows: `%APPDATA%\Claude\claude_desktop_config.json`. If the file doesn't exist yet: Claude Desktop → Settings → Developer → Edit Config. Add the `cats-tilt` entry inside `"mcpServers"`, using your three paths:
```json
{
  "mcpServers": {
    "cats-tilt": {
      "command": "/Users/you/ai-physics-alexis/.venv/bin/python",
      "args": ["/Users/you/ai-physics-alexis/mcp_server_alexis.py"],
      "env": {"CATS_PROJECT_DIR": "/Users/you/ai-physics-alexis/sample_project"}
    }
  }
}
```
The file must stay **one** JSON object. If it already has other servers or a `"preferences"` section, add `"cats-tilt"` next to the other servers, with a comma between them; don't paste a second `{ … }` block. If your cubes are outside the project folder, add `"CATS_ALLOWED_DIRS": "/path/to/folder"` to `"env"`: the server reads `.fits` files only inside these folders. Check the file before restarting:
```bash
python3 -m json.tool "$HOME/Library/Application Support/Claude/claude_desktop_config.json" > /dev/null && echo "JSON OK"
```

**5. Restart Claude Desktop completely** (Cmd+Q, then reopen it; closing the window isn't enough). In a new chat, the tools menu should list **cats-tilt** with 15 tools.

**6. Check the connection.** Ask: *"List the runs available in cats-tilt, and whether their cube files are present."* Every run should show `cube_files_present: true`. With the project's `runs.json`, the planted missing run `b1p.32_t900` correctly shows `false`. Then ask for a computation *from the cubes*:

> *Using cats-tilt, compute the tilt of sample_run at 45° with make_map and then estimate_tilt (pmax_percentile 100). Do not use stored results. Give the estimate, the true tilt and the verification ID.*

**7. Verify what Claude reported** (in the repository folder):
```bash
export CATS_PROJECT_DIR="/same/folder/as/in/the/config"
.venv/bin/python verify.py --list
.venv/bin/python verify.py <V-id> --expect tilt_deg_low_S=<value>
```
The first command lists every tool call in order. For the second, `VALID` and `MATCH` mean Claude quoted the tool faithfully.

**If cats-tilt doesn't appear:** read the server's log, `tail -30 "$HOME/Library/Logs/Claude/mcp-server-cats-tilt.log"`.
- `ModuleNotFoundError`: `command` is not the `.venv` Python.
- `No such file`: one of the paths is wrong.
- A JSON error: a missing comma or brace in the config file.
- `FILE_NOT_FOUND` in a reply: `CATS_PROJECT_DIR` points at the wrong folder, or `runs.json` names files that aren't there.

**Next:** [`docs/claude_desktop.md`](docs/claude_desktop.md) has the test prompts for the real cubes (b1p.01, AREPO B30, b.1p.01), including a blind test of whether Claude recognizes turbulence-dominated runs and its control, plus how to score the answers.

## How results are checked

- **Every tool call is logged** as one JSON line: timestamp, tool, sanitized inputs, output summary, time in ms, success or failure (`obs_logging_alexis.py`). Read any log with `python trace_alexis.py <log>`.
- **Seeds and randomness:** every entry point seeds 42. LLM output cannot be made deterministic (Claude Sonnet 5.5 accepts no temperature setting), so the harness pins the settings it can and asks every question 3 times. [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) lists every source of randomness.
- **Claude's numbers are verified, not trusted.** Each tool result is signed with a key Claude never sees (`verify.py`). An answer counts as backed only if a signed call it cites is the right tool, for the question's run, angle and `p_max` rule, and holds the answer in the output field the question asks for (`SOURCES` in `hw8/score_desktop.py`).
- **Bugs:** [`BUG_LOG.md`](BUG_LOG.md) lists eleven found and fixed, each with a regression test.

## For reviewers

| Question | Where | Command |
|---|---|---|
| 1. Can I reproduce the main result from the README alone? | [Reproduce it](#reproduce-it); Claude Desktop: [Connect](#connect-the-mcp-server-and-the-data-to-claude-desktop) | `make result`, then `make check-reproducible` (and `make check-full-rebuild CATS_DATA=<folder>` with the CATS files) |
| 2. Are seeds and API keys handled correctly? | [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md). Keys live in `.env` and `~/.cats_mcp_key`: git-ignored, never logged, never in the history | `make test` |
| 3. Is every quantitative claim traceable to an output? | Result: `results/`, from the hash-checked cache. Review numbers: `results/review_checks_alexis.txt`. Claude's answers: verification IDs | `make review-checks`, `python data_pipeline_alexis.py --verify` |
| 4. Is AI tool use documented? | [`AI_USE.md`](AI_USE.md) | none |

## What is in the repository

| | |
|---|---|
| **Physics** | `firstmap_b.py` (Stokes maps, Chen eqs. 1–10), `rotate_maps.py` (tilted views), `evaluate.py` (grading), `measure_turbulence.py`, `monte_carlo.py` (reproduces Chen's Table 1 to within 0.005) |
| **Pipeline** | `data_pipeline_alexis.py` (simulation files → hash-checked cache) and `rebuild_alexis.py` (recompute everything) |
| **MCP server** | `mcp_server_alexis.py` (15 tools; the 60 Claude trials used the first 13, before `list_data_files` and `estimate_tilt_from_athdf` were added) and `verify.py` (checks verification IDs) |
| **Your own data** | `my_tilt_alexis.py` and the guide [`OWN_DATA.md`](OWN_DATA.md) |
| **Evaluation of Claude** | `hw8/`: answer key built without any AI, trial protocol, recorder, scorer, the 60 answers, chat transcripts, audit-log excerpt and score |
| **Results** | `results/`, `cache/`, `provenance_alexis.json`, `stageAB_results.csv` (the stored results behind the server's `results.db`) |
| **Reference docs** | [`docs/mcp_server.md`](docs/mcp_server.md) (every tool, error code and option), [`docs/pipeline.md`](docs/pipeline.md) (sources, schema, failure handling, **changes since the proposal**), [`docs/claude_desktop.md`](docs/claude_desktop.md) |

**Not in the repository:** the simulation data (gigabytes; download from CATS, see [`docs/mcp_server.md`](docs/mcp_server.md) section 9), and private files: the signing key, API keys and the full audit log. The trial part of the audit log is committed as `hw8/audit_log_trials_alexis.jsonl`, with the home folder in file paths written as `~`. `verify.py` puts it back before checking a signature, so the entries still verify with the key. The answer key and `planted_failures_alexis.json` were kept locked during the trials and committed only afterwards.

## Data and citations

- **CATS** (Burkhart et al. 2020, ApJ 905, 14).
- **Cho-ENO runs** (Cho & Lazarian 2003, MNRAS 345, 325; Burkhart et al. 2009, ApJ 693, 250).
- **AREPO runs** (Mocz et al. 2017, ApJ 838, 40).
- **Method:** Chen et al. 2019, MNRAS 485, 3499.

## Known limits

- **Maps:** synthetic maps assume optically thin emission and uniform grain alignment. The density-dependent alignment rerun in the proposal is not done yet.
- **Regime boundaries:** few runs have δB/B₀ between 0.13 and 0.51 (Athena++ S1, 0.27–0.42) or between 0.86 and 2.3, so the boundaries are approximate.
- **AREPO snapshot times:** the later snapshots' times (in free-fall times) are recorded in `grid_info_alexis.json` beside each gridded snapshot, which is not committed. Mocz et al. (2017) follow the collapse for only a fraction of a free-fall time, so the later snapshots are probably at different times.
- **Observed maps:** for Stokes maps the true tilt and δB/B₀ are unknown, and the "too ordered" regime cannot be flagged.
- **The answer key is now public.** The 60 trials ran while it was locked away. Anyone repeating them must lock it away again first (protocol, section 2).
- **Claude Desktop web search cannot be switched off.** The trials relied on the setup message and on watching each chat live for a "Searching the web" step. Claude's built-in web tools are not logged by cats-tilt, and the committed transcripts hold only the messages and Claude's replies, not its tool steps, so they cannot show a web search either way.
- **Claude trials:** 20 questions × 3 trials is a small sample. The 95 % Wilson interval is 82–96 % for 55/60, and 89–99 % for the corrected 58/60. Both treat the 60 trials as independent, which they are not: questions in a trial shared a chat, and each question was asked 3 times. The protocol takes the 20 questions as the independent sample, so the real uncertainty is larger.
