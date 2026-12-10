# Bug log

PHYS 7440 project, B. Alexis. Failure-mode categories are from the class taxonomy: *silent failure, hallucination, context overflow, loop, non-reproducibility*.

**Origin.** All of the project's code was drafted by Claude and checked by the author (`AI_USE.md`, "Who wrote what"), so every bug below was in AI-drafted code or documentation. Each entry says which commit and which AI session it came from, where that is known.

---

## Bug 1: the recorded source URL of a CATS density cube is a 404

| | |
|---|---|
| **Found** | 26 Nov 2026 (HW10), while adding the JSON log to `data_pipeline_alexis.py` |
| **Failure mode** | **Silent failure.** No error, no warning; the pipeline exits 0 and `--verify` passes, but a provenance field is wrong. |
| **File** | `data_pipeline_alexis.py` (branch `week9pipeline`, commit `6ca05b3`) |
| **Origin** | AI-drafted (Claude Opus 5.5, HW9 pipeline) |
| **Lines affected** | 502, 549, 833, 847 (before the fix, commit `6ca05b3`) → 537, 585, 874, 888, plus the new helper `cats_url_of` at 497–510 (after; line numbers of the current `week10observability` head) |
| **Status** | Code fixed; regression test `test_source_url_is_the_url_of_the_file_actually_used` in `test_data_pipeline_alexis.py`. **The committed cache still holds the wrong URL until it is rebuilt from the CATS cubes** (see *Effect on committed outputs*) |

### What went wrong

CATS stores most cubes gzipped (`magx_t750.fits.gz`), but the density of run `b.1p.01` snapshot 750 exists **only uncompressed**, as `dens_t750.fits`. The fetch step handles this: it tries `.fits.gz`, gets a 404, and falls back to `.fits`. But four other places wrote the URL of a file with the hard-coded expression `cats_urls(run_folder, snap, comp)[0][0]`, which is **always the first candidate, the `.fits.gz` URL**, whatever file was actually on disk:

| Line (before) | Function | What it recorded |
|---|---|---|
| 502 | `fetch_cats_run`, branch for a file already on disk | `files[...].url` in `provenance_alexis.json` |
| 549 | `load_cats_cubes` | `source_url` of the missing-`BUNIT` log entry |
| 833 | `build_cats_run` | `datasets.source_url` **in the SQLite cache**, and the `source_url` of every missing-field log entry for that run |
| 847 | `build_cats_run`, re-recording a local file | `files[...].url` in `provenance_alexis.json` |

### How it showed up

In the committed cache (`cache/pipeline_cache_alexis.db`), the dataset row for `cho:b.1p.01:t750` says:

```
source_url = https://users.flatironinstitute.org/~bburkhart/data/CATS/MHD/256/b.1p.01/t_750/dens_t750.fits.gz
```

That URL returns HTTP 404. The file that was actually read is `b.1p.01/dens_t750.fits`, from `.../dens_t750.fits`, which is the URL `provenance_alexis.json` correctly lists under `files["b.1p.01_t750:rho"]` (that record came from the download branch, which was right). So the cache and the provenance file disagreed, and the cache pointed to a file that does not exist. The `missing_field_log_build` entries for this run in `provenance_alexis.json` carry the same wrong URL.

It was worse for the setup the README recommends: copying previously downloaded cubes into `b.1p.01/` and running without `--force`. Then lines 502 and 847 also wrote the 404 URL into the `files` records, so *no* record pointed to the real file.

Nothing caught it, for three reasons. The URL is only metadata: the estimator never uses it, so every number is right. `--verify` checks that the cache matches *itself*, not that its URLs resolve. And the existing test (`test_missing_header_field_logged_with_sentinel`) only checked that the URL started with `http`.

### Fix

A new helper chooses the URL whose file name matches the file actually on disk:

```python
def cats_url_of(local, run_folder, snap, comp):
    cands = cats_urls(run_folder, snap, comp)      # [(.fits.gz url, name), (.fits url, name)]
    if local is not None:
        for url, fname in cands:
            if Path(local).name == fname:
                return url
    return cands[0][0]                             # file not on disk: the URL tried first
```

All four lines now call `cats_url_of(<the local file>, ...)` instead of `cats_urls(...)[0][0]`. Line 561 (the record of a *failed* download) still records the first URL tried, which is correct there. `PIPELINE_VERSION` goes from 1.0 to 1.1.

The regression test runs the fake CATS server, which serves the density uncompressed as the real archive does. It fetches the run, then fetches again so the files count as pre-existing, then builds. It checks that every recorded URL ends in the name of the file on disk. It also GETs `datasets.source_url` and checks that the bytes it returns have the SHA-256 stored in the cache. Before the fix the test failed at the first check (`.../dens_t750.fits.gz`); after the fix all 28 pipeline tests pass.

### Effect on committed outputs

No tilt, grade or figure changes: the URL is not an input to any calculation.

**The committed cache has not been rebuilt yet**, so its row for `cho:b.1p.01:t750` still carries the 404 URL. The rebuild needs the four CATS runs (about 1 GB), which the archive does not serve to the environment this fix was written in. The committed cache is also older than the fix in a second way: it was built on 17 Nov by pipeline version 1.0 (`provenance_alexis.json`, `pipeline.version`), before the HW10 method changes. Rebuilding the Athena++ run from its raw file with the current pipeline moves its estimates by at most 0.2° (`results/full_rebuild_check_alexis.txt`).

To close this, on a computer with the CATS cubes:

```bash
make check-full-rebuild CATS_DATA=/path/to/cats            # report only
make check-full-rebuild CATS_DATA=/path/to/cats ADOPT=1    # replace cache + result, then commit
```

The check builds the cache twice from the raw files, requires the two builds to be identical and the raw files to have the SHA-256 stored in the committed cache, compares every row, and only then replaces the committed cache, `provenance_alexis.json` and `results/`. After adoption, `source_url` of `cho:b.1p.01:t750` is `.../dens_t750.fits`, and the cache content hash changes from `8f9c8db5…` once. The check's tests (`test_full_rebuild_alexis.py`) include a committed cache with the old URL and confirm the check reports it.

---

## Bug 2: an agent stuck calling tools was scored as "no answer"

| | |
|---|---|
| **Found** | 26 Nov 2026 (HW10), while adding the JSON log to `hw8/eval_harness.py` |
| **Failure mode** | **Loop**, reported as a different failure (so also a silent failure of the evaluation) |
| **File** | `hw8/eval_harness.py` (branch `week8eval`, commit `28b52cc`) |
| **Origin** | The course's Week 8 harness, as adapted by AI (Claude Opus 5.5, HW8) |
| **Lines affected** | 77 and 94 (before) → `MAX_TOOL_ROUNDS` constant, the new `ToolLoopCapReached` exception (line 89), the `raise` at line 152 and its handler at line 314 (after) |
| **Status** | Fixed; test `test_eval_harness_reports_a_tool_loop_not_no_answer` in `test_observability_alexis.py` |

### What went wrong

`answer_with_llm` lets the model make tool calls for at most 8 rounds (`for _ in range(8)`, line 77). If the model is still asking for tools after round 8, the function fell through to `return "", n_calls` (line 94). The empty text then went to `parse_answer`, which found no JSON, and `score_item` recorded `failure = "no answer"`. So a model **looping** on tool calls (for example, calling `list_runs` over and over) was reported exactly like a model that **gave up**. Those two failures need different fixes: a loop calls for better tool descriptions or stopping rules, giving up calls for a better prompt. The run printed no warning either way.

### Fix

The loop's fall-through now raises `ToolLoopCapReached("still calling tools after 8 rounds (N tool calls)")`. `run()` catches it and records `failure = "tool loop: ..."`, so the per-item table and the JSON results say *loop*. The cap is the named constant `MAX_TOOL_ROUNDS`. A `tool_loop_cap_reached` event is written to the JSON log, next to the 8 logged `anthropic.messages.create` calls that led to it. The test uses a fake model that never stops asking for tools. It checks that the row's failure starts with `tool loop` and that the log holds exactly 8 LLM calls and the cap event. Before the fix, that row's failure was `no answer`.

### Effect on committed outputs

Pass rates and errors do not change: an item that hits the cap was a failure before and is a failure now. Only its label changes, from `no answer` to `tool loop`. If any earlier LLM-mode result listed `no answer` items, re-running them now shows which of those were loops.

---

## Bugs 3–6: found in the physics review

These four were found in the physics review of 26 Nov 2026. The full analysis, with measurements, is in `PHYSICS_REVIEW_alexis.md` (findings 1–4).

All four were in AI-drafted code (Claude Opus 5.5): the MCP server (HW7), `measure_turbulence.py`, the README (HW9) and `firstmap_b.py`.

| # | Bug | Failure mode | Lines (before → after) | Fix | Test |
|---|---|---|---|---|---|
| 3 | The server labelled every δB/B₀ < 1 as the reliable regime. The project's own Athena++ run (δB/B₀ = 0.21) fails by −19° at 45°, and AREPO B100 (0.12) is −14° at 60°. Too ordered a field makes p_max underestimate p₀, so the tilt comes out low; Chen et al. (2019, Appendix A) state this limit, and the code ignored it. Claude was told an estimate was reliable when the project's data say it is biased. | **Silent failure** (a wrong statement served as fact; the LLM would repeat it) | `mcp_server_alexis.py` 98, 567–578, 738 → 98–105, 577–606, 767; `hw8/make_ground_truth.py` 170 → 173–174 | Three-way `regime()` with a `reliability` field (`reliable` / `biased_low` / `unreliable`) and a lower-bound warning below δB/B₀ = 0.35; the same rule in the answer key (its two items are unchanged) | `test_regime_rule_matches_the_six_tested_runs`, `test_very_ordered_field_is_flagged_biased_low`, `test_very_ordered_field_is_biased_low_with_derived_p0` |
| 4 | `measure_turbulence.py` computed M_A as the cell mean of \|v\|√ρ/\|B\| using the local total field, not v_rms/(\|⟨B⟩\|/√⟨ρ⟩). With δB/B₀ = 7.6 this gives 0.20 instead of 1.29 (`results/review_checks_alexis.txt`, section D), so a super-Alfvénic run reads as sub-Alfvénic. It disagreed with the pipeline's own M_A. | **Silent failure** | `measure_turbulence.py` 86–89 → 93, 97–115 | New `mach_numbers()` with standard M_s and M_A; the old values kept as `*_cellmean` | `--selftest`, `test_mach_numbers_are_standard_and_match_the_pipeline` |
| 5 | The README listed `stageAB_results.csv`, `stageAB_grades.csv`, `turbulence.csv` and `runs.json` as committed. They were on no branch, so `build_db.py --results stageAB_results.csv` failed from a clone. | **Non-reproducibility** | `README.md`, the file table in section 2 | README corrected. `stageAB_results.csv`, `stageAB_grades.csv` and `runs.json` are now committed (commit `2dc35c8`); `turbulence.csv` is not, and the README no longer lists it | n/a (documentation); `git ls-files` |
| 6 | `firstmap_b.estimate_from_maps` took the p_max rule from a module global that defaults to 99.5 (the pre-registered rule is 100). `check_arepo.py` silently used 99.5; the pipeline changed and restored the global. | **Non-reproducibility** (a hidden-state hazard; no stored number was wrong) | `firstmap_b.py` 32, 144 → 32–34, 137–150; `data_pipeline_alexis.py` (`estimate_run`); `check_arepo.py` 118, 120 | Explicit `pmax_percentile=` argument; the callers pass 100 | `test_explicit_pmax_rule_equals_module_setting`; the Athena++ cache hash is unchanged (`c2cc4e22…`) |

## Bug 7: regenerating the answer key could silently shrink it

| | |
|---|---|
| **Found** | 26 Nov 2026, while testing `rebuild_alexis.py` |
| **Failure mode** | **Silent failure** |
| **Origin** | AI-drafted (Claude Opus 5.5, HW8) |
| **File / lines** | `hw8/make_ground_truth.py`, `main()`: runs without cubes are skipped (lines 102–107 of the HW8 version), and the output file is overwritten regardless |
| **What went wrong** | Run in a folder where some cubes were missing, it replaced the 20-item `ground_truth_alexis.json` with a 5-item one, printing only a "skipped" note. The HW8 evaluation would then have scored Claude on a quarter of the questions without noticing. |
| **Fix** | `rebuild_alexis.py` writes the new key to a temporary file and replaces the committed key only when `_skipped` is empty (`--allow-skipped` overrides). Tested on a project with no cubes: the committed key was left untouched. |

## Bug 8: every result log said "uncommitted changes", even from a clean checkout

| | |
|---|---|
| **Found** | 26 Nov 2026, in the peer review of the committed log |
| **Failure mode** | **Silent failure** (wrong provenance metadata; nothing fails) |
| **Origin** | AI-drafted (Claude Opus 5.5, HW10) |
| **File / lines** | `obs_logging_alexis.py`, `_git_info()` (lines 248–258 before → 248–276 after) and its call in `configure()` (line 305 → 323) |
| **What went wrong** | `make result` first deletes the committed log, then each step appends to it. The dirty check (`git status --porcelain`) therefore always saw the log file itself as changed, and every `run_start` line said `uncommitted_changes: true`. A reviewer could not tell a run from a clean commit from a run with edited code. On top of that, the committed log named commit `82eb64b`, which was never pushed: the log was made before the final commit. |
| **Fix** | `_git_info(log_path)` leaves out the log file this run is writing, and records `changed_files`, the list of tracked files that differ from the commit (`trace_alexis.py` prints it). The committed result log was regenerated on a commit that is on the branch, from a clean tree. |
| **Test** | `test_git_info_ignores_the_log_being_written` in `test_observability_alexis.py` |


---

## Bug 9: the LLM mode of the harness could not make a single request, and scored that as wrong answers

| | |
|---|---|
| **Found** | 3 Dec 2026, from the Week 11 peer review (Z. Arif, comment B1); confirmed 9 Dec |
| **Failure mode** | **Silent failure.** The run finishes normally with a 0 % pass rate; nothing says the model was never asked. |
| **File** | `hw8/eval_harness.py` (commit `b9830d2`, HW10) |
| **Lines affected** | 58 and 131 (before: `TEMPERATURE` and `temperature=TEMPERATURE`), and the `except Exception` handler at 318 → `generation_settings()` at 111, the `LLMRequestError` raised at 171, its handler at 352 and the exit at 372 (after) |
| **Origin** | AI-drafted. Claude (Opus 5.5) added `temperature=0` in the HW10 commit `b9830d2`, and it was tested only with a fake client (`AI_USE.md`). The broad handler is from the Week 8 harness. |
| **Status** | Fixed; tests `test_eval_harness_request_is_accepted_by_the_real_sdk` and `test_eval_harness_stops_when_requests_fail` in `test_observability_alexis.py`, both shown to fail before the fix |

### What went wrong

HW10 added `temperature=0` to every request, for reproducibility. That fails twice over with the pinned setup:

- **The SDK refuses it.** `anthropic==2.14.0` (in `requirements-lock.txt`) has no `temperature` argument, so `client.messages.create(..., temperature=0.0)` raises `TypeError: Messages.create() got an unexpected keyword argument 'temperature'` before anything is sent.
- **The model refuses it.** Claude Sonnet 5.5, the default `EVAL_MODEL`, rejects `temperature`, `top_p` and `top_k` with a 400 error (Anthropic's Sonnet 5.5 migration guide), so sending it in the request body would not have worked either.

The `TypeError` was then caught by `run()`'s `except Exception` handler ("a crash is a result, not a stop") and recorded as `failure = "tool error: TypeError"`, item after item. So `--mode llm` would have reported every item as a wrong answer from Claude, when Claude was never asked. The two tests of the LLM mode used a fake client that accepts any keyword, so they passed.

### Fix

- **No sampling parameter is sent.** What the model does accept is pinned and logged instead, so a change of API default cannot change a run: `thinking: {"type": "between_tools"}` (the lowest thinking setting; `EVAL_THINKING`) and `output_config: {"effort": "high"}` (the API's default, now explicit; `EVAL_EFFORT`). `EVAL_TEMPERATURE` is sent only when set, for an older model that accepts it.
- **A failed request stops the run.** It raises `LLMRequestError`, and `run()` exits with the error and the settings to check, instead of scoring. MCP tool errors are still scored, as before.
- **Tests:** one sends a request through the real, pinned `anthropic` client (with a local mock transport) and checks the request body; before the fix it failed with the `TypeError` above. The other gives the harness a client that rejects every request and checks that the run stops without scoring; before the fix, no exit happened and the item was scored.

### Effect on committed outputs

None. No live `--mode llm` run was ever made with the HW10 harness (`AI_USE.md`), and the key result uses no LLM. The documents that said "LLM calls use temperature 0" (`README.md`, `REPRODUCIBILITY.md`, `hw8/README.md`) are corrected. A live run with a key is still needed to confirm the settings against the API.

## Bug 10: maps at the edge of the 30–60° window were dropped when the mean field is off the box axis

| | |
|---|---|
| **Found** | 10 Dec 2026, while grading the AREPO runs (Stage B) |
| **Failure mode** | **Silent failure.** The grade is computed from fewer maps than intended, with no warning. |
| **File** | `evaluate.py`, `grade()` (the window `TILT_MIN - TOL <= true tilt <= TILT_MAX + TOL`, `TOL = 0.5` deg); first met in `grade_arepo_alexis.py` |
| **Origin** | AI-drafted (Week 7 `evaluate.py`). `TOL` was sized for the Cho-ENO and Athena++ cubes, whose mean field lies on a box axis to within 1e-6 deg. |
| **Status** | Fixed in `grade_arepo_alexis.py`; test `test_grade_arepo_window_uses_applied_tilt` in `test_stageb_alexis.py` |

### What went wrong

The window was applied to the *true* tilt, measured from the cube's actual mean field. In the AREPO runs the mean field is up to 0.69° off the box axis (B10: the map rotated by 60° has a true tilt of 60.69°; B1: the 30° map has 29.45°). With 0.5° of slack, these maps fell outside the window: the B10 gravity-off grade was computed from 2 maps instead of 3 (median error +15.5° instead of +7.8°), with no message.

### Fix

`grade_arepo_alexis.py` selects the maps by the tilt the cube was rotated by (30, 45, 60° in the pre-registered analysis), and still measures each error against the true tilt. Every pre-registered AREPO grade now uses 3 maps; the test checks this, and that the B10 60° map's true tilt is above 60.5°.

### Effect on committed outputs

None on the key result: every Cho-ENO and Athena++ map's true tilt equals its applied tilt to within 1e-6°, so the same maps are selected either way. The AREPO grades were made with the fix from the start.

## Bug 11: the AREPO step of `rebuild_alexis.py` crashed after its work, in a fresh project folder

| | |
|---|---|
| **Found** | 10 Dec 2026, on the author's computer, running Stage B in a new folder |
| **Failure mode** | **Late crash.** About 40 minutes of estimates were computed, then lost: `FileNotFoundError` when writing `cache/arepo_results.csv`. |
| **File** | `rebuild_alexis.py`, `step_arepo()` |
| **Origin** | AI-drafted (HW10). The step had only been run in the old project folder, where `cache/` existed. |
| **Status** | Fixed (the step creates `cache/`); test `test_rebuild_arepo_step_creates_cache_folder` in `test_stageb_alexis.py`, shown to fail before the fix |

### Effect on committed outputs

None: the step was rerun after creating the folder, and its output is committed as `results/arepo/arepo_results_alexis.csv`.
