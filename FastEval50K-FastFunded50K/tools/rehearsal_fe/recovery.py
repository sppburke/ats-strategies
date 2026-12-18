"""Read-only R149 reference, recovery receipt validation and offline job rendering."""
from decimal import Decimal
import json
from pathlib import Path
import re
import sys

H = Path(__file__).resolve().parent
B = H.parent
sys.path[:0] = [str(B / "install_fe"), str(B / "impl_recrec")]
import identity as install
import verify_record_recovery as checker

CAL = B / "cal_fe/run_20261217"
# Hashes of accepted masked files. No account, signal, order or run IDs in the kit.
SEALED = {
    "morning_sr_201827_final.txt": "ed7241d5e1acf8b7a91b7b16b0deb78a70370478f64d3531e9587f1867532b53",
    "morning_tf_201827.txt": "81590218e5cc27c2c8b3b4aadf510153e4d2b6a8c763b7d600b3013c948c5112",
    "1217_reconcile_CAL_201953_3734239.txt": "1cff5e875ac00e2598c2159ba52222b41c4e8c07aa0d9b6a3d431079d0fe64d0",
}
OLD, DAY = "2026-12-18", "2026-12-21"
SWAP = B / "impl_recswap/recswap"
FILES = ("expected_replacement.json", "m4_rows.txt", "pre_sr.txt", "pre_tf.txt",
         "post_rows.txt", "post_sr.txt", "post_tf.txt")
BIND = H / "1218_recovery_v1.json"


def need(ok):
    if not ok:
        raise ValueError("inconsistent recovery evidence")


def unique(pairs):
    obj = dict(pairs)
    need(len(obj) == len(pairs))
    return obj


def sealed():
    for name, sha in SEALED.items():
        need(install.digest(install.read(CAL / name)) == sha)
    sr, tf, db = [CAL / name for name in SEALED]
    state = checker.parse_sr(sr)
    view, err = checker.parse_tf(tf)
    detail = checker.parse_cal_reconcile(db)
    need(not err and view["cash"] == Decimal("50542.70") and not view["nonterm"] and not view["pos"])
    need(detail["new_counts"] == (2, 3) and detail["exit0"] and detail["reconciled"]
         and detail["view_counts"] == (12, 7, Decimal("50542.70")) and detail["rec_map"] == state["rec"])
    need(checker.check_all_runs_stopped(state["logs"], state["h2"]["run"]) == (True, [], 3))
    need(checker.STOP_RE.fullmatch(state["logs"][-1]).groups() ==
         ("True", state["rec"]["pendingSignal"], "True", "True", state["h2"]["run"]))
    return state, view, detail


def reader():
    state, _, _ = sealed()
    record = "".join(f"{k}={'@' if k == 'account' else state['rec'][k]}\n" for k in checker.KEYS17)
    heartbeat = "".join(f"{k[4:]}={v}\n" for k, v in state["kv"].items() if k.startswith("hb2."))
    job = install.read(install.I / "12_state_check.py").decode()
    need(job.count("R3 = None") == 1)
    return job.replace("R3 = None", "R3 = " + repr((record, heartbeat, state["kv"]["log.sha256"])))


def inventory(view):
    # Strategy and Position are transient UI labels. Compare all material history fields.
    return {k: sorted(({a: b for a, b in row.items() if a not in ("Strategy", "Position")}
                      for row in view[k]), key=lambda r: r["ID"]) for k in ("orders", "execs")}


def plan_for(state, view):
    kv, hb, marked = state["kv"], state["h2"], state["rec"]
    replacement = dict(marked, status="", recoveryRequired="0", pendingSignal="", pendingDate="",
                       confirmedProfit="-22.38", modelProfit="-22.5", dayPnl="-22.5")
    return dict(schema="fasteval_record_recovery_plan_v1", day=OLD, run=hb["run"],
                pending_signal=marked["pendingSignal"], replacement=replacement,
                pre_sr=dict(nowUtc=kv["nowUtc"], nowUtc2=kv["nowUtc2"], log_count=len(state["logs"]),
                            log_sha256=kv["log.sha256"], hb_dispatch_utc=hb["dispatchUtc"],
                            hb_audit_utc=hb["lastCompletedAuditUtc"], heartbeat=hb, manual_present=False),
                arithmetic=dict(start_cash="50565.08", entry_price="27465.25", exit_price="27455",
                                gross="-20.5", db_fees="0", final_cash="50542.7", charges="1.88",
                                cal_cost_per_micro="2", verified_rt="1.88", cash_only="0.94", b8_cost_per_micro="2"),
                inventory=dict(expected_orders=12, expected_execs=7,
                               order_ids=sorted(r["ID"] for r in view["orders"]),
                               exec_ids=sorted(r["ID"] for r in view["execs"])),
                rollover_preview=checker.begin_day_preview(Decimal("-22.38"), Decimal("-2000"), OLD, DAY))


def verify_swap(folder):
    need(folder.parent == SWAP and re.fullmatch(r"receipt-[a-z0-9_-]+", folder.name)
         and folder.is_dir() and not folder.is_symlink())
    files = {n: install.digest(install.read(folder / n)) for n in FILES}
    state, view, _ = sealed()
    plan = json.loads(install.read(folder / FILES[0]), object_pairs_hook=unique)
    need(plan == plan_for(state, view))
    prior = checker.parse_utc(state["kv"]["nowUtc2"])
    hashes = None
    for phase, rows, rec in (("pre", "m4", state["rec"]), ("post", "post", plan["replacement"])):
        grid = install.read(folder / (rows + "_rows.txt")).decode()
        match = re.fullmatch(r"DEMO FastEval50K rows: 0 \| rows 270\n"
                             r"DEMO inventory: \[\(([1-9]\d{0,2}), 'VORB Open', 'MNQ MAR27', False\)\]\n"
                             r"enabled accounts: \[\]\n([a-f0-9]{64})\n([a-f0-9]{64})\n\n?\[exit 0\]\n", grid)
        need(match and int(match[1]) <= 270 and match[2] != match[3])
        pair = match[2], match[3]
        need(hashes is None or hashes == pair)
        hashes = pair
        sr = checker.parse_sr(folder / (phase + "_sr.txt"))
        raw = sr["kv"].copy()
        need(not sr["dup"] and not sr["recbad"] and sr["logs"] == state["logs"] and sr["rec"] == rec)
        need(raw.pop("record.sha256").lower() == pair[int(phase == "post")])
        start, end = (checker.parse_utc(raw[k]) for k in ("nowUtc", "nowUtc2"))
        need(start > prior and 7 <= (end-start).total_seconds() <= 120)
        prior = end
        constant = lambda kv: {k: v for k, v in kv.items() if not k.startswith(("rec.", "nowUtc"))}
        need(constant(raw) == constant(state["kv"]))
        tf, err = checker.parse_tf(folder / (phase + "_tf.txt"))
        need(not err and not tf["nonterm"] and not tf["pos"] and tf["cash"] == view["cash"]
             and inventory(tf) == inventory(view))
    need(checker.verify_post_sr(plan, folder / "post_sr.txt", False, folder / "post_tf.txt",
                                folder / "post_rows.txt").passed)
    return files, state


def binding(folder):
    files, state = verify_swap(folder)
    build, tag, sha = install.target()
    need((build, tag) == ("v45", "1218"))
    proof = install.completed(tag, sha)
    need(install.read(install.I / "v45_complete.sha256") == proof)
    mvid = install.seed(tag, True)
    need(install.read(install.I / "v45.progress") == f"{sha}-{tag}-retained 12\n".encode())
    for step in ("00", "12"):
        account = install.read(install.I / (step + "_account_check.txt")).decode().splitlines()
        retained = install.read(install.I / (step + "_state_check.txt")).decode().strip().splitlines()
        need("profile: RETAINED_ACCOUNT 2026-12-18" in account and "RESULT: RECONCILED" in account and "new executions 0, new orders 0" in account
             and "view: DEMO orders 12, executions 7, cash 50542.70" in account
             and "RETAINED R3 VERIFIED" in retained and retained[-1] == "[exit 0]")
    obj = dict(schema="fasteval_flat_recovery_v1", build=build, tag=tag, day=DAY, mvid=mvid,
               source=sha, a1_sha256=install.digest(proof), receipt=folder.name, sha256=files)
    return obj, state


def bound():
    obj = json.loads(install.read(BIND), object_pairs_hook=unique)
    expected, state = binding(SWAP / obj["receipt"])
    need(expected == obj)
    return obj, state


def render(mode, day):
    state, _, detail = sealed()
    need(mode in ("RETAINED_ACCOUNT", "RECOVERED_FLAT", "SWAPPED_FLAT"))
    need(day == (DAY if mode == "RECOVERED_FLAT" else OLD))
    if mode != "RETAINED_ACCOUNT":
        bound()
    rows = dict(marked=state["rec"], orders=detail["order_rows"],
                executions=[[t, *terms] for terms, t in detail["exec_rows"]])
    job = install.read(H / "demo_reconcile2.py").decode()
    for key, val in (("MODE", mode), ("DAY", day), ("ENTRY_CASH", ""), ("RUN", "")):
        job = job.replace(f'"__{key}__"', repr(val))
    need(job.count("R3 = None") == 1)
    return job.replace("R3 = None", "R3 = " + repr(rows))


def main(action, *args):
    if action == "reader":
        print(reader(), end="")
    elif action == "render":
        print(render(*args), end="")
    elif action == "bind":
        obj, _ = binding(Path(args[0]))
        if not BIND.exists():
            with BIND.open("x") as f:
                json.dump(obj, f, sort_keys=True)
        need(bound()[0] == obj)
        print(obj["mvid"])
    elif action == "check":
        print(bound()[0]["mvid"])
    else:
        raise ValueError()


if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except Exception:
        sys.exit("STOP: missing or inconsistent sealed recovery evidence")
