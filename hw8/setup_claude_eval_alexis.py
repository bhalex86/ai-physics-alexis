"""
setup_claude_eval_alexis.py  --  prepare the Claude Desktop evaluation (proposal, part 2) in one go.

  1. writes <project>/runs.json: the repository's runs.json, with the AREPO runs pointing at
     the grids made by grid_arepo_alexis.py from the raw snapshots (the planted missing run
     b1p.32_t900 is kept); every other run's four cubes must exist
  2. builds <project>/results.db from <project>/stageAB_results.csv (written by
     rebuild_alexis.py from the current cache), with the planted bad number
     (build_db.py --plant-failures; the true value goes to <project>/planted_failures.json)
  3. rebuilds the answer key from the same project: hw8/make_ground_truth.py
     -> hw8/ground_truth_alexis.json, hw8/physics_check_alexis.csv (never calls an LLM)
  4. writes the question sheet and the answer CSV: hw8/score_desktop.py --make-sheet
  5. adds the cats-tilt server to Claude Desktop's config (a backup is saved next to it)

Claude cannot see the answer key: it lives in hw8/ of the repository, outside the project
folder, and the server reads only runs.json, results.db, FITS files and its audit log inside
the project folder (read_source shows five code modules, none of which holds an answer).
planted_failures.json (the planted value's true number) is moved out of the project folder
to hw8/planted_failures_alexis.json, and the script stops if any answer-key file is found
inside the project folder.

    python hw8/setup_claude_eval_alexis.py --project ~/CATS_fresh
    (from elsewhere: python setup_claude_eval_alexis.py --repo ~/ai-physics-alexis --project ~/CATS_fresh)

Then quit Claude Desktop (Cmd+Q), reopen it, choose Claude Sonnet 5.5, and ask the
questions in hw8/desktop_questions_alexis.md, each in a new chat, 3 times.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent      # overridden by --repo
HW8 = REPO / "hw8"
CONFIG = Path.home() / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
AREPO_GRIDS = {"AREPO_B100_snap156": "arepo/mhd256GB100M10/grid256_snap156",
               "AREPO_B30_snap073": "arepo/mhd256GB30M10/grid256_snap073"}


def step(n, text):
    print(f"\n=== {n}. {text}", flush=True)


def write_runs(project):
    runs = json.loads((REPO / "runs.json").read_text())
    for run, grid in AREPO_GRIDS.items():
        e = runs["runs"][run]
        e.update(rho=f"{grid}/dens.fits", bx=f"{grid}/magx.fits", by=f"{grid}/magy.fits",
                 bz=f"{grid}/magz.fits")
        e["description"] += "; gridded from the raw CATS snapshot by grid_arepo_alexis.py"
    missing = [f"{r}: {e[k]}" for r, e in runs["runs"].items() if not e.get("planted")
               for k in ("rho", "bx", "by", "bz") if not (project / e[k]).exists()]
    if missing:
        sys.exit("cube files not found in the project folder:\n  " + "\n  ".join(missing))
    target = project / "runs.json"
    if target.exists():
        backup = project / f"runs_before_claude_eval_{time.strftime('%Y%m%d_%H%M%S')}.json"
        shutil.copy2(target, backup)
        print(f"kept the previous runs.json as {backup.name}")
    target.write_text(json.dumps(runs, indent=1) + "\n")
    print(f"wrote {target}: {len(runs['runs'])} runs "
          f"({sum(1 for e in runs['runs'].values() if e.get('planted'))} planted)")


def run(cmd, cwd):
    print("$", " ".join(str(c) for c in cmd), flush=True)
    r = subprocess.run([str(c) for c in cmd], cwd=cwd)
    if r.returncode:
        sys.exit(f"failed (exit {r.returncode}): {' '.join(str(c) for c in cmd)}")


def add_to_claude_desktop(project):
    python = REPO / ".venv" / "bin" / "python"
    if not python.exists():
        python = Path(sys.executable)
    entry = {"command": str(python), "args": [str(REPO / "mcp_server_alexis.py")],
             "env": {"CATS_PROJECT_DIR": str(project)}}
    cfg = {}
    if CONFIG.exists():
        cfg = json.loads(CONFIG.read_text() or "{}")
        backup = CONFIG.with_name(f"claude_desktop_config.backup_{time.strftime('%Y%m%d_%H%M%S')}.json")
        shutil.copy2(CONFIG, backup)
        print(f"backup: {backup}")
    else:
        CONFIG.parent.mkdir(parents=True, exist_ok=True)
    cfg.setdefault("mcpServers", {})["cats-tilt"] = entry
    CONFIG.write_text(json.dumps(cfg, indent=2) + "\n")
    json.loads(CONFIG.read_text())                       # still valid JSON
    print(f"cats-tilt added to {CONFIG}")
    print(json.dumps(entry, indent=2))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--project", default="~/CATS_fresh")
    ap.add_argument("--repo", default=None, help="the repository (default: where this script is)")
    ap.add_argument("--skip-config", action="store_true", help="do not touch Claude Desktop's config")
    a = ap.parse_args()
    global REPO, HW8
    if a.repo:
        REPO = Path(os.path.expanduser(a.repo)).resolve()
        HW8 = REPO / "hw8"
    if not (REPO / "runs.json").exists():
        sys.exit(f"{REPO} is not the repository (no runs.json); use --repo ~/ai-physics-alexis")
    project = Path(os.path.expanduser(a.project)).resolve()

    step(1, f"runs.json in {project}")
    write_runs(project)

    step(2, "results.db with the planted bad number")
    # HW13 review: the stored results must be the project's, written by rebuild_alexis.py from
    # the current cache. The repository's stageAB_results.csv predates the HW10 method (15 deg
    # steps, old values): planting into it recorded the wrong true value (44.0, not 43.6).
    results_csv = project / "stageAB_results.csv"
    if not results_csv.exists():
        sys.exit(f"{results_csv} not found. Make it from the current cache first:\n"
                 f"  python rebuild_alexis.py --project {project}                   (all steps), or\n"
                 f"  python rebuild_alexis.py --project {project} --steps results   (if the pipeline\n"
                 f"  and arepo steps have already run, so {project}/cache holds their results)")
    run([sys.executable, REPO / "build_db.py", "--results", results_csv,
         "--turbulence", project / "turbulence.csv", "--out", project / "results.db",
         "--plant-failures"], cwd=project)

    step(3, "answer key from the same project (about 1 minute per run)")
    run([sys.executable, HW8 / "make_ground_truth.py", "--project", project,
         "--out", HW8 / "ground_truth_alexis.json",
         "--physics-out", HW8 / "physics_check_alexis.csv"], cwd=HW8)

    # the answer key and the planted value stay out of Claude's reach: the server reads only
    # runs.json, results.db, FITS files and its own audit log inside the project folder
    src = project / "planted_failures.json"
    if src.exists():
        dest = HW8 / "planted_failures_alexis.json"
        shutil.move(str(src), dest)
        print(f"moved planted_failures.json out of the project folder, to {dest}")
    leaks = [p for p in project.rglob("*") if p.name.startswith(("ground_truth", "planted_failures",
                                                                   "physics_check", "desktop_"))]
    if leaks:
        sys.exit("answer-key files found inside the project folder; move them out first:\n  "
                 + "\n  ".join(map(str, leaks)))
    print(f"checked: no answer-key file inside {project}")

    step(4, "question sheet and answer CSV")
    run([sys.executable, HW8 / "score_desktop.py", "--make-sheet"], cwd=HW8)

    if not a.skip_config:
        step(5, "Claude Desktop config")
        add_to_claude_desktop(project)

    print("\nDone. Quit Claude Desktop with Cmd+Q, reopen it, pick Claude Sonnet 5.5, and check "
          "that the tools menu lists cats-tilt.\nQuestions: hw8/desktop_questions_alexis.md   "
          "Answers go in: hw8/desktop_answers_alexis.csv")


if __name__ == "__main__":
    main()
