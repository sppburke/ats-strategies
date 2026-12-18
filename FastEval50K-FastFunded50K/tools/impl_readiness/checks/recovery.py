"""Read an archived drill. No restart, release, record write or desktop job."""
from datetime import datetime, timedelta
import re

from kits import (HEX, absent, diagnostic, local, archive, banner, baseline, data, drill, drill_faults, evaluator, evidence,
                  fields, grammar, need, number, observations, one, only, read, receipt,
                  represented, segment, stage, startup, state, ticks)
from cash import ENTRY, RT, START
from receipts import accepted, stopped
from completion import installation, restoration, row_receipts, session
from handoff import protected_wait
import bracket


def monday_pre(env, snapshot):
    """The adjacent legacy baseline validator allows v43/v44 only. Check Monday's exact profile."""
    banner("v45", env["MVID"])
    d1 = env["DRILL_KIND"] == "D1"
    need(env["EVENING"] == "2026-12-21" and env["DAY"] == "2026-12-22")
    need(env["PREV_ROUTE"] == ("ordinary" if d1 else "post_drill"))
    need(env["AUTO_HANDOFF_OPEN"] in ("yes", "no") and env["BASE_EXEC"] == str(len(snapshot["exec_ids"])))
    need(env["CUT_DURATION_SEC"] == "60" and env["RESTART_DOWN_SEC"] == "30")
    need(env["FAULT_AFTER_SEC"] == "90" and env["FAULT_MAX_SEC"] == ("180" if d1 else "600"))
    need(env["DRILL_SIDE"] == "1" and env["HOLD_MIN"] == "10")
    schedule = ("START_BY", "PACE_UNTIL", "WINDOW_OPEN", "DRILL", "ENTRY_LATEST", "EXIT_LATEST", "END_BY")
    need([env[k] for k in schedule] == (
        ["18:24:30", "18:27", "18:29:30", "18:30", "18:33:00", "18:45:00", "19:00:00"] if d1 else
        ["19:54:30", "19:57", "19:59:30", "20:00", "20:03:00", "20:15:00", "20:30:00"]))
    baseline.validate_fees(env)
    need((number(env["VERIFIED_RT"]), number(env["CASH_ONLY"])) == (RT, ENTRY))
    expected = baseline.rolled(snapshot, env["DAY"])
    need(number(env["PRE_CASH"]) == number(expected["cash"]))
    need(number(env["START_BALANCE"]) == number(expected["start"]) == START)
    for key, field in (("PRE_FLOOR", "floor"), ("PRE_MODEL_PROFIT", "modelProfit"),
                       ("PRE_CONFIRMED_PROFIT", "confirmedProfit"), ("PRE_DAY_PNL", "dayPnl")):
        represented(env[key], expected[field])


def before(root):
    read(root / "drill.env")
    env = drill.load_env(root / "drill.env")
    a, b = (data(root / name) for name in ("pre_first.json", "pre_baseline.json"))
    if env["BUILD"] == "v45":
        monday_pre(env, a)
    else:
        baseline.validate(env, a)
    expected = baseline.rolled(a, env["DAY"])
    for k in ("start", "floor", "confirmedProfit", "modelProfit", "dayPnl"):
        if env["BUILD"] == "v45":
            represented(b[k], expected[k])
        else:
            need(abs(number(b[k]) - number(expected[k])) < number("0.000001"))
        expected[k] = b[k]
    need(b == expected)
    if env["EVENING"] == "2026-12-21" or len(a["exec_ids"]) > 5 or len(a["order_ids"]) > 9:
        prior = data(root / "history.before.json")
        baseline.same_snapshot(a, prior)
        if env["BUILD"] == "v45":
            need(number(a["cash"]) == number(prior["cash"]))
            for key in ("start", "floor", "confirmedProfit", "modelProfit", "dayPnl"):
                represented(a[key], prior[key])
    kv, logs = state(root / "prior.state")
    need(kv["hb2.run"] == env["PREV_RUN"] == grammar.g_st(logs[-1])[5])
    need(all(kv["hb1." + k] == kv["hb2." + k] for k in ("dispatchUtc", "lastCompletedAuditUtc")))
    return env, b, logs


def working_pair(root, env, st, begin):
    """Require the qualified IDs in an actual pre-dispatch tab view."""
    for path in sorted(root.glob("tf_*.txt"), reverse=True):
        match = re.fullmatch(r"tf_(\d{6})_\d+\.txt", path.name)
        if not match:
            continue
        at = datetime.strptime(env["EVENING"] + match[1], "%Y-%m-%d%H%M%S")
        if at > begin:
            continue
        read(path)
        view, _ = drill.parse_tf(path, strict=True)
        # A later closure flag applies only after the handoff, never at READY.
        need(view and bracket.check_trade(env, dict(st, bracket_closed=False), view,
                                          *bracket.check_history(root, view, st)) == "BRACKET INTACT")
        if number(env["CASH_ONLY"]) >= 0:
            need(number(env["PRE_CASH"]) - number(view["cash"]) == number(env["CASH_ONLY"]))
        return
    raise ValueError()


def restart(root, rid, logs, begin, zero, finish):
    consent = only(root, "owner_restart_consent.ok")
    need(not consent.is_symlink() and consent.is_file())
    when = datetime.strptime(read(consent).strip(), "consented_ct=%Y-%m-%d %H:%M:%S")
    need(when.date() == begin.date() and when <= begin)
    before, after = [fields(root / k) for k in ("d2_state_before_exit.txt", "recover_state_after.txt")]
    for snapshot in (before, after):
        need(snapshot["ninjatrader_running"] == "1" and snapshot["runner_running"] == "0"
             and snapshot["runner_stop_flag"] == "True")
    need(re.fullmatch(HEX, before["dll_sha256"].lower()) and
         before["dll_sha256"] == after["dll_sha256"] == read(root / "d2_dll_before.sha256").strip())
    probes = sorted(root.glob("d2_probe_*.txt"))
    need(1 <= len(probes) <= 8 and probes == [root / f"d2_probe_{i}.txt" for i in range(1, len(probes)+1)])
    need([fields(p)["ninjatrader_running"] for p in probes] == ["1"] * (len(probes)-1) + ["0"])
    need(datetime.fromisoformat(before["ninjatrader_started_ct"]) < begin <= zero
         < datetime.fromisoformat(after["ninjatrader_started_ct"]) <= finish)
    need(read(root / "d2_row.txt").splitlines() == [session.INSPECTION, "[exit 0]"])
    stage(root / "d2_stopped.check", "stopped", rid)
    offline, down = state(only(root, "sr_d2_down_*.txt"))
    need(down == logs and offline["hb2.run"] == rid and offline["files.manual"] == "0")
    need(zero <= local(offline["nowUtc"]) < local(offline["nowUtc2"]) <= finish)
    for k in (*drill.FLAGS, "dispatchUtc", "lastCompletedAuditUtc"):
        need(offline["hb1." + k] == offline["hb2." + k])
    return offline


def post_trade(root, env, st, pre, view, api):
    raw = only(root, "reconcile_POST.*")
    out = receipt(raw, "RECONCILED")
    need(len(out) == 6 and out[1] == "fee_check_ok=True" and out[-2:] == ["RESULT: RECONCILED", "[exit 0]"])
    hist = data(root / "history.json")
    replacement = data(root / "replacement.json")
    need(hist == baseline.extract(raw, "HISTORY_JSON: ") and
         replacement == baseline.extract(raw, "REPLACEMENT_JSON: "))
    need(hist["manual_ids"] == pre["manual_ids"] and hist["lastEod"] == replacement["lastEod"] == env["DAY"])
    for key in ("start", "floor"):
        need(number(hist[key]) == number(replacement[key]) == number(pre[key]))
    need(replacement["recoveryRequired"] == "0" and replacement["status"] == "" and
         replacement["pendingDate"] == replacement["pendingSignal"] == "")
    previous, _ = archive(pre, api)
    orders, fills = archive(hist, api)
    for key in ("order_terms", "exec_terms"):
        need(all(hist[key][k] == v for k, v in pre[key].items()))
    need(sorted(o["ID"] for o in view["orders"]) == hist["order_ids"])
    need(sorted(x["ID"] for x in view["execs"]) == hist["exec_ids"])
    fresh = [x for x in fills if x.id not in pre["exec_terms"]]
    entry = one(x for x in fresh if (x.entry, x.exit) == (1, 0))
    close = one(x for x in fresh if (x.entry, x.exit) == (0, 1))
    side = int(env["DRILL_SIDE"])
    need(len(fresh) == 2 and (entry.direction, close.direction) == ((0, 1) if side == 1 else (1, 0)))
    need(entry.qty == close.qty == 1 and entry.ticks < close.ticks)
    need((entry.id, entry.order, entry.name) == tuple(st["entry"][k] for k in ("id", "order_id", "name")))
    need(entry.price == drill.num(st["entry"]["price"]))
    need(drill.ENTRY_RE_BY_SIDE[env["DRILL_SIDE"]].fullmatch(entry.name))
    new = set(orders) - set(previous)
    legs = st["legs"]
    need(len({entry.order, legs["stop"], legs["target"]}) == 3)
    need(new == {entry.order, legs["stop"], legs["target"]} and close.order in (legs["stop"], legs["target"]))
    need(orders[entry.order].type == 1 and not any(orders[k].name.startswith("FPX") for k in new))
    for k in new:
        o = orders[k]
        need(o.qty == 1 and (o.status, o.filled) == ((2, 1) if k in (entry.order, close.order) else (1, 0)))
    for k, name in (("stop", "Stop loss"), ("target", "Profit target")):
        leg = orders[legs[k]]
        need(leg.oco == entry.id and leg.name == name)
        need((leg.type, leg.stop, leg.limit) == ((4, entry.price - side * 10, 0) if k == "stop"
                                                else (0, 0, entry.price + side * 20)))
    need(close.name == orders[close.order].name and orders[entry.order].name == entry.name)
    need(orders[close.order].average == close.price and orders[entry.order].average == entry.price)
    if close.order == legs["target"]:
        need(side * (close.price - orders[close.order].limit) >= 0)
    if st.get("exit"):
        need((st["exit"]["id"], st["exit"]["order_id"], st["exit"]["name"]) == (close.id, close.order, close.name))
        need(drill.tab_time(st["exit"]["time"]) == ticks(close.ticks).replace(microsecond=0))
    need(bracket.check_trade(env, st, view, *bracket.check_history(root, view, st)) == "BRACKET CLOSED")
    for x in fresh:
        row = one(r for r in view["execs"] if r["ID"] == x.id)
        need(drill.tab_time(row["Time"]) == ticks(x.ticks).replace(microsecond=0)
             and drill.num(row["Price"]) == x.price and row["Order ID"] == x.order)
    gross = side * 2 * (number(close.price) - number(entry.price))
    rt, debit = number(env["VERIFIED_RT"]), number(env["CASH_ONLY"])
    final = number(pre["cash"]) + gross - rt
    need(rt > 0 and final == number(view["cash"]) == number(hist["cash"]))
    need(sum(number(x.commission) + number(x.fee) for x in fresh) == (rt if debit == -1 else 0))
    if debit >= 0:
        need(number(pre["cash"]) - number(st["entry_cash"]) == debit)
    for k in ("confirmedProfit", "modelProfit", "dayPnl"):
        # Match the drill producer's double arithmetic and cents rounding for the two deltas.
        v = (final - number(pre["start"]) if k == "confirmedProfit" else
             number(round(float(number(pre[k])) + float(gross) - 2.0, 2)))
        need(number(hist[k]) == v == number(replacement[k]))
    amounts = dict(pre_cash=number(pre["cash"]), gross=gross, final_cash=final, charges=rt,
                   new_confirmedProfit=number(hist["confirmedProfit"]), new_modelProfit=number(hist["modelProfit"]),
                   new_dayPnl=number(hist["dayPnl"]))
    arithmetic = " | ".join(["drill arithmetic: kind " + st["kind"], *(f"{k} {v:.2f}" for k, v in amounts.items())])
    need(out[0] == arithmetic)
    return entry, close, hist, arithmetic


def watch(root, st, env, end):
    kind, rid = st["kind"], st["run"]
    verdict = f"VERDICT {kind.lower()}_check: PASS | run {rid}"
    need(st["phase"] == "POST_FAULT" and st["enable"] == "ok" and st.get("run_seen") in (None, rid))
    need(st["check_rc"] == 0 and st["check_verdict"] == verdict)
    need(all(st[k] is True for k in ("start_ok", "baseline_ok", "recon_ok", "check_ok", "fault_valid", "post_tf_ok")))
    descriptions = {
        "D1_FLAT": verdict, "D2_FLAT_BRACKET": verdict,
        "D1_OPEN_HELD": "acknowledged; session watches read-only for bracket exit and verifies flatness "
                        "and no working orders before switch-off",
        "D1_OPEN_UNHELD": f"verified past {env['EXIT_LATEST']} with zero FPX and intact bracket; "
                          "establish exclusive control and verify switch before read-only bracket watch",
        "D2_OPEN_PROTECTED": ("manual switch installed (instance stopped), 1 micro open with intact bracket; "
                              "session verifies exclusive control and watches read-only for bracket exit" if st["hold"]
                              else "1 micro open with intact bracket after NinjaTrader restart; "
                              "session verifies exclusive control and switch before read-only bracket watch"),
    }
    need(st["end"] == end + ": " + descriptions[end] and st["flat_done"] is ("OPEN" not in end))
    # decide() records the END, then act() records it once more before exit.
    lines = read(root / "watch.log").splitlines()
    endings = [s for s in lines if re.match(r"^\d\d:\d\d:\d\d END ", s)]
    need(len(endings) == 2 and lines[-2:] == endings)
    need(all(re.fullmatch(r"\d\d:\d\d:\d\d END " + re.escape(st["end"]), s) for s in endings))
    ended = drill.at(env, lines[-1][:8])
    need(ended >= drill.at(env, st["fault_ended"]).replace(microsecond=0))
    need(read(root / "workspace_saved.ok") == "preserved_ct=" + env["EVENING"] + "\n")
    need(read(root / "owner_recovery.ok") == "supervised_ct=" + env["EVENING"] + "\n")
    return ended


def paired_reads(root, env, st, check_file, finish, ended):
    """Bind the last successful check to the account read used for the watch decision."""
    checked = drill.at(env, st["check_at"])
    started = drill.at(env, st["tf_started"])
    # For automatic HOLD, the watch pairs the reads when it requests control.
    # The acknowledgment and END can come considerably later.
    decision = drill.at(env, st["hold"]["asked"]) if st["hold"] else ended
    second = timedelta(seconds=1)
    need(decision < ended + second)
    for at in (checked, started):
        need(finish <= at < decision + second and decision - at <= timedelta(seconds=90))
    check, _ = state(check_file)
    need(check["files.manual"] == "0" and check["rec.pendingSignal"] == st["entry"]["name"])
    need(finish <= local(check["nowUtc"]) <= local(check["nowUtc2"]) - timedelta(seconds=7))
    need(local(check["nowUtc2"]) <= checked + timedelta(seconds=2))
    if st["kind"] == "D1" and not st["flat_done"]:
        need(started >= drill.at(env, env["EXIT_LATEST"]))
    # The watch samples the seconds clock and then names the file with a second clock call.
    path = one(p for t in (started, started + second) for p in root.glob(f"tf_{t:%H%M%S}_*.txt"))
    read(path)
    view, _ = drill.parse_tf(path, strict=True)
    need(view)
    trade = dict(st, bracket_closed=False)
    verdict = bracket.check_trade(env, trade, view, *bracket.check_history(root, view, trade))
    if st["flat_done"]:
        need(verdict == "BRACKET CLOSED")
        need(any(x["ID"] == st["exit"]["id"] for x in view["execs"]))
    else:
        need(verdict == "BRACKET INTACT")
        if number(env["CASH_ONLY"]) >= 0:
            need(number(env["PRE_CASH"]) - number(view["cash"]) == number(env["CASH_ONLY"]))


def post_checks(root, summary, report, post, st, end, arithmetic, after):
    kind, rid = st["kind"], st["run"]
    hold = (st["hold"] or {}).get("code", "-")
    need(read(root / "post_done") == "")
    need(read(only(root, "post_inspect_*.txt")).splitlines() == [session.INSPECTION, "[exit 0]"])
    need(report == [arithmetic, "RESULT: RECONCILED"])
    when = datetime.strptime(summary[0], f"drill post checks ({kind}) %Y-%m-%d %H:%M:%S CT, run {rid}, watch end: {end}, hold: {hold}")
    need(after <= local(post["nowUtc"]) and local(post["nowUtc2"]).replace(microsecond=0) <= when)
    account = one(s for s in read(only(root, "post_tf_*.txt")).splitlines() if s.startswith("SUMMARY:"))
    switch = ["manual switch present (release only after stopped reconciliation and format-9 update; RECOVERY.md 6)"]
    release = post["log.count"] + ":" + post["log.sha256"]
    need(summary[1:] == ["row off: INSPECTION OK", "stopped check passed", "ALL RUNS STOPPED",
                         *(switch if "OPEN" in end else []), "account: " + account, "POST reconciliation: RECONCILED",
                         arithmetic, "A10 release argument (log lines:digest): " + release, "RESULT: ALL CHECKS PASSED"])
    return when


def recovery(root, identity):
    env, pre, prior = before(root)
    st = data(root / "state.json")
    rid, kind = st["run"], env["DRILL_KIND"]
    need((env["BUILD"], env["MVID"]) == identity)
    need(st["kind"] == kind)
    end = st["end"].split(":")[0]
    need(end in {"D1": ("D1_FLAT", "D1_OPEN_HELD", "D1_OPEN_UNHELD"),
                 "D2": ("D2_FLAT_BRACKET", "D2_OPEN_PROTECTED")}[kind])
    # Only the read-only gate branch. It binds outcome, acknowledged handoff, fault and markers.
    baseline.gate(root)
    ended = watch(root, st, env, end)
    begin, down, finish = evidence.fault_times(root, env, st)
    need(datetime.fromisoformat(st["down"]) == down)
    working_pair(root, env, st, begin)
    summary, final, logs, view, report = stopped(root, "post", rid, drill)
    post, _ = state(final)
    start_file, early = accepted(root, "clean_restart", rid, drill)
    check_file, check = accepted(root, kind.lower() + "_check", rid, drill)
    need(logs[:len(check)] == check and check[:len(early)] == early and early[:len(prior)] == prior)
    expected = banner(*identity)
    setup, start = segment(early, rid, expected, False)
    if identity[0] == "v45":
        need(early == prior + setup + start and len(setup) == 4)
        need(segment(logs, rid, expected, True)[1][-1] == logs[-1])
    diagnostic(start_file, rid, startup(start, identity[0], True))
    need(rid != env["PREV_RUN"] and start[0][:10] == env["EVENING"])
    paired_reads(root, env, st, check_file, finish, ended)
    need(one(s for s in setup if grammar.g_dr(s)).endswith(f"at {env['DRILL']} Chicago, DrillOnly=True"))
    _, rows = segment(logs, rid, expected, True)
    need(observations.no_requests(rows))

    cfg = dict(START_BALANCE=env["START_BALANCE"], MAX_MICROS="1", VERIFIED=env["VERIFIED_RT"],
               DEBIT=env["CASH_ONLY"], COST="2")
    api = evaluator(cfg, env["DAY"], {})
    entry, close, hist, arithmetic = post_trade(root, env, st, pre, view, api)
    need(ticks(entry.ticks) < begin <= down <= ticks(close.ticks))
    need(grammar.g_st(rows[-1]).groups()[:4] == ("True", entry.name, "True", "True"))
    if kind == "D1":
        cut_end = evidence.stamp(root, "cut_end.txt", "D1_connected", rid, env["EVENING"])
        need(down <= cut_end <= finish)
        need(observations.observations(rows, ticks(entry.ticks).replace(microsecond=0), begin, finish,
                                       api.stamp(rows[-1]), ticks(close.ticks)))
        allowed = drill_faults()
        need(all(any(p.fullmatch(s[24:]) for p in allowed)
                 for s in rows if s[24:].startswith("additional safety fault:")))
        # Validate the actual outage read in addition to the times copied into state.json.
        for path in root.glob("sr_*.txt"):
            if not re.fullmatch(r"sr_\d{6}_\d+\.txt", path.name):
                continue
            kv, _ = drill.parse_sr(path)
            if kv and evidence.healthy(kv, st, env, outage=True):
                times = [(drill.utc(kv[k]) - timedelta(hours=6)).replace(tzinfo=None).isoformat()
                         for k in ("nowUtc", "nowUtc2")]
                if times == st["outage_pair"]:
                    break
        else:
            raise ValueError()
    else:
        need(not any(grammar.low(s).startswith(("hold:", "additionalsafetyfault:")) for s in rows))
        off = restart(root, rid, logs, begin, down, finish)
        need(all(post[k] == v for k, v in off.items() if k.startswith(("rec.", "hb2.", "log.sha256"))))
    manual = "OPEN" in end
    handed = False
    if manual:
        handed = protected_wait(root, env, st, finish, ended, post, logs, entry, close)
    else:
        for name in ("hold.request", "handoff.json", "bracket"):
            absent(root / name)
        need(not list(root.glob("hold_*.txt")) and not list(root.glob("sr_*.txt.handoff_ack.txt")))
    summary_time = post_checks(root, summary, report, post, st, end, arithmetic, max(ended, ticks(close.ticks)))
    installed = installation(root, st, post, summary_time, manual)
    removed = row_receipts(root, kind.lower(), rid, hist, max(ended, ticks(close.ticks)), post=post, installed=installed)
    restoration(root, env, removed)
    return kind, rid, hist, handed
