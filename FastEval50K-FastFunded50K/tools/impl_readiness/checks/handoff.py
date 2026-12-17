"""Distinguish a verified recovery from exposure during exclusive control."""
from datetime import datetime, timedelta
import re

from kits import (data, drill, grammar, local, need, number, one, only, read, stage, state, ticks)
from receipts import accepted
import bracket


def acknowledged(kv, logs, st, requested):
    rid = st["run"]
    need(kv["hb2.run"] == rid and kv["rec.pendingSignal"] == st["entry"]["name"])
    need(kv["files.manual"] == "1" and kv["stem.manual"] == "True")
    current = logs[next(i for i, s in enumerate(logs) if grammar.g_su(s) and grammar.g_su(s)[2] == rid):]
    transition = one(m for m in map(grammar.g_mn, current) if m)
    need(transition[1] == "ON" and transition[3] == rid and not any(map(grammar.g_st, current)))
    prior = local(transition[2])
    need(requested - timedelta(seconds=2) <= prior)
    for index, clock in (("1", "nowUtc"), ("2", "nowUtc2")):
        prefix = "hb" + index + "."
        need(all(kv[prefix + k] == "True" for k in drill.FLAGS))
        now = local(kv[clock])
        dispatch, audit = (local(kv[prefix + k]) for k in ("dispatchUtc", "lastCompletedAuditUtc"))
        need(now - timedelta(seconds=60) <= dispatch <= audit <= now + timedelta(seconds=2))
        need(prior <= dispatch if index == "1" else prior < dispatch)
        prior = audit
    need(local(kv["nowUtc2"]) - local(kv["nowUtc"]) >= timedelta(seconds=7))


def control(root, env, st, finish, ended, logs):
    h = data(root / "handoff.json")
    need(set(h) == {"run", "route", "authorized_ct", "exclusive", "verified"})
    # baseline.gate also checks the full identity and delegated route.
    authorized = datetime.strptime(h["authorized_ct"], "%Y-%m-%dT%H:%M:%S")
    request = read(root / "hold.request")
    need(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ\n", request))
    requested = local(request[:-1])
    need(finish <= requested <= authorized and requested.date() == authorized.date() and ended <= authorized)
    if st["hold"]:
        need(st["hold"]["request_utc"] == request[:-1])
        need(drill.at(env, st["hold"]["asked"]).replace(microsecond=0) <= requested)
    dispatch = read(only(root, "hold_*.txt"))
    created = re.fullmatch(r"Request creation completed at (\S+) UTC for [^\r\n]*DEMO\.manual\n", dispatch)
    need(created and requested <= local(created[1]) <= authorized)
    if st["kind"] == "D1":
        path, ack = accepted(root, "handoff_ack", st["run"], drill)
        kv, _ = state(path)
        acknowledged(kv, ack, st, requested)
        need(logs[:len(ack)] == ack and local(kv["nowUtc2"]) <= authorized)
    else:
        # D2 has no running acknowledgment. restart() checks the offline stop,
        # process restart, row inspection and frozen state against POST.
        need(st["shutdown_verified"] is True and not st.get("ack"))
        need(not list(root.glob("sr_*.txt.handoff_ack.txt")))
    return requested, authorized


def protected_wait(root, env, st, finish, ended, post, logs, entry, close):
    need(not st.get("exit") and (st["post_open_protected"] is True or st.get("bracket_closed") is True))
    requested, authorized = control(root, env, st, finish, ended, logs)
    directory = root / "bracket"
    need(directory.is_dir() and not directory.is_symlink())
    names = {p.name for p in directory.iterdir()} - {"defer_d2"}
    count = len(names) // 3
    need(count and names == {f"{name}_{i}.{ext}" for i in range(1, count + 1)
                             for name, ext in (("state", "txt"), ("state", "verdict"), ("view", "txt"))})
    running = st["kind"] == "D1"
    through = authorized
    for i in range(1, count + 1):
        path = directory / f"state_{i}.txt"
        kv, prefix = state(path)
        stage(path.with_suffix(".verdict"), "handoff_ack" if running else "stopped", st["run"])
        need(kv["files.manual"] == "1" and kv["stem.manual"] == "True" and kv["hb2.run"] == st["run"])
        need(logs[:len(prefix)] == prefix and all(kv[k] == v for k, v in post.items() if k.startswith("rec.")))
        need(through <= local(kv["nowUtc"]))
        through = local(kv["nowUtc2"])
        need(local(kv["nowUtc"]) + timedelta(seconds=7) <= through <= local(post["nowUtc"]))
        if running:
            acknowledged(kv, prefix, st, requested)
        else:
            need(prefix == logs and all(kv[k] == v for k, v in post.items() if k.startswith(("hb", "log."))))
        path = directory / f"view_{i}.txt"
        read(path)
        # The loop saves no view verdict file. Replay the same pure validator,
        # including strict TF parsing, prior terms, entry, OCO and sibling.
        verdict = bracket.check_view(root, env, st, path)
        if i < count:
            need(verdict == "BRACKET INTACT" and through < ticks(close.ticks))
        else:
            need(verdict == "BRACKET CLOSED")
            view, _ = drill.parse_tf(path, strict=True)
            for fill in (entry, close):
                row = one(x for x in view["execs"] if x["ID"] == fill.id)
                need(row["Order ID"] == fill.order and row["Name"] == fill.name)
                need(drill.num(row["Price"]) == fill.price and
                     drill.tab_time(row["Time"]) == ticks(fill.ticks).replace(microsecond=0))
                need(number(drill.num(row["Commission"])) == number(fill.commission) + number(fill.fee))
    # A first view already flat, including closure during acknowledgment, can
    # settle the drill. It supplies no independent post-authority open view.
    return (count > 1 and not st.get("bracket_closed") and st["post_open_protected"] is True
            and ticks(entry.ticks) < authorized < ticks(close.ticks))
