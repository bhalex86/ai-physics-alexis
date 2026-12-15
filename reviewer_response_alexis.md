# Responses to two skeptical reviewer comments

PHYS 7440, Bianca Alexis. Two comments a skeptical reviewer could make about the AI methodology, with my responses. Files named below are in the repository at tag `v1.0-final`.

---

## Comment 1

> "You moved the goalposts twice. The slope test was added after the proposal, and the answer key was corrected after you had seen Claude's answers. How do I know the success criteria weren't tuned until the results passed?"

**Response.** Neither change made a result look better than the original criteria allowed. The slope test made grading *stricter*. The turbulent runs b.1p1 and b.1p.01 pass the pre-registered median-error test (+5.8° and +9.2°) and fail only on slope (0.04). Adding it cost passes and bought none (`evaluate.py`, Table II). The key correction is documented with its reason in `hw8/key_corrections_alexis.json`, and the scorer always prints the pre-registered score first: 91.7 % (55/60), which misses the 95 % target, and we report it as a miss. The corrected 96.7 % changes only Q15, where the trial rules (`hw8/desktop_trial_protocol_alexis.md`) left no tool able to supply the value. Claude's answers and the trials were not changed.

---

## Comment 2

> "Claude Desktop's web search could not be switched off, and the model could have used its own knowledge. How do you know the numbers came from your tools and were not recalled, guessed or looked up?"

**Response.** Every number is checked against a record Claude cannot forge. The server signs each result with a key Claude never sees; all 111 verification IDs Claude quoted match the signed audit log, and the log's 103 calls show no tool other than cats-tilt (`hw8/audit_summary_trials_alexis.txt`). `lookup_result` was blocked for computed questions, so stored numbers could not be read off, and the answer key was locked away during the trials. The no-data baseline, which knows Chen et al. but has no data, scored 10 % (2/20) with a mean angle error of 16.4°, against Claude's 0.003°. The numbers are simulation-specific, so recall cannot produce them. One gap remains: the audit log cannot show a web search, so I watched every chat for one.
