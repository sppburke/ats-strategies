"""Revisit each ordinary run using the pre-drill full SR and PRE database archive."""
from datetime import date, datetime, timedelta
import re

from kits import (BASE, CT, HEX, archive, banner, baseline, data, diagnostic, evaluator, grammar,
                  local, need, number, one, read, represented, segment, slots, startup, state, sunday, ticks)
from completion import attempt as off_attempt, row_receipts
from cash import RT, ENTRY, START, bursts, posting
from transition import rolled, SESSION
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


def later_source(root, through, previous):
    """A Wednesday ORD archive and independent stopped SR must extend the settled D2."""
    _, _, rid, hist, folder = previous
    need(through == "2026-12-23")
    prefix = state(folder / "installed.state")[1]
    need(grammar.g_st(prefix[-1])[5] == rid)
    off = off_attempt(root, "ord_multi", "off")
    # session_off redacts numeric order IDs and some prices. Its raw log hash
    # survives. Use a separate full masked read for the actual trade callbacks.
    original, _ = state(root / (off + "_off_state.txt"))
    kv, logs = state(root / "stopped.state")
    need(local(original["nowUtc2"]) < local(kv["nowUtc"]) <= local(kv["nowUtc2"]) - timedelta(seconds=7))
    need(all(original[k] == v for k, v in kv.items() if k.startswith(("hb", "log."))))
    need(grammar.g_st(logs[-1])[5] == kv["hb2.run"])
    snap = data(root / (through + "_midday") / "history.before.json")
    need(snap["lastEod"] == through and snap["manual_ids"] == hist["manual_ids"] == data(root / "manual_ids.json"))
    rolled(kv, day=through, preview=snap)
    opening = baseline.rolled(hist, through)
    return logs, snap, (prefix, opening)


def preserved(snap, day, orders, fills):
    for key, prior, column in (("order_terms", orders, 9), ("exec_terms", fills, 0)):
        actual = {k: row for k, row in snap[key].items() if slots.trading_day(ticks(row[column])) < day}
        need(actual.keys() == prior.keys())
        for k, expected in prior.items():
            need(len(actual[k]) == len(expected))
            for a, b in zip(actual[k], expected):
                need(a == b if isinstance(b, str) else number(a) == number(b))


def opening_history(snap, archive):
    _, _, orders, fills = archive
    orders, fills = orders.copy(), fills.copy()
    for key, terms in BASE["BASE_ORDER_TERMS"].items():
        stamp, avg = BASE["BASE_ORDER_EXTRA"][key]
        orders[key] = [*terms, stamp, BASE["BASE_INSTRUMENT"], round(avg, 6)]
    for key, terms in BASE["BASE_EXEC_TERMS"].items():
        stamp, fee, commission = BASE["BASE_EXEC_EXTRA"][key]
        fills[key] = [stamp, *terms[:4], commission, fee, *terms[4:], BASE["BASE_INSTRUMENT"]]
    preserved(snap, sunday.DAY, orders, fills)


def saved_start(root, identity, rid, logs, initial, cfg, pin, snap, reports, bridge):
    path = root / "startup.state"
    kv, early = state(path)
    need(kv["hb2.run"] == rid and logs[:len(early)] == early and len(early) >= initial)
    pre, rows = segment(early, rid, banner(*identity), False)
    diagnostic(path, rid, startup(rows, identity[0], True))
    need(slots.trading_day(local(kv["nowUtc"])) == pin["day"])
    need(local(kv["nowUtc2"]) >= local(kv["nowUtc"]) + timedelta(seconds=7))
    if identity[0] == "v44":
        need(startup_id(root, identity[1]) == rid)
    if identity[0] == "v45":
        # schedule() binds attempt/config/day/MVID/evidence, and ordinary() resolves
        # the complete run digest. Require the exact validated predecessor as well.
        need(bridge and early == bridge[0] + pre + rows)
        need(datetime.fromisoformat(bridge[0][-1][:23]) < datetime.fromisoformat(rows[0][:23])
             <= local(kv["nowUtc"]) + timedelta(seconds=2))
        need(not any(grammar.trading(s) or grammar.c_mn(s) or grammar.c_dr(s) for s in rows))
        need(sunday.digest(rid) == pin["run"] and logs[-1] == segment(logs, rid, banner(*identity), True)[1][-1])
        first = data(root / "evidence.json")
        need(first["pin"] == pin and first["orders"] == (12 if pin["day"] == sunday.DAY else len(bridge[1]["order_ids"]))
             and first["executions"] == (7 if pin["day"] == sunday.DAY else len(bridge[1]["exec_ids"])))
        need(reports[pin["day"]]["orders"] == len(snap["order_ids"]) and
             reports[pin["day"]]["executions"] == len(snap["exec_ids"]))
        for n, clock in (("1", "nowUtc"), ("2", "nowUtc2")):
            hb = "hb" + n + "."
            need(all(kv[hb + k] == v for k, v in dict(completed="True", held="False", manualHold="False",
                     stateOk="True", validated="True", recoveryRequired="False").items()))
            at = local(kv[clock])
            need(at - timedelta(seconds=60) <= local(kv[hb + "dispatchUtc"]) <=
                 local(kv[hb + "lastCompletedAuditUtc"]) <= at + timedelta(seconds=2))
        need(local(kv["hb1.lastCompletedAuditUtc"]) < local(kv["hb2.dispatchUtc"]))
        if pin["day"] == "2026-12-23":
            _, opening = bridge
            need(cfg["MAX_MICROS"] == "40" and pin["cash"] == opening["cash"])
            represented(pin["floor"], opening["floor"])
            rolled(kv, day=pin["day"], preview=opening)
            preserved(snap, pin["day"], opening["order_terms"], opening["exec_terms"])
            folder = root / (pin["day"] + "_midday")
            need(sunday.digest(snap) == reports[pin["day"]]["archive"])
            row_receipts(root, "ord_multi", rid, snap, datetime.fromisoformat(read(folder / "sent").strip()))
            return
        need(pin["day"] == sunday.DAY and snap["manual_ids"] == {})
        history, swap, archive = bridge
        need((root / "expected_replacement.json").read_bytes() == (swap / "expected_replacement.json").read_bytes())
        need(history[:len(archive[1])] == archive[1] and grammar.g_st(history[-1])[1] == "False")
        need(one(s[24:] for s in rows if s[24:].startswith("session ")) == SESSION)
        rolled(kv)
        opening_history(snap, archive)
    elif pin["day"] != sunday.DAY:
        return
    need(cfg["MAX_MICROS"] == "1" and number(cfg["DEBIT"]) >= 0)
    binding = sunday.binding(root, cfg)
    need(binding == data(root / "sunday.json"))
    prior_length = len(bridge[2][1]) if identity[0] == "v45" else len(early) - len(pre) - len(rows)
    need(0 < binding["lines"] == prior_length)
    previous = grammar.g_st(early[binding["lines"] - 1])
    need(previous and previous.groups() == ("True", binding["signal"], "True", "True", binding["predecessor"]))
    need(number(pin["cash"]) == number(binding["cash"]) and number(pin["floor"]) == number(binding["preview"]["floor"]))
    need(local(kv["nowUtc"]).date().isoformat() == "2026-12-20")
    for key in ("floor", "confirmedProfit", "modelProfit", "dayPnl"):
        represented(kv["rec." + key], binding["preview"][key])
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


def verified_cash(api, lines, posts, orders, fills, side, before, cursor):
    """Replay all events, including idle updates and intermediate observations."""
    expected = one(api.parse(api.EXPECTED, s) for s in lines if s[24:].startswith("cash expected "))
    end, start, gross, net, fees, last = map(number, expected)
    need(start == before and fees == 0)
    observed = [api.parse(api.OBSERVED, s) for s in lines if s[24:].startswith("cash observed ")]
    if not fills:
        need(start == end and gross == net == 0 and all(v == start for i, v in posts.items() if i > cursor))
        for cached, update, n, base in observed:
            need(cursor <= int(base) <= int(n) <= len(posts) and number(cached) == start)
            if int(n) > int(base):
                need(number(update) == start)
        return set()
    seq, pre = map(int, observed[-1][2:])
    need(cursor <= pre <= last < seq <= len(posts))
    need(all(posts[i] == start for i in range(cursor + 1, pre + 1)))
    index = pre
    for cached, update, n, base in observed:
        need(int(base) == pre and index <= int(n) <= seq)
        index = int(n)
        need(number(update) == number(cached) == (posts[index] if index > pre else start))
    actual = bursts(api, lines, fills, start, side, pre, last, seq, orders={o.id: o for o in orders})
    units = sum(x.qty for x in fills if x.entry)
    need(actual == end == posts[seq] and gross == end - start + RT * units and net == gross - 2 * units)
    return {"exact-debit"}


def demonstrations(api, group, orders, fills, posts, current=False, before=None, cursor=0):
    slot, sig, side, requested, _, _, deadline, *_ = api.parse(api.SUBMIT, group[1])
    entry = one(o for o in orders if o.name == sig)
    entries = [x for x in fills if x.order == entry.id]
    exits = sorted((x for x in fills if x.order != entry.id), key=lambda x: x.ticks)
    q = sum(x.qty for x in entries)
    texts = [s[24:] for s in group]
    if current:
        flags = verified_cash(api, group, posts, orders, fills, int(side), before, cursor)
    else:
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


def ordinary(root, through, identity, logs, snap, bridge=None):
    cfg, fees = settings(root)
    calendar, pin, reports, initial, attempt = schedule(root, through, identity, cfg)
    current = identity[0] == "v45"
    if current:
        need(fees == (RT, ENTRY, 2) and through == pin["day"] in (sunday.DAY, "2026-12-23"))
        need([(k, t.strftime("%H:%M"), mode) for d, k, t, mode in slots.due(calendar) if d == through] ==
             [("morning", "08:31", "CHECK"), ("night", "08:35", "CHECK"),
              ("open", "11:20", "CHECK"), ("midday", "14:35", "ORD")])
    api = evaluator(cfg, pin["day"], calendar)
    rid = one(grammar.g_su(s)[2] for s in logs if grammar.g_su(s) and api.digest(grammar.g_su(s)[2]) == pin["run"])
    saved_start(root, identity, rid, logs, initial, cfg, pin, snap, reports, bridge)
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
    if current:
        need(all(slots.trading_day(ticks(x.ticks)) <= through for x in [*all_orders.values(), *all_fills]))
    relevant = lambda t: pin["day"] <= slots.trading_day(ticks(t)) <= through
    orders = {k: v for k, v in all_orders.items() if relevant(v.ticks)}
    fills = [x for x in all_fills if relevant(x.ticks)]
    need(all(x.order in orders for x in fills))
    posts, active, stats = {}, [], {}
    day = None
    cursor, cash, floor = 0, pin["cash"], pin["floor"]
    ledger, last_stamp = number(cash), None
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
            if current:
                n, value, stamp = posting(api, line)
                need(last_stamp is None or last_stamp <= stamp)
                last_stamp = stamp
                posts[n] = value
            else:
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
                prior, previous = orders.copy(), cursor
                cash, model, daily, cursor = api.check_trade(active, day, orders, fills, posts, cursor,
                                                             cash, model, daily, floor)
                used = prior.keys() - orders.keys()
                new = demonstrations(api, active, [prior[k] for k in used], [x for x in fills if x.order in used],
                                     posts, current, ledger, previous)
                if current:
                    # The adjacent v44 checker only knows endpoint ranges. Replace
                    # that one predicate with the complete raw replay above.
                    if "exact-debit" in new:
                        ledger = posts[cursor]
                        if api.EVIDENCE["issues"] == ["unexplained cash movement"]:
                            api.EVIDENCE["issues"].pop()
                need(not api.EVIDENCE["issues"])
                flags.update(new)
                if api.MAX == 1 and "one" in new:
                    flags.update("single-" + f for f in new)
                active = []
        elif t.startswith(("submitting ", "closed ", "applied ", "cash expected ", "cash observed ",
                           "cash confirmed ", "retired ", "FPX")):
            raise ValueError()
    need(not active and not orders and stats == {k: v["slots"] for k, v in reports.items()})
    if current:
        need(all(posts[i] == ledger for i in range(cursor + 1, len(posts) + 1)))
        need(ledger == number(snap["cash"]))
        final = data(root / (through + "_midday") / "history.before.json")
        need(number(final["cash"]) == ledger and number(final["start"]) == START)
        for k, amount in (("confirmedProfit", ledger - START), ("modelProfit", model),
                          ("dayPnl", daily), ("floor", floor)):
            represented(final[k], amount)
    else:
        need(all(api.same(posts[i], cash) for i in range(cursor + 1, len(posts) + 1)))
    return pin["run"], fees, flags
