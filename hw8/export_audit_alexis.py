"""Export the cats-tilt audit log entries of a trial session, with a tool summary.

The MCP server signs every tool call into <project>/audit_log.jsonl. This script
keeps the entries at or after --since (local time, the server's own format) and
writes them unchanged, plus a short summary of which tools ran and how many
calls returned an error. It reads the server's log, not Claude's replies, so it
shows which tools were really used.

    python3 hw8/export_audit_alexis.py --since 2026-12-10T12:47
"""
import argparse
import collections
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent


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
            keep.append(line if line.endswith("\n") else line + "\n")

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
