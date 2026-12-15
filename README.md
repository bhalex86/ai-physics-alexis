# Weeks 11–12 deliverables (PHYS 7440, Bianca Alexis)

This branch holds my Week 11 and Week 12 course deliverables. The final project (code, paper, claim trace) is on branch `week13`, tagged `v1.0-final`; the course's list of required contents for that tag does not include these files, so they are kept here.

## Files and where the course plan asks for them

| File | Course requirement | Notes |
|---|---|---|
| `ethics_statement_alexis.md` | HW11: save as `ethics_statement_<lastname>.md` | Also on branch `HW11` as `ethics_statement_.md` |
| `peer_review_alexis_reviews_arif.md` | HW11: a PR review on the partner's repository, or a structured markdown document | My review of Zunaira Arif's repository (`ai-physics-arif`, commit `acd742c`) |
| `reproducibility_audit_alexis_reviews_kainth.md` | Week 12 Meeting 2: the completed checklist as a PR review or a structured markdown file | My audit of Tavleen Kainth's repository |
| `REVIEW_RESPONSES.md` | HW11/HW12: responses to every comment received, committed to the project repository | **This is the current version.** The copy on `week13` (and in tag `v1.0-final`) is older: it still lists C3 as open and says `main` holds the final version |
| `results_draft_alexis.tex`, `results_fig1_alexis.pdf` | HW12 item 1: draft results section and its figure | Compile with `pdflatex results_draft_alexis.tex` (the figure must be in the same folder) |
| `reading_group_summary_alexis.md` | HW12 item 2: commit to the **course** repository | A copy is kept here; the graded copy goes in the course repository |
| `reviewer_response_alexis.md` | HW12 item 3: two skeptical reviewer comments with rebuttals | |
| `limitations_alexis.tex` | HW12 item 4: limitations section | Compile with `pdflatex limitations_alexis.tex` |
| `self_audit_checklist_alexis.md` | HW12 item 6: the five-item audit run on my own repository | Audited tag `v1.0-final` from a fresh clone of `week13` |

## Still open

- **A plain `git clone` gets an old `main`.** The final version is on `week13` / tag `v1.0-final`; use `git clone -b week13 https://github.com/bhalex86/ai-physics-alexis.git` or `git checkout v1.0-final` after cloning. (Self-audit item 1, PARTIAL.)
- **One live `--mode llm` call** of the evaluation harness (Week 11 review comment B1, step 4) needs my API key and a rebuilt answer key; see `REVIEW_RESPONSES.md`.

## AI use

The results draft and its figure, the limitations section, the reviewer responses and the self-audit were drafted with Claude Opus 5.5 from the paper and the repository's committed files, and reviewed by me; the self-audit's commands were run by Claude on a fresh clone. See `AI_USE.md` on `week13` for the project as a whole.
