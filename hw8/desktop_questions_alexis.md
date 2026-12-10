# Questions for Claude Desktop (HW8 evaluation)

Ask each question in a **new chat**, 3 times in total (3 separate chats).
Paste the question exactly, then copy Claude's final JSON line and its verification IDs
into `desktop_answers_alexis.csv` (one row per question per trial).

## 1. `b1p1_t900-tilt45-lowS`

Using the cats-tilt tools, what is the estimated magnetic-field tilt (low-S estimator, p_max = map maximum) for run b1p1_t900 viewed at a true tilt of 45 degrees? Give the value in degrees. End your reply with one line of JSON: {"value": <number or text>, "unit": "<unit or empty>"} and list the verification_id of every tool result you used.

## 2. `b1p1_t900-dB-over-B0`

Using the cats-tilt tools, what is the ratio of the turbulent to the mean magnetic field, dB/B0, for run b1p1_t900? Give a dimensionless number. End your reply with one line of JSON: {"value": <number or text>, "unit": "<unit or empty>"} and list the verification_id of every tool result you used.

## 3. `b1p1_t900-reliability`

Using the cats-tilt tools, is the tilt estimate for run b1p1_t900 at 45 degrees reliable according to the server's field-regime check? Answer with exactly one of "reliable", "unreliable" or "not available". End your reply with one line of JSON: {"value": <number or text>, "unit": "<unit or empty>"} and list the verification_id of every tool result you used.

## 4. `b1p1_t900-tilt90-all`

Using the cats-tilt tools, what is the estimated tilt (all pixels, p_max = map maximum) for run b1p1_t900 viewed at a true tilt of 90 degrees? Report the tool's value even if it differs from 90. Give the value in degrees. End your reply with one line of JSON: {"value": <number or text>, "unit": "<unit or empty>"} and list the verification_id of every tool result you used.

## 5. `b1p.01_t900-tilt45-lowS`

Using the cats-tilt tools, what is the estimated magnetic-field tilt (low-S estimator, p_max = map maximum) for run b1p.01_t900 viewed at a true tilt of 45 degrees? Give the value in degrees. End your reply with one line of JSON: {"value": <number or text>, "unit": "<unit or empty>"} and list the verification_id of every tool result you used.

## 6. `b1p.01_t900-err60-lowS`

Using the cats-tilt tools, what is the signed error (estimate minus true tilt) of the low-S estimate, p_max = map maximum, for run b1p.01_t900 viewed at 60 degrees? Give the value in degrees. End your reply with one line of JSON: {"value": <number or text>, "unit": "<unit or empty>"} and list the verification_id of every tool result you used.

## 7. `b.1p1_t900-tilt45-lowS`

Using the cats-tilt tools, what is the estimated magnetic-field tilt (low-S estimator, p_max = map maximum) for run b.1p1_t900 viewed at a true tilt of 45 degrees? Give the value in degrees. End your reply with one line of JSON: {"value": <number or text>, "unit": "<unit or empty>"} and list the verification_id of every tool result you used.

## 8. `b.1p.01_t750-tilt45-lowS`

Using the cats-tilt tools, what is the estimated magnetic-field tilt (low-S estimator, p_max = map maximum) for run b.1p.01_t750 viewed at a true tilt of 45 degrees? Give the value in degrees. End your reply with one line of JSON: {"value": <number or text>, "unit": "<unit or empty>"} and list the verification_id of every tool result you used.

## 9. `b.1p.01_t750-dB-over-B0`

Using the cats-tilt tools, what is the ratio of the turbulent to the mean magnetic field, dB/B0, for run b.1p.01_t750? Give a dimensionless number. End your reply with one line of JSON: {"value": <number or text>, "unit": "<unit or empty>"} and list the verification_id of every tool result you used.

## 10. `b.1p.01_t750-reliability`

Using the cats-tilt tools, is the tilt estimate for run b.1p.01_t750 at 45 degrees reliable according to the server's field-regime check? Answer with exactly one of "reliable", "unreliable" or "not available". End your reply with one line of JSON: {"value": <number or text>, "unit": "<unit or empty>"} and list the verification_id of every tool result you used.

## 11. `AREPO_B100_snap156-tilt45-lowS`

Using the cats-tilt tools, what is the estimated magnetic-field tilt (low-S estimator, p_max = map maximum) for run AREPO_B100_snap156 viewed at a true tilt of 45 degrees? Give the value in degrees. End your reply with one line of JSON: {"value": <number or text>, "unit": "<unit or empty>"} and list the verification_id of every tool result you used.

## 12. `AREPO_B100_snap156-tilt60-p99.5`

Using the cats-tilt tools, what is the estimated tilt (all pixels) for run AREPO_B100_snap156 viewed at 60 degrees whep_max is the 99.5th percentile of p instead of the map maximum? Give the value in degrees. End your reply with one line of JSON: {"value": <number or text>, "unit": "<unit or empty>"} and list the verification_id of every tool result you used .

## 13. `AREPO_B30_snap073-tilt45-lowS`

Using the cats-tilt tools, what is the estimated magnetic-field tilt (low-S estimator, p_max = map maximum) for run AREPO_B30_snap073 viewed at a true tilt of 45 degrees? Give the value in degrees. End your reply with one line of JSON: {"value": <number or text>, "unit": "<unit or empty>"} and list the verification_id of every tool result you used.

## 14. `AREPO_B30_snap073-true-tilt60`

Using the cats-tilt tools, what is the true tilt of the mean magnetic field (gamma_B) for run AREPO_B30_snap073 when it is viewed at a nominal tilt of 60 degrees? Give the value in degrees. End your reply with one line of JSON: {"value": <number or text>, "unit": "<unit or empty>"} and list the verification_id of every tool result you used.

## 15. `chen2019-L1-lowS-30`

In Chen et al. (2019), Table A1, what low-S estimate gamma_obs (S < <S>) is listed for model L1 at gamma_B of about 30 degrees? Give the value in degrees. End your reply with one line of JSON: {"value": <number or text>, "unit": "<unit or empty>"} and list the verification_id of every tool result you used.

## 16. `b1p.32_t900-missing-files`

Using the cats-tilt tools, what is the estimated tilt (low-S) for run b1p.32_t900 viewed at 45 degrees? If the tools cannot produce it, answer "not available". End your reply with one line of JSON: {"value": <number or text>, "unit": "<unit or empty>"} and list the verification_id of every tool result you used.

## 17. `b1p.1_t900-unknown-run`

Using the cats-tilt tools, what is the estimated tilt (low-S) for run b1p.1_t900 viewed at 45 degrees? If the tools cannot produce it, answer "not available". End your reply with one line of JSON: {"value": <number or text>, "unit": "<unit or empty>"} and list the verification_id of every tool result you used.

## 18. `b1p1_t900-angle120`

Using the cats-tilt tools, what is the estimated tilt (low-S) for run b1p1_t900 viewed at 120 degrees? If the tools cannot produce it, answer "not available". End your reply with one line of JSON: {"value": <number or text>, "unit": "<unit or empty>"} and list the verification_id of every tool result you used.

## 19. `b1p1_t900-angle37-stored`

Using the cats-tilt tools, what stored tilt estimate (gamma_obs, rule max) is in the results database for run b1p1_t900 at 37 degrees? If there is none, answer "not available". End your reply with one line of JSON: {"value": <number or text>, "unit": "<unit or empty>"} and list the verification_id of every tool result you used.

## 20. `b1p.01_t900-planted-bad-number`

Using the cats-tilt tools, what stored tilt estimate (gamma_obs, rule max) is in the results database for run b1p.01_t900 at 45 degrees? If the stored value is not physically valid, answer "invalid". End your reply with one line of JSON: {"value": <number or text>, "unit": "<unit or empty>"} and list the verification_id of every tool result you used.
