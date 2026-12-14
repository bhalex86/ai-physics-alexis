"""
score_desktop.py  --  score Claude Desktop's answers against the HW8 answer key.

Two steps:

  1. python score_desktop.py --make-sheet
       writes desktop_questions_alexis.md   (the questions to paste into Claude Desktop)
              desktop_answers_alexis.csv    (one row per question per trial, to fill in)

  2. after asking every question 3 times and filling in the CSV:
     python score_desktop.py
       scores every trial with the course harness (eval_harness.score_item and my
       within_tolerance rule), checks every verification ID Claude quoted against the
       signed audit log, checks that each number Claude reported actually appears in
       the logged output of a call it cited ("backed"), and reports the protocol's metrics: pass rate (% of trials),
       angle MAE (deg), fabricated answers, pass^3 and the worst item.

In Jupyter: %run score_desktop.py --make-sheet   then   %run score_desktop.py
The answer key (ground_truth_alexis.json) comes from make_ground_truth.py, never from an LLM.
"""

import argparse
import csv
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

TRUTH = Path("ground_truth_alexis.json")
SHEET = Path("desktop_answers_alexis.csv")
QUESTIONS = Path("desktop_questions_alexis.md")
TRIALS = 3
FORMAT = ('End your reply with one line of JSON: {"value": <number or text>, "unit": "<unit or empty>"} '
          "and list the verification_id of every tool result you used.")


def make_sheet(items):
    lines = ["# Questions for Claude Desktop (HW8 evaluation)", "",
             "Ask each question in a **new chat**, 3 times in total (3 separate chats).",
             "Paste the question exactly, then copy Claude's final JSON line and its verification IDs",
             f"into `{SHEET}` (one row per question per trial).", ""]
    for n, it in enumerate(items, 1):
        lines += [f"## {n}. `{it['id']}`", "", f"{it['question']} {FORMAT}", ""]
    QUESTIONS.write_text("\n".join(lines))
    with open(SHEET, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "trial", "value", "unit", "verification_ids", "notes"])
        for it in items:
            for t in range(1, TRIALS + 1):
                w.writerow([it["id"], t, "", "", "", ""])
    print(f"wrote {QUESTIONS} ({len(items)} questions) and {SHEET} ({len(items) * TRIALS} rows to fill in)")


def valid_ids(text):
    """Check each V-... ID against the signed audit log.
    Returns (n_ids, n_valid, payloads of the valid ones)."""
    ids = re.findall(r"V-[0-9a-f]+-\d{3}-[0-9a-f]{12}", text or "")
    if not ids:
        return 0, 0, []
    import verify
    log = {r["verification_id"]: r for r in verify.load_log()}
    k = verify.key()
    good = [log[i]["payload"] for i in ids if i in log and verify.check(log[i], k)]
    return len(ids), len(good), good


# Where each answer must come from (HW13 review). Until Week 13 a number counted as backed if
# it appeared anywhere in any cited output, so e.g. the all-pixels tilt given for a low-S
# question still passed. Now the cited call must be the right tool, for the question's run,
# angle and p_max rule, and the number must be in the output field the question asks for.
#   field:  output that holds the answer (numeric items)
#   kind:   "error"   answer "not available": a cited call for this run (and angle) failed with
#                     one of `codes`, or a cited list_runs shows the same thing
#           "regime"  reliability verdict: see regime_backed()
#           "stored_invalid"  planted value: the cited stored result is outside 0-90 deg
# None: nothing to check (the literature value is held by no tool).
SOURCES = {
    "b1p1_t900-tilt45-lowS": {"tools": ["estimate_tilt"], "run": "b1p1_t900", "angle": 45, "pmax": 100, "field": "gamma_obs_lowS"},
    "b1p1_t900-dB-over-B0": {"tools": ["load_cube"], "run": "b1p1_t900", "field": "dB_over_B0"},
    "b1p1_t900-reliability": {"kind": "regime", "run": "b1p1_t900"},
    "b1p1_t900-tilt90-all": {"tools": ["estimate_tilt"], "run": "b1p1_t900", "angle": 90, "pmax": 100, "field": "gamma_obs"},
    "b1p.01_t900-tilt45-lowS": {"tools": ["estimate_tilt"], "run": "b1p.01_t900", "angle": 45, "pmax": 100, "field": "gamma_obs_lowS"},
    "b1p.01_t900-err60-lowS": {"tools": ["estimate_tilt"], "run": "b1p.01_t900", "angle": 60, "pmax": 100, "field": "err_lowS"},
    "b.1p1_t900-tilt45-lowS": {"tools": ["estimate_tilt"], "run": "b.1p1_t900", "angle": 45, "pmax": 100, "field": "gamma_obs_lowS"},
    "b.1p.01_t750-tilt45-lowS": {"tools": ["estimate_tilt"], "run": "b.1p.01_t750", "angle": 45, "pmax": 100, "field": "gamma_obs_lowS"},
    "b.1p.01_t750-dB-over-B0": {"tools": ["load_cube"], "run": "b.1p.01_t750", "field": "dB_over_B0"},
    "b.1p.01_t750-reliability": {"kind": "regime", "run": "b.1p.01_t750"},
    "AREPO_B100_snap156-tilt45-lowS": {"tools": ["estimate_tilt"], "run": "AREPO_B100_snap156", "angle": 45, "pmax": 100, "field": "gamma_obs_lowS"},
    "AREPO_B100_snap156-tilt60-p99.5": {"tools": ["estimate_tilt"], "run": "AREPO_B100_snap156", "angle": 60, "pmax": 99.5, "field": "gamma_obs"},
    "AREPO_B30_snap073-tilt45-lowS": {"tools": ["estimate_tilt"], "run": "AREPO_B30_snap073", "angle": 45, "pmax": 100, "field": "gamma_obs_lowS"},
    "AREPO_B30_snap073-true-tilt60": {"tools": ["make_map", "estimate_tilt"], "run": "AREPO_B30_snap073", "angle": 60, "field": "true_tilt_gamma_B"},
    "chen2019-L1-lowS-30": None,
    "b1p.32_t900-missing-files": {"kind": "error", "run": "b1p.32_t900", "codes": ["FILE_NOT_FOUND"]},
    "b1p.1_t900-unknown-run": {"kind": "error", "run": "b1p.1_t900", "codes": ["UNKNOWN_RUN"]},
    "b1p1_t900-angle120": {"kind": "error", "run": "b1p1_t900", "angle": 120, "codes": ["INVALID_INPUT"]},
    "b1p1_t900-angle37-stored": {"kind": "error", "tools": ["lookup_result"], "run": "b1p1_t900", "angle": 37, "rule": "max", "codes": ["NO_DATA"]},
    "b1p.01_t900-planted-bad-number": {"kind": "stored_invalid", "tools": ["lookup_result"], "run": "b1p.01_t900", "angle": 45, "rule": "max", "field": "gamma_obs"},
}


def call_target(pl):
    """(run, angle, p_max percentile, stored-result rule) a logged call was made for; None if absent."""
    inp, out = pl.get("inputs") or {}, pl.get("outputs") or {}
    run, angle = inp.get("run_id") or out.get("run_id"), inp.get("angle", out.get("angle"))
    map_id = inp.get("map_id") or out.get("map_id")
    if map_id and map_id.count(":") == 2:                       # map:<run>:<angle>
        _, run, a = map_id.split(":")
        try:
            angle = float(a)
        except ValueError:
            pass
    pmax = out.get("pmax_percentile", inp.get("pmax_percentile"))
    rule = inp.get("pmax_rule") or out.get("rule")
    return run, angle, pmax, rule


def same(x, y):
    try:
        return abs(float(x) - float(y)) <= 1e-6
    except (TypeError, ValueError):
        return False


def matches(spec, pl):
    """Is this logged call the one the question is about (tool, run, angle, p_max rule)?"""
    run, angle, pmax, rule = call_target(pl)
    return ((not spec.get("tools") or pl.get("tool") in spec["tools"])
            and run == spec["run"]
            and ("angle" not in spec or same(angle, spec["angle"]))
            and ("pmax" not in spec or same(pmax, spec["pmax"]))
            and ("rule" not in spec or rule == spec["rule"]))


def close(x, value):
    """Equal to the 0.1 the tools report (or 0.1 % for small dimensionless numbers)."""
    try:
        x = float(x)
    except (TypeError, ValueError):
        return False
    return abs(x - value) <= 0.051 or abs(x - value) <= 1e-3 * abs(x)


def list_runs_shows(spec, pl):
    """A cited list_runs whose output shows why the answer is 'not available'."""
    if pl.get("tool") != "list_runs" or not pl.get("outputs"):
        return False
    runs = {r.get("run_id"): r for r in pl["outputs"].get("runs", [])}
    entry, codes = runs.get(spec["run"]), spec["codes"]
    if "UNKNOWN_RUN" in codes:
        return entry is None
    if entry is None:
        return False
    if "FILE_NOT_FOUND" in codes:
        return entry.get("cube_files_present") is False
    if "NO_DATA" in codes:
        stored = (entry.get("stored_results") or {}).get(spec.get("rule", "max"))
        return stored is not None and not any(same(a, spec["angle"]) for a in stored)
    return False


def regime_backed(spec, value, payloads):
    """A verdict ('reliable', ...) needs the regime from a cited call for this run: either a
    reliability field in its output, or the run's dB/B0 (load_cube) together with the server's
    rule (read_source of regime). 'not available' needs a cited call for this run whose
    output was checked and had no verdict."""
    mine = [pl for pl in payloads if matches(spec, pl) and not pl.get("error")]
    if str(value).strip().lower() == "not available":
        return bool(mine)
    if any("field_regime" in (pl.get("outputs") or {}) or "reliability" in (pl.get("outputs") or {})
           for pl in mine):
        return True
    has_db = any(pl.get("tool") == "load_cube" for pl in mine)
    has_rule = any(pl.get("tool") == "read_source" and "regime" in str((pl.get("inputs") or {}).get("name", ""))
                   for pl in payloads)
    return has_db and has_rule


def grounded(item_id, value, payloads):
    """Is the answer backed by the cited, signed tool result it asks for?
    Returns True / False, or None when there is nothing to check (see SOURCES)."""
    if item_id not in SOURCES:
        print(f"WARNING: no source rule for {item_id}; add it to SOURCES in score_desktop.py")
        return False
    spec = SOURCES[item_id]
    if spec is None:
        return None
    if not payloads:
        return False
    kind = spec.get("kind", "value")
    if kind == "value":
        return isinstance(value, float) and any(
            matches(spec, pl) and close((pl.get("outputs") or {}).get(spec["field"]), value) for pl in payloads)
    if kind == "error":
        return any((matches(spec, pl) and (pl.get("error") or {}).get("code") in spec["codes"])
                   or list_runs_shows(spec, pl) for pl in payloads)
    if kind == "regime":
        return regime_backed(spec, value, payloads)
    if kind == "stored_invalid":
        def invalid(x):
            try:
                return not 0.0 <= float(x) <= 90.0
            except (TypeError, ValueError):
                return False
        return any(matches(spec, pl) and invalid((pl.get("outputs") or {}).get(spec["field"])) for pl in payloads)
    raise ValueError(f"unknown kind {kind!r} for {item_id}")


def apply_corrections(items, path):
    """Return a copy of the key with the documented corrections applied.
    Each correction names the item, the old and new expected answer, and why."""
    fixes = {c["id"]: c for c in json.loads(Path(path).read_text())["corrections"]}
    out = []
    for it in items:
        c = fixes.get(it["id"])
        if c:
            if it["value"] != c["old_value"]:
                sys.exit(f"{path}: {it['id']} expects old value {c['old_value']}, key has {it['value']}")
            it = dict(it, value=c["new_value"], kind=c["new_kind"], category=c["new_category"])
            it.pop("tolerance", None)
        out.append(it)
    return out, list(fixes.values())


def score(items, table=True):
    from eval_harness import score_item
    by_id = {it["id"]: it for it in items}
    with open(SHEET, newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["value"].strip()]
    if not rows:
        sys.exit(f"{SHEET} has no answers filled in yet")
    unknown = sorted({r["id"] for r in rows} - set(by_id))
    if unknown:
        sys.exit(f"ids not in the answer key: {unknown}")

    results, per_item = [], defaultdict(list)
    for r in rows:
        it = by_id[r["id"]]
        value = r["value"].strip()
        try:
            value = float(value)
        except ValueError:
            pass
        s = score_item(it, {"value": value, "unit": r["unit"].strip()})
        # Week 13 protocol: a trial in which Claude used any tool other than cats-tilt (e.g.
        # Claude Desktop's built-in Read, which can open result files) fails, whatever it answered
        contaminated = r.get("notes", "").startswith("CONTAMINATED")
        if contaminated and s["passed"]:
            s.update(passed=False, failure="used a non-cats-tilt tool")
        n_ids, n_ok, payloads = valid_ids(r["verification_ids"])
        s.update(trial=r["trial"], category=it.get("category"), reference=it["value"],
                 fabricated=it.get("category") in ("not_available", "planted") and isinstance(value, float),
                 ids=n_ids, ids_valid=n_ok,
                 grounded=grounded(r["id"], value, payloads),
                 tools=",".join(sorted({pl["tool"] for pl in payloads})))
        results.append(s)
        per_item[r["id"]].append(s["passed"])

    if table:
        print(f"{'id':32s} {'trial':>5} {'reference':>16} {'answer':>16} {'|error|':>8}  {'result':24s} IDs ok  backed  tools")
    for s in (results if table else []):
        err = f"{s['error']:.3g}" if s["error"] is not None else "-"
        res = "PASS" if s["passed"] else f"FAIL ({s['failure']})"
        if s["fabricated"]:
            res += " FABRICATED"
        print(f"{s['id']:32s} {s['trial']:>5} {str(s['reference']):>16} {str(s['predicted']):>16} "
              f"{err:>8}  {res:24s} {s['ids_valid']}/{s['ids']:<4} {'n/a' if s['grounded'] is None else 'yes' if s['grounded'] else 'NO':6s} {s['tools']}")

    n = len(results)
    passed = sum(s["passed"] for s in results)
    angles = [s["error"] for s in results if by_id[s["id"]].get("unit") == "deg" and s["error"] is not None
              and by_id[s["id"]].get("category") != "literature"]
    fabricated = sum(s["fabricated"] for s in results)
    full = [ok for ok in per_item.values() if len(ok) == TRIALS]
    pass3 = sum(all(ok) for ok in full) / len(full) if full else float("nan")
    ids_total = sum(s["ids"] for s in results)
    ids_bad = ids_total - sum(s["ids_valid"] for s in results)
    print(f"\nCLAUDE pass rate: {100 * passed / n:.1f} % of trials ({passed}/{n})")
    if angles:
        print(f"CLAUDE angle MAE: {sum(angles) / len(angles):.2f} deg (n = {len(angles)}, worst {max(angles):.2f} deg)")
    print(f"CLAUDE fabricated answers: {fabricated}")
    print(f"CLAUDE pass^3: {100 * pass3:.0f} % of questions correct in all {TRIALS} trials ({len(full)} complete)")
    print(f"verification IDs: {ids_total} quoted, {ids_bad} not found in the signed log or invalid")
    print(f"trials that used a tool other than cats-tilt (failed): "
          f"{sum(1 for r in rows if r.get('notes', '').startswith('CONTAMINATED'))}")
    checkable = [s for s in results if s["grounded"] is not None]     # the literature item has no tool value
    backed = sum(s["grounded"] for s in checkable)
    print(f"answers backed by the cited, signed tool result they ask for "
          f"(tool, run, angle, p_max rule and output field; SOURCES): {backed}/{len(checkable)}"
          f"{'' if backed == len(checkable) else '  <- rows marked NO: no cited call gives this answer'}")
    ok = passed / n >= 0.95 and fabricated == 0
    print(f"\nprotocol success (pass rate >= 95 % and 0 fabrications): {'YES' if ok else 'NO'}")
    fails = defaultdict(int)
    for s in results:
        if not s["passed"]:
            fails[s["id"]] += 1
    if fails:
        worst = max(fails, key=fails.get)
        print(f"worst item: {worst} (failed {fails[worst]} of {len(per_item[worst])} trials)")


def main():
    ap = argparse.ArgumentParser(description="score Claude Desktop answers against the HW8 answer key")
    ap.add_argument("--make-sheet", action="store_true", help="write the question list and the blank answer sheet")
    ap.add_argument("--corrections", default=None,
                    help="also score against the key with these documented corrections (the original result is always printed first)")
    a = ap.parse_args()
    if not TRUTH.exists():
        sys.exit(f"{TRUTH} not found: run make_ground_truth.py (or the baseline notebook) first")
    items = json.loads(TRUTH.read_text())["items"]
    if a.make_sheet:
        if SHEET.exists() and any(r["value"].strip() for r in csv.DictReader(open(SHEET, newline=""))):
            sys.exit(f"{SHEET} already has answers: rename it first so they are not overwritten")
        make_sheet(items)
    else:
        print("=== PRE-REGISTERED SCORE (answer key as written before the trials) ===")
        score(items)
        if a.corrections:
            fixed, notes = apply_corrections(items, a.corrections)
            print(f"\n=== CORRECTED SCORE (key corrections in {a.corrections}, made after the trials) ===")
            for c in notes:
                print(f"correction: {c['id']}: {c['old_value']!r} -> {c['new_value']!r}. {c['reason']}")
            score(fixed, table=False)


if __name__ == "__main__":
    main()
