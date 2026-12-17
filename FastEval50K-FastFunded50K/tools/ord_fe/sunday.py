"""Local inputs for the first ordinary session after the Dec 18 calibration."""
import ast
from decimal import Decimal
import hashlib
import json
import re

DAY = "2026-12-21"
CAL = "2026-12-18"


def require(ok):
    if not ok:
        raise ValueError("invalid Sunday evidence")


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs))
    return result


def private(path):
    require(path.is_file() and not path.is_symlink() and not path.stat().st_mode & 0o077)
    return path.read_text()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def manual_ids(path, *, strict=False):
    require(path.is_file() and not path.is_symlink())
    manual = json.loads(private(path) if strict else path.read_text(), object_pairs_hook=unique)
    require(isinstance(manual, dict))
    for oid, eid in manual.items():
        require(re.fullmatch(r"[0-9]{6,}", oid) and re.fullmatch(oid + r"_[0-9]+", eid))
    return manual


def calibration(lines, inv):
    # CAL prints str() of each SQL column, moving execution Time to a suffix.
    # Hash those same values at START. Preserve ticks, fees and unrounded averages.
    fills, orders = [], []
    for line in lines:
        if line.startswith("   exec "):
            body, sep, ticks = line[8:].partition(" | time ")
            row = ast.literal_eval(body)
            require(sep and ticks.isdigit() and isinstance(row, list) and len(row) == 11)
            fills.append([ticks, *row])
        elif line.startswith("   order "):
            row = ast.literal_eval(line[9:])
            require(isinstance(row, list) and len(row) == 13)
            orders.append(row)
    require(lines[-1] == "[exit 0]" and [s for s in lines if s.startswith("RESULT:")] == ["RESULT: RECONCILED"])
    require(len(fills) == 2 and len(orders) == inv["expected_orders"] - 9)
    require(all(r[9] in inv["exec_ids"] and Decimal(r[5]) == Decimal(r[6]) == 0 for r in fills)
            and all(r[0] in inv["order_ids"] for r in orders))
    return digest([sorted(fills), sorted(orders)])


def binding(folder, cfg):
    plan = json.loads(private(folder / "expected_replacement.json"), object_pairs_hook=unique)
    require(plan["schema"] == "fasteval_record_recovery_plan_v1" and plan["day"] == CAL
            and re.fullmatch("[0-9a-f]{32}", plan["run"]) and plan["pre_sr"]["heartbeat"]["run"] == plan["run"])
    inv, a = plan["inventory"], plan["arithmetic"]
    require(inv["expected_orders"] in (12, 13) and inv["expected_execs"] == 7)
    for kind in ("order", "exec"):
        ids = inv[kind + "_ids"]
        require(ids == sorted(set(ids)) and len(ids) == inv["expected_" + kind + "s"])
    for key, setting in (("verified_rt", "VERIFIED"), ("cash_only", "DEBIT"), ("b8_cost_per_micro", "COST")):
        require(Decimal(a[key]) == Decimal(cfg[setting]))
    require(Decimal(a["db_fees"]) == 0 and Decimal(cfg["COST"]) == 2)
    rec, preview = plan["replacement"], plan["rollover_preview"]
    profit = Decimal(rec["confirmedProfit"])
    floor = max(Decimal("-2000"), min(profit - 2000, Decimal("100")))
    require(rec["status"] == preview["status"] == "" and preview["liveStatus"] == "trading"
            and rec["lastEod"] == preview["from_day"] == CAL and preview["to_day"] == DAY
            and Decimal(rec["start"]) == Decimal(cfg["START_BALANCE"])
            and Decimal(rec["floor"]) == -2000 and Decimal(a["final_cash"]) == Decimal(rec["start"]) + profit
            and Decimal(preview["confirmedProfit"]) == Decimal(preview["modelProfit"]) == profit
            and Decimal(preview["floor"]) == floor and Decimal(preview["room"]) == profit - floor
            and Decimal(preview["dayPnl"]) == 0)
    terms = calibration(private(folder / "cal_reconcile.txt").splitlines(), inv)
    return dict(plan=digest(plan), predecessor=plan["run"], signal=plan["pending_signal"],
                lines=plan["pre_sr"]["log_count"], inventory=digest(inv), terms=terms,
                cash=a["final_cash"], preview=preview,
                manual=digest(manual_ids(folder / "manual_ids.json", strict=True)))
