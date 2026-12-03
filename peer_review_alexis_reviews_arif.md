# Peer review: Bianca Alexis reviews Zunaira Arif

- **Reviewer:** Bianca Alexis
- **Repository:** [ZunairaArif44/ai-physics-arif](https://github.com/ZunairaArif44/ai-physics-arif), branch `main`
- **Commit reviewed:** `acd742c47304d76b53862131d158dc2504ca0dcc`
- **Did I try to run it?** Yes, on my MacBook Air (Python 3.14.7), on 1 Dec 2026.
- **Result:** the Week 10 result worked and matched yours exactly: Claude alone 4/20, AI pipeline 20/20. But I had to add some setup steps myself, and the Week 9 instructions didn't work for me as written.

## Ratings

| Category | Rating (0–3) | Why |
|---|---|---|
| A. Running it from the README | 2 | It works, but the README skips the first steps (getting the code and setting up Python). |
| B. Randomness and API keys | 3 | Very well handled. No keys are in the repo. |
| C. Tracing the numbers | 2 | The numbers trace back to the data, but the "Claude alone" test was given a smaller word limit than the AI pipeline. |
| D. AI use statement | 2 | Clear and honest, but it doesn't say which files the AI wrote. |

## Blocking issues

1. **`week09/README.md:57–65`: the instructions can't be followed from scratch.** They start with `cd ~/Downloads/week07`, but nothing says to download the code first, and that folder doesn't exist until you do. **Fix:** start the instructions with the download and setup steps (see comment A1).
2. **`week08/baseline_arif.ipynb`, code cell 9, line 7: the comparison isn't fair.** "Claude alone" could only write 400 tokens per answer, but the AI pipeline could write 1024. Some of Claude's answers just stop in the middle. **Fix:** rerun "Claude alone" with the same 1024-token limit (see comment C1).

## Top 3 things to talk about

1. The README needs a "start from nothing" version of the instructions (A1, A2).
2. The 400-token limit on "Claude alone" may be part of why it scored only 4/20 (C1).
3. Running the result script changes your saved result files (A4).

## What works well

- The Week 10 result reproduced exactly on my computer.
- `REPRODUCIBILITY.md` and `BUG_LOG.md` are very clear and well organized.
- Saving the AI's answers so the result can be rerun without an API key is a great idea.
- The ethics statement is honest about its limits.

---

# Comments

## A. Running it from the README

**A1. `week09/README.md:57–65`**
**[blocking]** I tried the "How to run (Mac, Terminal)" steps and got stuck on the first line. They start with `cd ~/Downloads/week07` and `source .venv/bin/activate`, but there's no step before that to download the code or create the `.venv`. **Why it matters:** someone new can't get started at all. **Suggested fix:** replace the block with this:
```bash
cd ~/Downloads
git clone https://github.com/ZunairaArif44/ai-physics-arif.git
cd ai-physics-arif/week07
python3 -m venv .venv
source .venv/bin/activate
cd ../week09
pip install -r requirements.txt
python data_pipeline_arif.py
```

**A2. `week10/README.md:16–19`**
**[suggestion]** The Week 10 instructions have the same gap. They say to run `pip install -r requirements.txt`, but not to make a virtual environment first, and they don't say which Python version to use. **Why it matters:** on many Macs, `pip install` won't work without a virtual environment. **Suggested fix:** add `python3 -m venv .venv` and `source .venv/bin/activate` before the install line, and add "Tested with Python 3.14".

**A3. `week09/README.md:67`**
**[suggestion]** When I ran `python data_pipeline_arif.py`, I got a lot of `WARNING MISSING |t|` lines and "missing fields logged: 17". I thought it had failed. Lines 47–53 explain that these warnings are normal, but the "How to run" part doesn't. **Why it matters:** people can't tell a normal run from a broken one. **Suggested fix:** add one sentence under the code: "You will see about 17 MISSING warnings. This is normal."

**A4. `week10/run_result_arif.py:176`**
**[suggestion]** Running the result script saves over your committed files in `results/`. After I ran it, `results/RESULT_arif.md` no longer said your result came from your live run on 24 Nov. It named my run instead. **Why it matters:** after one run, there's no record of where your original result came from. **Suggested fix:** save new runs to a different folder, for example `out/`.

**A5. `week10/README.md:34`**
**[question]** I ran `make check` inside `week09/` and got `No rule to make target 'check'`. I later realized the `Makefile` is only in `week10/`. Could the top-level README say that the `make` commands only work from `week10/`?

## B. Randomness and API keys

**B1. `week10/agent_arif.py:196–200`**
**[praise]** Saving the AI's answers and keeping the old ones, instead of overwriting them, means anyone can rerun the result without an API key. This is a really good idea.

**B2. `week10/agent_arif.py:57–70`**
**[suggestion]** There is no `.env.example` file showing where the API key goes, and the rubric asks for one. **Suggested fix:** add a file `week10/.env.example` containing the line `ANTHROPIC_API_KEY=`.

## C. Tracing the numbers

**C1. `week08/baseline_arif.ipynb`, code cell 9, line 7**
**[blocking]** "Claude alone" had `max_tokens=400`, but the AI pipeline had 1024 (`week10/agent_arif.py:42`). When I printed Claude's saved answers, 4 of them (G19, G21, G23, G24) stop in the middle of the math, and all 12 data answers are blank. **Why it matters:** part of the 4/20 score may come from the word limit, not from Claude being worse without tools. **Suggested fix:** rerun the 20 "Claude alone" questions with `max_tokens=1024`. If there's no time, add a sentence to `week10/README.md` line 53 saying that some answers were cut off by the limit.

**C2. `week10/logs/run_20261124T215606Z_live.jsonl:1`**
**[suggestion]** The log of your main run says `"git_commit": "UNKNOWN"`, so nobody can tell which version of the code made the result. **Suggested fix:** commit your changes before the live run, and check that the log shows a real commit ID.

## D. AI use statement

**D1. `week11/ethics_statement_arif.md:9–16`**
**[praise]** You name both AI models with their exact versions and explain what each one did. That makes it easy to check.

**D2. `week11/ethics_statement_arif.md:18`**
**[suggestion]** You say "nearly all of the Python code was AI-drafted", but not which files. **Why it matters:** readers need to know which code to double-check. **Suggested fix:** add a short list of the main files, each marked "written by AI", "AI then edited by me" or "written by me".

**D3. `week11/ethics_statement_arif.md:28`**
**[question]** You say your slopes (3.5–4.6) agree with H1's 3.86 ± 0.34. Do your slopes have error bars? 4.6 seems a bit far from 3.86 without them.

---

*How I used AI: I ran all the commands and checks in this review myself on my Mac. I used Claude (Anthropic, Claude Opus 5.5, in the Claude app) to help me read the code, write the terminal commands and word these comments. I checked every comment against my own results.*
