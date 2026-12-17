"""Revisit each ordinary run using the pre-drill full SR and PRE database archive."""
from datetime import date, datetime, timedelta
import re

from kits import (BASE, CT, HEX, archive, banner, baseline, data, diagnostic, evaluator, grammar,
                  local, need, number, one, read, segment, slots, startup, state, sunday, ticks)
from completion import row_receipts
from startup_pin import startup_id


def settings(root):
    cfg = data(root / "settings.json")
    need(cfg == data(root / "disabled.json") and cfg["MAX_MICROS"] in ("1", "40"))
    rt, debit, cost = (number(cfg[k]) for k in ("VERIFIED", "DEBIT", "COST"))
    need(number(cfg["START_BALANCE"]) == number(BASE["BASE_CASH"]) and rt > 0 and cost == 2)
    need(debit == -1 or 0 <= debit <= rt)
    return cfg, (rt, debit, cost)


def report(folder, day, slot, mode, previous):
    r = data(folder / "evidence.json")
    need((r["day"], r["slot"], r["mode"]) == (day, slot, mode))
    need(all(r[k] is True for k in ("complete", "running", "paired")) and r["issues"] == [])
    need(all(r[k] == 0 for k in ("positions", "working", "holds", "faults", "differences")))
    need(r["comparisons"] > 0 and re.fullmatch(HEX, r["logDigest"]) and r["lines"] > 0)
    need(r["flags"] == [dict(completed=True, held=False, manualHold=False,
                              validated=True, stateOk=True, recoveryRequired=False)] * 2)
    t1, t2 = map(datetime.fromisoformat, r["sampleTimes"])
    a1, a2 = map(datetime.fromisoformat, r["auditTimes"])
    need(t2 - t1 >= timedelta(seconds=7) and a2 > a1)
    for t, a in ((t1, a1), (t2, a2)):
        need(t.tzinfo and a.tzinfo and -2 <= (t - a).total_seconds() <= 60)
    if previous:
        need(a1 > datetime.fromisoformat(previous["auditTimes"][1]))
        need(all(r[k] >= previous[k] for k in ("lines", "orders", "executions")))
        if previous["lines"] == r["lines"]:
            need(r["logDigest"] == previous["logDigest"])
    for key in slots.SLOTS:
        counts = r["slots"][key]
        for k in ("entries", "micros", "pairs", "exits"):
            need(type(counts[k]) is int and counts[k] >= 0)
        need(counts["entries"] <= counts["pairs"] <= counts["micros"])
        need(counts["entries"] <= counts["exits"] <= counts["micros"])
    if mode == "ORD":
        need(r["reconciled"] is True and r["dailyMicros"] == sum(v["micros"] for v in r["slots"].values()))
        need(r["dailyExecutions"] == sum(v["pairs"] + v["exits"] for v in r["slots"].values()))
    return r


def schedule(root, through, identity, cfg):
    cal, pin, attempt = (data(root / (s + ".json")) for s in ("calendar", "pin", "attempt"))
    first = pin["day"]
    need(first == attempt["day"] == min(d for d, c in cal.items() if c != "closed"))
    need(attempt["mvid"] == identity[1] and attempt["config"] == cfg)
    need(all(re.fullmatch(HEX, pin[k]) for k in ("run", "history", "prefix")))
    need(first <= through and through in cal and cal[through] != "closed")
    span = (date.fromisoformat(through) - date.fromisoformat(first)).days
    need(span < len(cal) and all((date.fromisoformat(first) + timedelta(days=i)).isoformat() in cal
                                 for i in range(span + 1)))
    prev = report(root, first, "start", "START", None)
    need(prev["pin"] == pin and not any(v["micros"] for v in prev["slots"].values()))
    initial = prev["lines"]
    expected, days = set(), {}
    for day, slot, when, mode in slots.due(cal):
        if not first <= day <= through:
            continue
        folder = root / (day + "_" + slot)
        expected.add(folder.name)
        due = data(folder / "due.json")
        need((due["day"], due["slot"], due["mode"], due["due"]) == (day, slot, mode, when.isoformat()))
        observed = datetime.fromisoformat(due["observed"])
        need(0 <= (observed - when).total_seconds() < 180)
        need(read(folder / "summary.txt") == f"ORD OK {slot}\n")
        current = report(folder, day, slot, mode, prev)
        t1, t2 = (datetime.fromisoformat(t).astimezone(CT).replace(tzinfo=None) for t in current["sampleTimes"])
        sent = datetime.fromisoformat(read(folder / "sent").strip())
        # Match the admission and finish limits in controller.py and monitor.py.
        limit = (when.replace(hour=8, minute=37 if slot == "morning" else 44)
                 if slot in ("morning", "night") else when + timedelta(seconds=615))
        need(observed <= t1 < when + timedelta(minutes=3) and t2 <= sent < limit)
        need(current.get("pin", pin) == pin)
        if prev["day"] == day:
            for name in slots.SLOTS:
                need(all(current["slots"][name][k] >= v for k, v in prev["slots"][name].items()))
        prev = current
        if mode == "ORD":
            days[day] = current
    observed = {p.name for p in root.iterdir() if re.match(r"^\d{4}-\d\d-\d\d_", p.name)}
    need(observed == expected and through in days)
    return cal, pin, days, initial, attempt


def saved_start(root, identity, rid, logs, initial, cfg, pin, snap, reports):
    path = root / "startup.state"
    kv, early = state(path)
    need(kv["hb2.run"] == rid and logs[:len(early)] == early and len(early) >= initial)
    pre, rows = segment(early, rid, banner(*identity), False)
    diagnostic(path, rid, startup(rows, identity[0], True))
    need(slots.trading_day(local(kv["nowUtc"])) == pin["day"])
    need(local(kv["nowUtc2"]) >= local(kv["nowUtc"]) + timedelta(seconds=7))
    if identity[0] == "v44":
        need(startup_id(root, identity[1]) == rid)
    if pin["day"] != sunday.DAY:
        return
    need(cfg["MAX_MICROS"] == "1" and number(cfg["DEBIT"]) >= 0)
    binding = sunday.binding(root, cfg)
    need(binding == data(root / "sunday.json"))
    need(0 < binding["lines"] == len(early) - len(pre) - len(rows))
    previous = grammar.g_st(early[binding["lines"] - 1])
    need(previous and previous.groups() == ("True", binding["signal"], "True", "True", binding["predecessor"]))
    need(number(pin["cash"]) == number(binding["cash"]) and number(pin["floor"]) == number(binding["preview"]["floor"]))
    need(local(kv["nowUtc"]).date().isoformat() == "2026-12-20")
    for key in ("floor", "confirmedProfit", "modelProfit", "dayPnl"):
        need(number(kv["rec." + key]) == number(binding["preview"][key]))
    need(kv["rec.lastEod"] == sunday.DAY and kv["rec.status"] == "" and kv["rec.recoveryRequired"] == "0")
    folder = root / (sunday.DAY + "_midday")
    history = data(folder / "history.before.json")
    need(sunday.digest(history) == reports[sunday.DAY]["archive"] and history["lastEod"] == sunday.DAY)
    need(history["manual_ids"] == data(root / "manual_ids.json"))
    baseline.same_snapshot(snap, baseline.rolled(history, snap["lastEod"]))
    row_receipts(root, "ord_one", rid, history, datetime.fromisoformat(read(folder / "sent").strip()))


def posting_check(api, lines, posts, qty, entry_fees):
    """Stricter than CashPathAgrees. A subsequent correct balance cannot erase a short debit."""
    if not qty:
        return set()
    values = [api.parse(api.OBSERVED, s) for s in lines if s[24:].startswith("cash observed ")]
    _, _, seq, pre = values[-1]
    expected = one(api.parse(api.EXPECTED, s) for s in lines if s[24:].startswith("cash expected "))
    end, start, last = number(expected[0]), number(expected[1]), int(expected[-1])
    seq, pre = int(seq), int(pre)
    need(pre <= last < seq)
    debit = number(api.DEBIT) * qty if api.DEBIT >= 0 else entry_fees
    paid = start - debit
    # Look at every event, including those before the last execution and those later corrected.
    chain = [number(posts[i]) for i in range(pre + 1, seq + 1)]
    need(chain and chain[-1] == end)
    need(all(c in (start, paid, end) for c in chain))
    if api.DEBIT < 0:
        return {"reported"}
    # Require positive evidence of the amount before exit. An ambiguous overlap is manual.
    before_exit = []
    for s in lines:
        if s[24:].startswith("execution ") and api.parse(api.EXEC, s)[6]:
            break
        if s[24:].startswith("USD CashValue "):
            n, v, _ = api.parse(api.POSTING, s)
            if pre < int(n) <= last:
                before_exit.append(number(v))
    need(all(v in (start, paid) for v in before_exit))
    if debit > 0:
        need(paid in before_exit and all(v == paid for v in before_exit[before_exit.index(paid):]))
        return {"exact-debit"}
    return {"zero-debit"}


def demonstrations(api, group, orders, fills, posts):
    slot, sig, side, requested, _, _, deadline, *_ = api.parse(api.SUBMIT, group[1])
    entry = one(o for o in orders if o.name == sig)
    entries = [x for x in fills if x.order == entry.id]
    exits = sorted((x for x in fills if x.order != entry.id), key=lambda x: x.ticks)
    q = sum(x.qty for x in entries)
    texts = [s[24:] for s in group]
    flags = posting_check(api, group, posts, q, sum(number(x.commission) + number(x.fee) for x in entries))
    if int(requested) > q and entry.status == 1 and "cancellation requested for remaining " + sig in texts:
        if q:
            flags.add("partial-cancel")
        elif api.MAX == 1:
            flags.add("entry-cancel")
    if not q:
        return flags
    flags.add(slot)
    if len(entries) > 1:
        flags.add("pairs")
        if len({x.price for x in entries}) > 1:
            flags.add("prices")
    # Require a working pair before the closing execution, not merely two eventual terminal rows.
    first_exit = next(i for i, s in enumerate(group) if s[24:].startswith("execution ")
                      and api.parse(api.EXEC, s)[6])
    events = [api.parse(api.ORDER_EVENT, s) for s in group[:first_exit] if s[24:].startswith("order ")]
    legs = [o for o in orders if o.oco in {x.id for x in entries}]
    if all(any(e[0] == o.id and e[4] == "Working" and e[6] == "0" and e[9] == o.oco
               for e in events) for o in legs) and len(legs) == 2 * len(entries):
        flags.add("working")
    if any(o.status == 1 and o.filled == 0 for o in legs):
        flags.add("sibling")
    if api.MAX == 1:
        need(q == 1 and len(entries) == len(exits) == 1)
        flags.add("one")
    for order in (o for o in orders if o.name.startswith("FPX") and o.filled):
        # Check exposure at the last logged decision for this request. Managed callbacks
        # (even fills) can precede the managed return.
        checks = [(i, re.fullmatch(r"exit \((.+)\) checking " + re.escape(order.name) +
                                   r" qty (\d+) signed (-?\d+)", t)) for i, t in enumerate(texts)]
        checked = [(i, m) for i, m in checks if m]
        if not checked:
            continue
        i, decision = checked[-1]
        known = {api.parse(api.EXEC, s)[0] for s in group[:i] if s[24:].startswith("execution ")}
        remaining = sum(x.qty if x.entry else -x.qty for x in fills if x.id in known)
        need(order.qty == int(decision[2]) == remaining and int(decision[3]) == remaining * int(side))
        need(all(x.id not in known for x in exits if x.order == order.id))
        if 0 < remaining < q:
            flags.add("residual")
        if 0 < order.filled < order.qty:
            flags.add("partial-fpx")
        reason = "scheduled CT deadline " + deadline
        if decision[1] == reason and "exit wanted: " + reason in texts[:i]:
            need(api.stamp(group[i]) >= datetime.fromisoformat(deadline))
            need(all(ticks(x.ticks) >= datetime.fromisoformat(deadline) for x in exits if x.order == order.id))
            flags.add("timed")
    if any(x.name.startswith("FPX") for x in exits) and any(x.name in ("Stop loss", "Profit target") for x in exits):
        flags.add("mixed-exits")
    return flags


def ordinary(root, through, identity, logs, snap):
    cfg, fees = settings(root)
    calendar, pin, reports, initial, attempt = schedule(root, through, identity, cfg)
    api = evaluator(cfg, pin["day"], calendar)
    rid = one(grammar.g_su(s)[2] for s in logs if grammar.g_su(s) and api.digest(grammar.g_su(s)[2]) == pin["run"])
    saved_start(root, identity, rid, logs, initial, cfg, pin, snap, reports)
    pre, rows = segment(logs, rid, banner(*identity), True)
    need(len(pre) == 3 and pre[0][24:].startswith("session close enabled=True, seconds=30, tick=0.25, point value=2, fees per micro="))
    need(number(pre[0].split("=")[-1]) == fees[0])
    need(pre[1].endswith(f", MaxMicros {api.MAX}, quantity Strategy, brackets PerEntryExecution"))
    lo = logs.index(rows[0])
    need(lo < initial <= reports[through]["lines"] < lo + len(rows))
    need(slots.trading_day(api.stamp(rows[0])) == pin["day"] and
         api.stamp(rows[0]) >= datetime.fromisoformat(attempt["start"]) - api.TOL)
    need(grammar.g_st(rows[-1]).groups()[:4] == ("False", "", "True", "True"))
    need(not any(grammar.c_dr(s) or grammar.c_mn(s) or "cancellation failed for " in s for s in rows))
    startup(rows, identity[0], False)
    need(not any(grammar.CC_RE.fullmatch(s) for s in rows[initial - lo:]))
    need(not any(m and "ConnectionLost" in m.group(3, 4) for m in map(grammar.CU_RE.fullmatch, rows)))
    all_orders, all_fills = archive(snap, api)
    relevant = lambda t: pin["day"] <= slots.trading_day(ticks(t)) <= through
    orders = {k: v for k, v in all_orders.items() if relevant(v.ticks)}
    fills = [x for x in all_fills if relevant(x.ticks)]
    need(all(x.order in orders for x in fills))
    posts, active, stats = {}, [], {}
    day = None
    cursor, cash, floor = 0, pin["cash"], pin["floor"]
    flags, callbacks, executions = set(), set(), set()
    for index, line in enumerate(rows, lo):
        t = line[24:]
        # The last daily check predates the stop. Only already matched callbacks
        # may repeat outside a reservation, including during that final gap.
        if t.startswith("execution "):
            event = api.parse(api.EXEC, line)
            need(active or event in callbacks)
            callbacks.add(event)
            executions.add(event[0])
        elif t.startswith("duplicate execution "):
            need(t.removeprefix("duplicate execution ") in executions)
        elif t.startswith("order "):
            event = api.parse(api.ORDER_EVENT, line)[:-1]
            need(active or (event[0] and event[4] in BASE["TERMINAL"] and event in callbacks))
            callbacks.add(event)
        if t.startswith("USD CashValue"):
            n, amount, utc = api.parse(api.POSTING, line)
            api.utc_time(utc)
            need(int(n) == len(posts) + 1)
            posts[int(n)] = float(number(amount))
        if t.startswith("session "):
            d, *values = api.parse(api.SESSION, line)
            need(not active and d in reports and slots.trading_day(api.stamp(line)) == d)
            if day != d:
                if day:
                    floor = max(floor, min(cash - api.BASE - 2000, 100))
                day, model, daily = d, cash - api.BASE, 0
                stats[day] = {k: dict.fromkeys(("entries", "micros", "pairs", "exits"), 0) for k in slots.SLOTS}
                api.check_trade.__globals__["DAY"] = day
                api.EVIDENCE["slots"] = stats[day]
            need(api.amounts(values, (cash, model, floor, min(model, cash - api.BASE) - floor, daily)))
        if t.startswith("recovery marker"):
            need(day and not active and initial <= index < reports[day]["lines"])
            active = [line]
        elif active:
            active.append(line)
            if t.startswith("retired "):
                need(index < reports[day]["lines"])
                prior = orders.copy()
                cash, model, daily, cursor = api.check_trade(active, day, orders, fills, posts, cursor,
                                                             cash, model, daily, floor)
                need(not api.EVIDENCE["issues"])
                used = prior.keys() - orders.keys()
                new = demonstrations(api, active, [prior[k] for k in used], [x for x in fills if x.order in used], posts)
                flags.update(new)
                if api.MAX == 1 and "one" in new:
                    flags.update("single-" + f for f in new)
                active = []
        elif t.startswith(("submitting ", "closed ", "applied ", "cash expected ", "retired ", "FPX")):
            raise ValueError()
    need(not active and not orders and stats == {k: v["slots"] for k, v in reports.items()})
    need(all(api.same(posts[i], cash) for i in range(cursor + 1, len(posts) + 1)))
    return pin["run"], fees, flags
