"""Join the Friday installation to Sunday's original CT receipts. Never replay a dispatch."""
import json
from pathlib import Path
import re
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from recovery import H, BIND, DAY, bound, checker, install, need, unique

MANIFEST = H / "1218_flat_1220.json"
STEPS = ("a2_setup", "a3_enable", "a4", "diag4", "a5_reconcile", "a6_manual_on", "a7",
         "a8_disable", "a8", "a9_reconcile", "a10_release", "a11_enable", "a11", "diag11",
         "a12_disable", "a12", "a12b_reconcile", "a13_remove")
STATES = ("a4", "a7", "a8", "a11", "a12")
ROWS = {
    "a2_setup": ("ROW READY (disabled): flat", "flat", ("configure", "press_ok")),
    "a3_enable": ("ROW ON: flat", "flat", ("enable", "conf_ok", "inspect_on")),
    "a8_disable": ("ROW OFF: flat_a8", "flat_a8", ("disable", "inspect_off")),
    "a11_enable": ("ROW ON: flat_a11", "flat_a11", ("enable", "conf_ok", "inspect_on")),
    "a12_disable": ("ROW OFF: flat_a12", "flat_a12", ("disable", "inspect_off")),
}
CASH = "view: DEMO orders 12, executions 7, cash 50542.70"


def pattern(step):
    stem = "sr_" + step if step in STATES else step
    return "1218_" + stem + "_*.txt"


def receipt(step):
    path, = H.glob(pattern(step))
    need(re.fullmatch(pattern(step).replace("*.txt", r"\d{6}\.txt"), path.name))
    return path


def underlying(step):
    if step in ROWS:
        _, stem, names = ROWS[step]
        return [H / f"1220_{stem}_{name}.txt" for name in names]
    return []


def verify_step(step, data):
    path = receipt(step)
    paths = [path] + underlying(step)
    text = install.read(path).decode()
    if step in STATES:
        sr = checker.parse_sr(path)
        prev = STATES.index(step)
        if prev:
            last = checker.parse_sr(receipt(STATES[prev-1]))
            need(sr["logs"][:len(last["logs"])] == last["logs"])
            need(checker.parse_utc(sr["kv"]["nowUtc"]) > checker.parse_utc(last["kv"]["nowUtc2"]))
        run = sr["h2"]["run"]
        if step in ("a4", "a11"):
            data["runs"][step] = run
        else:
            need(run == data["runs"]["a11" if step == "a12" else "a4"])
        return paths
    lines = text.strip().splitlines()
    need(lines[0] == "command exit 0" and "[job.sh] still running" not in text)
    if step in ROWS:
        need(lines[-1] == ROWS[step][0])
        for p in paths[1:]:
            job = install.read(p).decode().strip()
            need("[job.sh] still running" not in job and (job.endswith("[exit 0]") or
                 (p.name.endswith("_enable.txt") and "Order Confirmation" in job and job.endswith("[exit 1]"))))
    elif step.startswith("diag"):
        need(lines[-1] in ("CONNECTING AT START: yes", "CONNECTING AT START: no"))
    elif step.endswith("_reconcile"):
        name, = [l[10:] for l in lines if l.startswith("evidence: ")]
        detail = Path(name)
        need(detail.parent == H and re.fullmatch(r"1220_reconcile_RECOVERED_FLAT_\d{6}_\d+\.txt", detail.name))
        paths.append(detail)
        raw = install.read(detail).decode().strip().splitlines()
        for report in (raw, lines):
            need("profile: RECOVERED_FLAT " + DAY in report and CASH in report and "new executions 0, new orders 0" in report
                 and [l for l in report if l.startswith("RESULT:")] == ["RESULT: RECONCILED"])
        need(raw[-1] == "[exit 0]" and "lastEod=" + DAY in "\n".join(raw))
    elif step == "a10_release":
        need(len(lines) == 2 and re.fullmatch(
            r"removed: DEMO\.manual while holding the instance lock \| heartbeat still since \S+ \| gate kept: True \| lock kept: True", lines[1]))
    elif step == "a13_remove":
        need(lines[-1] == "[exit 0]" and "rows 271 -> 270; every other row unchanged and off" in text
             and "other DEMO rows: [('VORB Open', 'MNQ MAR27', False)]" in lines)
    return paths


def manifest(steps):
    identity, _ = bound()
    data = dict(schema="fasteval_flat_manifest_v1", install=identity, calendar="2026-12-20",
                steps=list(steps), runs={}, sha256={BIND.name: install.digest(install.read(BIND))})
    for step in steps:
        for path in verify_step(step, data):
            need(path.name not in data["sha256"])
            data["sha256"][path.name] = install.digest(install.read(path))
    return data


def check_saved(steps, data):
    """A new shell can resume only from values proved by the accepted receipts."""
    path = H / "1218_flat.env"
    if "a4" not in steps:
        need(not path.exists())
        return
    expected = dict(MVID=data["install"]["mvid"], R1=data["runs"]["a4"], R2=data["runs"].get("a11", ""),
                    AUD7="", AUD11="", REQ="", REL="", A4_FILE=str(receipt("a4")), A11_FILE="")
    if "a6_manual_on" in steps:
        request, = re.findall(r"^Request creation completed at (\S+) UTC for .*DEMO\.manual$",
                              install.read(receipt("a6_manual_on")).decode(), re.M)
        expected["REQ"] = request
    for stage in ("a7", "a11"):
        if stage in steps:
            expected["AUD" + stage[1:]] = checker.parse_sr(receipt(stage))["h2"]["lastCompletedAuditUtc"]
    if "a8" in steps:
        kv = checker.parse_sr(receipt("a8"))["kv"]
        expected["REL"] = kv["log.count"] + ":" + kv["log.sha256"]
    if "a11" in steps:
        expected["A11_FILE"] = str(receipt("a11"))
    need(install.read(path).decode().splitlines() == [f"{k}={v}" for k,v in expected.items()])


def advance(action, step):
    n = STEPS.index(step)
    if n:
        saved = json.loads(install.read(MANIFEST), object_pairs_hook=unique)
        need(saved == manifest(STEPS[:n]))
    else:
        bound()
        need(not MANIFEST.exists())
        saved = {}
    if action == "before":
        check_saved(STEPS[:n], saved)
        need(not list(H.glob(pattern(step))) and not any(p.exists() for p in underlying(step)))
        return
    need(action == "accept")
    data = manifest(STEPS[:n+1])
    check_saved(STEPS[:n+1], data)
    if step == "a13_remove":
        data["sha256"]["1218_flat.env"] = install.digest(install.read(H / "1218_flat.env"))
    with tempfile.NamedTemporaryFile(mode="w", dir=H, delete=False) as tmp:
        json.dump(data, tmp, sort_keys=True, indent=2)
    Path(tmp.name).replace(MANIFEST)


def no_start(path):
    # A frozen R3 heartbeat can only prove the untouched post-swap case.
    identity, old = bound()
    sr = checker.parse_sr(path)
    need(sr["logs"] == old["logs"] and sr["kv"]["log.r3sha256"] == old["kv"]["log.sha256"]
         and sr["kv"]["inventory"] == "5")
    from recovery import SWAP
    folder = SWAP / identity["receipt"]
    plan = json.loads(install.read(folder / "expected_replacement.json"))
    need(checker.verify_post_sr(plan, path, False, None, None).passed)
    need(checker.parse_utc(sr["kv"]["nowUtc"]) >
         checker.parse_utc(checker.parse_sr(folder / "post_sr.txt")["kv"]["nowUtc2"]))
    print("NO NEW START | STOPPED R3 UNCHANGED | SWAPPED RECORD")


if __name__ == "__main__":
    try:
        if sys.argv[1] == "no-start":
            no_start(Path(sys.argv[2]))
        else:
            advance(*sys.argv[1:])
    except Exception:
        sys.exit("STOP: missing, duplicate, changed or out-of-sequence Sunday evidence")
