# Review responses

PHYS 7440, Bianca Alexis. These are my responses to two reviews of branch `week10observability` at commit `8935ff0`:

- the **Week 11 peer review** by Zunaira Arif;
- the **Week 12 reproducibility audit** by Tavleen Kainth (3 December 2026).

The fixes are the commits after `8935ff0`, listed below: five on `week10observability` (8–9 December, drafted by Claude Sonnet 5.5), then two on `week13` (10 December: the rebuild from the raw CATS files, which I ran on my computer, and Stage B, drafted by Claude Opus 5.5). I checked all of them (see `AI_USE.md`). On `week13` (tag `v1.0-final`), `make test` gives 147 passed and 1 skipped, and `make reproduce` reproduces the key result in a fresh clone.

| Commit | What it does | Answers |
|---|---|---|
| `74e4ff8` | `make reproduce`, figure targets, `.env.example`, manual provenance, shell blocks that work in zsh | A1, B2; audit items 1–5 |
| `b316dad` | the terminal summary shows the signed error and no repeated rows | A4, A5 |
| `1a62d92` | the harness sends no `temperature`, and stops when a request fails (bug 9) | B1, B2 |
| `d378a9c` | how to get Python 3.13; the key result is labelled as the pipeline 1.0 cache | A2, C1; audit item 1 |
| `d090176` | AI models, interfaces and dates; who wrote what; the origin of each bug | D1, D2 |
| `e9148c3` | the cache and key result rebuilt from a fresh download of the raw CATS files | C1; audit items 1 and 3 |
| `283f016` | README with the rebuilt numbers; provenance of every AREPO snapshot; download script and manifest; Stage B (AREPO, gravity off vs on) | C1; audit item 3 |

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

**Answer:** they were identical because the cache had not yet been rebuilt with the HW10 method (5° tilts), so the extended analysis had no extra data. Since the rebuild (`e9148c3`) the extended rows use every 5° tilt and differ from the pre-registered ones, so all ten are printed again. Before it, the script printed one line in place of the ten:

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
4. **Make one real call with a key.** **Still open.** I spent the time before Week 13 on the CATS rebuild and Stage B, which the key result depends on. The call needs my API key, and my Week 8 answer key predates the 26 November method change, so it must be rebuilt first; otherwise the scores, though not the API check, could be wrong. Until then the paper reports no live LLM scores.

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

### C1. `README.md:24`, the key result comes from the pipeline 1.0 cache [question]: Fixed in `e9148c3` and `283f016`

**Answer:** it is now rebuilt from the raw files. On 10 December I downloaded every raw file again into an empty folder (`download_data_alexis.sh`, which records each file's URL, time and SHA-256 in `download_manifest_alexis.tsv`) and ran `make check-full-rebuild CATS_DATA=<folder> ADOPT=1`:

- the two builds are identical;
- all five raw inputs have the SHA-256 stored in the 17 November cache, so the old result was made from the same files;
- the current method moves the estimates by at most 2.9°;
- the rebuilt cache and result were adopted (`e9148c3`), which also replaced the bug-1 URL.

The conclusion is unchanged. The README table (`283f016`) now gives −1.6° and −2.0° (slope 0.75–0.82) for the two moderate runs, +5.8° and +9.2° for the turbulent runs, and −19.0° (slope 0.61) for Athena++.

### C2. Trace from `README.md:15` to `evaluate.py:49` [praise]: No change

Thank you.

### C3. `evaluate.py:7–10`, the pre-registered test alone would pass the turbulent runs [suggestion]: Fixed in `96e50e7`

As you note, the README already said this, in the first bullet under "Key result". The paper now says it too (`paper/paper_final_alexis.tex`, Results, Sec. III A, added in `96e50e7`): the turbulent runs (+9.2° and +5.8° after the rebuild) pass the original median-error test, but their slopes (0.04) show that the estimate says nothing about the tilt, and the slope test correctly fails them.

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

- **The default branch holds the Week 2 project:** **Open:** the final version is on `week13` (tagged `v1.0-final`); `main` still holds an older version, so a plain clone needs `git checkout v1.0-final`. Merging `week13` into `main` fixes this.
- **No `make reproduce`:** **Fixed** in `74e4ff8`. It runs `result`, `figures` and `check-reproducible`, and the README's first command block ends with it.
- **Inline `#` comments fail in zsh:** **Fixed** in `74e4ff8`, as in A1 above, and tested in an interactive zsh.
- **The Python version appears only in a comment:** **Fixed** in `74e4ff8` and `d378a9c`, as in A2 above.

### Item 2, figure provenance (PARTIAL): Fixed in `74e4ff8`

- **The two notebook figures.** `make_figures_alexis.py` now holds the plotting code from notebook cells 15 and 21, with matplotlib reset to its defaults. It runs as `make figures`, which `make reproduce` calls.
- **The committed PNGs** were regenerated by the script. Their content is unchanged (side by side, only the text rendering differs), and two runs give byte-identical files.
- **The Graphviz diagram.** `make architecture` redraws `hw8/architecture_alexis.png` and `.pdf` from the `.dot` file.
- **The README "Figures" table** names the script and function for each figure rather than line numbers, which go stale with the next edit.

### Item 3, data provenance (PARTIAL)

- **`stageAB_results.csv`:** **Fixed** in the HW13 review fixes (14 Dec). The file was regenerated from the current results; it holds exactly the 228 rows of the Claude trial database, and rebuilding `results.db` from it reproduces every `lookup_result` in the signed trial log, row ids included. Its generating step and new SHA-256 (`805046be…0d92482`) are in `provenance_manual_alexis.json`; the old file (`f149acb9…bc1ac5`, pre-HW10) is recorded there as the previous version.
  - The entry is in a separate file because `ADOPT=1` regenerates `provenance_alexis.json`.
- **AREPO snapshots:** **Fixed** in `283f016`. All eight raw snapshots (four runs, gravity off and on) were downloaded again on 10 December; `provenance_manual_alexis.json` gives each one's URL, date and SHA-256, and `download_manifest_alexis.tsv` the exact download time. The two older entries (the archive's 512³ uniform files) now give their URLs; their download date and SHA-256 were never recorded, and they are superseded by the raw snapshots for the Stage B result.
- **The bug-1 404 URL:** **Fixed** in `e9148c3`, by the CATS rebuild (C1 above).
- **Every other raw file:** the fresh download's manifest also lists the 16 CATS Cho-ENO cubes, whose SHA-256 match those in the committed cache.

### Item 4, secret hygiene (PARTIAL): Fixed in `74e4ff8` and `1a62d92`

`.env.example` lists `ANTHROPIC_API_KEY` and `GITHUB_TOKEN`, with which command needs each and where to get each, as well as the harness settings (B2 above).

### Item 5, output stability (PASS): suggestion adopted in `74e4ff8`

The README now says that `make reproduce` rewrites the tracked `results/key_result_run_alexis.jsonl` and can rewrite the PNGs, so `git status` may not be clean afterwards.

---

## Still open

| What | Comment | Needs |
|---|---|---|
| One live `--mode llm` call | B1, step 4 | my API key; rebuild the answer key first |
| A plain clone gets the final version | audit item 1 | merge `week13` into `main` |
