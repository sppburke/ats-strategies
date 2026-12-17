"""Evaluate private post-handoff evidence without changing the drill watch state."""
from datetime import datetime
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from baseline import gate, read, require
from drill_eval import (CONTRACTS, ENTRY_RE_BY_SIDE, ROLES_BY_SIDE, at, load_env, num,
                        parse_sr, parse_tf, tab_time, terms)


def check_state(root, env, st, path):
    sr, _ = parse_sr(path)
    require(sr and sr["files.manual"] == "1" and sr["stem.manual"] == "True"
            and sr["rec.pendingSignal"] == st["entry"]["name"])
    req = (root / "hold.request").read_text().removesuffix("\n")
    require(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", req))
    if st["hold"]:
        require(st["hold"]["request_utc"] == req)
    if st["kind"] == "D1":
        stage = "handoff_ack"
        args = ["--marked", "--drill-fault", "d1", "--request-utc", req]
    else:
        # The switch was installed after shutdown. A stopped instance cannot acknowledge it.
        stage = "stopped"
        args = ["--route", "d2", "--expect-recovery", "True"]
        runs = subprocess.run([sys.executable, "-IB", Path(env["H"])/"runs_check.py", path],
                              capture_output=True, text=True, timeout=30, check=True)
        require(not runs.stderr and re.fullmatch(r"ALL RUNS STOPPED(?: \([1-9]\d* runs\))?", runs.stdout.splitlines()[-1]))
    cmd = [sys.executable, "-IB", Path(env["DH"])/"drill_state_eval.py", stage, path,
           "--day", env["DAY"], "--run", st["run"], "--evidence", root,
           "--start", env["START_BALANCE"], "--floor", env["PRE_FLOOR"],
           "--confirmed-profit", env["PRE_CONFIRMED_PROFIT"], "--model-profit", env["PRE_MODEL_PROFIT"],
           "--day-pnl", env["PRE_DAY_PNL"], "--verified-rt", env["VERIFIED_RT"], "--drill-side", env["DRILL_SIDE"], *args]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    with path.with_suffix(".verdict").open("x") as out:
        out.write(result.stdout)
    require(result.returncode == 0 and not result.stderr and
            [s for s in result.stdout.splitlines() if s.startswith("VERDICT ")] == [f"VERDICT {stage}: PASS | run {st['run']}"])


def new_rows(rows, base):
    by_id = {r["ID"]: r for r in rows}
    require(len(by_id) == len(rows) and set(base) <= by_id.keys())
    return {k: by_id[k] for k in by_id.keys() - set(base)}


def check_view(root, env, st, path):
    view, _ = parse_tf(path, strict=True)
    require(view)
    pre = read(root / "pre_baseline.json")
    require(pre["order_ids"] == st["base_order_ids"] and pre["exec_ids"] == st["base_exec_ids"])
    orders = new_rows(view["orders"], pre["order_ids"])
    fills = new_rows(view["execs"], pre["exec_ids"])
    entry, legs, side = st["entry"], st["legs"], env["DRILL_SIDE"]
    require(len(orders) == 3 and set(orders) == {entry["order_id"], legs["stop"], legs["target"]})
    require(all(r["Instrument"] in CONTRACTS and r["Quantity"] == "1" for r in [*orders.values(), *fills.values()]))
    actions = ROLES_BY_SIDE[side]
    e = fills.pop(entry["id"])
    eo = orders[entry["order_id"]]
    require(e["Order ID"] == eo["ID"] and e["Name"] == eo["Name"] == entry["name"]
            and ENTRY_RE_BY_SIDE[side].fullmatch(e["Name"]) and e["E/X"] == "Entry"
            and e["Action"] == eo["Action"] and (e["Action"] in actions["entry"][0])
            and eo["Type"] == "Market" and eo["State"] == "Filled" and eo["Filled"] == "1"
            and not eo["OCO"] and e["Time"] == entry["time"] and e["Commission"] == entry["commission"]
            and num(e["Price"]) == num(eo["Avg. price"]) == num(entry["price"]))
    for key, name in (("stop", "Stop loss"), ("target", "Profit target")):
        o = orders[legs[key]]
        require(o["Name"] == name and terms(o, key, entry, int(side), actions[key][0]))

    if view["pos"]:
        require(not st.get("bracket_closed"))
        p, = view["pos"]
        require(p["Instrument"] in CONTRACTS and p["Side"] == ("Long" if side == "1" else "Short")
                and p["Quantity"] == "1" and not fills and len(view["nonterm"]) == 2)
        require(all(o["State"] == "Working" and o["Filled"] == "0" and num(o["Avg. price"]) == 0
                    for o in (orders[legs["stop"]], orders[legs["target"]])))
        return "BRACKET INTACT"

    require(not view["nonterm"])
    x, = fills.values()
    require(x["Order ID"] in (legs["stop"], legs["target"]) and x["E/X"] == "Exit"
            and re.fullmatch(re.escape(x["Order ID"]) + r"_\d+", x["ID"])
            and tab_time(e["Time"]) < datetime.fromisoformat(st["down"]) <= tab_time(x["Time"]))
    if st.get("tf_started"):
        require(tab_time(x["Time"]) >= at(env, st["tf_started"]))
    winner = orders[x["Order ID"]]
    sibling = orders[legs["stop"] if winner["ID"] == legs["target"] else legs["target"]]
    price = num(x["Price"])
    require(winner["Name"] == x["Name"] and winner["Action"] == x["Action"]
            and winner["State"] == "Filled" and winner["Filled"] == "1"
            and price == num(winner["Avg. price"]) and price > 0 and price*4 == round(price*4)
            and sibling["State"] == "Cancelled" and sibling["Filled"] == "0" and num(sibling["Avg. price"]) == 0)
    if winner["ID"] == legs["target"]:
        require(int(side) * (price - num(winner["Limit"])) >= 0)
    return "BRACKET CLOSED"


if __name__ == "__main__":
    try:
        root, op, path = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
        env = load_env(root / "drill.env")
        st = gate(root)
        require(st["phase"] == "POST_FAULT" and st["post_tf_ok"] and (st["post_open_protected"] or st.get("bracket_closed"))
                and "OPEN" in st["end"].split(":")[0] and not st["exit"])
        if op == "state":
            check_state(root, env, st, path)
        else:
            require(op == "view")
            print(check_view(root, env, st, path))
    except Exception:
        sys.exit(1)
