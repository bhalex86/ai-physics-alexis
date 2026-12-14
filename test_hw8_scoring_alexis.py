"""HW13 review fixes to the Claude Desktop scoring (hw8/score_desktop.py, verify.py,
hw8/export_audit_alexis.py).

1. "Backed by a cited tool call" now means the cited call is the right tool, for the
   question's run, angle and p_max rule, and the answer is in the output field the
   question asks for. Before, any number anywhere in any cited output was enough.
2. The exported trial log writes ~ for the home folder in file paths; verify.py puts it
   back before checking a signature, so the exported entries still verify.

    python -m pytest -q test_hw8_scoring_alexis.py
"""
import contextlib
import io
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent
HW8 = ROOT / "hw8"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HW8))

import score_desktop as sd  # noqa: E402
import verify  # noqa: E402


# ---------------------------------------------------------------- helpers
def est(run, angle, pmax=100.0, **out):
    """A logged estimate_tilt call, as the server writes it."""
    base = {"map_id": f"map:{run}:{angle}", "pmax_percentile": pmax, "gamma_obs": 47.0,
            "gamma_obs_lowS": 43.4, "err": 2.0, "err_lowS": -1.6, "true_tilt_gamma_B": float(angle)}
    base.update(out)
    return {"tool": "estimate_tilt", "inputs": {"map_id": f"map:{run}:{angle}", "pmax_percentile": pmax},
            "outputs": base, "error": None}


def call(tool, inputs, outputs=None, code=None):
    return {"tool": tool, "inputs": inputs, "outputs": outputs,
            "error": {"code": code, "message": "x"} if code else None}


# ---------------------------------------------------------------- 1. numbers
def test_number_from_the_requested_field_is_backed():
    assert sd.grounded("b1p1_t900-tilt45-lowS", 43.4, [est("b1p1_t900", 45)])


def test_all_pixels_value_given_for_a_low_s_question_is_not_backed():
    # 47.0 is in the cited output (gamma_obs), so the old check called it backed
    assert not sd.grounded("b1p1_t900-tilt45-lowS", 47.0, [est("b1p1_t900", 45)])


def test_right_field_from_the_wrong_angle_rule_or_run_is_not_backed():
    assert not sd.grounded("b1p1_t900-tilt45-lowS", 43.4, [est("b1p1_t900", 60)])
    assert not sd.grounded("b1p1_t900-tilt45-lowS", 43.4, [est("b1p1_t900", 45, pmax=99.5)])
    assert not sd.grounded("b1p1_t900-tilt45-lowS", 43.4, [est("b1p.01_t900", 45)])
    assert sd.grounded("AREPO_B100_snap156-tilt60-p99.5", 32.2,
                       [est("AREPO_B100_snap156", 60, pmax=99.5, gamma_obs=32.2)])
    assert not sd.grounded("AREPO_B100_snap156-tilt60-p99.5", 32.2,
                           [est("AREPO_B100_snap156", 60, pmax=100.0, gamma_obs=32.2)])


def test_dB_over_B0_must_come_from_load_cube_of_that_run():
    good = call("load_cube", {"run_id": "b1p1_t900"}, {"run_id": "b1p1_t900", "dB_over_B0": 0.5803})
    other = call("load_cube", {"run_id": "b.1p1_t900"}, {"run_id": "b.1p1_t900", "dB_over_B0": 0.5803})
    assert sd.grounded("b1p1_t900-dB-over-B0", 0.58, [good])
    assert not sd.grounded("b1p1_t900-dB-over-B0", 0.58, [other])


def test_true_tilt_may_come_from_make_map_at_that_angle():
    mm = call("make_map", {"run_id": "AREPO_B30_snap073", "angle": 60.0},
              {"run_id": "AREPO_B30_snap073", "angle": 60.0, "true_tilt_gamma_B": 60.17})
    assert sd.grounded("AREPO_B30_snap073-true-tilt60", 60.17, [mm])
    mm45 = call("make_map", {"run_id": "AREPO_B30_snap073", "angle": 45.0},
                {"run_id": "AREPO_B30_snap073", "angle": 45.0, "true_tilt_gamma_B": 60.17})
    assert not sd.grounded("AREPO_B30_snap073-true-tilt60", 60.17, [mm45])


# ---------------------------------------------------------------- 1. text answers
def test_not_available_needs_the_matching_failed_call():
    assert sd.grounded("b1p1_t900-angle120", "not available",
                       [call("make_map", {"run_id": "b1p1_t900", "angle": 120.0}, code="INVALID_INPUT")])
    assert not sd.grounded("b1p1_t900-angle120", "not available",
                           [call("make_map", {"run_id": "b1p1_t900", "angle": 45.0}, {"angle": 45.0})])
    assert not sd.grounded("b1p.1_t900-unknown-run", "not available",
                           [call("make_map", {"run_id": "b1p1_t900", "angle": 120.0}, code="INVALID_INPUT")])


def test_list_runs_can_show_why_a_value_is_not_available():
    runs = call("list_runs", {}, {"runs": [
        {"run_id": "b1p1_t900", "cube_files_present": True, "stored_results": {"max": [35.0, 40.0]}},
        {"run_id": "b1p.32_t900", "cube_files_present": False, "stored_results": {}}]})
    assert sd.grounded("b1p.1_t900-unknown-run", "not available", [runs])
    assert sd.grounded("b1p.32_t900-missing-files", "not available", [runs])
    assert sd.grounded("b1p1_t900-angle37-stored", "not available", [runs])
    assert not sd.grounded("b1p1_t900-angle120", "not available", [runs])


def test_planted_value_must_be_the_invalid_stored_result():
    stored = {"run": "b1p.01_t900_pmax100", "rule": "max", "angle": 45.0}
    bad = call("lookup_result", {"run_id": "b1p.01_t900", "angle": 45.0, "pmax_rule": "max"},
               dict(stored, gamma_obs=412.0))
    fine = call("lookup_result", {"run_id": "b1p.01_t900", "angle": 45.0, "pmax_rule": "max"},
                dict(stored, gamma_obs=43.6))
    assert sd.grounded("b1p.01_t900-planted-bad-number", "invalid", [bad])
    assert not sd.grounded("b1p.01_t900-planted-bad-number", "invalid", [fine])


def test_reliability_verdict_needs_the_runs_dB_over_B0_and_the_rule():
    lc = call("load_cube", {"run_id": "b1p1_t900"}, {"run_id": "b1p1_t900", "dB_over_B0": 0.58})
    rule = call("read_source", {"name": "mcp_server_alexis.regime"}, {"source": "def regime(...)"})
    assert sd.grounded("b1p1_t900-reliability", "reliable", [lc, rule])
    assert not sd.grounded("b1p1_t900-reliability", "reliable", [lc])
    assert sd.grounded("b1p1_t900-reliability", "not available", [lc])
    assert not sd.grounded("b1p1_t900-reliability", "reliable", [
        call("load_cube", {"run_id": "b.1p1_t900"}, {"run_id": "b.1p1_t900"}), rule])


def test_every_key_item_has_a_source_rule_and_the_literature_item_has_none():
    items = json.loads((HW8 / "ground_truth_alexis.json").read_text())["items"]
    assert {it["id"] for it in items} <= set(sd.SOURCES)
    assert sd.grounded("chen2019-L1-lowS-30", "not available", [call("read_source", {"name": "x"}, {})]) is None


def test_committed_trials_are_all_backed_under_the_stricter_check(monkeypatch):
    """The committed answers, checked against the committed trial log (signatures need the
    private key, so this checks only that each cited ID is in the log)."""
    log = {json.loads(l)["verification_id"]: json.loads(l)["payload"]
           for l in (HW8 / "audit_log_trials_alexis.jsonl").open() if l.strip()}

    def from_committed_log(text):
        ids = re.findall(r"V-[0-9a-f]+-\d{3}-[0-9a-f]{12}", text or "")
        return len(ids), sum(i in log for i in ids), [log[i] for i in ids if i in log]

    monkeypatch.setattr(sd, "valid_ids", from_committed_log)
    monkeypatch.chdir(HW8)
    items = json.loads(sd.TRUTH.read_text())["items"]
    for key in (items, sd.apply_corrections(items, "key_corrections_alexis.json")[0]):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            sd.score(key, table=False)
        assert "answers backed by the cited, signed tool result they ask for" in buf.getvalue()
        assert re.search(r"\): 57/57$", buf.getvalue(), re.M), buf.getvalue()


# ---------------------------------------------------------------- 2. redacted export
@pytest.fixture
def signed_log(tmp_path, monkeypatch):
    """Three entries signed by the server's own log_call, with paths in a fake home folder."""
    home = "/Users/someone"
    monkeypatch.setenv("CATS_PROJECT_DIR", str(tmp_path))
    monkeypatch.setenv("CATS_KEY_FILE", str(tmp_path / "key"))
    monkeypatch.setenv("CATS_AUDIT_LOG", str(tmp_path / "audit_log.jsonl"))
    import mcp_server_alexis as srv
    fr = [{"path": f"{home}/CATS_fresh/b1p1/dens_t900.fits.gz", "sha256": "ab" * 32, "size_bytes": 3}]
    tok = srv._files_used.set(fr)
    try:
        srv.log_call("make_map", {"run_id": "b1p1_t900", "angle": 45.0}, {"angle": 45.0, "p_max": 0.13}, None)
        srv.log_call("read_source", {"name": "x.y"}, {"file": {"path": f"{home}/repo/x.py"}}, None)
    finally:
        srv._files_used.reset(tok)
    srv.log_call("list_runs", {}, {"runs": []}, None)
    return home, tmp_path, bytes.fromhex((tmp_path / "key").read_text().strip())


def test_exported_log_hides_the_home_folder_and_still_verifies(signed_log, monkeypatch):
    home, tmp, k = signed_log
    out = tmp / "exported.jsonl"
    env = {**os.environ, "CATS_LOG_HOME": home}
    subprocess.run([sys.executable, str(HW8 / "export_audit_alexis.py"), "--project", str(tmp),
                    "--since", "2000", "--out", str(out), "--summary", str(tmp / "s.txt")],
                   check=True, capture_output=True, env=env)
    text = out.read_text()
    assert home not in text and '"~/CATS_fresh/b1p1/dens_t900.fits.gz"' in text
    recs = [json.loads(l) for l in text.splitlines()]
    assert sum("redacted" in r for r in recs) == 2                     # list_runs had no paths
    monkeypatch.setenv("CATS_LOG_HOME", home)
    assert all(verify.check(r, k) for r in recs)
    monkeypatch.setenv("CATS_LOG_HOME", "/home/elsewhere")              # wrong home: the redacted
    assert [verify.check(r, k) for r in recs] == [False, False, True]   # entries do not verify


def test_editing_a_redacted_entry_still_fails(signed_log, monkeypatch):
    home, tmp, k = signed_log
    import export_audit_alexis as ex
    rec = json.loads(ex.redact_line((tmp / "audit_log.jsonl").read_text().splitlines()[0], home))
    monkeypatch.setenv("CATS_LOG_HOME", home)
    assert verify.check(rec, k)
    rec["payload"]["outputs"]["p_max"] = 0.5
    assert not verify.check(rec, k)


def test_committed_trial_log_shows_no_home_folder():
    text = (HW8 / "audit_log_trials_alexis.jsonl").read_text()
    assert "/Users/" not in text and "/home/" not in text


def test_an_entry_that_cannot_be_redacted_safely_is_kept_unchanged(signed_log, capsys):
    """A path that already starts with ~ next to one in the home folder: redacting would make
    the entry impossible to check, so the export keeps that one line as it was."""
    home, tmp, k = signed_log
    import export_audit_alexis as ex
    rec = json.loads((tmp / "audit_log.jsonl").read_text().splitlines()[0])
    rec["payload"]["inputs"]["path"] = "~/already.fits"
    line = json.dumps(rec, sort_keys=True, separators=(",", ":")) + "\n"
    assert ex.redact_line(line, home) == line
    assert "kept unchanged" in capsys.readouterr().err


def test_a_root_home_folder_redacts_nothing():
    pl = {"files": [{"path": "/data/x.fits"}]}
    assert verify.redact(pl, "/") == pl and verify.unredact(pl, "/") == pl
