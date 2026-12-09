# Review responses

PHYS 7440, Bianca Alexis. These are my responses to two reviews of branch `week10observability` at commit `8935ff0`:

- the **Week 11 peer review** by Zunaira Arif;
- the **Week 12 reproducibility audit** by Tavleen Kainth (3 December 2026).

The fixes are the five commits after `8935ff0`, listed below. Claude Sonnet 5.5 drafted them and I checked them (see `AI_USE.md`). After the fixes, `make test` gives 116 passed and 1 skipped, and `make reproduce` reproduces the key result exactly in a fresh clone.

| Commit | What it does | Answers |
|---|---|---|
| `74e4ff8` | `make reproduce`, figure targets, `.env.example`, manual provenance, shell blocks that work in zsh | A1, B2; audit items 1–5 |
| `b316dad` | the terminal summary shows the signed error and no repeated rows | A4, A5 |
| `1a62d92` | the harness sends no `temperature`, and stops when a request fails (bug 9) | B1, B2 |
| `d378a9c` | how to get Python 3.13; the key result is labelled as the pipeline 1.0 cache | A2, C1; audit item 1 |
| `d090176` | AI models, interfaces and dates; who wrote what; the origin of each bug | D1, D2 |

**Fixed** means implemented, with the commit. **Open** means planned, with what it still needs. **No change** comes with the reason.

---

## Week 11 peer review (Zunaira Arif)

Thank you for reproducing the result from scratch on a Mac. A1 and B1 are both problems I could not have found from my own setup.

### Blocking issues

1. **The README block stalls zsh** (A1): **Fixed** in `74e4ff8`.
2. **`temperature` is refused by `claude-sonnet-5-5`** (B1): **Fixed** in `1a62d92`. One live call is still to do.

### A1. `README.md:32–33`, comments in the copy-paste block [blocking]: Fixed in `74e4ff8`

I moved every comment out of the shell blocks, as you proposed. The explanations are now in the text around the blocks. This covers `README.md:90–91` as well, and the same pattern in `hw8/README.md` and `docs/`. I also replaced a placeholder clone line in `docs/mcp_server.md` that contained an apostrophe.

**Test.** I fed the old and new "Reproduce it" blocks to an interactive zsh 5.9 with its default options. The old block stops at `quote>` and never reaches `pip install` or `make`. The new block runs every line.

### A2. `README.md:32`, no way to get Python 3.13 [suggestion]: Fixed in `74e4ff8` and `d378a9c`

- A **Requirements: Python 3.13** line now sits above the commands, and the venv step calls `python3.13` explicitly.
- If `python3.13` is not found, the README gives three routes: Homebrew, the python.org installer, or the `conda create -n py313 python=3.13` command you used.
- `make check-env` already printed the Python version next to the reference (`python 3.13.18 (reference 3.13)`, with `DIFFERENT` when they differ), and `--strict` fails on a mismatch. The README's command table now says so.

### A3. `Makefile:34–39`, hash check before grading [praise]: No change

Thank you.

### A4. `make_key_result_alexis.py:324`, terminal prints only |error| [suggestion]: Fixed in `b316dad`

Each summary line now gives both values, for example `median err= -19.0 |err|= 19.0`. This changes only the terminal output: the tables and the figure are byte- and pixel-identical to the committed ones.

### A5. Ten "extended" rows identical to the pre-registered rows [question]: Fixed in `b316dad`

**Answer:** they are identical because the cache has not yet been rebuilt with the HW10 method (5° tilts, every snapshot), so the extended analysis has no extra data yet. The script now prints an extended row only when it differs from its pre-registered row. Until the rebuild, it prints one line in place of the ten:

```
extended       10 rows identical to the pre-registered rows above, not repeated: the cache has not yet been rebuilt with the HW10 method (see 'Extension' in results/tilt_recovery_grades_alexis.md)
```

### B1. `hw8/eval_harness.py:131`, `temperature` sent to `claude-sonnet-5-5` [blocking]: Fixed in `1a62d92`; the live check is Open

You were right, and the problem was worse than the comment suggests. The pinned `anthropic==2.14.0` has no `temperature` argument at all. Every request raised `TypeError: Messages.create() got an unexpected keyword argument 'temperature'` before anything was sent.

`run()` also treats any exception as a scored failure. So a live run would have finished normally and reported every item as a wrong answer from Claude (`tool error: TypeError`), when Claude was never asked. That makes it a silent failure, now logged as **bug 9** in `BUG_LOG.md`.

Your four steps:

1. **Send `temperature` only when the model accepts it.** Done. None is sent by default. `EVAL_TEMPERATURE` is sent only if set, for an older model, through the request body (the SDK has no argument for it).
2. **Pin the settings that can be set.** Done:
   - thinking is `between_tools`, the lowest thinking setting (`EVAL_THINKING`);
   - effort is `high`, the API's default made explicit (`EVAL_EFFORT`).

   Both are written into every `anthropic.messages.create` log line. Anthropic's migration guide does not say that these settings reduce variability, so the documents describe them as *pinned*, not as low-variability.
3. **Update the documents.** Done: `REPRODUCIBILITY.md` ("The LLM"), `README.md` ("How results are checked"), `hw8/README.md` and the harness docstring now say that temperature cannot be set for this model.
4. **Make one real call with a key.** **Open.** It needs my API key, and I will run it before Week 13. My Week 8 answer key predates the 26 November method change, so I will rebuild it first. Otherwise the scores, though not the API check, could be wrong.

**Also changed:** a failed request now raises `LLMRequestError`, and the run stops with the error and the settings to check. MCP tool errors are still scored, as before. Two new tests cover this:

- `test_eval_harness_request_is_accepted_by_the_real_sdk` sends a request through the real, pinned client to a local mock server and checks the request body;
- `test_eval_harness_stops_when_requests_fail` gives the harness a client that rejects every request and checks that nothing is scored.

Both tests fail on the old harness.

### B2. `.gitignore:24`, no `.env.example` [suggestion]: Fixed in `74e4ff8` and `1a62d92`

`.env.example` lists:

- `ANTHROPIC_API_KEY`, which command needs it, and where to get one;
- `GITHUB_TOKEN`, as Tavleen asked;
- the harness settings `EVAL_MODEL`, `EVAL_THINKING`, `EVAL_EFFORT` and `EVAL_TEMPERATURE`, with their defaults.

### B3. `test_observability_alexis.py:29`, secret search [praise]: No change

Thank you for checking the history as well.

### C1. `README.md:24`, the key result comes from the pipeline 1.0 cache [question]: label Fixed in `d378a9c`; the rebuild is Open

**Answer:** yes, the CATS rebuild is planned before Week 13. It needs the four CATS runs, about 1 GB, which are on my computer.

`make check-full-rebuild CATS_DATA=<folder> ADOPT=1` replaces the cache, `provenance_alexis.json` and `results/` only if two builds are identical and the raw files are the same ones. It also clears the bug-1 URL. If any number moves, I will update the README table in the same commit.

Until then, the key-result paragraph and the table heading both say **pipeline 1.0 cache** and point to "Pending rebuild".

### C2. Trace from `README.md:15` to `evaluate.py:49` [praise]: No change

Thank you.

### C3. `evaluate.py:7–10`, the pre-registered test alone would pass the turbulent runs [suggestion]: No change to the repository

As you note, the README already says this, in the first bullet under "Key result". I will carry it into the paper's results section. The paper will state that the turbulent runs (+6.1°, +9.0°) pass the pre-registered median-error test and fail only the slope test added in Week 7. The paper draft is not in the repository yet.

### D1. `AI_USE.md:6`, assistant model not named [suggestion]: Fixed in `d090176`

A new table, "Which Claude, when, for what", gives each AI role's model, API identifier, interface and dates:

- **Claude Opus 5.5** (`claude-opus-5-5`), in the Claude app, from October to November 2026, for the project code and documentation;
- **Claude Sonnet 5.5** (`claude-sonnet-5-5`), in the Claude app, on 8–9 December 2026, for these review fixes.

The table also notes that Sonnet 5.5 is the model studied in role 1, and that it ran no scoring trials in this role.

### D2. `AI_USE.md:8`, unresolved mark; AI-written code not identified [suggestion]: Fixed in `d090176`

1. **The unresolved line** is removed, and nothing in the file is left to confirm.
2. **A "Who wrote what" table** gives the origin of the main files. In short, all the code was drafted by Claude and checked by me. The table also says what I did myself (the question, method, simulations and pre-registered criteria) and how the code was checked.
3. **Every `BUG_LOG.md` entry** now has an **Origin** row, and a line at the top says that every bug was in AI-drafted code or documentation.

### D3. `AI_USE.md:16`, "Things the AI could not check" [praise]: No change, apart from an update

I kept the section and updated it for bug 9: the harness is now tested with the real client against a mock server, but it has still never made a live request.

---

## Week 12 reproducibility audit (Tavleen Kainth)

Thank you for auditing both branches and for the exact commands and hashes, which made each item quick to check.

### Item 1, clone test (FAIL)

- **The default branch holds the Week 2 project:** **Open.** Before Week 13, I will merge `week10observability` into `main` through a pull request on GitHub, so that a plain clone gets the project.
- **No `make reproduce`:** **Fixed** in `74e4ff8`. It runs `result`, `figures` and `check-reproducible`, and the README's first command block ends with it.
- **Inline `#` comments fail in zsh:** **Fixed** in `74e4ff8`, as in A1 above, and tested in an interactive zsh.
- **The Python version appears only in a comment:** **Fixed** in `74e4ff8` and `d378a9c`, as in A2 above.

### Item 2, figure provenance (PARTIAL): Fixed in `74e4ff8`

- **The two notebook figures.** `make_figures_alexis.py` now holds the plotting code from notebook cells 15 and 21, with matplotlib reset to its defaults. It runs as `make figures`, which `make reproduce` calls.
- **The committed PNGs** were regenerated by the script. Their content is unchanged (side by side, only the text rendering differs), and two runs give byte-identical files.
- **The Graphviz diagram.** `make architecture` redraws `hw8/architecture_alexis.png` and `.pdf` from the `.dot` file.
- **The README "Figures" table** names the script and function for each figure rather than line numbers, which go stale with the next edit.

### Item 3, data provenance (PARTIAL)

- **`stageAB_results.csv`:** partly **Fixed** in `74e4ff8`. Its entry is in `provenance_manual_alexis.json`, with your SHA-256 (`f149acb9…bc1ac5`).
  - The generating step is marked *to confirm*. The committed file lacks the Athena++ rows that `rebuild_alexis.py` would now write, so it predates the current script. The entry will be updated after the next `make rebuild`.
  - The entry is in a separate file because `ADOPT=1` regenerates `provenance_alexis.json`.
- **AREPO snapshots:** **Open.** The two entries are in `provenance_manual_alexis.json`. I will fill in their URL, download date and SHA-256 from my copies before Week 13.
- **The bug-1 404 URL:** **Open.** It is cleared by the CATS rebuild, as in C1 above.

### Item 4, secret hygiene (PARTIAL): Fixed in `74e4ff8` and `1a62d92`

`.env.example` lists `ANTHROPIC_API_KEY` and `GITHUB_TOKEN`, with which command needs each and where to get each, as well as the harness settings (B2 above).

### Item 5, output stability (PASS): suggestion adopted in `74e4ff8`

The README now says that `make reproduce` rewrites the tracked `results/key_result_run_alexis.jsonl` and can rewrite the PNGs, so `git status` may not be clean afterwards.

---

## Still open, planned before Week 13

| What | Comment | Needs |
|---|---|---|
| Merge `week10observability` into `main` | audit item 1 | a pull request on GitHub (it merges with no conflicts) |
| CATS rebuild: `make check-full-rebuild CATS_DATA=<folder> ADOPT=1` | C1; audit item 3 | the CATS cubes, on my computer |
| AREPO URL, date and SHA-256 | audit item 3 | my AREPO files |
| One live `--mode llm` call | B1, step 4 | my API key; rebuild the answer key first |
| The pre-registered-test sentence in the paper | C3 | the paper draft |
