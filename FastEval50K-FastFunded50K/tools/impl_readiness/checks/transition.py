"""The only cross-build transfer. All inputs are masked local receipts."""
from datetime import datetime, timedelta
import ast
import re

from kits import (BASE, HEX, banner, cal, data, diagnostic, evaluator, grammar, local, need,
                  number, one, only, read, receipt, represented, segment, startup, state, sunday, ticks)
from cash import ENTRY, RT, SETTLED, START, bursts

DATES = ("lastEod", "confirmedDate", "modelDate", "dayPnlDate")
ACCOUNT = "view: DEMO orders 12, executions 7, cash 50542.70"
SESSION = ("session 2026-12-21, confirmed cash 50542.70, model -22.38, floor -2000.00, "
           "room 1977.62, daily 0.00, status trading")


def cal_terms(lines):
    """Project the printed CAL database rows into the later archive's column order."""
    orders, fills = {}, {}
    for line in lines:
        if line.startswith("   exec "):
            body, stamp = line[8:].split(" | time ")
            entry, exit_, q, price, com, fee, name, oid, eid, side, instrument = ast.literal_eval(body)
            need(eid not in fills and eid not in BASE["BASE_EXEC"])
            fills[eid] = [int(stamp), int(entry), int(exit_), int(q), number(price), number(com),
                          number(fee), name, oid, int(side), int(instrument)]
        if line.startswith("   order "):
            oid, name, action, kind, q, filled, status, oco, limit, stop, stamp, instrument, avg = ast.literal_eval(line[9:])
            need(oid not in orders and oid not in BASE["BASE_ORDERS"])
            orders[oid] = [name, int(action), int(kind), int(q), int(filled), int(status), oco,
                           number(limit), number(stop), int(stamp), int(instrument), number(avg)]
    need(len(orders) == 3 and len(fills) == 2)
    return orders, fills


def historical(root, flat, identity, previous, amounts):
    """R149 sampled endpoints and raw postings are independent requirements."""
    need(amounts == (RT, ENTRY))
    env, st = cal.load_env(root / "cal.env"), data(root / "state.json")
    need((env["EVENING"], env["DAY"]) == ("2026-12-17", sunday.CAL))
    need(st["base_exec_ids"] == sorted(BASE["BASE_EXEC"]))
    series = st["cash_series"]
    times = [datetime.strptime(t, "%H:%M:%S") for t, _ in series]
    need(times == sorted(set(times)))
    endpoints = []
    for _, amount in series:
        if not endpoints or number(amount) != endpoints[-1]:
            endpoints.append(number(amount))
    need(endpoints == [START, START - ENTRY, SETTLED])
    r2, prefix = state(only(flat, "1217_sr_a12_*.txt"))
    kv, logs = state(only(root, "morning_sr_*_final.txt"))
    rid = st["run"]
    pre, rows = segment(logs, rid, banner(*identity), True)
    need(r2["hb2.run"] == previous and logs == prefix + pre + rows)
    starts = [s[2] for s in map(grammar.g_su, logs) if s]
    need(len(starts) == len(set(starts)) == 3 and starts == [m[5] for m in map(grammar.g_st, logs) if m])
    need(grammar.g_st(rows[-1]).groups() == ("True", st["entry"]["name"], "True", "True", rid))
    lines = receipt(only(root, "*_reconcile_CAL_*.txt"), "RECONCILED")
    orders, terms = cal_terms(lines)
    api = evaluator(dict(START_BALANCE=str(START), MAX_MICROS="1", VERIFIED=str(RT),
                         DEBIT=str(ENTRY), COST="2"), sunday.CAL, {})
    fills = [api.Fill(*v[:9], eid, *v[9:]) for eid, v in terms.items()]
    entry, close = fills
    need(entry.price == number("27465.25") and close.price == number("27455") and close.name == "Stop loss")
    need(set(orders) >= {entry.order, close.order} and entry.name == kv["rec.pendingSignal"])
    need(all(x.instrument == BASE["BASE_INSTRUMENT"] for x in fills))
    target = one(v for k, v in orders.items() if k not in (entry.order, close.order))
    need(orders[entry.order] == [entry.name, 0, 1, 1, 1, 2, "", 0, 0, entry.ticks, entry.instrument, entry.price])
    need(orders[close.order] == ["Stop loss", 2, 4, 1, 1, 2, entry.id, 0, entry.price - 10,
                                 close.ticks, entry.instrument, close.price])
    need(target == ["Profit target", 2, 0, 1, 0, 1, entry.id, entry.price + 20, 0,
                    target[9], entry.instrument, 0] and target[9] >= entry.ticks)
    for when, (_, value) in zip(times, series):
        if number(value) == START - ENTRY:
            need(ticks(entry.ticks).time() <= when.time() < ticks(close.ticks).time())
    view, _ = cal.parse_tf(only(root, "morning_tf_*.txt"), strict=True)
    need(sorted(x["ID"] for x in view["execs"]) == sorted(BASE["BASE_EXEC"].union(terms)))
    need(sorted(x["ID"] for x in view["orders"]) == sorted(BASE["BASE_ORDERS"].union(orders)))
    need(one(s[24:] for s in rows if s[24:].startswith("cash expected ")) ==
         "cash expected NaN from 50565.08, gross -20.50, modeled net -22.50, execution fees 0, execution sequence 4")
    need(one(s[24:] for s in rows if s[24:].startswith("cash observed ")) ==
         "cash observed 50542.70, update 50542.70 sequence 9, pre-trade sequence 0")
    for line in rows:
        if line[24:].startswith("execution "):
            eid, oid, name, action, _, _, link, _, _ = api.parse(api.EXEC, line)
            x = one(x for x in fills if x.id == eid)
            need((oid, name, action, link) == (x.order, x.name, "Buy" if x.entry else "Sell",
                                               "" if x.entry else entry.name))
    need(bursts(api, rows, fills, START, 1, 0, 4, 9, historical=True) == SETTLED)
    return kv, logs, orders, terms


def retained(root):
    """Require step 12's retained ACCOUNT and inventory results plus the complete stopped SR."""
    reconciled(root / "12_account_check.txt", "1218", "ACCOUNT")
    lines = read(root / "12_state_check.txt").strip().splitlines()
    need([s for s in lines if s.startswith("DEMO files now:")] == ["DEMO files now: 5"])
    need([s for s in lines if "[exit " in s] == lines[-1:] == ["[exit 0]"])
    need(not any(s.lstrip().startswith(("STOP", "FAIL", "Traceback", "[job.sh]")) for s in lines))
    kv, logs = state(root / "12_retained_sr.txt")
    need(local(kv["nowUtc"]).date().isoformat() == "2026-12-18")
    need(kv["rec.status"] == "RECOVERY" and kv["rec.recoveryRequired"] == "1")
    need(grammar.g_st(logs[-1]).groups() == ("True", kv["rec.pendingSignal"], "True", "True", kv["hb2.run"]))
    return kv, logs


def reconciled(path, date, mode):
    lines = receipt(path, "RECONCILED")
    # reconcile.sh prints a summary. Resolve only its constrained basename in
    # the supplied archive, never the path on the machine that produced it.
    refs = [s.split("/")[-1] for s in lines if s.startswith("evidence: ")]
    if refs:
        ref = one(refs)
        need(re.fullmatch(date + r"_reconcile_[A-Z_]*" + mode + r"[A-Z_]*_\d{6}_\d+\.txt", ref))
        raw = receipt(path.parent / ref, "RECONCILED")
        need(all(s in raw for s in lines if s.startswith(("new executions ", "checks:", "view:"))))
        lines = raw
    need(lines[-1] == "[exit 0]" and re.fullmatch(r"checks: [1-9]\d*, failed 0",
                                                 one(s for s in lines if s.startswith("checks:"))))
    need(one(s for s in lines if s.startswith("new executions ")) == "new executions 0, new orders 0")
    need(one(s for s in lines if s.startswith("view:")) == ACCOUNT)
    return ref if refs else path.name


def swap_proof(folder, installed, archive):
    from impl_recrec import verify_record_recovery as verifier

    kv, logs, orders, fills = archive
    plan = data(folder / "expected_replacement.json")
    need(plan["schema"] == "fasteval_record_recovery_plan_v1" and plan["day"] == sunday.CAL)
    need(plan["run"] == kv["hb2.run"] and plan["pending_signal"] == kv["rec.pendingSignal"])
    pre = plan["pre_sr"]
    need(pre["log_count"] == len(logs) and pre["log_sha256"] == kv["log.sha256"])
    need(pre["heartbeat"] == {k: kv["hb2." + k] for k in verifier.HB_KEYS} and pre["manual_present"] is False)
    need(all(pre[k] == kv[k] for k in ("nowUtc", "nowUtc2")))
    need(plan["inventory"] == dict(expected_orders=12, expected_execs=7,
         order_ids=sorted(BASE["BASE_ORDERS"].union(orders)), exec_ids=sorted(BASE["BASE_EXEC"].union(fills))))
    arithmetic = dict(start_cash=START, entry_price="27465.25", exit_price="27455", gross="-20.50",
                      db_fees=0, final_cash=SETTLED, charges=RT, cal_cost_per_micro=2,
                      verified_rt=RT, cash_only=ENTRY, b8_cost_per_micro=2)
    need(all(number(plan["arithmetic"][k]) == number(v) for k, v in arithmetic.items()))
    replacement = {k[4:]: v for k, v in kv.items() if k.startswith("rec.")}
    replacement.update(status="", recoveryRequired="0", pendingSignal="", pendingDate="",
                       confirmedProfit="-22.38", modelProfit="-22.5", dayPnl="-22.5")
    need(plan["replacement"] == replacement)
    need(plan["rollover_preview"] == verifier.begin_day_preview(SETTLED - START, number(-2000), sunday.CAL, sunday.DAY))
    previous = local(kv["nowUtc2"])
    hashes = []
    for label, (current, history) in (("install", retained(installed)), ("pre", state(folder / "pre_sr.txt")),
                                      ("post", state(folder / "post_sr.txt"))):
        need(previous < local(current["nowUtc"]) <= local(current["nowUtc2"]) - timedelta(seconds=7))
        previous = local(current["nowUtc2"])
        need(history == logs and all(current[k] == v for k, v in kv.items()
                                     if k.startswith(("hb", "log.", "files.", "stem."))))
        if label != "post":
            need({k: v for k, v in current.items() if k.startswith("rec.")} ==
                 {k: v for k, v in kv.items() if k.startswith("rec.")})
        if label != "install":
            hashes.append(current["record.sha256"].lower())
    need(hashes[0] != hashes[1])
    for name in ("m4_rows.txt", "post_rows.txt"):
        lines = read(folder / name).splitlines()
        need([s for s in lines if re.fullmatch(HEX, s)] == hashes)
    view, _ = verifier.parse_tf(folder / "pre_tf.txt")
    need(view and not view["nonterm"] and not view["pos"] and view["cash"] == SETTLED)
    for kind, key in (("orders", "order_ids"), ("execs", "exec_ids")):
        need(sorted(x["ID"] for x in view[kind]) == plan["inventory"][key])
    need(verifier.verify_post_sr(plan, folder / "post_sr.txt", False, folder / "post_tf.txt",
                                  folder / "post_rows.txt").passed)
    return previous


def rolled(kv, manual=False, day=sunday.DAY, preview=None):
    """Check the complete clean record, allowing serialization noise on computed balances."""
    expected = dict(format="9", mode="evaluation", FundedVersion="10", start="50565.08",
                    status="", recoveryRequired="0", pendingSignal="", pendingDate="",
                    **dict.fromkeys(DATES, day))
    rec = {k[4:]: v for k, v in kv.items() if k.startswith("rec.")}
    balances = preview or dict(floor=-2000, confirmedProfit="-22.38", modelProfit="-22.38", dayPnl=0)
    for k in ("floor", "confirmedProfit", "modelProfit", "dayPnl"):
        represented(rec.pop(k), balances[k])
    need(rec == expected)
    for name in ("manual.gate", "log", "lock", "txt.heartbeat", "manual"):
        present = name != "manual" or manual
        need(kv["files." + name] == str(int(present)) and kv["stem." + name] == str(present))


def recovered_flats(root, identity, history, after):
    """A4 starts a new R1 after marked R3. A11 restarts only after that R1's clean stop."""
    previous = history
    runs = {m[2] for m in map(grammar.g_su, history) if m}
    need(len(runs) == 3)
    request = read(only(root, "1218_a6_manual_on_*.txt"))
    requested = local(one(re.findall(r"Request creation completed at (\S+) UTC", request)))
    for step in (4, 7, 8, 11, 12):
        path = only(root, f"1218_sr_a{step}_*.txt")
        kv, logs = state(path)
        active, stopped, manual = step in (4, 11), step in (8, 12), step in (7, 8)
        rolled(kv, manual)
        now, end = local(kv["nowUtc"]), local(kv["nowUtc2"])
        need(after < now <= end - timedelta(seconds=7) and now.date().isoformat() == "2026-12-20")
        if active:
            rid = kv["hb2.run"]
            need(rid not in runs)
            runs.add(rid)
            prefix = previous
        need(kv["hb2.run"] == rid and logs[:len(previous)] == previous)
        pre, rows = segment(logs, rid, banner(*identity), stopped)
        need(logs == prefix + pre + rows)
        need(len(pre) == 3 and pre[0][24:] == "session close enabled=True, seconds=30, tick=0.25, point value=2, "
             "fees per micro=unknown, first fill requires reconciliation")
        need(re.fullmatch(r"trading hours .+, cash sessions \d+, ranges \d+, MaxMicros 1, quantity Strategy, "
                          "brackets PerEntryExecution", pre[1][24:]))
        start = datetime.fromisoformat(rows[0][:23])
        watchdog = one(i for i, s in enumerate(rows) if grammar.g_ws(s))
        watch = datetime.fromisoformat(rows[watchdog][:23])
        need(datetime(2026, 12, 20, 17) <= start <= watch <= now + timedelta(seconds=2))
        need(one(s[24:] for s in rows if s[24:].startswith("session ")) == SESSION)
        need(re.fullmatch(r"live on MNQ (03-27|MAR27), start 50565\.08, yardstick [0-9.]+, active contract True, "
                          "mode evaluation, status trading", one(s[24:] for s in rows[:watchdog] if s[24:].startswith("live on "))))
        need(not any(grammar.trading(s) or grammar.c_dr(s) or grammar.low(s).startswith(
            ("usdcashvalue", "additionalsafetyfault:")) for s in rows))
        need(not grammar.conn_problems(rows))
        if active:
            need(start >= after)
            diagnostic(path, rid, startup(rows, "v45", False))
        transitions = [m for m in map(grammar.g_mn, rows) if m]
        holds = [s[24:] for s in rows if grammar.low(s).startswith("hold:")]
        if manual:
            event = one(transitions)
            need(event[1] == "ON" and event[3] == rid and "DEMO.manual, run=" in event[0])
            need(requested - timedelta(seconds=2) <= local(event[2]) <= local(kv["hb1.dispatchUtc"]))
            need(holds == ["HOLD: manual recovery, all authored order actions disabled until restart (no new entries until restart)"])
        else:
            need(not transitions and not holds)
        for n, at in (("1", now), ("2", end)):
            hb = {k[4:]: v for k, v in kv.items() if k.startswith("hb" + n + ".")}
            need(all(hb[k] == str(v) for k, v in dict(completed=True, held=manual, manualHold=manual,
                                                       stateOk=True, validated=True, recoveryRequired=False).items()))
            dispatch, audit = local(hb["dispatchUtc"]), local(hb["lastCompletedAuditUtc"])
            need(watch - timedelta(seconds=2) <= dispatch <= audit <= at + timedelta(seconds=2))
            if stopped:
                need(all(kv["hb1." + k] == v for k, v in hb.items()))
                stop = datetime.fromisoformat(rows[-1][:23])
                need(grammar.g_st(rows[-1]).groups() == ("False", "", "True", "True", rid))
                need(min_audit <= audit <= stop + timedelta(seconds=2) and watch <= stop <= now + timedelta(seconds=2))
            else:
                need(at - timedelta(seconds=60) <= dispatch and (n == "1" or min_audit < dispatch))
                min_audit = audit
        if step == 4:
            need(end <= requested)
        if step == 8:
            release = read(only(root, "1218_a10_release_*.txt"))
            match = re.fullmatch(r"command exit 0\nremoved: DEMO\.manual while holding the instance lock "
                                 r"\| heartbeat still since (\S+) \| gate kept: True \| lock kept: True\n?", release)
            need(match and dispatch <= local(match[1]) <= end)
        after, previous = end, logs
    need(len({reconciled(only(root, f"1218_a{step}_reconcile_*.txt"), "1220", "FLAT")
              for step in ("5", "9", "12b")}) == 3)
    removal = read(only(root, "1218_a13_remove_*.txt")).strip().splitlines()
    need(one(s for s in removal if s.startswith("RESULT:")) == "RESULT: old DEMO FastEval50K row removed; "
         "rows 271 -> 270; every other row unchanged and off")
    need([s for s in removal if "[exit " in s] == removal[-1:] == ["[exit 0]"])
    return logs
