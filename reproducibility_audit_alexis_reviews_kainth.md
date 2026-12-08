# Reproducibility audit: SNRCat (PWN CW search MCP server)

## Reproducibility audit summary

- Auditor: Alexis
- Author / repository: Tavlen Kainth, `SNRCat` (audited from `SNRCat copy.zip`, plus the separate `HOW_TO_RUN.md`)
- **Source of the audited copy:** a zip file of the GitHub repository's contents, not a `git clone`. The zip contains no `.git` directory, so the commit SHA and git history (item 4) could not be checked. Files ignored by git could also be in the zip, and files tracked by git could be missing from it. Item 1 was therefore run on the unzipped folder in a fresh venv instead of a fresh clone.
- Commit audited (SHA): **not available.** The zip has no `.git` directory (`git rev-parse HEAD` → `fatal: not a git repository`). The committed `results/key_result_meta.json` records `6d4538410e3b24fc0820dda58ef7f2d90c6e425c`, but that is the commit of the 2026-11-19 run, not of this snapshot.
- Date: 2026-12-08
- Environment: macOS 15.6.1 (arm64), Python 3.14.7 (python.org build), fresh venv: yes, API key: not needed (key result uses no LLM). Python 3.11 was not available on the audit machine. README asks for 3.11, and `HOW_TO_RUN.md` says 3.11 or newer, including 3.14.
- Reproduction wall-clock time: `pip install -r requirements.txt` 17 s (wheels cached), `make key-result` 37 s (first run) and 31 s (rerun)

| # | Item | Rating | One-sentence justification | Evidence (command + output, or file:line) |
|---|---|---|---|---|
| 1 | Clone test | **PARTIAL** | Install and `make key-result` complete, but there is no `make reproduce`, and on a python.org macOS Python the live baseline fails silently with SSL errors until `SSL_CERT_FILE` is set. | `make reproduce` → `No rule to make target 'reproduce'`; `make key-result` exits 0 but prints `baseline accuracy: not run`. `logs/key_result_run.jsonl`: `URLError … CERTIFICATE_VERIFY_FAILED` ×8 |
| 2 | Figure provenance | **PARTIAL** | `results/key_result.png` maps cleanly to a script and make target, but `baseline_comparison_kainth.png` is written only from a notebook cell, isn't committed and isn't wired into any make target. The paper draft wasn't in the bundle, so the full figure list can't be confirmed. | `make_key_result.py:135` `fig.savefig(path)` ← `:175` ← `Makefile:7-8 key-result`; `lab_notebook_kainth.ipynb:795` `plt.savefig("baseline_comparison_kainth.png")` |
| 3 | Data provenance | **PARTIAL** | `provenance_kainth.json` covers SNR.csv, the arXiv feeds and PDFs with URL, date and sha256, and every spot-check matched. The ground-truth labels and the live baseline queries aren't covered, though, and a reproduction run refreshes the cache without updating the provenance file. | SNR.csv, all 30 feed hashes and one downloaded PDF match (below). After `make key-result`, only 21 of 30 cached feeds match provenance |
| 4 | Secret hygiene | **PARTIAL** | No real secrets are in the tree, notebooks or logs, but `.env.example` and `.gitignore` are missing although the README and two scripts tell users to copy `.env.example`. Git history couldn't be checked because the bundle has no `.git`. | `grep` hits only dummy fixtures in `test_tool_logging.py:78-81`; `ls -a` shows no `.env*` or `.gitignore`; `README.md:35` `cp .env.example .env` |
| 5 | Output stability | **PARTIAL** | The key numbers match the README exactly (`key_result.csv` and `.png` are byte-identical), but the documented test result (`OK (skipped=1)`) fails on Python 3.14, which `HOW_TO_RUN.md` says is supported. The committed `key_result_meta.json` is also stale, and there is no checksum file. | `make test` → `FAILED (errors=33, skipped=1)`; sha256 of `key_result.csv` before and after: `e03106f4…186673e` (match) |

---

## Item 1: Clone test (PARTIAL)

Checklist:

- [x] Python version stated (`README.md:23`: 3.11, key result made with 3.11.17).
- [~] `requirements.txt` pins versions, **except `pint`** (`requirements.txt:15`, unpinned; `eval_harness.py` imports it).
- [x] Install completes in a fresh venv (Python 3.14.7, exit 0, `install.log` clean).
- [~] There is no `make reproduce`. The documented equivalent is `make key-result` (`README.md:337`, `Makefile:7`).
- [~] It runs without edits, but on python.org Python for macOS the baseline half fails quietly (see below).
- [?] Can't tell whether it regenerates all figures, because the paper draft wasn't in the bundle (see item 2).
- [x] No hardcoded absolute paths were hit. The only one is in a stored notebook output (`lab_notebook_kainth.ipynb:136`, `file:///Users/tavleenkainth/…`), which doesn't affect running.

The first failure point:

```
$ make key-result            # exit 0
baseline accuracy: not run
pipeline accuracy: 8/8 = 100.0%  (95% Wilson CI (67.6, 100.0))   (threshold 87.5%)

$ grep baseline_abstract_search logs/key_result_run.jsonl | head -1
… "error_code": "URLError", "message": "<urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate (_ssl.c:1082)>"
```

What causes it:

- `make_key_result.py:68` uses `urllib.request`, which on python.org macOS builds has no CA bundle unless "Install Certificates.command" was run.
- The pipeline side uses `httpx`, which ships `certifi`, so it succeeds. The result is a run that half-works.
- The script prints `baseline accuracy: not run`, the same text as `--offline`, rather than "8 of 8 not scored: request failed", because `make_key_result.py:197-200` adds that note only when `0 < m < n`.

The workaround I could infer, which turned it into a full success:

```
$ SSL_CERT_FILE=$(python -m certifi) make key-result
baseline accuracy: 3/8 = 37.5%  (95% Wilson CI (13.7, 69.4))
pipeline accuracy: 8/8 = 100.0%  (95% Wilson CI (67.6, 100.0))   (threshold 87.5%)
```

Other discrepancies:

- `requirements.txt:3` refers to a `gw_triage/` sub-project that isn't in the bundle.
- `HOW_TO_RUN.md` and `run_kainth.py` aren't mentioned in `README.md`.
- `HOW_TO_RUN.md` isn't inside the project folder.

## Item 2: Figure provenance (PARTIAL)

| Figure | Script:line of savefig | Make target | Committed | Regenerated by my run |
|---|---|---|---|---|
| `results/key_result.png` (embedded at `README.md:332`) | `make_key_result.py:135` (called from `:175`) | `key-result` (`Makefile:7-8`) | yes | yes: mtime changed to 2026-12-08 12:03:41, and sha256 `6ae09196…873df` is identical to the committed file |
| `baseline_comparison_kainth.png` (listed in `README.md:308`) | `lab_notebook_kainth.ipynb:795` (notebook cell only) | **none** | **no** | no |

- I couldn't check which figures the paper draft uses, because no draft was in the bundle. If the draft uses only `key_result.png`, this item becomes PASS.
- `baseline_kainth.ipynb` "was not re-executed" (`README.md:346`). Any figure taken from it would have no reproducible generator.

## Item 3: Data provenance (PARTIAL)

Data sources the code reads, checked against `provenance_kainth.json`:

| Source | Read at | Covered? |
|---|---|---|
| `SNR.csv` (SNRcat export) | `pwn_mcp_server.py:194`, pipeline | ✅ URL, access date, sha256, encoding, transformations |
| arXiv Atom API feeds (pipeline) | `data_pipeline_kainth.py:172` | ✅ 37 requests with URL, timestamp and sha256 |
| arXiv PDFs | `data_pipeline_kainth.py`, `pwn_mcp_server.py:641` | ✅ 51 papers with URL, timestamp and sha256 |
| `ground_truth_kainth.json` (labels transcribed from ApJ doi:10.3847/1538-4357/ae6263) | `make_key_result.py:146`, `eval_harness.py:210` | ❌ Each item has a `source` string, but the provenance file has no entry, access date or hash |
| Live baseline arXiv queries | `make_key_result.py:68` | ❌ Not cached and not hashed. The baseline numbers can't be traced to a response |
| `.arxiv_text_cache/*.txt` (MCP server's text cache) | `pwn_mcp_server.py:661` | ❌ Not listed (the server's own cache, separate from SQLite) |

Spot-checks (all matched):

```
$ shasum -a 256 SNR.csv
e5b8e9dc7aaff4f51618443528695e8c492063f1f59fa8cc66deeadd24b6ba26   # = provenance + README:55

$ curl -sL https://arxiv.org/pdf/2111.15116v2 | shasum -a 256
138e4d7e79687a918da1aa846f25d6c5b490450735768584b9efab1d515d79fe   # = provenance arxiv_pdfs[2111.15116v2]

feeds in pipeline_cache.sqlite (pristine copy): sha256(xml) == provenance for 30/30
module_sha256 of data_pipeline_kainth.py: 8f10a003…d20d130 (matches)
```

Gaps that still hold:

- **Provenance goes stale on reproduction.**
  - `make key-result` calls `dp.ingest_arxiv` (`make_key_result.py:152`), which re-fetches feeds older than `CACHE_TTL_DAYS=7` (`data_pipeline_kainth.py:91`).
  - It does not rewrite `provenance_kainth.json`.
  - After my run, only 21 of 30 cached feeds still matched provenance, and 9 had been re-fetched on 2026-12-08. The key-result numbers didn't change this time.
- **Provenance environment differs from the pinned one.** It records Python 3.10.12, httpx 0.29.0 and pymupdf 1.28.2 (the peer reviewer's environment). `requirements.txt` pins httpx 0.28.1 and pymupdf 2.0.

## Item 4: Secret hygiene (PARTIAL)

```
$ grep -rnaE "sk-ant-|sk-[A-Za-z0-9_-]{20,}|ghp_…|AKIA…|Bearer …|api[_-]?key\s*[:=]\s*['\"]…" .
test_tool_logging.py:78-81   sk-ant-abcdef… / sk-ant-zzzzzz…   ← dummy fixtures for the redaction test
__pycache__/test_tool_logging.cpython-310.pyc   (same fixtures, compiled)
```

- [x] There are no real keys in the tree, `logs/*.jsonl`, `results/*`, the notebook outputs or `pipeline_cache.sqlite`.
- [?] **Git history: not checked.** The bundle has no `.git`, so `git log --all -p -G…` couldn't be run.
- [ ] **`.env` is not git-ignored.** There is no `.gitignore` at all, although the zip does include other dotfiles (`.DS_Store`, `.arxiv_text_cache/`).
- [ ] **`.env.example` is missing.** Three places refer to it:
  - `README.md:35`
  - `check_temperature.py:39` (`Copy .env.example to .env`)
  - `eval_harness.py:220`
- [x] A missing key gives a clear message:

  ```
  $ python eval_harness.py --mode llm --server pwn_mcp_server.py --truth ground_truth_kainth.json
  ANTHROPIC_API_KEY not set. Add it to a .env file, or use --mode tool.
  ```

Variables the code reads:

- `ANTHROPIC_API_KEY` and `EVAL_MODEL`. These two should go in `.env.example`.
- `SNRCAT_CSV`, `ARXIV_API_URL`, `HTTP_TIMEOUT`, `ARXIV_PDF_URL`, `PDF_TIMEOUT`, `ARXIV_FULLTEXT_BUDGET`, `ARXIV_TEXT_CACHE`, `ARXIV_RATE_DELAY`, `CACHE_TTL_DAYS`, `PIPELINE_DB`, `PROVENANCE_JSON`, `TOOL_LOG` and `LIVE_TESTS`. These are optional and mostly documented at `README.md:94-103`. `CACHE_TTL_DAYS`, `PIPELINE_DB`, `PROVENANCE_JSON` and `TOOL_LOG` are not in that table.

Separately, `__pycache__/` (with `.pyc` files from Python 3.10) is committed.

## Item 5: Output stability (PARTIAL)

| Output | Documented value | Obtained |
|---|---|---|
| Baseline accuracy | `3/8 = 37.5%` (`README.md:342`) | `3/8 = 37.5%`, CI (13.7, 69.4) ✅ (after the SSL fix; without it, `not run`) |
| Pipeline accuracy | `8/8 = 100.0%` | `8/8 = 100.0%`, CI (67.6, 100.0) ✅ |
| `results/key_result.csv` pipeline column | "should match exactly" | **Whole file byte-identical**: `e03106f4d7dcbf73a74c332a2afc7487ecb22495bacf269f5d8e33092186673e` before and after ✅ |
| `results/key_result.png` | no checksum | byte-identical, `6ae09196e1f4…873df` ✅ |
| `SNR.csv` sha256 | `e5b8e9dc…24b6ba26` | match ✅ |
| `query_snrcat` default count | 87; 26 with `known_age_only` (`README.md:132,154`) | 87 / 26 ✅ |
| `eval_harness.py --mode tool` | none documented | `pass rate [all]: 8/8` |
| `make test` | `Ran 64 tests … OK (skipped=1)` (`README.md:386-387`, `HOW_TO_RUN.md:115`) | ❌ `FAILED (errors=33, skipped=1)` on 3.14 |
| `results/key_result_meta.json` | committed | ❌ Changed. The committed copy (2026-11-19) predates the current code: it lacks `baseline_scored`, `pipeline_scored`, the `*_ci95_wilson_pct` fields and `baseline_unscored`, and it is 12 days older than `SNR.csv` |

All 33 test errors have the same cause:

```
test_mcp_server.py:98  return asyncio.get_event_loop().run_until_complete(coro)
RuntimeError: There is no current event loop in thread 'MainThread'.
```

Changing that line to `return asyncio.run(coro)` gives `Ran 64 tests … OK (skipped=1)` on 3.14 (I verified this on a scratch copy). The README asks for 3.11, so this may pass there. But `HOW_TO_RUN.md:21` explicitly lists 3.14, and `run_kainth.py:75` will use any Python 3.11 or newer.

Nondeterminism is well documented in `REPRODUCIBILITY.md`: LLM sampling, arXiv drift and timestamps. However:

- `REPRODUCIBILITY.md` table row 4 still says `python check_temperature.py` is **"[not yet run — run before submitting]"**.
- `results/temperature_check.json` doesn't exist, so the claim that the API rejects `temperature` is still unbacked.
- Running `make_key_result.py --offline` overwrites the committed `key_result.csv` with `baseline=not_run`, which leaves the working tree dirty.

---

### Required fixes (every PARTIAL and FAIL)

1. **Item 1: no `make reproduce`.** Add `reproduce: key-result` (or `reproduce: test key-result`) to the `Makefile` and name it in the README.
2. **Item 1: silent baseline failure on macOS python.org Python.**
   - Use `httpx` (already a dependency, ships certifi) in `abstract_search` instead of `urllib`, or pass `ssl.create_default_context(cafile=certifi.where())`.
   - Make `make_key_result.py` print `0 of 8 scored: request failed` and exit non-zero when every baseline request errors.
3. **Item 1: unpinned dependency.** Pin `pint==0.26.2` (the version that resolved here) in `requirements.txt`. Remove the `gw_triage/` comment or include that folder.
4. **Item 1 / docs: launcher isn't documented.** Move `HOW_TO_RUN.md` into the repo and link it, and `run_kainth.py`, from the README.
5. **Item 2: notebook-only figure.**
   - Either drop `baseline_comparison_kainth.png` from `README.md:308`, or generate it from a script that a make target calls.
   - Add a "Figures" table to the README (figure → script → make target) that matches the paper draft.
6. **Item 3: uncovered data sources.**
   - Add a `ground_truth_kainth.json` entry to the provenance file (DOI, table name, transcription date, sha256 of the file).
   - Record the live baseline queries: cache each response and its sha256, as the pipeline already does.
   - Either list `.arxiv_text_cache/` or note that it's a regenerable cache.
7. **Item 3: provenance drifts on reproduction.** Have `make_key_result.py` call the pipeline's provenance writer after `ingest_arxiv`. Alternatively, run it with an "offline pipeline, live baseline" mode so that reproduction doesn't silently re-fetch the cache.
8. **Item 4: missing `.env.example` and `.gitignore`.**
   - Commit `.env.example` with `ANTHROPIC_API_KEY=` (get one at console.anthropic.com → API Keys; only needed for `eval_harness.py --mode llm` and `check_temperature.py`) and `EVAL_MODEL=claude-sonnet-5-5`.
   - Commit a `.gitignore` covering `.env`, `.venv/`, `__pycache__/`, `.DS_Store` and `pipeline_run.log`, and delete the committed `__pycache__/`.
   - Share the repository with its `.git` so the history can be audited.
9. **Item 5: tests fail on Python ≥ 3.14, and the docs are inconsistent.**
   - Change `test_mcp_server.py:98` to `asyncio.run(coro)`.
   - Make `README.md` and `HOW_TO_RUN.md` state the same supported Python range.
   - Fix the test count: `requirements.txt:5` says 63, `README.md:386` says 64.
10. **Item 5: stale outputs and missing checksums.**
    - Recommit `results/key_result_meta.json` from the current code.
    - Add `checksums.sha256` for `results/key_result.csv` and `SNR.csv` (run `sha256sum -c checksums.sha256` as part of `make reproduce`).
    - Run `check_temperature.py`, or remove the "[not yet run]" claim.

### Item for the round-robin share-out

**Item 1, the silent baseline failure.** On a fresh python.org Python on macOS, `make key-result` exits 0 and the pipeline half succeeds, but all 8 baseline arXiv requests fail with `SSL: CERTIFICATE_VERIFY_FAILED`. The output reads `baseline accuracy: not run`, so a stranger can't reproduce the paper's 37.5% baseline and gets no clear error.

To fix it, switch `abstract_search` (`make_key_result.py:68`) to `httpx`, which already works in the same run, and fail loudly when 0 of 8 baseline requests succeed. With `SSL_CERT_FILE=$(python -m certifi)`, the full result reproduces byte-for-byte.
