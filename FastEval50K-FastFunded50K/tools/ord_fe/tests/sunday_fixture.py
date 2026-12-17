"""Preserved B7 rows and v1 swap plan for the one-micro synthetic history."""
import json

DAY = "2026-12-21"
START = "2026-12-20T17:02:00"


def stage(folder, fixture):
    run = "c" * 32
    fixture.log = [s.replace("v43,", "v44,") for s in fixture.log]
    plan = dict(schema="fasteval_record_recovery_plan_v1", day="2026-12-18", run=run,
                pending_signal="FPL1_" + run, pre_sr=dict(heartbeat=dict(run=run), log_count=5),
                arithmetic=dict(final_cash="50574.08", verified_rt="1", cash_only="0.45",
                                db_fees="0", b8_cost_per_micro="2", entry_price="25000", exit_price="25005"),
                inventory=dict(expected_orders=13, expected_execs=7, order_ids=sorted(r[0] for r in fixture.orders),
                               exec_ids=sorted(r[9] for r in fixture.fills)),
                replacement=dict(start="50565.08", confirmedProfit="9", floor="-2000", status="", lastEod="2026-12-18"),
                rollover_preview=dict(from_day="2026-12-18", to_day=DAY, floor="-1991", confirmedProfit="9",
                                      modelProfit="9", dayPnl="0", room="2000", status="", liveStatus="trading"))
    rows = ["new executions 2, new orders 4"]
    rows += [f"   exec {list(map(str,r[1:]))} | time {r[0]}" for r in fixture.fills[5:]]
    rows += [f"   order {list(map(str,r))}" for r in fixture.orders[9:]]
    rows += ["checks: 172, failed 0", "RESULT: RECONCILED", "[exit 0]"]
    for name, body in (("manual_ids.json", "{}"), ("expected_replacement.json", json.dumps(plan)),
                       ("cal_reconcile.txt", "\n".join(rows))):
        path = folder / name
        path.write_text(body + "\n")
        path.chmod(0o600)
    fixture.save(START)
