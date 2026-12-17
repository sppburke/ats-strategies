"""Read an archived drill. No restart, release, record write or desktop job."""
from datetime import datetime, timedelta
import re

from kits import (HEX, archive, banner, baseline, data, drill, drill_faults, evaluator, evidence,
                  fields, grammar, need, number, observations, one, only, read, receipt,
                  segment, stage, startup, state, ticks)
from receipts import accepted, stopped


def before(root):
    env = drill.load_env(root / "drill.env")
    a, b = (data(root / name) for name in ("pre_first.json", "pre_baseline.json"))
    baseline.validate(env, a)
    expected = baseline.rolled(a, env["DAY"])
    for k in ("start", "floor", "confirmedProfit", "modelProfit", "dayPnl"):
        need(abs(number(b[k]) - number(expected[k])) < number("0.000001"))
        expected[k] = b[k]
    need(b == expected)
    if len(a["exec_ids"]) > 5 or len(a["order_ids"]) > 9:
        prior = data(root / "history.before.json")
        need(all(prior[k] == a[k] for k in ("order_terms", "exec_terms", "manual_ids")))
    kv, logs = state(root / "prior.state")
    need(kv["hb2.run"] == env["PREV_RUN"] == grammar.g_st(logs[-1])[5])
    need(all(kv["hb1." + k] == kv["hb2." + k] for k in ("dispatchUtc", "lastCompletedAuditUtc")))
    return env, b, logs


def working_pair(root, env, st, begin):
    """Require the qualified IDs in an actual pre-dispatch tab view."""
    side = env["DRILL_SIDE"]
    actions = drill.ROLES_BY_SIDE[side]["stop"][0]
    for path in sorted(root.glob("tf_*.txt"), reverse=True):
        match = re.fullmatch(r"tf_(\d{6})_\d+\.txt", path.name)
        if not match:
            continue
        at = datetime.strptime(env["EVENING"] + match[1], "%Y-%m-%d%H%M%S")
        if at > begin:
            continue
        view, _ = drill.parse_tf(path)
        need(view and len(view["pos"]) == 1 and len(view["nonterm"]) == 2)
        entry = one(x for x in view["execs"] if x["ID"] == st["entry"]["id"])
        need(entry["Order ID"] == st["entry"]["order_id"] and entry["Name"] == st["entry"]["name"]
             and entry["Quantity"] == "1" and entry["E/X"] == "Entry"
             and drill.num(entry["Price"]) == drill.num(st["entry"]["price"]))
        position = view["pos"][0]
        need(position["Side"] == ("Long" if side == "1" else "Short")
             and abs(int(position["Quantity"])) == 1 and position["Instrument"] in drill.CONTRACTS)
        for role, name in (("stop", "Stop loss"), ("target", "Profit target")):
            order = one(o for o in view["nonterm"] if o["ID"] == st["legs"][role])
            need(order["Name"] == name and order["State"] == "Working" and order["Filled"] == "0"
                 and drill.terms(order, role, st["entry"], int(side), actions))
        return
    raise ValueError()


def restart(root, rid, logs, begin):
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
    need(datetime.fromisoformat(before["ninjatrader_started_ct"]) < datetime.fromisoformat(after["ninjatrader_started_ct"]))
    need("INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off" in read(root / "d2_row.txt").splitlines())
    stage(root / "d2_stopped.check", "stopped", rid)
    offline, down = state(only(root, "sr_d2_down_*.txt"))
    need(down == logs and offline["hb2.run"] == rid)
    for k in (*drill.FLAGS, "dispatchUtc", "lastCompletedAuditUtc"):
        need(offline["hb1." + k] == offline["hb2." + k])
    return offline


def post_trade(root, env, st, pre, view, api):
    raw = only(root, "reconcile_POST.*")
    out = receipt(raw, "RECONCILED")
    need("fee_check_ok=True" in out and out[-1] == "[exit 0]")
    hist = data(root / "history.json")
    replacement = data(root / "replacement.json")
    need(hist == baseline.extract(raw, "HISTORY_JSON: ") and
         replacement == baseline.extract(raw, "REPLACEMENT_JSON: "))
    baseline.verify_record(root, root / "installed.state")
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
    need(new == {entry.order, legs["stop"], legs["target"], close.order})
    need(orders[entry.order].type == 1 and not any(orders[k].name.startswith("FPX") for k in new))
    for k in new:
        o = orders[k]
        need(o.qty == 1 and (o.status, o.filled) == ((2, 1) if k in (entry.order, close.order) else (1, 0)))
    for k, name in (("stop", "Stop loss"), ("target", "Profit target")):
        leg = orders[legs[k]]
        need(leg.oco == entry.id and leg.name == name)
        need((leg.type, leg.stop, leg.limit) == ((4, entry.price - side * 10, 0) if k == "stop"
                                                else (0, 0, entry.price + side * 20)))
    if close.order not in legs.values():
        h = baseline.handoff(root)
        need(h["order_id"] == close.order and h["execution_id"] == close.id and orders[close.order].type == 1)
        need(datetime.fromisoformat(h["authorized_ct"]) <= ticks(close.ticks))
    else:
        need(close.name == orders[close.order].name)
        if close.order == legs["target"]:
            need(side * (close.price - orders[close.order].limit) >= 0)
    if st.get("exit"):
        need(st["exit"]["id"] == close.id and st["exit"]["order_id"] == close.order)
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
    return entry, close, hist


def recovery(root, identity):
    env, pre, prior = before(root)
    st = data(root / "state.json")
    rid, kind = st["run"], env["DRILL_KIND"]
    need((env["BUILD"], env["MVID"]) == identity)
    need(st["kind"] == kind and st["start_ok"] and st["baseline_ok"] and st["recon_ok"])
    end = st["end"].split(":")[0]
    need(end in {"D1": ("D1_FLAT", "D1_OPEN_HELD", "D1_OPEN_UNHELD"),
                 "D2": ("D2_FLAT_BRACKET", "D2_OPEN_PROTECTED")}[kind])
    # Only the read-only gate branch. It binds outcome, acknowledged handoff, fault and markers.
    baseline.main(root, "gate", [])
    begin, down, finish = evidence.fault_times(root, env, st)
    need(datetime.fromisoformat(st["down"]) == down)
    working_pair(root, env, st, begin)
    summary, final, logs, view, _ = stopped(root, "post", rid, drill)
    need(f"({kind})" in summary[0] and f"watch end: {end}," in summary[0] and "POST reconciliation: RECONCILED" in summary)
    _, early = accepted(root, "clean_restart", rid, drill)
    _, check = accepted(root, kind.lower() + "_check", rid, drill)
    need(logs[:len(check)] == check and check[:len(early)] == early and early[:len(prior)] == prior)
    expected = banner(*identity)
    setup, start = segment(early, rid, expected, False)
    startup(start, identity[0], True)
    need(one(s for s in setup if grammar.g_dr(s)).endswith(f"at {env['DRILL']} Chicago, DrillOnly=True"))
    _, rows = segment(logs, rid, expected, True)
    need(observations.no_requests(rows))
    if "OPEN" in end:
        need("files.manual=1" in read(final).splitlines())
    cfg = dict(START_BALANCE=env["START_BALANCE"], MAX_MICROS="1", VERIFIED=env["VERIFIED_RT"],
               DEBIT=env["CASH_ONLY"], COST="2")
    api = evaluator(cfg, env["DAY"], {})
    entry, close, hist = post_trade(root, env, st, pre, view, api)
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
        off = restart(root, rid, logs, begin)
        now, _ = state(final)
        need(all(now[k] == v for k, v in off.items() if k.startswith(("rec.", "hb2.", "log.sha256"))))
    return kind, rid, hist, "OPEN" in end
