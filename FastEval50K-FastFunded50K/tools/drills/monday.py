"""Private local receipts for the December 21 D1 to D2 transition."""
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
from baseline import extract, gate, read, require, save, verify_record, MONEY

EVENING = "2026-12-21"
CUTOFF = datetime(2026, 12, 21, 19, 15)
CT = ZoneInfo("America/Chicago")


def now_ct():
    return datetime.now(CT).replace(tzinfo=None)


def private(path):
    require(path.is_file() and not path.is_symlink())
    return path.read_bytes().decode("utf-8")


def settled(d1):
    """Check independent receipts in addition to the session's D1-0 through D1-10 verdicts."""
    require(d1.name == "run_D1_20261221" and d1.is_dir() and not d1.is_symlink())
    veto = d1 / "bracket/defer_d2"
    require(not veto.exists() and not veto.is_symlink())
    st = gate(d1)
    require(st["kind"] == "D1" and st["evening"] == EVENING and st["run"])
    require(all(st[k] is True for k in ("start_ok", "baseline_ok", "recon_ok", "post_tf_ok")))
    end = st["end"].split(":")[0]
    require(end in ("D1_FLAT", "D1_OPEN_HELD", "D1_OPEN_UNHELD"))
    summary = private(d1 / "post_summary.txt").splitlines()
    require(summary[0].startswith("drill post checks (D1) ") and
            f"CT, run {st['run']}, watch end: {end}," in summary[0] and
            "POST reconciliation: RECONCILED" in summary and
            [s for s in summary if s.startswith("RESULT:")] == ["RESULT: ALL CHECKS PASSED"] == summary[-1:])
    require(private(d1 / "d1_off_result.txt") == "command exit 0\nSESSION OFF OK: d1\n")
    removed = private(d1 / "d1_remove_check.txt").splitlines()
    require(removed[0] == "command exit 0" and removed[-1] == "[exit 0]" and
            "DEMO FastEval50K rows: 0 | rows 270" in removed and "enabled accounts: []" in removed)
    require(not (d1 / "charts.failed").exists())
    require(private(d1 / "charts.restored") == "CHARTS RESTORED OK\n")
    request = None
    if end != "D1_FLAT":
        request = private(d1 / "hold.request").removesuffix("\n")
        require(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", request))
        if st["hold"]:
            require(st["hold"]["request_utc"] == request)
        require(re.fullmatch(r"removed: DEMO\.manual while holding the instance lock \| heartbeat still since [^\r\n]+"
                             r" \| gate kept: True \| lock kept: True", private(d1 / "release.private").strip()))
    else:
        require(not (d1 / "hold.request").exists())
    installed = private(d1 / "installed.state").splitlines()
    for prefix in ("hb1.run=", "hb2.run="):
        require([line for line in installed if line.startswith(prefix)] == [prefix + st["run"]])
    verify_record(d1, d1 / "installed.state")
    rec, hist = read(d1 / "replacement.json"), read(d1 / "history.json")
    raw, = d1.glob("reconcile_POST.*")
    lines = private(raw).splitlines()
    require(lines[-1] == "[exit 0]" and "RESULT: RECONCILED" in lines and "fee_check_ok=True" in lines
            and extract(raw, "HISTORY_JSON: ") == hist and extract(raw, "REPLACEMENT_JSON: ") == rec)
    require(rec["status"] == rec["pendingDate"] == rec["pendingSignal"] == "" and rec["recoveryRequired"] == "0")
    require(hist["lastEod"] == rec["lastEod"] == "2026-12-22")
    for key in MONEY:
        expected = float(rec["start"]) + float(rec["confirmedProfit"]) if key == "cash" else float(rec[key])
        require(abs(float(hist[key]) - expected) < 1e-6)
    return dict(run=st["run"], evening=EVENING, end=end, request=request, recovered_ct=st["fault_ended"],
                verdicts={f"D1-{i}": "PASS" for i in range(11)})


def complete(d1, verdicts):
    # Called deliberately by the supervising session, never by a wrapper.
    result = settled(d1)
    require(verdicts == [f"D1-{i}=PASS" for i in range(11)])
    now = now_ct()
    require(datetime.fromisoformat(EVENING + "T" + result["recovered_ct"]) <= now < CUTOFF)
    save(d1 / "d1_complete.json", dict(result, completed_ct=now.isoformat()))


def admission(root, env=None, *, start=False):
    require(root.name == "run_D2_20261221" and root.is_dir() and not root.is_symlink())
    d1 = root.parent / "run_D1_20261221"
    result = settled(d1)
    receipt = json.loads(private(d1 / "d1_complete.json"))
    completed = datetime.fromisoformat(receipt.pop("completed_ct"))
    require(receipt == result and datetime.fromisoformat(EVENING + "T" + result["recovered_ct"]) <= completed)
    if result["request"]:
        requested = datetime.fromisoformat(result["request"].replace("Z", "+00:00")).astimezone(CT)
        require(requested.date().isoformat() == EVENING and requested.replace(tzinfo=None) <= completed)
    if env is not None:
        require(env["PREV_ROUTE"] == "post_drill" and env["PREV_RUN"] == result["run"]
                and env["DAY"] == "2026-12-22" and env["EVENING"] == EVENING)
    path = root / "d2_start.json"
    now = now_ct()
    require(now.date().isoformat() == EVENING)
    binding = dict(evening=EVENING, predecessor=result["run"], completed_ct=completed.isoformat())
    if start:
        require(completed <= now < CUTOFF)
        save(path, dict(binding, started_ct=now.isoformat()))
    else:
        saved = json.loads(private(path))
        started = datetime.fromisoformat(saved.pop("started_ct"))
        require(saved == binding and completed <= started <= now and started < CUTOFF)
    return result


if __name__ == "__main__":
    try:
        path = Path(sys.argv[1])
        if sys.argv[2:] == ["start"]:
            admission(path, start=True)
        elif sys.argv[2] == "complete":
            complete(path, sys.argv[3:])
        else:
            raise ValueError()
    except Exception:
        sys.exit("D2 deferred. Missing, inconsistent or late D1 settlement or D2 start.")
