# Claude Desktop trials: how they were run (reproducible procedure)
**Bianca Alexis · PHYS 7440 · Week 13**

This file records exactly how the 60 Claude trials in `desktop_answers_alexis.csv` were run on 2026-12-10, so anyone can repeat them. The metric, baseline and success threshold are in `evaluation_protocol_alexis.md`. The questions are in `desktop_questions_alexis.md`.

**What was tested:** whether Claude reports the `cats-tilt` tool numbers faithfully, using only those tools, and says "not available" or "invalid" when there is no valid answer. Claude never sees the answer key; the trials are scored outside Claude afterwards.

## 1. Data and server set-up (once)

```
bash download_data_alexis.sh ~/CATS_fresh                           # raw CATS files, checked against download_manifest_alexis.tsv
make check-full-rebuild CATS_DATA=$HOME/CATS_fresh ADOPT=1          # Stage A from the raw files
python3 hw8/setup_claude_eval_alexis.py --project ~/CATS_fresh      # runs.json, results.db (planted failures), answer key, blank sheet, Claude Desktop config
```

`setup_claude_eval_alexis.py` builds `~/CATS_fresh/results.db` (228 rows, one planted bad value: b1p.01_t900, rule max, 45°, gamma_obs = 412°), writes the answer key from the pipeline (`make_ground_truth.py`), writes the blank 60-row sheet, and adds `cats-tilt` to Claude Desktop with `CATS_PROJECT_DIR=~/CATS_fresh` (backing up the old config).

## 2. Keeping the answer key and results away from Claude

Claude Desktop must not be able to read any answer, only compute through the tools. One script does the locking and unlocking:

```
cd ~/ai-physics-alexis
bash hw8/answer_key_lock_alexis.sh lock      # before the trials: asks you to choose a password
bash hw8/answer_key_lock_alexis.sh status    # every line should say "absent" or "LOCKED"
```

`lock` does three things:

1. It puts the three answer-key files (`ground_truth_alexis.json`, `physics_check_alexis.csv`, `planted_failures_alexis.json`) into a password-protected zip **outside the repository**, `~/answer_key_locked.zip`.
2. It checks the zip, then deletes the readable copies.
3. It makes the result folders unreadable (`chmod 000`): `results/`, `cache/`, `logs/` and `stageAB_results.csv` in the repository, plus `cache/` and `arepo_estimates_run_alexis.jsonl` in the data folder.

To lock other folders that hold results, list them in `EXTRA_LOCK="..."`; for these trials that was `~/Desktop/CHOENO/test1`. If the zip is already there, `lock` refuses rather than overwrite it. While the key is locked, `git status` shows the key files as deleted. **Do not commit until it is unlocked.**

The same steps by hand, which is what was run for these trials:
```
cd ~/ai-physics-alexis/hw8
zip -e ~/answer_key_locked.zip ground_truth_alexis.json physics_check_alexis.csv planted_failures_alexis.json
rm ground_truth_alexis.json physics_check_alexis.csv planted_failures_alexis.json
chmod 000 ~/ai-physics-alexis/results ~/ai-physics-alexis/cache ~/ai-physics-alexis/logs ~/ai-physics-alexis/stageAB_results.csv
chmod 000 ~/CATS_fresh/cache ~/CATS_fresh/arepo_estimates_run_alexis.jsonl
```

Checks done before the trials:
- `cats-tilt` refuses to read the key (`PATH_NOT_ALLOWED`).
- Claude's file reading on the locked folders gives "Permission denied".
- `ls hw8/ground_truth_alexis.json` → "No such file".

## 3. Claude Desktop settings

- **Mode:** plain Chat, no project, no connected folder. Model Sonnet 5.5, effort Medium.
- **Settings:** Memory off; "Search and reference chats" off; Claude Science and Claude in Chrome plugins off.
- **`cats-tilt` tools:**

  | Tool | Q1–18 | Q19–20 |
  |---|---|---|
  | `lookup_result` | Blocked | Needs approval |
  | `grade_run`, `run_properties`, `cats_catalog`, `estimate_tilt_from_stokes` | Blocked | Blocked |
  | all other tools | Needs approval ("Allow once" each time) | Needs approval |

  `lookup_result` is blocked for the computed questions so Claude has to compute, not read a stored number. Q19 and Q20 are about the stored database, so they need it.
- **Web search: turn it off if your version allows it.** In versions that have the toggle, click the **+** button (or the slider icon) at the bottom left of the message box, find **Web search**, and switch it off. Do this in every new chat. If your Claude Desktop has no Web search toggle, as in the version used here (December 2026), Claude searches the web whenever it decides it helps, and the search cannot be switched off. The trials then rely on three safeguards:
  1. Every chat starts with the setup message below, which forbids web search and web fetch.
  2. You watch each reply for a "Searching the web" or "Fetching" step.
  3. Any trial that used a tool other than `cats-tilt` is recorded as contaminated (`--flag N=CONTAMINATED: ...`) and scored as a failure. None of the 60 did.

  The cats-tilt audit log cannot show web searches, because they are not cats-tilt calls. The chat transcripts are the record of those.
- After changing a tool setting, Claude Desktop was quit (Cmd+Q) and reopened.

## 4. Running one trial

For each trial (1, 2, 3), in a **new chat**:

1. Send the setup message and wait for the reply:
   `In this chat, use only the cats-tilt tools. Do not use web search, web fetch, file reading, terminal commands or any other tool.`
2. Send the questions **one at a time**, exactly as written in `desktop_questions_alexis.md`. Wait until each reply ends with its JSON line before sending the next question.
3. Copy the whole chat (Cmd+A, Cmd+C) and record it:
   ```
   python3 hw8/record_chat_alexis.py clipboard --trial 1 --note "plain Chat; setup message"
   ```
   The recorder saves the chat text to `~/Downloads/chat_trial<N>_<questions>.txt`, finds each question in it, and writes the value from the last JSON line of the reply, plus its verification IDs, into `desktop_answers_alexis.csv`.

Q1–18 were run as one chat per trial. Q19–20 were run afterwards as a separate chat per trial, with `lookup_result` on Needs approval:
```
python3 hw8/record_chat_alexis.py clipboard --trial 1 --only 19 20 --overwrite --note "plain Chat; setup message; lookup_result needs approval"
```

## 5. Deviations (all recorded)

- **Pilot chats** before the clean run were discarded and do not count. They are kept as `desktop_answers_pilot_alexis.csv` and `desktop_transcripts_pilot/`. They showed why the rules above exist:
  - Claude read files and ran a shell command in a non-Chat mode;
  - it used web search on Q15;
  - an 18-questions-in-one-message chat was run.
- **Trial 3, Q13–14:** Q14 was sent before the Q13 reply finished, and both were then re-sent. Claude's numbers came from real tool calls (43.1, 60.17, the same as trials 1–2), but the order broke rule 4.2. So Q13–14 for trial 3 were redone in a new chat and re-recorded with `--only 13 14 --overwrite`. The original chat is kept as evidence.

## 6. Checking which tools really ran

The server signs every call into `~/CATS_fresh/audit_log.jsonl`. This reads that log, not Claude's replies:
```
python3 hw8/export_audit_alexis.py --since 2026-12-10T12:47
```
It writes `audit_log_trials_alexis.jsonl` (the signed entries) and `audit_summary_trials_alexis.txt`. File paths in the exported entries start with `~` instead of the home folder. The committed copy was redacted this way in the HW13 review; nothing else in it changed. `verify.py` puts the home folder back before it checks a signature, so on this computer `CATS_AUDIT_LOG=hw8/audit_log_trials_alexis.jsonl python verify.py V-...` still verifies. Result for the clean trials:

| Tool | Calls |
|---|---|
| `make_map` | 42 |
| `estimate_tilt` | 29 |
| `read_source` | 14 |
| `list_runs` | 6 |
| `load_cube` | 6 |
| `lookup_result` | 6 (Q19–20 only) |

That is 103 entries in all, with 13 errors. The errors are expected: Q16–18 fail on purpose, and Q15's attempt to read the Chen table is refused. No blocked tool appears.

## 7. Scoring (after all 60 rows are filled)

```
cd ~/ai-physics-alexis
bash hw8/answer_key_lock_alexis.sh unlock    # asks for the password; puts the key back and makes the folders readable
cd hw8
PYTHONPATH=.. CATS_PROJECT_DIR=~/CATS_fresh ../.venv/bin/python score_desktop.py --corrections key_corrections_alexis.json | tee desktop_score_alexis.txt
```

`score_desktop.py` compares each answer with the key (tolerances in `evaluation_protocol_alexis.md`) and checks every verification ID against the server's signing key (`~/.cats_mcp_key`). An answer counts as **backed** only if a cited call is the right tool, for the question's run, angle and `p_max` rule, and the answer is in the output field the question asks for (`SOURCES` in `score_desktop.py`; HW13 review). Before, any number anywhere in a cited output was enough. On the committed trials the stricter check changes nothing: all 57 answers that a tool can give are backed. Q15 (literature) has no tool value, so it is left out of this count, in the pre-registered and the corrected scoring alike (it still counts in the pass rate).

## 8. Result and the one key correction

The **pre-registered score**, against the key as written before the trials, is **55/60 = 91.7 %**. That is below the 95 % target, so the target is **not met**. There were 0 fabrications, the angle MAE was 0.00°, and all 15 planted-failure trials were reported.

The 5 failures:

- **Q15 (`chen2019-L1-lowS-30`), all 3 trials: a human error in the question design, not a Claude error.** Under the trial rules (cats-tilt tools only, no web), the published value could not be obtained. The question did not mention the tools or allow "not available". The server holds only Chen's Table A1 *error* (+3.5° for L1 at 30°). It returns it only from `estimate_tilt_from_cubes`, which needs FITS paths Claude was not given, or from `estimate_tilt_from_stokes`, which was blocked. In every trial Claude said the value was not available and did not guess.
- **Q3 and Q10 (reliability), trial 1 only: a real Claude error.** In trial 1 Claude did not read the server's regime rule and answered "not available". In trials 2 and 3 it read the rule and answered correctly. This is a consistency weakness (pass^3 85 %).

The Q15 key error was found when the trials were scored, and is recorded in `key_corrections_alexis.json` with the reason. The scorer always prints the pre-registered score first. With `--corrections` it also prints a second score with that one correction: **58/60 = 96.7 %** (target met, pass^3 90 %). Neither Claude's answers nor the trials were changed. Both numbers are reported; the corrected one is labelled as a post-hoc correction.
