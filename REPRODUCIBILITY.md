# Reproducibility

**In short:** running the pipeline twice gives identical results. Every random number in the project comes from a fixed seed. Everything that can still differ between runs (timestamps, IDs, the LLM's wording) is kept out of the results, or checked by a hash.

## Check it yourself

| Command | Passes if |
|---|---|
| `make check-reproducible` | the key result, made twice, is identical, and matches the committed files (tables byte for byte; figure pixel for pixel on the same operating system, and to within 0.1 % of pixels across macOS and Linux, where anti-aliasing differs) |
| `python data_pipeline_alexis.py --verify` | the committed cache still has the hash recorded when it was built, and every raw data file still has its recorded SHA-256. It prints `VERIFY OK` |
| `make test` | 123 tests (122 pass, 1 skipped without `CATS_LIVE=1`), including two that build the pipeline twice and compare the results, and three that run the full-rebuild check on synthetic CATS cubes |
| `make check-full-rebuild` | the cache, rebuilt **from the raw simulation files** in two independent scratch folders, is identical both times; the raw files have the SHA-256 stored in the committed cache; every committed row is compared column by column. Report: `results/full_rebuild_check_alexis.txt` |
| `make check-env` | the installed packages are the versions in `requirements-lock.txt` |
| `make rebuild`, then `python data_pipeline_alexis.py --build --verify --all` | a full rebuild from the CATS data matches the previous build. It prints `REPRODUCED` (needs the data) |

| `make arepo` | the Stage B (AREPO) grades, from the committed estimates, are byte-identical to the committed tables (`test_grade_arepo_reproduces_committed_tables`) |
| `bash download_data_alexis.sh` | every raw file is downloaded again, and its SHA-256 is written to `download_manifest_alexis.tsv`, for comparison with the committed manifest |

Last checked 10 Dec 2026: the key result was rebuilt from the raw CATS files on macOS (Python 3.14.7; all 140 locked packages at their pinned versions) and checked on Linux (Python 3.13): tables byte-identical, figure within 54 pixels.

## What each check proves, and what is still open

There are two steps between the raw data and the figure, and they are checked separately:

1. **cache → result** (`make check-reproducible`). The grading, tables and figure are recomputed from the committed cache, twice. The tables are **exact** (identical bytes, on a fresh clone, on macOS and Linux). The figure is pixel-identical on the same operating system; between macOS and Linux, anti-aliasing changes 54 of its 1.02 million pixels by at most 2/255, so the check allows 0.1 %.
2. **raw files → cache** (`make check-full-rebuild`). The cache is rebuilt from the raw simulation files with the current pipeline, in two separate scratch folders.
   - *Athena++ (raw file in the repository):* the two builds are **identical** (content hash `50e1c9ed…`), and the raw file has the SHA-256 recorded in the committed cache. The rebuilt estimates differ from the committed ones by **at most 0.2°** (`p_max` by 1.2 × 10⁻⁴). That is expected: the committed cache was built on 17 Nov by pipeline **1.0**, and HW10 changed the method (pipeline 1.1).
   - *CATS (about 1 GB, not in the repository):* **rebuilt on 10 Dec 2026** from a fresh download (`download_data_alexis.sh`, manifest in `download_manifest_alexis.tsv`) with `make check-full-rebuild CATS_DATA=<folder> ADOPT=1`. The two builds are identical, all five raw inputs have the SHA-256 stored in the 17 Nov cache, and the estimates moved by at most 2.9° with the HW10 method. The rebuilt cache and result were adopted in commit `e9148c3`; this also replaced the wrong `source_url` of BUG_LOG.md bug 1.
3. **Stage B, AREPO** (`make arepo`). The raw AREPO snapshots (about 18 GB) are not in the repository. Their SHA-256 are in `results/arepo/arepo_runs_alexis.json`, `provenance_manual_alexis.json` and the download manifest. From them, `grid_arepo_alexis.py` makes the 256³ grids (deterministic: a nearest-cell lookup, no random numbers) and `python rebuild_alexis.py --project <folder> --steps arepo` the estimates, committed as `results/arepo/arepo_results_alexis.csv`. `make arepo` grades them; that step runs from a fresh clone.

## Seeds

Every main script starts by calling `seed_everything(42)` (in `obs_logging_alexis.py`), which runs `random.seed(42)` and `numpy.random.seed(42)`. The scripts are `data_pipeline_alexis.py`, `mcp_server_alexis.py`, `make_key_result_alexis.py`, `rebuild_alexis.py`, `review_checks_alexis.py`, `hw8/eval_harness.py` and `hw8/make_ground_truth.py`. The seeds are also written into the first line of every JSON log. The Makefile also sets `PYTHONHASHSEED=0`.

Most of the project's random numbers come from their own generators with fixed seeds (table below), not from these global ones. The global seeds fix everything else, for example the random wait between download retries.

## Every source of randomness

### Random numbers used in the analysis: fixed seeds

| Where | What is random | Seed | Does it affect a result? |
|---|---|---|---|
| `evaluate.grade_with_ci` | bootstrap resampling for the 95% intervals and P(pass) | 0 | only the intervals and P(pass), not the grades |
| `monte_carlo.py` | random field directions, for the check against Chen et al. Table 1 | 0 | only that check |
| `firstmap_b.fake_cube` | synthetic test cube (sample project, tests) | 0 (tests use other fixed seeds) | only the sample project and tests |
| `hw8/baseline_alexis.ipynb` | isotropic-prior check; bootstrap interval of the baseline | 0 and 1 | the baseline's interval |
| `measure_turbulence.py`, `check_arepo.py`, `prepare_arepo.py` | synthetic cubes for their self-tests | 3, 2, 1 | no, self-tests only |
| Athena++ simulation | turbulence driving | `rseed = 1234` in `data/athena/athinput.turb_mhd_64` | the simulation (see "Varies between machines" below) |

**Removed rather than seeded:** the tilt estimate's KDE used to analyse a random sample of 20 000 pixels. Changing that seed moved estimates by 0.7–0.9°, more than the answer key's 0.5° tolerance (`results/review_checks_alexis.txt`, section A). It now uses every pixel, so there is nothing random left in the estimate.

### Download retries: timing only

Failed downloads are retried after a random wait (`tenacity`). The global seed fixes these waits, and they change only *when* a retry happens, never the data stored.

### The LLM: as controlled as the API allows

`hw8/eval_harness.py` calls a fixed model (`EVAL_MODEL`, default `claude-sonnet-5-5`) with `max_tokens=1024` and at most 8 rounds of tool calls.

**Temperature cannot be set for this model.** Claude Sonnet 5.5 rejects `temperature`, `top_p` and `top_k` with an error, so the harness sends none (BUG_LOG.md, bug 9). What can be set is pinned explicitly and written into every request's log line, so that a change of API default cannot change a run: thinking `between_tools`, the lowest thinking setting (`EVAL_THINKING`), and effort `high`, the API's default (`EVAL_EFFORT`). Anthropic does not say whether these settings reduce variability, so replies are **not expected to be identical**, and the API promises no bit-identical output in any case. So:
- every question is asked **3 times**, and the scores are pass rate and pass^3, with a confidence interval (`hw8/evaluation_protocol_alexis.md`);
- every request and reply is logged as JSON (model, response ID, text, tool calls), so any run can be inspected later;
- **numbers never come from the LLM.** They come from the tools, signed with a verification ID, and are checked with `verify.py`. Different wording cannot change a scored number without failing that check.

Claude Desktop, used for the HW8 scoring, has no generation settings at all. It is the least controlled source, and it is handled the same way: 3 repeats, and every number checked against the signed log.

### Random on purpose, never part of a result

| What | Why |
|---|---|
| The server's session code and signing key (`~/.cats_mcp_key`) | verification IDs must be unpredictable, or they could be forged |
| The run ID in each JSON log | to tell runs apart in a shared log file |

So verification IDs and run IDs differ every time. That is expected.

## Varies between runs or machines, but kept out of the results

| What | How it is handled |
|---|---|
| Timestamps | stored only in logs and in `provenance_alexis.json`, never in the cache or the results |
| CATS data (no version numbers) | every file's SHA-256 is recorded; `--verify` reports any change |
| Rerunning the Athena++ simulation | exact only on the same compiler and CPU, so its output file is committed and identified by its SHA-256. Rerunning the *pipeline* on it is exact |
| Floating-point rounding between computers | results are rounded to 6 decimals before hashing |
| The SQLite file itself | it contains the SQLite version, so the hash covers the table contents, not the file |
| The figure | every plotting setting is fixed in the script, so local matplotlib settings cannot change it. The PNG *bytes* still depend on the Pillow version, so the figure is compared by its pixels |
| Order of dictionaries and sets | everything is sorted before it is written |

## Environment, and what is not covered

- **Package versions** are now pinned. `requirements.txt` pins every direct dependency (`==`), and `requirements-lock.txt` pins the full environment (all 140 packages, from `pip freeze`) that the committed result was made with. `make check-env` lists any installed version that differs. The versions are also written in every log's `run_start` line. A different Python version (the lock is for 3.13) is not covered: some pinned versions may not exist for it. The committed cache itself was built on macOS with Python 3.14 and pipeline 1.0 (see above).
- **GPU or multithreaded nondeterminism.** None of the code uses either.
