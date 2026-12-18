#!/usr/bin/env python3
"""Offline unittest suite for verify_record_recovery.py on synthetic and private DEMO calibration fixtures."""

from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
from decimal import Decimal
import hashlib
from io import StringIO
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import verify_record_recovery as vrr


MVID = "7f384863-61c7-4ec3-90b7-7d4c36ba2e14"
RUN1 = "1" * 32
RUN2 = "2" * 32
RUN3 = "3" * 32
SIG = "FPL1_" + "a" * 32
DAY = "2026-12-18"
EVENING = "2026-12-17"


def _baseline_orders_and_execs() -> tuple[list[dict], list[dict]]:
    orders = [
        {"ID": "747786120007", "Account display name": "DEMO", "Instrument": "MNQ MAR27", "Action": "Buy", "Type": "Market", "Quantity": "9", "Limit": "0", "Stop": "0", "State": "Filled", "Filled": "9", "Name": "FPL1", "OCO": "", "Avg. price": "26435.22", "Time": "12/15/2026 08:30:00 AM"},
        {"ID": "747786120030", "Account display name": "DEMO", "Instrument": "MNQ MAR27", "Action": "Sell", "Type": "Stop Market", "Quantity": "3", "Limit": "0", "Stop": "26326.25", "State": "Cancelled", "Filled": "0", "Name": "Stop loss", "OCO": "747786120007_1", "Avg. price": "0", "Time": "12/15/2026 08:30:01 AM"},
        {"ID": "747786120033", "Account display name": "DEMO", "Instrument": "MNQ MAR27", "Action": "Sell", "Type": "Limit", "Quantity": "3", "Limit": "26602.75", "Stop": "0", "State": "Cancelled", "Filled": "0", "Name": "Profit target", "OCO": "747786120007_1", "Avg. price": "0", "Time": "12/15/2026 08:30:01 AM"},
        {"ID": "747786120036", "Account display name": "DEMO", "Instrument": "MNQ MAR27", "Action": "Sell", "Type": "Stop Market", "Quantity": "4", "Limit": "0", "Stop": "26326.50", "State": "Cancelled", "Filled": "0", "Name": "Stop loss", "OCO": "747786120007_2", "Avg. price": "0", "Time": "12/15/2026 08:30:01 AM"},
        {"ID": "747786120039", "Account display name": "DEMO", "Instrument": "MNQ MAR27", "Action": "Sell", "Type": "Limit", "Quantity": "4", "Limit": "26603.00", "Stop": "0", "State": "Cancelled", "Filled": "0", "Name": "Profit target", "OCO": "747786120007_2", "Avg. price": "0", "Time": "12/15/2026 08:30:01 AM"},
        {"ID": "747786120042", "Account display name": "DEMO", "Instrument": "MNQ MAR27", "Action": "Sell", "Type": "Stop Market", "Quantity": "2", "Limit": "0", "Stop": "26326.75", "State": "Cancelled", "Filled": "0", "Name": "Stop loss", "OCO": "747786120007_3", "Avg. price": "0", "Time": "12/15/2026 08:30:01 AM"},
        {"ID": "747786120045", "Account display name": "DEMO", "Instrument": "MNQ MAR27", "Action": "Sell", "Type": "Limit", "Quantity": "2", "Limit": "26603.25", "Stop": "0", "State": "Cancelled", "Filled": "0", "Name": "Profit target", "OCO": "747786120007_3", "Avg. price": "0", "Time": "12/15/2026 08:30:01 AM"},
        {"ID": "747786120048", "Account display name": "DEMO", "Instrument": "MNQ MAR27", "Action": "Sell", "Type": "Market", "Quantity": "9", "Limit": "0", "Stop": "0", "State": "Filled", "Filled": "9", "Name": "FPX", "OCO": "", "Avg. price": "26467.56", "Time": "12/15/2026 08:30:00 AM"},
        {"ID": "747786120089", "Account display name": "DEMO", "Instrument": "MNQ MAR27", "Action": "Buy", "Type": "Limit", "Quantity": "1", "Limit": "25957.00", "Stop": "0", "State": "Cancelled", "Filled": "0", "Name": "", "OCO": "", "Avg. price": "0", "Time": "12/15/2026 09:55:00 AM"},
    ]
    execs = [
        {"ID": "747786120007_1", "Order ID": "747786120007", "Account display name": "DEMO", "Instrument": "MNQ MAR27", "Action": "Buy", "Price": "26435.00", "Quantity": "3", "Name": "FPL1", "E/X": "Entry", "Commission": "$0.00", "Time": "12/15/2026 08:30:00 AM"},
        {"ID": "747786120007_2", "Order ID": "747786120007", "Account display name": "DEMO", "Instrument": "MNQ MAR27", "Action": "Buy", "Price": "26435.25", "Quantity": "4", "Name": "FPL1", "E/X": "Entry", "Commission": "$0.00", "Time": "12/15/2026 08:30:00 AM"},
        {"ID": "747786120007_3", "Order ID": "747786120007", "Account display name": "DEMO", "Instrument": "MNQ MAR27", "Action": "Buy", "Price": "26435.50", "Quantity": "2", "Name": "FPL1", "E/X": "Entry", "Commission": "$0.00", "Time": "12/15/2026 08:30:00 AM"},
        {"ID": "747786120048_1", "Order ID": "747786120048", "Account display name": "DEMO", "Instrument": "MNQ MAR27", "Action": "Sell", "Price": "26468.00", "Quantity": "1", "Name": "FPX", "E/X": "Exit", "Commission": "$0.00", "Time": "12/15/2026 08:30:00 AM"},
        {"ID": "747786120048_2", "Order ID": "747786120048", "Account display name": "DEMO", "Instrument": "MNQ MAR27", "Action": "Sell", "Price": "26467.50", "Quantity": "8", "Name": "FPX", "E/X": "Exit", "Commission": "$0.00", "Time": "12/15/2026 08:30:00 AM"},
    ]
    return orders, execs


_SESS_NUMBER_RE = re.compile(
    r"\b[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\b"
    r"|(?:run=|log\.sha256=|FP[LS][0-9]+_)(?:[0-9a-f]{32}|[0-9a-f]{64})\b"
    r"|(?<![a-z0-9])(?<![0-9]\.)([0-9]{5,})(?![a-z0-9]|\.[0-9])",
    re.I,
)


def _session_redact(text: str) -> str:
    return _SESS_NUMBER_RE.sub(lambda m: "[redacted]" if m.group(1) else m.group(0), text)


def write_b6_receipts(cal_run: Path, tag: str, tf_text: str, sr_text: str) -> None:
    """Write a complete passing B6 session_off_fe.sh receipt set (matching session_fe.py)."""
    inspect_ok = "INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off"
    for step in ("before", "disable", "inspect", "state", "after"):
        (cal_run / f"{tag}_off_guard_{step}.txt").write_text("command exit 1\n", encoding="utf-8")
    red_tf = "command exit 0\n" + _session_redact(tf_text)
    (cal_run / f"{tag}_off_before.txt").write_text(red_tf, encoding="utf-8")
    (cal_run / f"{tag}_off_after.txt").write_text(red_tf, encoding="utf-8")
    (cal_run / f"{tag}_off_disable.txt").write_text(
        "command exit 0\nDEMO off\nDEMO final observed state: False\nenabled accounts: []\n\n[exit 0]\n",
        encoding="utf-8",
    )
    (cal_run / f"{tag}_off_inspect.txt").write_text(
        f"command exit 0\n{inspect_ok}\n\n[exit 0]\n",
        encoding="utf-8",
    )
    (cal_run / f"{tag}_off_confirm.txt").write_text(
        f"command exit 0\n{inspect_ok}\nROW OFF: {tag}\n",
        encoding="utf-8",
    )
    (cal_run / f"{tag}_off_state.txt").write_text("command exit 0\n" + _session_redact(sr_text), encoding="utf-8")
    (cal_run / f"{tag}_off_runs.txt").write_text(
        "command exit 0\n"
        f"run {RUN1[:8]}: stop 17:08:00.000 (recovery required=False, stateOk=True, validated=True)\n"
        f"run {RUN2[:8]}: stop 17:18:00.000 (recovery required=False, stateOk=True, validated=True)\n"
        f"run {RUN3[:8]}: stop 18:52:00.000 (recovery required=True, stateOk=True, validated=True)\n"
        "ALL RUNS STOPPED (3 runs)\n",
        encoding="utf-8",
    )
    (cal_run / f"{tag}_off_result.txt").write_text(
        f"command exit 0\nSESSION OFF OK: {tag}\n",
        encoding="utf-8",
    )


def write_m4_receipts(cal_run: Path, tag: str, tf_text: str, sr_text: str, *, write_result: bool = False) -> None:
    """Write a complete passing M4 session_remove_fe.sh receipt set (matching session_fe.py)."""
    inspect_ok = "INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off"
    for step in ("inspect", "state", "before", "remove", "check"):
        (cal_run / f"{tag}_remove_guard_{step}.txt").write_text("command exit 1\n", encoding="utf-8")
    (cal_run / f"{tag}_remove_inspect.txt").write_text(
        f"command exit 0\n{inspect_ok}\n\n[exit 0]\n",
        encoding="utf-8",
    )
    (cal_run / f"{tag}_remove_state.txt").write_text("command exit 0\n" + _session_redact(sr_text), encoding="utf-8")
    (cal_run / f"{tag}_remove_runs.txt").write_text(
        "command exit 0\n"
        f"run {RUN1[:8]}: stop 17:08:00.000 (recovery required=False, stateOk=True, validated=True)\n"
        f"run {RUN2[:8]}: stop 17:18:00.000 (recovery required=False, stateOk=True, validated=True)\n"
        f"run {RUN3[:8]}: stop 18:52:00.000 (recovery required=True, stateOk=True, validated=True)\n"
        "ALL RUNS STOPPED (3 runs)\n",
        encoding="utf-8",
    )
    (cal_run / f"{tag}_remove_before.txt").write_text("command exit 0\n" + _session_redact(tf_text), encoding="utf-8")
    (cal_run / f"{tag}_remove_remove.txt").write_text(
        "command exit 0\n"
        "other DEMO rows: [('VORB Open', 'MNQ MAR27', False)]\n"
        "RESULT: old DEMO FastEval50K row removed; rows 271 -> 270; every other row unchanged and off\n\n[exit 0]\n",
        encoding="utf-8",
    )
    (cal_run / f"{tag}_remove_check.txt").write_text(
        "command exit 0\n"
        "DEMO FastEval50K rows: 0 | rows 270\n"
        "DEMO inventory: [(12, 'VORB Open', 'MNQ MAR27', False)]\n"
        "enabled accounts: []\n\n[exit 0]\n",
        encoding="utf-8",
    )
    if write_result:
        (cal_run / f"{tag}_remove_result.txt").write_text(
            f"command exit 0\nROW REMOVED OK: {tag}\n",
            encoding="utf-8",
        )


def build_synthetic_case(
    root: Path,
    *,
    p_in: Decimal = Decimal("26500.00"),
    p_out: Decimal = Decimal("26520.00"),
    closer: str = "Profit target",
    rt_fee: Decimal = Decimal("1.88"),
    cash_only_debit: Decimal = Decimal("0.94"),
    b8_cost: Decimal = Decimal("2"),
    include_overnight_timeout_fault: bool = False,
    manual_switch_present: bool = False,
    omit_entry_cash: bool = False,
    cash_events: list[str] | None = None,
) -> dict[str, Path]:
    """Build a complete synthetic calibration run folder, B8 report, and post-recovery fixtures."""
    cal_run = root / "run_20261217"
    cal_run.mkdir(parents=True)

    gross = (p_out - p_in) * Decimal("2")
    final_cash = vrr.BASE_CASH + gross - rt_fee
    cal_model = gross - Decimal("2")
    entry_cash = (vrr.BASE_CASH - cash_only_debit) if (cash_only_debit >= 0 and not omit_entry_cash) else None
    is_exec_reported = cash_only_debit == Decimal("-1")
    com_each = (rt_fee / Decimal("2")) if is_exec_reported else Decimal("0.0")
    db_fees = rt_fee if is_exec_reported else Decimal("0")

    # 1. cal.env
    (cal_run / "cal.env").write_text(
        "\n".join([
            f"EVENING={EVENING}",
            f"DAY={DAY}",
            f"PREV_RUN={RUN2}",
            "PREV_ROUTE=r2",
            f"MVID={MVID}",
            "BUILD=v44",
            "H=/tmp/h",
            "CH=/tmp/ch",
            "START_CASH=50565.08",
            "BASE_EXEC=5",
            "DRILL=18:30",
            "WINDOW_OPEN=18:29:30",
            "ENTRY_LATEST=18:33:00",
            "EXIT_LATEST=18:45:00",
            "START_BY=18:24:30",
            "END_BY=18:55:00",
            "PACE_UNTIL=18:27",
        ]) + "\n",
        encoding="utf-8",
    )

    # Determine exit order id & new orders
    is_fpx = closer.startswith("FPX")
    entry_oid, stop_oid, target_oid, fpx_oid = "790001", "790002", "790003", "790004"
    exit_oid = fpx_oid if is_fpx else (target_oid if closer == "Profit target" else stop_oid)
    entry_eid = f"{entry_oid}_1"
    exit_eid = f"{exit_oid}_1"

    # 2. state.json
    series = [["18:28:00", float(vrr.BASE_CASH)]]
    if entry_cash is not None:
        series.append(["18:31:00", float(entry_cash)])
    series.append(["18:41:00", float(final_cash)])
    state_obj = {
        "run": RUN3,
        "enable": "ok",
        "hold": None,
        "end": f"NORMAL: flat after 1 micro ({closer})",
        "start_ok": True,
        "baseline_ok": True,
        "recon_ok": True,
        "flat_done": True,
        "entry": {"id": entry_eid, "order_id": entry_oid, "name": SIG, "time": "12/17/2026 06:30:01 PM", "price": f"{p_in:.2f}", "commission": f"${com_each:.2f}", "seen": "18:30:10"},
        "exit": {"id": exit_eid, "order_id": exit_oid, "name": closer, "time": "12/17/2026 06:40:02 PM", "price": f"{p_out:.2f}", "commission": f"${com_each:.2f}", "seen": "18:40:15"},
        "entry_cash": float(entry_cash) if entry_cash is not None else None,
        "cash_series": series,
    }
    (cal_run / "state.json").write_text(json.dumps(state_obj, indent=2) + "\n", encoding="utf-8")

    # 3. Synthetic log lines covering R1 (flat+handoff), R2 (flat), R3 (calibration)
    logs = [
        "2026-12-17 17:03:00.000 session close enabled=True, seconds=30, tick=0.25, point value=2, fees per micro=unknown, first fill requires reconciliation",
        "2026-12-17 17:03:00.000 trading hours CME US Index Futures ETH / CME US Index Futures ETH, cash sessions 120, ranges 214, MaxMicros 1, quantity Strategy, brackets PerEntryExecution",
        f"2026-12-17 17:03:00.001 FastEval50K v44, module {MVID}, Calculate=OnBarClose",
        f"2026-12-17 17:03:00.002 startup DEMO MNQ 03-27, run={RUN1}, stateOk=True, orders and prices connected=True, flat=True, recovery required=False ",
        "2026-12-17 17:03:00.010 session 2026-12-18, confirmed cash 50565.08, model 0.00, floor -2000.00, room 2000.00, daily 0.00, status trading",
        "2026-12-17 17:03:00.011 live on MNQ 03-27, start 50565.08, yardstick 555.00, active contract True, mode evaluation, status trading",
        f"2026-12-17 17:03:00.012 watchdog started, heartbeat C:\\Users\\test\\Documents\\NinjaTrader 8\\FastEval50K\\DEMO.txt.heartbeat, run={RUN1}",
        "2026-12-17 17:07:00.000 HOLD: manual recovery, all authored order actions disabled until restart (no new entries until restart)",
        f"2026-12-17 17:07:00.001 MANUAL ON UTC 2026-12-17T23:07:00.0010000Z C:\\Users\\test\\Documents\\NinjaTrader 8\\FastEval50K\\DEMO.manual, run={RUN1}, HOLD, no authored orders until reconciliation and restart",
        f"2026-12-17 17:08:00.000 watchdog stopped, recovery required=False , stateOk=True, validated=True, run={RUN1}",
        "2026-12-17 17:15:00.000 session close enabled=True, seconds=30, tick=0.25, point value=2, fees per micro=unknown, first fill requires reconciliation",
        "2026-12-17 17:15:00.000 trading hours CME US Index Futures ETH / CME US Index Futures ETH, cash sessions 120, ranges 214, MaxMicros 1, quantity Strategy, brackets PerEntryExecution",
        f"2026-12-17 17:15:00.001 FastEval50K v44, module {MVID}, Calculate=OnBarClose",
        f"2026-12-17 17:15:00.002 startup DEMO MNQ 03-27, run={RUN2}, stateOk=True, orders and prices connected=True, flat=True, recovery required=False ",
        "2026-12-17 17:15:00.010 session 2026-12-18, confirmed cash 50565.08, model 0.00, floor -2000.00, room 2000.00, daily 0.00, status trading",
        "2026-12-17 17:15:00.011 live on MNQ 03-27, start 50565.08, yardstick 555.00, active contract True, mode evaluation, status trading",
        f"2026-12-17 17:15:00.012 watchdog started, heartbeat C:\\Users\\test\\Documents\\NinjaTrader 8\\FastEval50K\\DEMO.txt.heartbeat, run={RUN2}",
        f"2026-12-17 17:18:00.000 watchdog stopped, recovery required=False , stateOk=True, validated=True, run={RUN2}",
        "2026-12-17 18:10:00.000 Simulation drills enabled on DEMO at 18:30 Chicago, DrillOnly=True",
        "2026-12-17 18:10:00.001 session close enabled=True, seconds=30, tick=0.25, point value=2, fees per micro=unknown, first fill requires reconciliation",
        "2026-12-17 18:10:00.001 trading hours CME US Index Futures ETH / CME US Index Futures ETH, cash sessions 120, ranges 214, MaxMicros 1, quantity Strategy, brackets PerEntryExecution",
        f"2026-12-17 18:10:00.002 FastEval50K v44, module {MVID}, Calculate=OnBarClose",
        f"2026-12-17 18:10:00.003 startup DEMO MNQ 03-27, run={RUN3}, stateOk=True, orders and prices connected=True, flat=True, recovery required=False ",
        "2026-12-17 18:10:00.010 session 2026-12-18, confirmed cash 50565.08, model 0.00, floor -2000.00, room 2000.00, daily 0.00, status trading",
        "2026-12-17 18:10:00.011 live on MNQ 03-27, start 50565.08, yardstick 555.00, active contract True, mode evaluation, status trading",
        f"2026-12-17 18:10:00.012 watchdog started, heartbeat C:\\Users\\test\\Documents\\NinjaTrader 8\\FastEval50K\\DEMO.txt.heartbeat, run={RUN3}",
        "2026-12-17 18:10:05.012 connection update Status=Connecting, PriceStatus=Connecting, PreviousStatus=Disconnected, PreviousPriceStatus=Disconnected, live Status=Connected, live PriceStatus=Connected, deferred=True",
        "2026-12-17 18:10:05.013 connection update Status=Connected, PriceStatus=Connected, PreviousStatus=Connecting, PreviousPriceStatus=Connecting, live Status=Connected, live PriceStatus=Connected, deferred=False",
        "2026-12-17 18:10:05.013 connection confirmed, deferred update cleared",
        f"2026-12-17 18:30:00.100 recovery marker installed for {SIG}, entry cutoff CT {DAY}T15:30:00",
        f"2026-12-17 18:30:00.200 submitting drill entry {SIG} side 1 qty 1 stop 40 target 80 ticks, CT deadline {EVENING}T18:40:00, cash 50565.08, model 0.00, room 2000.00",
        f"2026-12-17 18:40:02.100 cash expected NaN from 50565.08, gross {gross:.2f}, modeled net {cal_model:.2f}, execution fees {vrr.fmt_dec(db_fees)}, execution sequence 2",
        "2026-12-17 18:40:02.101 HOLD: commission unverified, reconcile calibration trade and cash manually (no new entries until restart)",
        f"2026-12-17 18:40:02.102 closed long 1 micros, {p_in:.2f} -> {p_out:.2f} ({closer}), model {cal_model:.2f}, daily {cal_model:.2f} on {DAY}",
    ]
    if cash_events:
        logs.extend(cash_events)
    if include_overnight_timeout_fault:
        logs.append("2026-12-17 18:41:03.000 additional safety fault: trade cash or cleanup unconfirmed for 60 seconds")
    logs.append(f"2026-12-17 18:52:00.000 watchdog stopped, recovery required=True {SIG}, stateOk=True, validated=True, run={RUN3}")
    log_bytes = ("\n".join(logs) + "\n").encode("utf-8")
    log_sha = hashlib.sha256(log_bytes).hexdigest()

    def write_sr(
        dest: Path,
        *,
        now1: str,
        now2: str,
        rec_vals: dict[str, str],
        manual_file: int,
        hb_disp: str = "2026-12-18T00:51:55.0000000Z",
        hb_aud: str = "2026-12-18T00:51:55.5000000Z",
        hb_run: str = RUN3,
        hb_rec_req: str = "True",
        hb_held: str = "True",
        hb_man_hold: str = "False",
        log_override: list[str] | None = None,
        sha_override: str | None = None,
    ) -> None:
        ll = logs if log_override is None else log_override
        lsha = log_sha if sha_override is None else sha_override
        out = [
            f"nowUtc={now1}",
            "records=1",
            "files.txt.heartbeat=1",
            "files.log=1",
            "files.lock=1",
            f"files.manual={manual_file}",
            "files.manual.gate=1",
            "stem.txt.heartbeat=True",
            "stem.log=True",
            "stem.lock=True",
            f"stem.manual={'True' if manual_file else 'False'}",
            "stem.manual.gate=True",
            "recmeta.lines=17",
            "recmeta.accountLines=1",
            f"rec.format={rec_vals['format']}",
            "recmeta.accountMatchesStem=True",
        ]
        for k in vrr.KEYS16:
            if k == "format":
                continue
            out.append(f"rec.{k}={rec_vals[k]}")
        for n in ("1", "2"):
            out.extend([
                f"hb{n}.dispatchUtc={hb_disp}",
                f"hb{n}.lastCompletedAuditUtc={hb_aud}",
                f"hb{n}.completed=True",
                f"hb{n}.held={hb_held}",
                f"hb{n}.run={hb_run}",
                f"hb{n}.manualHold={hb_man_hold}",
                f"hb{n}.stateOk=True",
                f"hb{n}.validated=True",
                f"hb{n}.recoveryRequired={hb_rec_req}",
            ])
        out.extend([
            f"nowUtc2={now2}",
            f"log.count={len(ll)}",
            "log.terminated=True",
            f"log.sha256={lsha}",
            "id.startup=3/3",
            "id.drill=1/1",
            "id.manualOn=1/1",
            "log.since=",
            f"log.sent={len(ll)}",
        ])
        out.extend("log: " + l for l in ll)
        dest.write_text("\n".join(out) + "\n", encoding="utf-8")

    marked_rec = {
        "format": "9",
        "mode": "evaluation",
        "FundedVersion": "10",
        "start": "50565.08",
        "floor": "-2000",
        "status": "RECOVERY",
        "lastEod": DAY,
        "confirmedProfit": "0",
        "confirmedDate": DAY,
        "modelProfit": "0",
        "modelDate": DAY,
        "dayPnl": "0",
        "dayPnlDate": DAY,
        "recoveryRequired": "1",
        "pendingSignal": SIG,
        "pendingDate": DAY,
    }
    pre_sr = cal_run / "morning_sr_185300_final.txt"
    write_sr(
        pre_sr,
        now1="2026-12-18T00:53:00.0000000Z",
        now2="2026-12-18T00:53:08.0000000Z",
        rec_vals=marked_rec,
        manual_file=1 if manual_switch_present else 0,
    )

    # 4. morning_tf
    base_orders, base_execs = _baseline_orders_and_execs()
    new_orders = [
        {"ID": entry_oid, "Account display name": "DEMO", "Instrument": "MNQ MAR27", "Action": "Buy", "Type": "Market", "Quantity": "1", "Limit": "0", "Stop": "0", "State": "Filled", "Filled": "1", "Name": SIG, "OCO": "", "Avg. price": f"{p_in:.2f}", "Time": "12/17/2026 06:30:01 PM"},
        {"ID": stop_oid, "Account display name": "DEMO", "Instrument": "MNQ MAR27", "Action": "Sell", "Type": "Stop Market", "Quantity": "1", "Limit": "0", "Stop": f"{p_in - 10:.2f}", "State": "Filled" if closer == "Stop loss" else "Cancelled", "Filled": "1" if closer == "Stop loss" else "0", "Name": "Stop loss", "OCO": entry_eid, "Avg. price": f"{p_out:.2f}" if closer == "Stop loss" else "0", "Time": "12/17/2026 06:40:02 PM"},
        {"ID": target_oid, "Account display name": "DEMO", "Instrument": "MNQ MAR27", "Action": "Sell", "Type": "Limit", "Quantity": "1", "Limit": f"{p_in + 20:.2f}", "Stop": "0", "State": "Filled" if closer == "Profit target" else "Cancelled", "Filled": "1" if closer == "Profit target" else "0", "Name": "Profit target", "OCO": entry_eid, "Avg. price": f"{p_out:.2f}" if closer == "Profit target" else "0", "Time": "12/17/2026 06:40:02 PM"},
    ]
    if is_fpx:
        new_orders.append({"ID": fpx_oid, "Account display name": "DEMO", "Instrument": "MNQ MAR27", "Action": "Sell", "Type": "Market", "Quantity": "1", "Limit": "0", "Stop": "0", "State": "Filled", "Filled": "1", "Name": closer, "OCO": "", "Avg. price": f"{p_out:.2f}", "Time": "12/17/2026 06:40:02 PM"})
    all_orders = base_orders + new_orders
    all_execs = base_execs + [
        {"ID": entry_eid, "Order ID": entry_oid, "Account display name": "DEMO", "Instrument": "MNQ MAR27", "Action": "Buy", "Price": f"{p_in:.2f}", "Quantity": "1", "Name": SIG, "E/X": "Entry", "Commission": f"${com_each:.2f}", "Time": "12/17/2026 06:30:01 PM"},
        {"ID": exit_eid, "Order ID": exit_oid, "Account display name": "DEMO", "Instrument": "MNQ MAR27", "Action": "Sell", "Price": f"{p_out:.2f}", "Quantity": "1", "Name": closer, "E/X": "Exit", "Commission": f"${com_each:.2f}", "Time": "12/17/2026 06:40:02 PM"},
    ]
    tf_lines = [
        f"Orders: grid rows {len(all_orders)}, other accounts 0, DEMO rows {len(all_orders)}",
        *[f"    {r!r}" for r in all_orders],
        "Positions: grid rows 0, other accounts 0, DEMO rows 0",
        f"Executions: grid rows {len(all_execs)}, other accounts 0, DEMO rows {len(all_execs)}",
        *[f"    {r!r}" for r in all_execs],
        "Accounts: grid rows 1, other accounts 0, DEMO rows 1",
        f"    {{'': 'Connected', 'Display name': 'DEMO', 'Connection': 'Simulation', 'Cash value': '${final_cash:,.2f}'}}",
        f"SUMMARY: DEMO orders {len(all_orders)}, non-terminal 0 | DEMO positions 0 | DEMO executions {len(all_execs)} | cash {final_cash:.2f}",
        "RESULT: COMPLETE",
        "",
        "[exit 0]",
    ]
    morning_tf = cal_run / "morning_tf_185320.txt"
    morning_tf.write_text("\n".join(tf_lines) + "\n", encoding="utf-8")

    # 5. Full CAL reconcile + morning_reconcile summary
    cal_rec_name = "1217_reconcile_CAL_185400_12345.txt"
    cal_rec_path = cal_run / cal_rec_name
    rec_summary = " | ".join(f"{k}={marked_rec[k]}" for k in vrr.KEYS16)
    db_exec_entry = ["1", "0", "1", f"{p_in:.2f}", f"{com_each:.2f}", "0.0", SIG, entry_oid, entry_eid, "0", str(vrr.BASE_INSTRUMENT)]
    db_exec_exit = ["0", "1", "1", f"{p_out:.2f}", f"{com_each:.2f}", "0.0", closer, exit_oid, exit_eid, "1", str(vrr.BASE_INSTRUMENT)]
    db_orders = [
        [entry_oid, SIG, "0", "1", "1", "1", "2", "", "0.0", "0.0", "639331000000000000", str(vrr.BASE_INSTRUMENT), f"{p_in:.2f}"],
        [stop_oid, "Stop loss", "2", "4", "1", "1" if closer == "Stop loss" else "0", "2" if closer == "Stop loss" else "1", entry_eid, "0.0", f"{p_in - 10:.2f}", "639331000001000000", str(vrr.BASE_INSTRUMENT), f"{p_out:.2f}" if closer == "Stop loss" else "0.0"],
        [target_oid, "Profit target", "2", "0", "1", "1" if closer == "Profit target" else "0", "2" if closer == "Profit target" else "1", entry_eid, f"{p_in + 20:.2f}", "0.0", "639331000001000000", str(vrr.BASE_INSTRUMENT), f"{p_out:.2f}" if closer == "Profit target" else "0.0"],
    ]
    if is_fpx:
        db_orders.append([fpx_oid, closer, "2", "1", "1", "1", "2", "", "0.0", "0.0", "639331000002000000", str(vrr.BASE_INSTRUMENT), f"{p_out:.2f}"])
    arith_line = (
        f"calibration arithmetic: gross {gross:.2f} | every execution commission and fee component zero: "
        f"{'False' if is_exec_reported else 'True'} | final cash {final_cash:.2f} | "
        f"charges = 50565.08 + gross - cash = {rt_fee:.2f}"
    )
    full_rec_lines = [
        f"new executions 2, new orders {len(db_orders)}",
        f"   exec {db_exec_entry!r} | time 639331000000000000",
        f"   exec {db_exec_exit!r} | time 639331000002000000",
        *[f"   order {o!r}" for o in db_orders],
        f"record: {rec_summary}",
        arith_line,
        "POSTING UNVERIFIED - arithmetic only; no fee setting changes before a stopped review of the kept posting evidence",
        f"view: DEMO orders {len(all_orders)}, executions 7, cash {final_cash:.2f}",
        "checks: 185, failed 0",
        "RESULT: RECONCILED",
        "",
        "[exit 0]",
    ]
    cal_rec_path.write_text("\n".join(full_rec_lines) + "\n", encoding="utf-8")
    (cal_run / "morning_reconcile_185400.txt").write_text(
        "\n".join([
            f"new executions 2, new orders {len(db_orders)}",
            arith_line,
            "POSTING UNVERIFIED - arithmetic only; no fee setting changes before a stopped review of the kept posting evidence",
            "checks: 185, failed 0",
            "RESULT: RECONCILED",
            f"evidence: {cal_rec_path}",
        ]) + "\n",
        encoding="utf-8",
    )

    # 6. morning_summary.txt + normal B6 & M4 receipts
    tf_text = "\n".join(tf_lines) + "\n"
    sr_text = pre_sr.read_text(encoding="utf-8")
    write_b6_receipts(cal_run, "cal_b6", tf_text, sr_text)
    write_m4_receipts(cal_run, "cal_m4", tf_text, sr_text)
    (cal_run / "morning_summary.txt").write_text(
        "\n".join([
            f"calibration morning checks 2026-12-17 18:54:30 CT, run {RUN3}, watch end: NORMAL, hold: -",
            "row off: INSPECTION OK",
            f"stopped: VERDICT stopped: PASS | run {RUN3}",
            "ALL RUNS STOPPED",
            f"account: SUMMARY: DEMO orders {len(all_orders)}, non-terminal 0 | DEMO positions 0 | DEMO executions 7 | cash {final_cash:.2f}",
            f"CAL reconciliation: RECONCILED (evidence: {cal_rec_path})",
            "B6: SESSION OFF OK: cal_b6",
            "RESULT: ALL CHECKS PASSED",
        ]) + "\n",
        encoding="utf-8",
    )

    # 7. B8 report
    b8_path = root / "R149_cal_evidence.md"
    b8_path.write_text(
        "# R149 calibration evidence review\n\nAll checks passed.\n"
        f"RESULT: FEE MODEL VERIFIED: VerifiedRoundTurn={vrr.fmt_dec(rt_fee)} "
        f"CashOnlyEntryPerMicro={vrr.fmt_dec(cash_only_debit)} CostPerMicro={vrr.fmt_dec(b8_cost)}\n",
        encoding="utf-8",
    )

    # 8. Post-recovery clean state_read, tabs_full, row check, and local record file
    clean_rec = dict(marked_rec)
    clean_rec.update({
        "status": "",
        "confirmedProfit": vrr.fmt_dec(final_cash - vrr.BASE_CASH),
        "modelProfit": vrr.fmt_dec(cal_model),
        "dayPnl": vrr.fmt_dec(cal_model),
        "recoveryRequired": "0",
        "pendingSignal": "",
        "pendingDate": "",
    })
    post_dir = root / "recovery_20261218"
    post_dir.mkdir()
    post_sr = post_dir / "post_sr_161500.txt"
    write_sr(
        post_sr,
        now1="2026-12-18T22:15:00.0000000Z",
        now2="2026-12-18T22:15:08.0000000Z",
        rec_vals=clean_rec,
        manual_file=0,
    )
    post_tf = post_dir / "post_tf_161530.txt"
    post_tf.write_text("\n".join(tf_lines) + "\n", encoding="utf-8")
    post_rows = post_dir / "post_rows_m4.txt"
    post_rows.write_text(
        "DEMO FastEval50K rows: 0 | rows 270\n"
        "DEMO inventory: [(12, 'VORB Open', 'MNQ MAR27', False)]\n"
        "enabled accounts: []\n\n[exit 0]\n",
        encoding="utf-8",
    )
    cand_file = post_dir / "DEMO99999999.txt"
    cand_lines = [
        f"{k}={'DEMO99999999' if k == 'account' else clean_rec[k]}"
        for k in vrr.KEYS17
    ]
    cand_file.write_bytes(("\n".join(cand_lines) + "\n").encode("utf-8"))

    return {
        "cal_run": cal_run,
        "cal_rec": cal_rec_path,
        "b8": b8_path,
        "pre_sr": pre_sr,
        "post_sr": post_sr,
        "post_tf": post_tf,
        "post_rows": post_rows,
        "cand_file": cand_file,
        "post_dir": post_dir,
        "write_sr": write_sr,
        "clean_rec": clean_rec,
        "logs": logs,
        "log_sha": log_sha,
    }


def run_cli(*argv: str) -> tuple[int, str, str]:
    out, err = StringIO(), StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        rc = vrr.main(list(argv))
    return rc, out.getvalue(), err.getvalue()


# Private accepted evidence, never copied into a kit (repo saves publish the kits). Session change 17 Dec: the fix workspace's
# private/ folder when present, otherwise the deployed run folder and B8 report (read-only; every test copies them into a
# temporary folder before any mutation); FE_PRIVATE_RUN / FE_PRIVATE_B8 override; absent evidence -> these cases are skipped.
import os as _os
_WS = HERE.parents[1] / "private"
PRIVATE_RUN = Path(_os.environ.get("FE_PRIVATE_RUN") or (_WS / "run_20261217" if (_WS / "run_20261217").is_dir()
                   else "/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/cal_fe/run_20261217"))
PRIVATE_B8 = Path(_os.environ.get("FE_PRIVATE_B8") or (_WS / "R149_cal_evidence.md" if (_WS / "R149_cal_evidence.md").is_file()
                  else "/mnt/data/ats-strategies-backtests/2026-12-08-per-future/reports/R149_cal_evidence.md"))
R3_REPLACEMENT = dict(format="9", mode="evaluation", FundedVersion="10", start="50565.08",
                      floor="-2000", status="", lastEod=DAY, confirmedProfit="-22.38", confirmedDate=DAY,
                      modelProfit="-22.5", modelDate=DAY, dayPnl="-22.5", dayPnlDate=DAY,
                      recoveryRequired="0", pendingSignal="", pendingDate="")


def copy_private(folder: Path, report: Path) -> None:
    """Copy the entire accepted tree, including nested attempts. No synthetic fallback."""
    if not (PRIVATE_RUN.is_dir() and PRIVATE_B8.is_file()):
        raise unittest.SkipTest("private 17 Dec calibration evidence not available on this machine")
    shutil.copytree(PRIVATE_RUN, folder)
    shutil.copyfile(PRIVATE_B8, report)


def assert_r3_plan(test, folder: Path, path: Path) -> None:
    plan = json.loads(path.read_text())
    test.assertTrue(plan["run"] == json.loads((folder / "state.json").read_text())["run"])
    test.assertEqual(plan["replacement"], R3_REPLACEMENT)
    test.assertEqual(plan["rollover_preview"], dict(from_day=DAY, to_day="2026-12-21", floor="-2000",
                     confirmedProfit="-22.38", modelProfit="-22.38", dayPnl="0", room="1977.62",
                     status="", liveStatus="trading"))
    test.assertFalse((folder / "cal_m4_remove_result.txt").exists())


# Shared with the wrapper suite. Assert the precise checker failure and the
# wrapper's public STOP stage separately. Never include private text in a failure.
R3_MUTATIONS = {
    "B6 changed transaction": "cal_b6_off history disagrees with B7",
    "M4 changed cash": "cal_m4_remove history disagrees with B7",
    "B6 wrong run": "cal_b6_off history wrong run",
    "M4 wrong run": "cal_m4_remove history wrong run",
    "B6 unmatched": "cal_b6_off history wrong run or unmatched",
    "M4 duplicate key": "invalid cal_m4_remove history JSON",
    "B6 missing JSON": "invalid cal_b6_off history JSON",
    "M4 missing JSON": "invalid cal_m4_remove history JSON",
    "stripped receipts": "invalid cal_b6_off history JSON",
    "altered masked view": "cal_m4_remove before view disagrees with B7",
    "removal guard": "invalid M4 remove guard",
    "missing prestate": "missing or failed cal_b6_off_prestate.txt",
    "prestate guard": "invalid B6 prestate guard",
    "prestate truncated": "incomplete or mismatched cal_b6_off_prestate.txt",
    "prestate wrong run": "run or state mismatch in cal_b6_off_prestate.txt",
    "prestate frozen": "invalid B6 prestate heartbeat",
    "stale removal": "B6 prestate, shutdown, B7 and M4 out of order",
    "emergency": "FAIL no emergency B6 resolution",
    "B6 malformed retry": "unexpected B6 receipt",
    "M4 malformed retry": "unexpected M4 receipt",
    "B6 extra": "unexpected B6 receipt",
    "M4 extra": "unexpected M4 receipt",
    "B6 later guard": "cal_b6_r2_off_result.txt missing",
    "M4 later guard": "invalid cal_m4_r2_remove history JSON",
    "entry amount": "FAIL R3 ordered entry fee components",
    "exit amount": "FAIL R3 ordered exit fee components",
    "component order": "FAIL R3 ordered entry fee components",
    "extra posting": "FAIL R3 exactly nine ordered",
    "absent stream": "FAIL R3 exactly nine ordered",
    "delayed entry": "FAIL R3 burst timing",
    "delayed exit": "FAIL R3 burst timing",
    "separated entry": "FAIL R3 burst timing",
    "delayed settlement": "FAIL R3 burst timing",
    "pre-fill posting": "FAIL R3 burst timing",
    "credit": "FAIL R3 ordered exit fee components",
    "restored": "FAIL R3 ordered entry fee components",
    "gross": "FAIL R3 gross posting",
    "callback commission": "FAIL R3 entry fill matches CAL",
    "wrong fill time": "FAIL R3 exit fill matches CAL",
    "changed B8 split": "FAIL R3 ordered entry fee components",
    "sampled component": "FAIL state.json cash_series",
}


def mutate_private(folder: Path, report: Path, case: str) -> None:
    if case.startswith(("B6 ", "M4 ")):
        name = "cal_b6_off" if case.startswith("B6") else "cal_m4_remove"
        path = folder / (name + "_history.json")
        data = json.loads(path.read_text())
        if case.endswith("missing JSON"):
            path.unlink()
        elif case.endswith("malformed retry"):
            retry = name.replace("_off", "_r01_off").replace("_remove", "_r1_remove")
            shutil.copyfile(path, folder / (retry + "_history.json"))
        elif case.endswith("later guard"):
            retry = name.replace("_off", "_r2_off").replace("_remove", "_r2_remove")
            (folder / (retry + "_guard_before.txt")).write_text("command exit 1\n")
        elif case.endswith("extra"):
            (folder / (name + "_unknown.txt")).touch()
        elif case.endswith("duplicate key"):
            path.write_text('{"matched":true,' + path.read_text()[1:])
        else:
            if case.endswith("wrong run"):
                data["run"] = RUN2
            elif case.endswith("unmatched"):
                data["matched"] = False
            elif case.endswith("changed cash"):
                data["views"]["before"]["cash"] += 1
            else:
                for view in data["views"].values():
                    next(iter(view["orders"].values()))["Quantity"] = "99"
            path.write_text(json.dumps(data))
        return
    pre = folder / "cal_b6_off_prestate.txt"
    if case == "stripped receipts":
        for path in [*folder.glob("cal_*_history.json"), *folder.glob("cal_b6*_prestate.txt")]:
            path.unlink()
    elif case == "altered masked view":
        path = folder / "cal_m4_remove_before.txt"
        path.write_text(path.read_text().replace("50542.70", "50542.71"))
    elif case == "removal guard":
        (folder / "cal_m4_remove_guard_remove.txt").unlink()
    elif case == "missing prestate":
        pre.unlink()
    elif case == "prestate guard":
        (folder / "cal_b6_off_guard_prestate.txt").write_text("command exit 0\n")
    elif case == "prestate truncated":
        pre.write_text(re.sub(r"(?m)^hb2\.validated=.*\n", "", pre.read_text()))
    elif case == "prestate wrong run":
        pre.write_text(re.sub(r"(?m)^hb1\.run=.*", "hb1.run=" + RUN2, pre.read_text()))
    elif case == "prestate frozen":
        raw = pre.read_text()
        sample = re.search(r"(?m)^(?:hb1\..*\n)+", raw)[0]
        pre.write_text(re.sub(r"(?m)^(?:hb2\..*\n)+", sample.replace("hb1.", "hb2."), raw))
    elif case == "stale removal":
        shutil.copyfile(folder / "cal_b6_off_state.txt", folder / "cal_m4_remove_state.txt")
    elif case == "emergency":
        (folder / "cal_b6_emergency.txt").touch()
    elif case == "sampled component":
        path = folder / "state.json"
        state = json.loads(path.read_text())
        state["cash_series"][0][1] = 50564.73
        path.write_text(json.dumps(state))
    elif case == "changed B8 split":
        report.write_text(report.read_text().replace("CashOnlyEntryPerMicro=0.94", "CashOnlyEntryPerMicro=0.95"))
    else:
        # Mutate every matching copy so cross-receipt equality alone cannot
        # satisfy a negative test. Keep log counts consistent for insert/delete.
        for path in [next(folder.glob("morning_sr_*_final.txt")), pre,
                     folder / "cal_b6_off_state.txt", folder / "cal_m4_remove_state.txt"]:
            lines = path.read_text().splitlines()
            idx = [i for i, s in enumerate(lines) if "USD CashValue" in s]
            if len(idx) != 9:
                raise AssertionError("wrong private event count")
            if case in ("extra posting", "absent stream"):
                if case == "extra posting":
                    lines.insert(idx[-1] + 1, lines[idx[-1]].replace("#9 ", "#10 "))
                else:
                    lines = [s for s in lines if "USD CashValue" not in s]
                count = sum(s.startswith("log: ") for s in lines)
                lines = [re.sub(r"^(log\.(?:count|sent)=)\d+$", rf"\g<1>{count}", s) for s in lines]
            elif case == "callback commission":
                i = next(i for i, s in enumerate(lines) if " execution " in s and " Buy qty " in s)
                lines[i] = lines[i].replace("commission 0", "commission 1")
            elif case == "wrong fill time":
                i = next(i for i, s in enumerate(lines) if " execution " in s and " Sell qty " in s)
                lines[i] = lines[i].replace("13.3850000", "13.3840000")
            elif case == "delayed entry":
                for i in idx[:4]:
                    lines[i] = lines[i].replace("00:30:01.", "00:30:02.")
            else:
                # Reorder components without changing their sum or the event numbers.
                n, old, new = {
                    "entry amount": (2, "50564.54", "50564.55"),
                    "exit amount": (7, "50563.59", "50563.58"),
                    "component order": (1, "50564.73", "50564.89"),
                    "separated entry": (4, "00:30:01.236", "00:30:01.238"),
                    "delayed exit": (8, "00:30:14.371", "00:30:14.381"),
                    "delayed settlement": (9, "00:30:14.", "00:30:15."),
                    "pre-fill posting": (1, "00:30:01.", "00:29:59."),
                    "credit": (6, "50563.6 ", "50563.90 "),
                    "restored": (3, "50564.53", "50565.08"),
                    "gross": (9, "50542.7 ", "50542.71 "),
                }[case]
                i = idx[n - 1]
                if old not in lines[i]:
                    raise AssertionError("missing mutation target")
                lines[i] = lines[i].replace(old, new)
            path.write_text("\n".join(lines) + "\n")


class PrivateRecoveryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.run_dir = self.root / "run_20261217"
        self.report = self.root / "report.md"
        self.plan = self.root / "expected.json"

    def replay(self):
        return run_cli("plan", "--cal-run", str(self.run_dir), "--b8-report", str(self.report),
                       "--next-day", "2026-12-21", "--out-json", str(self.plan))

    def test_private_replay(self):
        copy_private(self.run_dir, self.report)
        rc, out, err = self.replay()
        self.assertEqual(rc, 0)
        self.assertTrue("VERDICT PLAN: PASS" in out and not err)
        assert_r3_plan(self, self.run_dir, self.plan)

    def test_private_refusals(self):
        for case, reason in R3_MUTATIONS.items():
            with self.subTest(case=case):
                copy_private(self.run_dir, self.report)
                mutate_private(self.run_dir, self.report, case)
                rc, out, _ = self.replay()
                shutil.rmtree(self.run_dir)
                self.assertEqual(rc, 1)
                self.assertTrue(any(reason in s for s in out.splitlines() if s.startswith("FAIL ")), reason)
                self.assertFalse(self.plan.exists())

    def test_private_stale_or_ambiguous_readback(self):
        copy_private(self.run_dir, self.report)
        self.assertEqual(self.replay()[0], 0)
        marked = next(self.run_dir.glob("morning_sr_*_final.txt")).read_text()
        post = self.root / "post.txt"
        clean = re.sub(r"(?m)^rec\.(\w+)=.*", lambda m: f"rec.{m[1]}={R3_REPLACEMENT[m[1]]}", marked)
        fresh = re.sub(r"(?m)^(nowUtc2?=)2026-12-18", r"\g<1>2026-12-19", clean)
        for text, reason in ((fresh, None), (clean, "strictly newer"),
                             (fresh + "rec.modelProfit=-22.5\n", "no duplicate keys")):
            post.write_text(text)
            rc, out, _ = run_cli("verify", "--expected", str(self.plan), "--post-sr", str(post))
            self.assertEqual(rc, int(reason is not None))
            if reason:
                self.assertTrue(any(reason in s for s in out.splitlines() if s.startswith("FAIL ")), reason)
        self.plan.write_text('{"replacement": {},' + self.plan.read_text()[1:])
        rc, _, err = run_cli("verify", "--expected", str(self.plan), "--post-sr", str(post))
        self.assertEqual(rc, 2)
        self.assertTrue("duplicate JSON field" in err)


class RecordRecoveryTests(unittest.TestCase):
    def test_profitable_target_cash_only_full_flow(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(Path(td), p_in=Decimal("26500.00"), p_out=Decimal("26520.00"), closer="Profit target")
            plan_json = fx["post_dir"] / "expected.json"
            rc, out, err = run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]), "--out-json", str(plan_json))
            self.assertEqual(rc, 0, out + err)
            self.assertIn("VERDICT PLAN: PASS", out)
            self.assertIn("confirmedProfit=38.12", out)
            self.assertIn("modelProfit=38", out)
            self.assertIn("dayPnl=38", out)
            self.assertIn("floor=-2000", out)
            self.assertIn("NEXT_SESSION_PREVIEW (2026-12-18 -> 2026-12-21): floor=-1961.88 confirmedProfit=38.12 modelProfit=38.12 dayPnl=0 room=2000 status=trading", out)

            rc2, out2, err2 = run_cli(
                "verify",
                "--expected", str(plan_json),
                "--post-sr", str(fx["post_sr"]),
                "--post-tf", str(fx["post_tf"]),
                "--post-rows", str(fx["post_rows"]),
            )
            self.assertEqual(rc2, 0, out2 + err2)
            self.assertIn("VERDICT RECORD_RECOVERY: PASS", out2)

            rc3, out3, err3 = run_cli("verify-file", "--expected", str(plan_json), "--record-file", str(fx["cand_file"]))
            self.assertEqual(rc3, 0, out3 + err3)
            self.assertIn("VERDICT RECORD_FILE: PASS", out3)
            # Privacy check: synthetic account number never appears in stdout/stderr
            self.assertNotIn("DEMO99999999", out + err + out2 + err2 + out3 + err3)

    def test_losing_stop_floor_stays_minus_2000_on_rollover(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(Path(td), p_in=Decimal("26500.00"), p_out=Decimal("26490.00"), closer="Stop loss")
            plan_json = fx["post_dir"] / "expected.json"
            rc, out, err = run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]), "--out-json", str(plan_json))
            self.assertEqual(rc, 0, out + err)
            self.assertIn("confirmedProfit=-21.88", out)
            self.assertIn("modelProfit=-22", out)
            self.assertIn("dayPnl=-22", out)
            self.assertIn("NEXT_SESSION_PREVIEW (2026-12-18 -> 2026-12-21): floor=-2000 confirmedProfit=-21.88 modelProfit=-21.88 dayPnl=0 room=1978.12 status=trading", out)

            rc2, out2, _ = run_cli("verify", "--expected", str(plan_json), "--post-sr", str(fx["post_sr"]))
            self.assertEqual(rc2, 0, out2)

    def test_timed_fpx_exit_4_new_orders_and_ieee754_exact_decimal(self) -> None:
        # 50565.08 + (26505.00 - 26500.00)*2 - 1.88 = 50573.20; 50573.20 - 50565.08 = 8.12 (not 8.119999999995343)
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(
                Path(td),
                p_in=Decimal("26500.00"),
                p_out=Decimal("26505.00"),
                closer="FPX1_" + SIG,
                include_overnight_timeout_fault=True,
            )
            plan_json = fx["post_dir"] / "expected.json"
            rc, out, err = run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]), "--out-json", str(plan_json))
            self.assertEqual(rc, 0, out + err)
            self.assertIn("confirmedProfit=8.12", out)
            self.assertIn("modelProfit=8", out)
            self.assertIn("dayPnl=8", out)
            data = json.loads(plan_json.read_text())
            self.assertEqual(data["inventory"]["expected_orders"], 13)
            self.assertEqual(data["replacement"]["confirmedProfit"], "8.12")
            rc2, out2, _ = run_cli("verify", "--expected", str(plan_json), "--post-sr", str(fx["post_sr"]), "--post-tf", str(fx["post_tf"]))
            self.assertEqual(rc2, 0, out2)

    def test_execution_reported_fee_mode_cash_only_minus_one(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(
                Path(td),
                p_in=Decimal("26500.00"),
                p_out=Decimal("26500.00"),
                closer="FPX1_" + SIG,
                rt_fee=Decimal("1.00"),
                cash_only_debit=Decimal("-1"),
            )
            rc, out, err = run_cli(
                "verify",
                "--cal-run", str(fx["cal_run"]),
                "--verified-rt", "1",
                "--cash-only", "-1",
                "--cost", "2",
                "--post-sr", str(fx["post_sr"]),
            )
            self.assertEqual(rc, 0, out + err)
            self.assertIn("VERDICT RECORD_RECOVERY: PASS", out)

    def test_rejects_reset_baseline_start(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(Path(td))
            plan_json = fx["post_dir"] / "expected.json"
            run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]), "--out-json", str(plan_json))
            bad = dict(fx["clean_rec"], start="50603.20", confirmedProfit="0")
            fx["write_sr"](fx["post_sr"], now1="2026-12-18T22:15:00.0000000Z", now2="2026-12-18T22:15:08.0000000Z", rec_vals=bad, manual_file=0)
            rc, out, _ = run_cli("verify", "--expected", str(plan_json), "--post-sr", str(fx["post_sr"]))
            self.assertEqual(rc, 1)
            self.assertIn("FAIL record start='50565.08'", out)

    def test_rejects_retained_recovery_marker_or_pending_fields(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(Path(td))
            plan_json = fx["post_dir"] / "expected.json"
            run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]), "--out-json", str(plan_json))
            for patch in (
                {"recoveryRequired": "1"},
                {"status": "RECOVERY"},
                {"pendingSignal": SIG},
                {"pendingDate": DAY},
            ):
                bad = dict(fx["clean_rec"], **patch)
                fx["write_sr"](fx["post_sr"], now1="2026-12-18T22:15:00.0000000Z", now2="2026-12-18T22:15:08.0000000Z", rec_vals=bad, manual_file=0)
                rc, out, _ = run_cli("verify", "--expected", str(plan_json), "--post-sr", str(fx["post_sr"]))
                self.assertEqual(rc, 1, f"expected fail for {patch}: {out}")

    def test_rejects_premature_rollover_date_or_wrong_floor_string(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(Path(td))
            plan_json = fx["post_dir"] / "expected.json"
            run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]), "--out-json", str(plan_json))
            for patch in (
                {"lastEod": "2026-12-21", "confirmedDate": "2026-12-21", "modelDate": "2026-12-21", "dayPnlDate": "2026-12-21"},
                {"floor": "-2000.00"},
                {"floor": "-1961.88"},
                {"modelProfit": "38.12"},
                {"confirmedProfit": "0", "modelProfit": "0", "dayPnl": "0"},
            ):
                bad = dict(fx["clean_rec"], **patch)
                fx["write_sr"](fx["post_sr"], now1="2026-12-18T22:15:00.0000000Z", now2="2026-12-18T22:15:08.0000000Z", rec_vals=bad, manual_file=0)
                rc, out, _ = run_cli("verify", "--expected", str(plan_json), "--post-sr", str(fx["post_sr"]))
                self.assertEqual(rc, 1, f"expected fail for {patch}: {out}")

    def test_rejects_stale_replay_mutated_log_or_changed_heartbeat(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(Path(td))
            plan_json = fx["post_dir"] / "expected.json"
            run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]), "--out-json", str(plan_json))

            # Stale timestamp (same as pre_sr)
            fx["write_sr"](fx["post_sr"], now1="2026-12-18T00:53:00.0000000Z", now2="2026-12-18T00:53:08.0000000Z", rec_vals=fx["clean_rec"], manual_file=0)
            rc, out, _ = run_cli("verify", "--expected", str(plan_json), "--post-sr", str(fx["post_sr"]))
            self.assertEqual(rc, 1)
            self.assertIn("strictly newer", out)

            # Mutated log digest
            fx["write_sr"](fx["post_sr"], now1="2026-12-18T22:15:00.0000000Z", now2="2026-12-18T22:15:08.0000000Z", rec_vals=fx["clean_rec"], manual_file=0, sha_override="0" * 64)
            rc, out, _ = run_cli("verify", "--expected", str(plan_json), "--post-sr", str(fx["post_sr"]))
            self.assertEqual(rc, 1)
            self.assertIn("byte-identical", out)

            # Changed heartbeat timestamp
            fx["write_sr"](fx["post_sr"], now1="2026-12-18T22:15:00.0000000Z", now2="2026-12-18T22:15:08.0000000Z", rec_vals=fx["clean_rec"], manual_file=0, hb_disp="2026-12-18T00:52:00.0000000Z")
            rc, out, _ = run_cli("verify", "--expected", str(plan_json), "--post-sr", str(fx["post_sr"]))
            self.assertEqual(rc, 1)
            self.assertIn("heartbeat remains frozen", out)

    def test_manual_switch_blocked_by_default_and_allowed_only_on_intermediate_flag(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            # B7 pre-recovery with files.manual=1 must be rejected by plan (emergency branch)
            fx_em = build_synthetic_case(Path(td) / "em", manual_switch_present=True)
            rc, out, _ = run_cli("plan", "--cal-run", str(fx_em["cal_run"]), "--b8-report", str(fx_em["b8"]))
            self.assertEqual(rc, 1)
            self.assertIn("FAIL pre-recovery manual switch absent", out)

            # Normal B7 plan, then intermediate verify with files.manual=1 vs final verify
            fx = build_synthetic_case(Path(td) / "norm", manual_switch_present=False)
            plan_json = fx["post_dir"] / "expected.json"
            rc, out, _ = run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]), "--out-json", str(plan_json))
            self.assertEqual(rc, 0, out)

            fx["write_sr"](fx["post_sr"], now1="2026-12-18T22:15:00.0000000Z", now2="2026-12-18T22:15:08.0000000Z", rec_vals=fx["clean_rec"], manual_file=1)
            # Final verify MUST reject files.manual=1
            rc, out, _ = run_cli("verify", "--expected", str(plan_json), "--post-sr", str(fx["post_sr"]))
            self.assertEqual(rc, 1)
            self.assertIn("manual switch absent", out)
            # Intermediate verify before section 6 release accepts --allow-manual-present
            rc, out, _ = run_cli("verify", "--expected", str(plan_json), "--post-sr", str(fx["post_sr"]), "--allow-manual-present")
            self.assertEqual(rc, 0, out)

    def test_rejects_missing_lock_gate_bad_tf_and_owner_decides_summary(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(Path(td))
            plan_json = fx["post_dir"] / "expected.json"
            rc, out, _ = run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]), "--out-json", str(plan_json))
            self.assertEqual(rc, 0, out)

            orig_sr = fx["post_sr"].read_text(encoding="utf-8")
            for bad_line, good_line in (
                ("files.lock=0", "files.lock=1"),
                ("files.manual.gate=0", "files.manual.gate=1"),
                ("records=2", "records=1"),
                ("recmeta.accountMatchesStem=False", "recmeta.accountMatchesStem=True"),
            ):
                p = fx["post_dir"] / "bad_sr.txt"
                p.write_text(orig_sr.replace(good_line, bad_line, 1), encoding="utf-8")
                rc, out, _ = run_cli("verify", "--expected", str(plan_json), "--post-sr", str(p))
                self.assertEqual(rc, 1, f"expected fail for {bad_line}: {out}")

            # Cash mismatch in post_tf
            bad_tf = fx["post_dir"] / "bad_tf.txt"
            bad_tf.write_text(fx["post_tf"].read_text(encoding="utf-8").replace("cash 50603.20", "cash 50602.20"), encoding="utf-8")
            rc, out, _ = run_cli("verify", "--expected", str(plan_json), "--post-sr", str(fx["post_sr"]), "--post-tf", str(bad_tf))
            self.assertEqual(rc, 1)
            self.assertIn("FAIL fresh post-recovery tabs_full", out)

            # morning_summary ending RESULT: OWNER DECIDES must fail plan
            ms = fx["cal_run"] / "morning_summary.txt"
            ms.write_text(ms.read_text(encoding="utf-8").replace("RESULT: ALL CHECKS PASSED", "RESULT: OWNER DECIDES"), encoding="utf-8")
            rc, out, _ = run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]))
            self.assertEqual(rc, 1)
            self.assertIn("FAIL morning_summary.txt ends RESULT: ALL CHECKS PASSED", out)

    def test_next_status_and_begin_day_boundaries(self) -> None:
        self.assertEqual(vrr.next_status(Decimal("3000"), Decimal("-2000"), False), "PASSED")
        self.assertEqual(vrr.next_status(Decimal("2999.99"), Decimal("-2000"), False), "")
        self.assertEqual(vrr.next_status(Decimal("-2000"), Decimal("-2000"), False), "FAILED")
        self.assertEqual(vrr.next_status(Decimal("-1940.01"), Decimal("-2000"), True), "FAILED")
        self.assertEqual(vrr.next_status(Decimal("-1940.00"), Decimal("-2000"), True), "REPLACE")
        self.assertEqual(vrr.next_status(Decimal("-1000.01"), Decimal("-2000"), True), "REPLACE")
        self.assertEqual(vrr.next_status(Decimal("-1000.00"), Decimal("-2000"), True), "")
        # FloorLock caps floor at +100 when profit exceeds 2100
        rp = vrr.begin_day_preview(Decimal("2500"), Decimal("-2000"), "2026-12-18", "2026-12-21")
        self.assertEqual(rp["floor"], "100")
        self.assertEqual(rp["room"], "2400")
        self.assertEqual(rp["status"], "")

    def test_rejects_bad_b7_b8_post_tf_post_rows_and_path_traversal(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(Path(td))
            plan_json = fx["post_dir"] / "expected.json"
            run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]), "--out-json", str(plan_json))

            # Bad post_rows (1 FastEval50K row remaining)
            bad_rows = fx["post_dir"] / "bad_rows.txt"
            bad_rows.write_text("DEMO FastEval50K rows: 1 | rows 271\nenabled accounts: []\n[exit 0]\n", encoding="utf-8")
            rc, out, _ = run_cli("verify", "--expected", str(plan_json), "--post-sr", str(fx["post_sr"]), "--post-rows", str(bad_rows))
            self.assertEqual(rc, 1)
            self.assertIn("FAIL row check", out)

            # Bad B8 report (NOT VERIFIED)
            bad_b8 = Path(td) / "bad_b8.md"
            bad_b8.write_text("RESULT: NOT VERIFIED: unexplained cash\n", encoding="utf-8")
            rc, out, _ = run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(bad_b8))
            self.assertEqual(rc, 1)
            self.assertIn("FAIL B8 evidence report", out)

            # Path traversal in morning_reconcile evidence line is rejected safely
            mrec = fx["cal_run"] / "morning_reconcile_185400.txt"
            mrec.write_text(mrec.read_text().replace(str(fx["cal_rec"]), "../../etc/passwd"), encoding="utf-8")
            rc, _, err = run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]))
            self.assertEqual(rc, 2)
            self.assertIn("unexpected CAL reconcile evidence basename", err)

    def test_verify_file_catches_bom_blank_line_plus_sign_and_stem_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(Path(td))
            plan_json = fx["post_dir"] / "expected.json"
            run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]), "--out-json", str(plan_json))
            good_text = fx["cand_file"].read_text(encoding="utf-8")

            # UTF-8 BOM rejected
            bom = fx["post_dir"] / "DEMO99999999.txt"
            bom.write_bytes(b"\xef\xbb\xbf" + good_text.encode("utf-8"))
            rc, out, _ = run_cli("verify-file", "--expected", str(plan_json), "--record-file", str(bom))
            self.assertEqual(rc, 1)
            self.assertIn("UTF-8 BOM", out)

            # Extra trailing blank line (18 lines -> LoadState FormatException) rejected
            bom.write_bytes((good_text + "\n").encode("utf-8"))
            rc, out, _ = run_cli("verify-file", "--expected", str(plan_json), "--record-file", str(bom))
            self.assertEqual(rc, 1)
            self.assertIn("17 physical lines", out)

            # Leading '+' on positive profit rejected
            bom.write_bytes(good_text.replace("confirmedProfit=38.12", "confirmedProfit=+38.12").encode("utf-8"))
            rc, out, _ = run_cli("verify-file", "--expected", str(plan_json), "--record-file", str(bom))
            self.assertEqual(rc, 1)
            self.assertIn("FAIL field confirmedProfit", out)

            # Filename stem mismatch rejected
            wrong = fx["post_dir"] / "DEMO88888888.txt"
            wrong.write_bytes(good_text.encode("utf-8"))
            rc, out, _ = run_cli("verify-file", "--expected", str(plan_json), "--record-file", str(wrong))
            self.assertEqual(rc, 1)
            self.assertIn("matches filename stem", out)

    def test_cal_state_eval_stopped_behavior_before_and_after_replacement(self) -> None:
        """Empirically verify documented behavior of cal_fe/tools/state_eval.py stopped on pre vs post reads."""
        state_eval = HERE.parent / "cal_fe" / "tools" / "state_eval.py"
        if not state_eval.is_file():
            self.skipTest("adjacent cal_fe/tools/state_eval.py not present")
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(Path(td), include_overnight_timeout_fault=True)
            pre = subprocess.run(
                [sys.executable, "-IB", str(state_eval), "stopped", str(fx["pre_sr"]),
                 "--day", DAY, "--run", RUN3, "--expect-recovery", "True", "--route", "r3"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(pre.returncode, 0, pre.stdout + pre.stderr)
            self.assertIn(f"VERDICT stopped: PASS | run {RUN3}", pre.stdout)

            post = subprocess.run(
                [sys.executable, "-IB", str(state_eval), "stopped", str(fx["post_sr"]),
                 "--day", DAY, "--run", RUN3, "--expect-recovery", "True", "--route", "r3"],
                capture_output=True, text=True, check=False,
            )
            # Core checks all pass (not exit 1); only the 4 pre-replacement record settle assertions fail -> exit 3
            self.assertEqual(post.returncode, 3, post.stdout + post.stderr)
            fails = [l for l in post.stdout.splitlines() if l.startswith("FAIL ")]
            self.assertEqual(len(fails), 4, fails)
            self.assertTrue(any("record holds the same marked signal" in l for l in fails))
            self.assertTrue(any("pre-trade confirmedProfit unchanged (0)" in l for l in fails))
            self.assertTrue(any("pre-trade modelProfit unchanged (0)" in l for l in fails))
            self.assertTrue(any("pre-trade dayPnl unchanged (0)" in l for l in fails))

            runs_check = HERE.parent / "rehearsal_fe" / "runs_check.py"
            if runs_check.is_file():
                rc_proc = subprocess.run(
                    [sys.executable, "-IB", str(runs_check), str(fx["post_sr"])],
                    capture_output=True, text=True, check=False,
                )
                self.assertEqual(rc_proc.returncode, 0, rc_proc.stdout + rc_proc.stderr)
                self.assertIn("ALL RUNS STOPPED (3 runs)", rc_proc.stdout)

    def test_cash_only_missing_entry_cash_fails_without_cash_events(self) -> None:
        """I168 9.4 regression: missing entry_cash with no strategy cash events must fail plan."""
        for debit in (Decimal("0.94"), Decimal("0.50"), Decimal("0")):
            with tempfile.TemporaryDirectory() as td:
                fx = build_synthetic_case(Path(td), cash_only_debit=debit, omit_entry_cash=True)
                rc, out, err = run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]))
                self.assertEqual(rc, 1, f"expected fail for missing entry_cash debit={debit}: {out}{err}")
                self.assertIn("FAIL cash-only mode: entry debit established", out)
                self.assertIn("missing entry_cash", out)

    def test_cash_only_missing_entry_cash_with_only_post_exit_cash_event_fails(self) -> None:
        """I168 9.4 regression: a post-exit final cash event alone cannot establish entry debit."""
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(
                Path(td),
                cash_only_debit=Decimal("0.94"),
                omit_entry_cash=True,
                cash_events=["2026-12-17 18:40:05.000 USD CashValue #1 50603.2 UTC 2026-12-18T00:40:02.2000000Z"],
            )
            rc, out, err = run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]))
            self.assertEqual(rc, 1, out + err)
            self.assertIn("FAIL cash-only mode: entry debit established", out)

    def test_cash_only_missing_entry_cash_established_by_timestamped_cash_events(self) -> None:
        """I168 9.4: timestamped USD CashValue events establish entry debit when entry_cash is absent."""
        # Valid entry debit event between entry (00:30:01Z) and exit (00:40:02Z) + post-exit final cash -> PASS
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(
                Path(td),
                cash_only_debit=Decimal("0.94"),
                omit_entry_cash=True,
                cash_events=[
                    "2026-12-17 18:30:05.000 USD CashValue #1 50564.14 UTC 2026-12-18T00:30:01.2000000Z",
                    "2026-12-17 18:40:05.000 USD CashValue #2 50603.2 UTC 2026-12-18T00:40:02.2000000Z",
                ],
            )
            rc, out, err = run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]))
            self.assertEqual(rc, 0, out + err)
            self.assertIn("VERDICT PLAN: PASS", out)

        # Unsupported supplied split (0.50) disagrees with strategy cash event (50564.14 -> 0.94) -> FAIL
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(
                Path(td),
                cash_only_debit=Decimal("0.50"),
                omit_entry_cash=True,
                cash_events=[
                    "2026-12-17 18:30:05.000 USD CashValue #1 50564.14 UTC 2026-12-18T00:30:01.2000000Z",
                    "2026-12-17 18:40:05.000 USD CashValue #2 50603.2 UTC 2026-12-18T00:40:02.2000000Z",
                ],
            )
            rc, out, err = run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]))
            self.assertEqual(rc, 1, out + err)
            self.assertIn("FAIL cash-only mode: entry debit established", out)

        # Pre-entry timestamped cash event (before submission/entry) cannot establish entry debit -> FAIL
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(
                Path(td),
                cash_only_debit=Decimal("0.94"),
                omit_entry_cash=True,
                cash_events=[
                    "2026-12-17 18:25:05.000 USD CashValue #1 50564.14 UTC 2026-12-18T00:25:00.0000000Z",
                    "2026-12-17 18:40:05.000 USD CashValue #2 50603.2 UTC 2026-12-18T00:40:02.2000000Z",
                ],
            )
            rc, out, err = run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]))
            self.assertEqual(rc, 1, out + err)
            self.assertIn("FAIL cash-only mode: entry debit established", out)

        # Reversed post-exit order (final_cash then entry_cash) -> FAIL
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(
                Path(td),
                cash_only_debit=Decimal("0.94"),
                omit_entry_cash=True,
                cash_events=[
                    "2026-12-17 18:40:05.000 USD CashValue #1 50603.2 UTC 2026-12-18T00:40:02.2000000Z",
                    "2026-12-17 18:40:10.000 USD CashValue #2 50564.14 UTC 2026-12-18T00:40:05.0000000Z",
                ],
            )
            rc, out, err = run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]))
            self.assertEqual(rc, 1, out + err)
            self.assertIn("FAIL cash-only mode: entry debit established", out)

        # Zero entry debit (CashOnlyEntryPerMicro=0) established only by an in-trade BASE_CASH event
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(
                Path(td),
                cash_only_debit=Decimal("0"),
                omit_entry_cash=True,
                cash_events=[
                    "2026-12-17 18:35:00.000 USD CashValue #1 50565.08 UTC 2026-12-18T00:35:00.0000000Z",
                    "2026-12-17 18:40:05.000 USD CashValue #2 50603.2 UTC 2026-12-18T00:40:02.2000000Z",
                ],
            )
            rc, out, err = run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]))
            self.assertEqual(rc, 0, out + err)

        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(
                Path(td),
                cash_only_debit=Decimal("0"),
                omit_entry_cash=True,
                cash_events=[
                    "2026-12-17 18:25:00.000 USD CashValue #1 50565.08 UTC 2026-12-18T00:25:00.0000000Z",
                    "2026-12-17 18:40:05.000 USD CashValue #2 50603.2 UTC 2026-12-18T00:40:02.2000000Z",
                ],
            )
            rc, out, err = run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]))
            self.assertEqual(rc, 1, out + err)

    def test_rejects_emergency_b6_and_requires_normal_matching_b6(self) -> None:
        """I168 10.4 regression: emergency B6 resolution and missing/mismatched B6 receipts fail plan."""
        # Emergency B6 resolution file + summary line -> FAIL
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(Path(td))
            (fx["cal_run"] / "cal_b6_off_result.txt").unlink()
            (fx["cal_run"] / "cal_b6_emergency.txt").write_text(f"B6 EMERGENCY RESOLVED: {RUN3}\n", encoding="utf-8")
            ms = fx["cal_run"] / "morning_summary.txt"
            ms.write_text(ms.read_text().replace("B6: SESSION OFF OK: cal_b6", "B6: recorded emergency resolution"), encoding="utf-8")
            rc, out, err = run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]))
            self.assertEqual(rc, 1, out + err)
            self.assertIn("FAIL no emergency B6 resolution", out)

        # Missing B6 result -> FAIL
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(Path(td))
            (fx["cal_run"] / "cal_b6_off_result.txt").unlink()
            rc, out, err = run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]))
            self.assertEqual(rc, 1, out + err)
            self.assertIn("FAIL normal matching B6 evidence", out)

        # Wrong run in B6 state receipt -> FAIL
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(Path(td))
            st = fx["cal_run"] / "cal_b6_off_state.txt"
            st.write_text(st.read_text().replace(f"hb2.run={RUN3}", f"hb2.run={RUN2}"), encoding="utf-8")
            rc, out, err = run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]))
            self.assertEqual(rc, 1, out + err)
            self.assertIn("FAIL normal matching B6 evidence", out)

        # Incomplete newer retry attempt cal_b6_r2 invalidates cal_b6 -> FAIL
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(Path(td))
            (fx["cal_run"] / "cal_b6_r2_off_guard_before.txt").write_text("command exit 1\n", encoding="utf-8")
            rc, out, err = run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]))
            self.assertEqual(rc, 1, out + err)
            self.assertIn("FAIL normal matching B6 evidence", out)

        # Complete newer retry attempt cal_b6_r2 matching morning_summary -> PASS
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(Path(td))
            tf_text = (fx["cal_run"] / "morning_tf_185320.txt").read_text(encoding="utf-8")
            sr_text = fx["pre_sr"].read_text(encoding="utf-8")
            write_b6_receipts(fx["cal_run"], "cal_b6_r2", tf_text, sr_text)
            ms = fx["cal_run"] / "morning_summary.txt"
            ms.write_text(ms.read_text().replace("B6: SESSION OFF OK: cal_b6", "B6: SESSION OFF OK: cal_b6_r2"), encoding="utf-8")
            rc, out, err = run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]))
            self.assertEqual(rc, 0, out + err)
            self.assertIn("VERDICT PLAN: PASS", out)

    def test_strict_parse_tf_rejects_non_simulation_and_duplicate_tab(self) -> None:
        """Strict parse_tf parity with cal_eval.parse_tf(strict=True)."""
        with tempfile.TemporaryDirectory() as td:
            fx = build_synthetic_case(Path(td))
            plan_json = fx["post_dir"] / "expected.json"
            rc, out, err = run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]), "--out-json", str(plan_json))
            self.assertEqual(rc, 0, out + err)

            # Non-Simulation connection rejected
            bad_conn = fx["post_dir"] / "bad_conn_tf.txt"
            bad_conn.write_text(fx["post_tf"].read_text().replace("'Connection': 'Simulation'", "'Connection': 'Playback'"), encoding="utf-8")
            rc, out, _ = run_cli("verify", "--expected", str(plan_json), "--post-sr", str(fx["post_sr"]), "--post-tf", str(bad_conn))
            self.assertEqual(rc, 1)
            self.assertIn("FAIL fresh post-recovery tabs_full", out)

            # Duplicate tab header rejected
            dup_tab = fx["post_dir"] / "dup_tab_tf.txt"
            dup_tab.write_text("Positions: grid rows 0, other accounts 0, DEMO rows 0\n" + fx["post_tf"].read_text(), encoding="utf-8")
            rc, out, _ = run_cli("verify", "--expected", str(plan_json), "--post-sr", str(fx["post_sr"]), "--post-tf", str(dup_tab))
            self.assertEqual(rc, 1)
            self.assertIn("FAIL fresh post-recovery tabs_full", out)


if __name__ == "__main__":
    unittest.main()
