"""Export the cats-tilt audit log entries of a trial session, with a tool summary.

The MCP server signs every tool call into <project>/audit_log.jsonl. This script
keeps the entries at or after --since (local time, the server's own format) and
writes them, plus a short summary of which tools ran and how many calls returned
an error. It reads the server's log, not Claude's replies, so it shows which
cats-tilt tools were really used (it cannot show tools of other servers).

The home folder at the start of each file path is written as ~ (verify.redact), so
the committed copy does not show the user's folder. Nothing else changes: verify.py
puts the home folder back before it checks a signature, so the exported entries
still verify on the computer that made them. --keep-home-paths writes them unchanged.

    python3 hw8/export_audit_alexis.py --since 2026-12-10T12:47
"""
import argparse
import collections
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import verify  # noqa: E402  (repository root)


def redact_line(line, home=None):
    """One exported log line with the home folder written as ~ in its file paths."""
    rec = json.loads(line)
    if not isinstance(rec.get("payload"), dict):
        return line if line.endswith("\n") else line + "\n"
    red = verify.redact(rec["payload"], home)
    if red == rec["payload"]:
        return line if line.endswith("\n") else line + "\n"
    if verify.unredact(red, home) != rec["payload"]:        # never write an entry that cannot be undone
        print(f"WARNING: {rec.get('verification_id')} kept unchanged: a path in it already starts "
              "with ~, so it could not be checked after redaction", file=sys.stderr)
        return line if line.endswith("\n") else line + "\n"
    rec["payload"] = red
    rec["redacted"] = "home folder in file paths written as ~ (verify.py undoes it)"
    return json.dumps(rec, sort_keys=True, separators=(",", ":")) + "\n"     # the server's own format


def payload(line):
    d = json.loads(line)
    p = d.get("payload", d)
    return json.loads(p) if isinstance(p, str) else p


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--project", default=os.environ.get("CATS_PROJECT_DIR", "~/CATS_fresh"))
    ap.add_argument("--since", required=True, help="first time to keep, e.g. 2026-12-10T12:47")
    ap.add_argument("--out", default=str(HERE / "audit_log_trials_alexis.jsonl"))
    ap.add_argument("--summary", default=str(HERE / "audit_summary_trials_alexis.txt"))
    ap.add_argument("--keep-home-paths", action="store_true",
                    help="write file paths unchanged (they show the user's home folder)")
    a = ap.parse_args()

    log = Path(a.project).expanduser() / "audit_log.jsonl"
    counts, errors, keep = collections.Counter(), 0, []
    for line in log.open():
        if not line.strip():
            continue
        p = payload(line)
        if str(p.get("time", "")) >= a.since:
            counts[p.get("tool")] += 1
            errors += bool(p.get("error"))
            keep.append((line if line.endswith("\n") else line + "\n") if a.keep_home_paths
                        else redact_line(line))

    Path(a.out).write_text("".join(keep))
    text = (f"cats-tilt audit log, entries from {a.since} (clean trials)\n"
            + "\n".join(f"{k}: {v}" for k, v in sorted(counts.items()))
            + f"\nerrors: {errors}\nentries: {len(keep)}\n")
    Path(a.summary).write_text(text)
    print(text, end="")
    for tool in ("grade_run", "run_properties", "cats_catalog", "estimate_tilt_from_stokes"):
        if counts.get(tool):
            print(f"WARNING: blocked tool {tool} appears {counts[tool]} times")


if __name__ == "__main__":
    main()
