"""Local receipt checks shared by the supervised session, B7 and B8."""
from datetime import timedelta
import json
import re

from cal_fe.cal_eval import FLAGS, parse_sr, parse_tf, utc

INSPECTION = "INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off"
PASS = "RESULT: ALL CHECKS PASSED"
FAILURES = ("STOP:", "[job.sh] still running", "NOT VERIFIED:", "Traceback ")


class Stop(Exception):
    """Only fixed messages and local step labels may reach the terminal."""


def require(condition, reason):
    if not condition:
        raise Stop(reason)


def read(path):
    require(path.is_file() and not path.is_symlink(), "missing or invalid receipt")
    return path.read_bytes().decode("utf-8")


def field(lines, prefix):
    matches = [line for line in lines if line.lstrip().startswith(prefix)]
    require(len(matches) == 1, "missing or ambiguous " + prefix.rstrip(": "))
    return matches[0]


def job(lines):
    require(lines and lines[-1] == "[exit 0]" and sum(s.count("[exit ") for s in lines) == 1
            and not any(s.lstrip().startswith(FAILURES) for s in lines), "job not confirmed")


def flat_view(path, lines):
    job(lines)
    require(field(lines, "RESULT:") == "RESULT: COMPLETE", "account view unresolved")
    summary = field(lines, "SUMMARY:")
    view, _ = parse_tf(path, strict=True)
    require(view and not view["nonterm"] and not view["pos"]
            and not any(s.lstrip().startswith(("POSITION:", "NON-TERMINAL:")) for s in lines),
            "position, working order or uncertain account view")
    return summary


def disabled(lines):
    require([s for s in lines if s.lstrip().startswith(("DEMO off", "DEMO already off"))]
            in (["DEMO off"], ["DEMO already off"])
            and field(lines, "DEMO final observed state:") == "DEMO final observed state: False"
            and field(lines, "enabled accounts:") == "enabled accounts: []", "disable not confirmed")


def inspected(lines):
    require(field(lines, "INSPECTION OK") == INSPECTION, "disabled row not confirmed")


def heartbeat(path, expected=None, *, frozen=True):
    kv, _ = parse_sr(path)
    keys = [s.partition("=")[0] for s in read(path).splitlines()
            if s.startswith(("hb1.", "hb2.", "nowUtc", "log."))]
    require(kv and len(keys) == len(set(keys)), "incomplete or ambiguous state read")
    first, second = utc(kv["nowUtc"]), utc(kv["nowUtc2"])
    require(second - first >= timedelta(seconds=7), "invalid box times")
    if expected is not None:
        require(kv["hb1.run"] == kv["hb2.run"] == expected, "calibration run mismatch")
    if frozen:
        require(all(kv["hb1." + k] == kv["hb2." + k] for k in ("run", "dispatchUtc", "lastCompletedAuditUtc") + FLAGS),
                "heartbeat still changing")
        dispatch, audit = utc(kv["hb1.dispatchUtc"]), utc(kv["hb1.lastCompletedAuditUtc"])
        require(max(dispatch, audit) <= first + timedelta(seconds=2)
                and (kv["hb1.completed"] != "True" or dispatch <= audit), "invalid frozen heartbeat")
    return kv


def stopped(lines):
    verdict = field(lines, "ALL RUNS")
    require(lines[-1] == verdict and re.fullmatch(r"ALL RUNS STOPPED \([1-9][0-9]* runs\)", verdict)
            and not any(s.lstrip().startswith(FAILURES) for s in lines), "runs not confirmed stopped")


def cal_detail(lines):
    job(lines)
    counts = re.fullmatch(r"new executions 2, new orders ([34])", field(lines, "new executions "))
    require(counts and sum(s.startswith("   exec [") for s in lines) == 2
            and sum(s.startswith("   order [") for s in lines) == int(counts[1])
            and re.fullmatch(r"checks: [1-9][0-9]*, failed 0", field(lines, "checks:"))
            and field(lines, "RESULT:") == "RESULT: RECONCILED"
            and not any(s.startswith("FAIL ") for s in lines), "incomplete CAL database evidence")


def watch(folder):
    def unique(pairs):
        require(len(pairs) == len(dict(pairs)), "duplicate watch field")
        return dict(pairs)
    state = json.loads(read(folder / "state.json"), object_pairs_hook=unique)
    require(isinstance(state, dict) and isinstance(state.get("run"), str)
            and re.fullmatch("[0-9a-f]{32}", state["run"]), "missing calibration run")
    return state


def normal(state):
    require(state.get("end") == "NORMAL: VERDICT cal_done: PASS | run " + state["run"]
            and state.get("hold") is None and state.get("entry"), "normal watch END not confirmed")


def accepted(folder, run):
    summary = read(folder / "morning_summary.txt").splitlines()
    require(summary and summary[0].endswith(f"run {run}, watch end: NORMAL, hold: -")
            and field(summary, "RESULT:") == summary[-1] == PASS
            and "row off: INSPECTION OK" in summary and "ALL RUNS STOPPED" in summary
            and f"stopped: VERDICT stopped: PASS | run {run}" in summary
            and "non-terminal 0 | DEMO positions 0 |" in field(summary, "account: SUMMARY:")
            and field(summary, "CAL reconciliation:").startswith("CAL reconciliation: RECONCILED")
            and field(summary, "B6:").startswith(("B6: SESSION OFF OK: cal_b6", "B6: recorded emergency resolution")),
            "no accepted B7 summary for R3")


def affirmative(report):
    lines = [line for line in read(report).splitlines() if line.strip()]
    number = r"-?[0-9]+(?:\.[0-9]+)?"
    require(lines and field(lines, "RESULT:") == lines[-1] and re.fullmatch(
        rf"RESULT: FEE MODEL VERIFIED: VerifiedRoundTurn={number} CashOnlyEntryPerMicro={number} CostPerMicro={number}",
        lines[-1]), "no affirmative B8 verdict")
