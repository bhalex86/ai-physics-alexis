# How AI tools were used in this project

PHYS 7440, B. Alexis. The project uses AI in two different roles, which are kept apart:

1. **AI as the subject of the study.** Claude Sonnet 5.5 answers questions through the read-only MCP server, and the project measures whether it reports the tools' numbers faithfully (`hw8/evaluation_protocol_alexis.md`). Claude does no physics in that role: every number comes from a tool call with a signed verification ID.
2. **AI as a coding and writing assistant.** Claude (Anthropic) drafted the code and documentation; the author directed it, ran everything, and checked the results. This file documents that role.

## Which Claude, when, for what

| Model (API identifier) | Interface | When | Used for |
|---|---|---|---|
| Claude Opus 5.5 (`claude-opus-5-5`) | Claude app (claude.ai), with its code workspace | October–November 2026: the physics scripts through HW10 | First drafts of all the project code and documentation (table below); code review; debugging. The three HW10 review-fix commits `93957f1`, `dda9bfa` and `5825895` carry a `Co-Authored-By: Claude Opus 5.5` line. |
| Claude Sonnet 5.5 (`claude-sonnet-5-5`) | Claude app (claude.ai), with its code workspace | 8–9 December 2026: the Week 11 peer review and Week 12 audit | The review fixes and the first draft of `REVIEW_RESPONSES.md`. Each of those commits carries a `Co-Authored-By: Claude Sonnet 5.5` line. This is also the model studied in role 1; in this role it ran no scoring trials. |
| Claude Opus 5.5 (`claude-opus-5-5`) | Claude app (claude.ai), with its code workspace | 9–10 December 2026: Week 13 | The fresh download script, the AREPO gridding and Stage B grading scripts, the documentation updates after the rebuild, and bugs 10 and 11. Those commits carry a `Co-Authored-By: Claude Opus 5.5` line. The downloads, the CATS rebuild and the AREPO runs were run by the author on her own computer. |

Opus 5.5 was the model mostly used in October–November, from the author's record; earlier commits carry no `Co-Authored-By` line, so the model of an individual earlier change is not recorded.

## Who wrote what

| Files | Origin |
|---|---|
| Physics: `firstmap_b.py`, `rotate_maps.py`, `evaluate.py`, `monte_carlo.py`, `measure_turbulence.py`, `sensitivity.py`, `prepare_arepo.py`, `check_arepo.py` | AI-drafted; checked by the author against Chen et al. (2019) (see below) |
| MCP server: `mcp_server_alexis.py`, `verify.py`, `build_db.py`, `make_sample_data.py` | AI-drafted; tested by the author in Claude Desktop |
| Pipeline (HW9): `data_pipeline_alexis.py`, `lab_notebook_alexis.ipynb`, `rebuild_alexis.py` | AI-drafted |
| Observability and checks (HW10): `obs_logging_alexis.py`, `trace_alexis.py`, `make_key_result_alexis.py`, `check_full_rebuild_alexis.py`, `check_env_alexis.py`, `review_checks_alexis.py`, `check_p0_athena_alexis.py`, `sweep_turbulence_alexis.py` | AI-drafted |
| Evaluation (HW8): `hw8/eval_harness.py` | The course's Week 8 harness, adapted by AI |
| Evaluation (HW8): `hw8/make_ground_truth.py`, `hw8/score_desktop.py`, `hw8/baseline_alexis.ipynb` | AI-drafted |
| Tests: `test_*.py` | AI-drafted; every bug's regression test was run against the code before its fix, to see it fail |
| Review fixes (December): `make_figures_alexis.py`, `.env.example`, `provenance_manual_alexis.json`, the `reproduce`, `figures` and `architecture` Make targets | AI-drafted (Claude Sonnet 5.5) |
| Week 13: `download_data_alexis.sh`, `grid_arepo_alexis.py`, `grade_arepo_alexis.py`, `test_stageb_alexis.py`, the `arepo` Make target | AI-drafted (Claude Opus 5.5); run by the author on her computer |
| Documentation: `README.md`, `REPRODUCIBILITY.md`, `BUG_LOG.md`, `PHYSICS_REVIEW_alexis.md`, `docs/`, `hw8/*.md` | AI-drafted, edited by the author (several `README.md` and `AI_USE.md` commits were made directly on GitHub) |

**What the author did:** chose the question, the method, the simulations and the pre-registered success criteria (proposal, 15 October 2026); directed each change; ran the code on her own computer and in Claude Desktop; and checked the results as listed below. `BUG_LOG.md` gives the origin of each bug.

## How AI-written work was checked

- **Tests:** 123 offline tests (`make test`), including physics invariants that hold regardless of the code (`test_physics_alexis.py`: Chen eqs. 7–10, the eq. 8 ceiling, geometry invariance) and a regression test for every bug in `BUG_LOG.md`, each shown to fail before its fix.
- **Against the paper:** every implemented equation was compared with Chen et al. (2019), eqs. 1–10 and Table A1, and the Monte Carlo test reproduces their Table 1 (`monte_carlo.py`).
- **Reproduction:** `make check-reproducible`, and a fresh clone in a new virtual environment reproduces the committed result (tables byte for byte, figure pixel for pixel).
- **Traceability:** every number in the review documents is either read from the committed cache or recomputed by `review_checks_alexis.py` (output committed in `results/`).
- **Things the AI could not check:** the CATS archive was not reachable from its session, so the HW10 method has not yet been run on the CATS data (`make rebuild`), and the LLM harness has never made a live request (no API key in that session). Since the Week 11 review it is tested with the real `anthropic` client against a local mock server (BUG_LOG.md, bug 9), which checks what is sent but not what the API accepts.

## Rules followed

- No API key or signing key was ever given to an AI tool. `.env`, `~/.cats_mcp_key`, `planted_failures.json` and `audit_log.jsonl` are git-ignored, and a scan of the full git history found none of them and no key strings.
- During the Claude Desktop scoring runs, Claude gets only the `cats-tilt` MCP server: no web search, no filesystem connector, memory off (see `hw8/README.md`), because the HW8 answer key is public on GitHub.
