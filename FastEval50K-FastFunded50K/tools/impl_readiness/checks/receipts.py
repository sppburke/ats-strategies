"""Installed identity, rehearsal and stopped calibration evidence."""
import ast
import hashlib
import re

from kits import (BASE, BOT, GUID, HEX, PINS, absent, banner, cal, data, fields, grammar, need,
                  number, offline_stage, one, only, read, receipt, segment, stage, startup, state)
from cal_fe import evidence as session
import transition

CSV_HASH = "43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937"


def installed(root):
    target = fields(root / "target.env")
    b, tag = target["BUILD"], target["TAG"]
    need(b in PINS and re.fullmatch(HEX, PINS[b]))
    if b in ("v44", "v45"):
        need(target["CHECK"] == f"'FastEval50K {b}, module '")
        need(tag == {"v44": "1217", "v45": "1218"}[b])
    if b == "v45":
        need(PINS[b] != PINS["v44"])
        transition.retained(root)
    need(re.fullmatch(r"\d{4}", tag) and target["NEW"] == PINS[b] == fields(root / "pins.env")[b.upper()])
    source = root / f"FastEval50K_{b}_{tag}.cs"
    need(not source.is_symlink() and hashlib.sha256(source.read_bytes()).hexdigest() == PINS[b])
    mvid = read(root / "10_loaded_mvid.txt").strip()
    expected = banner(b, mvid)
    need(re.fullmatch("dll module version id: " + GUID, read(root / "05_mvid.txt").strip()))
    dll = read(root / "05_dll.txt").split()[0]
    need(re.fullmatch(HEX, dll))
    snapshot = read(root / "09_snapshot_check.txt").splitlines()
    need(snapshot == [f"snapshot FastEval50K.cs {PINS[b][:16]} | DLL {dll[:16]}", "SNAPSHOT OK"])
    compile_lines = read(root / "05_compile.txt").strip().splitlines()
    need(compile_lines[-1] == "[exit 0]" and any(s.startswith("compiled: Custom.dll rewritten") for s in compile_lines))
    need(not any(s.startswith("[job.sh] still running") for s in compile_lines))
    seed = read(root / "10_seed_attempt.txt").strip()
    need(seed.startswith("fasteval_eval_base_" + tag) and read(root / "10_seed_output_verified.txt").strip() == expected)
    for run in ("base", "extreme"):
        prefix = "10_eval_" + run
        need(read(root / (prefix + "_output_verified.txt")).strip() == expected)
        meta = data(root / (prefix + "_meta.json"))
        if run == "base":
            need(meta["run_id"] == seed)
        need(meta["run_id"].startswith("fasteval_eval_" + run + "_" + tag + "_") and meta["strategy_display"] == "FastEval50K")
        checks = read(root / (prefix + "_meta_check.txt")).splitlines()
        need(checks[-1] == "META: OK" and all(s.startswith("PASS ") for s in checks[:-1]))
        need(one(s for s in checks if "exactly one build line" in s) ==
             f"PASS exactly one build line in the run's output: FastEval50K {b}, module {mvid[:8]}, Calculate=OnBarClose")
        errors = read(root / (prefix + "_ntlog_count.txt")).splitlines()
        need("relevant error lines: 0" in errors and "log acquired: True" in errors)
        lines = receipt(root / ("10_compare_" + run + ".txt"), "IDENTICAL")
        need(lines[0].startswith("new: 3853 rows (") and " | reference: 3853 rows (" in lines[0])
        need("headers equal: True" in [s.strip() for s in lines] and "differing rows: 0, differing fields: 0" in lines)
        csv = (root / (prefix + ".csv")).read_bytes()
        digest = hashlib.sha256(csv).hexdigest()
        need(any(s.startswith("sha256 new " + digest[:16] + " | ref 4171f99f261183e5 |") for s in lines))
        need(hashlib.sha256(csv.replace(b"\r\n", b"\n")).hexdigest() == CSV_HASH)
    return (b, mvid), tag


def rehearsal(root, tag, identity, history=None, after=None):
    parser = BOT / "rehearsal_fe/state_eval.py"
    b, mvid = identity
    if b == "v45":
        need(tag == "1218" and history and after)
        return transition.recovered_flats(root, identity, history, after)
    prev = []
    paths = {n: only(root, f"{tag}_sr_a{n}_*.txt") for n in (4, 7, 8, 11, 12)}
    for n, path in paths.items():
        kv, logs = state(path)
        need(logs[:len(prev)] == prev)
        prev = logs
        rid = kv["hb2.run"]
        _, rows = segment(logs, rid, banner(b, mvid), n in (8, 12))
        if n == 4:
            first, day = rid, kv["rec.lastEod"]
            if b == "v44" and tag == "1217":
                need(day == "2026-12-18")
        if n in (4, 11):
            startup(rows, b, False)
            args = [] if n == 4 else ["--prev-run", first, "--prev-route", "r1"]
            offline_stage(parser, path, "flat_start" if n == 4 else "clean_restart", day,
                          "--build", b, "--mvid", mvid, *args)
            if n == 11:
                second = rid
        if n == 7:
            request = read(only(root, tag + "_a6_manual_on_*.txt"))
            utc = one(re.findall(r"Request creation completed at (\S+) UTC", request))
            offline_stage(parser, path, "handoff_ack", day, "--run", first, "--request-utc", utc)
        if n in (7, 11):
            audit = kv["hb2.lastCompletedAuditUtc"]
        if n in (8, 12):
            offline_stage(parser, path, "stopped", day, "--run", first if n == 8 else second,
                          "--expect-recovery", "False", "--route", "r1" if n == 8 else "r2", "--min-audit", audit)
    for step in ("5", "9", "12b"):
        lines = receipt(only(root, f"{tag}_a{step}_reconcile_*.txt"), "RECONCILED")
        need("new executions 0, new orders 0" in lines)
    release = read(only(root, tag + "_a10_release_*.txt"))
    need("removed: DEMO.manual while holding the instance lock" in release and "gate kept: True | lock kept: True" in release)
    removed = read(only(root, tag + "_a13_remove_*.txt"))
    need("rows 271 -> 270; every other row unchanged and off" in removed and removed.strip().endswith("[exit 0]"))
    return second


def accepted(root, name, rid, parser):
    # Earlier attempts can fail while a condition is still pending. The last
    # stage run must itself pass, with its own complete SR and full identity.
    suffix = "." + name + ".txt"
    latest = max(root.glob("sr_*.txt" + suffix))
    stage(latest, name, rid)
    path = latest.with_name(latest.name.removesuffix(suffix))
    kv, logs = state(path, parser)
    need(kv["hb2.run"] == rid)
    return path, logs


def stopped(root, prefix, rid, parser):
    summary = receipt(root / (prefix + "_summary.txt"), "ALL CHECKS PASSED")
    need(summary[-1] == session.PASS and f"run {rid}," in summary[0] and "ALL RUNS STOPPED" in summary
         and "row off: INSPECTION OK" in summary)
    final = only(root, prefix + "_sr_*_final.txt")
    stage(final.with_name(final.name + ".stopped.txt"), "stopped", rid)
    kv, logs = state(final, parser)
    need(kv["hb2.run"] == rid and grammar.g_st(logs[-1])[5] == rid)
    need(all(kv["hb2." + k] == kv["hb1." + k] for k in (*parser.FLAGS, "dispatchUtc", "lastCompletedAuditUtc")))
    tf = only(root, prefix + "_tf_*.txt")
    need(receipt(tf, "COMPLETE")[-1] == "[exit 0]")
    view, _ = parser.parse_tf(tf, strict=True)
    need(view and not view["nonterm"] and not view["pos"])
    recon = receipt(only(root, prefix + "_reconcile_*.txt"), "RECONCILED")
    return summary, final, logs, view, recon


def calibration(root, flat, identity, previous):
    env, st = cal.load_env(root / "cal.env"), data(root / "state.json")
    rid = st["run"]
    need((env["BUILD"], env["MVID"]) == identity and env["PREV_RUN"] == previous and env["PREV_ROUTE"] == "r2")
    need(env["DRILL"] == "18:30" and number(env["START_CASH"]) == number(BASE["BASE_CASH"]) and env["BASE_EXEC"] == "5")
    need(not st["hold"])
    session.normal(st)
    need(st["enable"] == "ok" and read(root / "morning_done") == "")
    absent(root / "morning_failed")
    session.accepted(root, rid)
    need(all(st[k] is True for k in ("start_ok", "baseline_ok", "recon_ok", "flat_done")))
    parser = BOT / "cal_fe/tools/state_eval.py"
    p, early = accepted(root, "clean_restart", rid, cal)
    offline_stage(parser, p, "clean_restart", env["DAY"], "--prev-run", previous, "--prev-route", "r2",
                  "--build", identity[0], "--mvid", identity[1], "--drill", env["DRILL"])
    if identity[0] != "v44":
        # P3 also applies to A4 and A11 in the earlier calibration history.
        need(not any(grammar.CC_RE.fullmatch(s) for s in early))
    startup(segment(early, rid, banner(*identity), False)[1], identity[0], True)
    done, done_logs = accepted(root, "cal_done", rid, cal)
    offline_stage(parser, done, "cal_done", env["DAY"], "--run", rid)
    summary, final, logs, view, report = stopped(root, "morning", rid, cal)
    need(re.fullmatch(r"calibration morning checks \d{4}-\d\d-\d\d \d\d:\d\d:\d\d CT, run " + rid +
                      ", watch end: NORMAL, hold: -", summary[0]))
    need(re.fullmatch(r"B6: SESSION OFF OK: cal_b6(?:_r[23])?", session.field(summary, "B6:")))
    offline_stage(parser, final, "stopped", env["DAY"], "--run", rid, "--expect-recovery", "True", "--route", "r3")
    need(logs[:len(done_logs)] == done_logs and done_logs[:len(early)] == early)
    segment(logs, rid, banner(*identity), True)
    # CAL_EVIDENCE_DIR is the calibration run. Keep only the constrained basename.
    ref = one(s for s in report if s.startswith("evidence: ")).split("/")[-1]
    need(re.fullmatch(r"\d{4}_reconcile_CAL_\d{6}_\d+\.txt", ref))
    need(only(root, "*_reconcile_CAL_*.txt").name == ref)
    need(session.field(summary, "CAL reconciliation:").endswith("/" + ref + ")"))
    full = receipt(root / ref, "RECONCILED")
    session.cal_detail([s for s in full if s.strip()])
    need(full[-1] == "[exit 0]" and one(s for s in full if s.startswith("new executions "))
         in ("new executions 2, new orders 3", "new executions 2, new orders 4"))
    need(all(s in full for s in report if not s.startswith("evidence: ")))
    return calibration_amounts(st, view, full)


def calibration_amounts(st, view, full):
    # demo_reconcile2 prints str() of each DB row without Time, followed by its ticks.
    rows = [ast.literal_eval(s.partition("exec ")[2].partition(" | time ")[0])
            for s in full if s.startswith("   exec ")]
    need(len(rows) == 2 and len(view["execs"]) == 7)
    fees = []
    for label, row, direction in zip(("entry", "exit"), rows, ("0", "1")):
        x = st[label]
        entry, exit_, qty, price, com, fee, name, oid, eid, side, instrument = row
        need((entry, exit_) == (("1", "0") if label == "entry" else ("0", "1")))
        need(number(qty) == 1 and side == direction and int(instrument) == BASE["BASE_INSTRUMENT"])
        need((name, oid, eid) == (x["name"], x["order_id"], x["id"]) and number(price) == number(cal.num(x["price"])))
        tab = one(t for t in view["execs"] if t["ID"] == eid)
        need((tab["Order ID"], tab["Name"], tab["Quantity"]) == (oid, name, "1"))
        need(number(cal.num(tab["Price"])) == number(price) and min(number(com), number(fee)) >= 0)
        fees.append(number(com) + number(fee))
        need(number(cal.num(tab["Commission"])) == fees[-1])
    base = number(BASE["BASE_CASH"])
    gross = 2 * (number(rows[1][3]) - number(rows[0][3]))
    rt = base + gross - number(view["cash"])
    need(rt > 0 and (sum(fees) == 0 or sum(fees) == rt))
    debit = base - number(st["entry_cash"]) if st["entry_cash"] is not None else None
    need(sum(fees) or debit is not None)
    if debit is not None:
        need(0 <= debit <= rt and (not sum(fees) or debit == fees[0]))
    need(all(number(v) in {base, number(view["cash"]), base - debit if debit is not None else base}
             for _, v in st["cash_series"]))
    return rt, number(-1) if sum(fees) else debit


def signed_fees(path):
    lines = [s for s in read(path).splitlines() if s.strip()]
    need(session.field(lines, "RESULT:") == lines[-1])
    amount = r"(-?[0-9]+(?:\.[0-9]+)?)"
    match = re.fullmatch(r"RESULT: FEE MODEL VERIFIED: VerifiedRoundTurn=" + amount +
                         " CashOnlyEntryPerMicro=" + amount + " CostPerMicro=" + amount, lines[-1])
    need(match)
    rt, debit, cost = map(number, match.groups())
    need(rt > 0 and (debit == -1 or 0 <= debit <= rt) and cost == 2)
    return rt, debit, cost
