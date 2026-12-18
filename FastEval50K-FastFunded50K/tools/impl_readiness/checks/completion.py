"""Read-only replay of the session, stopped installation and Monday receipts."""
from datetime import datetime, timedelta
import hashlib
import re

from kits import (HEX, absent, baseline, data, drill, fields, local, need,
                  one, only, read, state, sunday)
from cal_fe import evidence as session
from session_off.history import compare_archive
import monday


def command(path):
    text = read(path)
    need(text.startswith("command exit 0\n") and text.count("command exit ") == 1)
    lines = [s for s in text.splitlines()[1:] if s.strip()]
    need(lines and not any(s.lstrip().startswith(session.FAILURES) for s in lines))
    return lines


def attempt(root, name, mode):
    # A partially written later attempt must not revive an earlier success.
    tags = set()
    for path in root.glob(f"{name}*_{mode}_*"):
        m = re.fullmatch(rf"({name}(?:_r[23])?)_{mode}_.+", path.name)
        need(m)
        tags.add(m[1])
    return max(tags)


def row_receipts(root, name, rid, history, earliest, *, post=None, installed=None):
    previous = None
    log_hash = post["log.sha256"] if post else None
    for mode in (("off",) if name == "ord_multi" else ("off", "remove")):
        tag = attempt(root, name, mode)
        prefix = f"{tag}_{mode}_"

        def path(step):
            return root / (prefix + step + ".txt")

        def job(step):
            lines = command(path(step))
            session.job(lines)
            return lines

        session.inspected(job("inspect"))
        if mode == "off":
            need(read(path("result")) == f"command exit 0\nSESSION OFF OK: {tag}\n")
            need(command(path("confirm")) == [session.INSPECTION, "ROW OFF: " + tag])
            session.disabled(job("disable"))
            command(path("prestate"))
            pre = session.heartbeat(path("prestate"), rid, frozen=False)
            need(local(pre["nowUtc"]) >= earliest)
            earliest = local(pre["nowUtc2"])
        else:
            removed = job("remove")
            need(session.field(removed, "RESULT:") == "RESULT: old DEMO FastEval50K row removed; "
                 "rows 271 -> 270; every other row unchanged and off")
            need(session.field(removed, "other DEMO rows:") == "other DEMO rows: [('VORB Open', 'MNQ MAR27', False)]")
            check = job("check")
            need(session.field(check, "DEMO FastEval50K rows:") == "DEMO FastEval50K rows: 0 | rows 270")
            need(session.field(check, "enabled accounts:") == "enabled accounts: []")
            inventory = re.fullmatch(r"DEMO inventory: \[\(([1-9]\d*), 'VORB Open', 'MNQ MAR27', False\)\]",
                                     session.field(check, "DEMO inventory:"))
            need(inventory and int(inventory[1]) <= 270)
        command(path("state"))
        kv = session.heartbeat(path("state"), rid)
        need(local(kv["nowUtc"]) >= earliest and kv["log.since"] == "")
        if mode == "remove":
            need(kv["files.manual"] == "0" and kv["rec.recoveryRequired"] == "0")
            if installed:
                need(local(kv["nowUtc"]) >= installed)
        elif post:
            need(local(kv["nowUtc2"]) <= local(post["nowUtc"]) and kv["files.manual"] == post["files.manual"])
        if log_hash is None:
            log_hash = kv["log.sha256"]
        need(kv["log.sha256"] == log_hash)
        earliest = local(kv["nowUtc2"])
        session.stopped(command(path("runs")))
        saved = data(root / (prefix + "history.json"))
        need(saved["run"] == rid and saved["matched"] is True)
        if name == "ord_one":
            need(saved["archive"] == sunday.digest(history))
        views = saved["views"]
        need(set(views) == ({"before", "after"} if mode == "off" else {"before"}))
        for view in views.values():
            compare_archive(view, history)
            need(previous is None or previous == view)
            previous = view
    return earliest


def installation(root, st, post, summary_time, manual):
    directory = root / "record_install"
    need(directory.is_dir() and not directory.is_symlink())
    need(read(directory / "result.txt") == "DRILL INSTALL VERIFIED\n")
    proof_path = directory / "before.txt"
    proof = fields(proof_path)
    need(len(read(proof_path).splitlines()) == len(proof) == 7)
    receipt = directory / "readback.state"
    back = fields(receipt)
    need(len(read(receipt).splitlines()) == len(back) == 22)
    need(proof["run"] == post["hb2.run"] == st["run"])
    need(proof["pendingSignal"] == post["rec.pendingSignal"] == st["entry"]["name"])
    need(post["rec.recoveryRequired"] == "1" and post["rec.status"] == "RECOVERY")
    keys = "dispatchUtc lastCompletedAuditUtc completed held run manualHold stateOk validated recoveryRequired".split()
    hb = "".join(k + "=" + post["hb2." + k] + "\n" for k in keys)
    need(proof["log.sha256"] == post["log.sha256"] and
         proof["heartbeat.sha256"] == hashlib.sha256(hb.encode()).hexdigest())
    old, new = proof["marked.sha256"], proof["replacement.sha256"]
    need(re.fullmatch(HEX, old) and re.fullmatch(HEX, new) and old != new and back["record.sha256"] == new.upper())
    baseline.verify_record(root, receipt)
    installed = root / "installed.state"
    baseline.verify_record(root, installed)
    actual, logs = state(installed)
    need(logs == state(only(root, "post_sr_*_final.txt"))[1])
    need(all(actual[k] == v for k, v in post.items() if k.startswith(("hb", "files.", "stem.", "log."))))
    need(post["files.manual"] == str(int(manual)) and post["stem.manual"] == str(manual))
    need(post["files.manual.gate"] == "1" and post["stem.manual.gate"] == "True")
    need(local(post["nowUtc2"]) < local(proof["nowUtc2"]) < local(back["nowUtc2"]) <= local(actual["nowUtc"]))
    need(summary_time <= local(proof["nowUtc2"]) and local(actual["nowUtc2"]) - local(actual["nowUtc"]) >= timedelta(seconds=7))
    if manual:
        release = re.fullmatch(r"removed: DEMO\.manual while holding the instance lock \| heartbeat still since (\S+) "
                               r"\| gate kept: True \| lock kept: True\n", read(root / "release.private"))
        need(release and local(post["hb2.dispatchUtc"]) <= local(release[1]) <= local(post["nowUtc2"]))
    else:
        absent(root / "release.private")
    return local(actual["nowUtc2"])


def restoration(root, env, after):
    absent(root / "charts.failed")
    need(read(root / "charts.restored") == "CHARTS RESTORED OK\n")
    timers = read(root / "timers.before").splitlines()
    need(len(timers) == len(set(timers)) and
         all(re.fullmatch(r"ats-(paper|fwd)-[A-Za-z0-9_.@-]+\.timer", t) for t in timers))
    labels = read(root / "paper_labels_before.sha256").strip()
    restored = fields(root / "charts_after.txt")
    need(re.fullmatch(HEX, labels.lower()) and restored["ninjatrader_running"] == "1"
         and labels == restored["labels_sha256"] == fields(root / "charts_before.txt")["labels_sha256"])
    if env["DRILL_KIND"] == "D2":
        need(restored["ninjatrader_started_ct"] == fields(root / "recover_state_after.txt")["ninjatrader_started_ct"])
    need(read(root / "inventory_status.txt").splitlines() == ["INVENTORY paper=1 ES=1 NQ=1", "[exit 0]"])
    lines = read(root / "hb_after.txt").splitlines()
    for symbol in ("ES", "NQ"):
        line = one(s for s in lines if s.startswith("FWD2 " + symbol + " "))
        need(line.startswith(tuple(f"FWD2 {symbol} instrument={symbol} {c} " for c in ("03-27", "MAR27"))))
        bar = dict(re.findall(r"(\w+)=(\S+)", line))
        need(bar["session_day"] == env["DAY"] and bar["coverage"] in ("building", "ok")
             and int(bar["prior_cash"]) >= 23 and -5 <= int(bar["bar_age_s"]) <= 180
             and datetime.fromisoformat(bar["last_bar_ct"]) >= after.replace(microsecond=0))


def admission(first, second, env, pre, hist):
    """Replay the saved Monday decision without checking today's clock or creating a receipt."""
    need(first == second.parent / "run_D1_20261221" and second.name == "run_D2_20261221")
    need(not second.is_symlink() and env["DAY"] == "2026-12-22")
    baseline.same_snapshot(pre, hist)
    need(data(second / "history.before.json") == hist)
    need(state(second / "prior.state")[1] == state(first / "installed.state")[1])
    result = monday.settled(first)
    done = data(first / "d1_complete.json")
    completed = datetime.fromisoformat(done.pop("completed_ct"))
    need(done == result and result["run"] == env["PREV_RUN"])
    need(drill.at(env, result["recovered_ct"]) <= completed < monday.CUTOFF)
    need(local(session.heartbeat(first / "d1_remove_state.txt", result["run"])["nowUtc2"]) <= completed)
    for line in read(first / "hb_after.txt").splitlines():
        if line.startswith(("FWD2 ES ", "FWD2 NQ ")):
            need(datetime.fromisoformat(re.search(r"last_bar_ct=(\S+)", line)[1]) <= completed)
    saved = data(second / "d2_start.json")
    started = datetime.fromisoformat(saved.pop("started_ct"))
    need(saved == dict(evening=monday.EVENING, predecessor=result["run"], completed_ct=completed.isoformat()))
    need(completed <= started < monday.CUTOFF)
    consent = datetime.strptime(read(second / "owner_restart_consent.ok"), "consented_ct=%Y-%m-%d %H:%M:%S\n")
    need(started.replace(microsecond=0) <= consent)
    decision, grant = second / "owner_extra_hold.decision.txt", second / "owner_extra_hold.ok"
    request = result["request"]
    if request:
        need(local(request) <= completed)
        need(monday.private(decision) == "2026-12-16 Pre-authorize one more\n")
        need(monday.private(grant) == f"authorize_extra_hold=D2 {monday.EVENING} {request}\n")
    else:
        absent(decision)
        absent(grant)
