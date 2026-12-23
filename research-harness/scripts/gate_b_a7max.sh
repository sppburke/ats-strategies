#!/usr/bin/env bash
# Gate B: Non-mutating genuine Windows NinjaTrader 8.1.9.1 verification on a7-max.
#
# Modes:
#   --mode=non-mutating (default):
#       Verifies a7-max's legacy FastEval50K v45 against Linux Driver_V45 on fresh matched BarDump
#       bars (status=BLOCKED_AWAITING_NT8_EXPORT until v48 and v9 are installed on a7-max).
#   --mode=v48-v9:
#       Verifies installed FastEval50K v48 (ded1f951...) and FastFunded50K v9 (73b31987...) on
#       a7-max against Linux Driver_V48 and Driver_V9 on a single fresh matched BarDump series,
#       recording status=PASS in reports/gate_b_manifest.json only when every check passes.
#       Never compiles or mutates NinjaTrader.Custom.dll during verification.
set -euo pipefail

WS=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
STATE="${HARNESS_STATE:-/mnt/data/ats-strategies-backtests/2026-12-22-research-harness}"
[[ -d "$STATE" ]] || STATE="$WS"
VENDOR="$STATE/vendor"
[[ -d "$VENDOR" ]] || VENDOR="$WS/vendor"
REPORTS_DIR="$WS/packs/mnq_fast50k/reports"
[[ -d "$REPORTS_DIR" ]] || REPORTS_DIR="$WS/reports"
A7="$WS/scripts/a7tools"
OUT="$STATE/.build/gate_b"
MODE="non-mutating"
REUSE_EXPORT=0
RUN_TAG="gateb_$(TZ=America/Chicago date +%Y%m%d_%H%M%S)"
V48_SHA="ded1f9519b9795c679b5c1f9176dcd513b31622b69ec0a0c01319e051942bd89"
V9_SHA="73b31987e23ed6ad9ca891d40e271a368dd4f0b0fcd5bfa98a81b097bc3d29de"

for arg in "$@"; do
    case "$arg" in
        --mode=non-mutating) MODE="non-mutating" ;;
        --mode=v48-v9) MODE="v48-v9" ;;
        --reuse-export) REUSE_EXPORT=1 ;;
        *) echo "Unknown arg: $arg" >&2; exit 2 ;;
    esac
done

# 1. Protected a7-max schedule guard (mirroring box/guard.sh without writing outside $WS)
check_guard_window() {
    local dow hm
    dow=$(TZ=America/Chicago date +%u)
    hm=$(TZ=America/Chicago date +%H%M)
    if (( dow <= 5 )); then
        if (( (10#$hm >= 625 && 10#$hm <= 645) || (10#$hm >= 725 && 10#$hm <= 745) || (10#$hm >= 810 && 10#$hm <= 830) )); then
            echo "BLOCKED: inside a7-max protected morning window ($hm CT)" >&2
            exit 3
        fi
    elif (( dow == 6 && 10#$hm >= 955 && 10#$hm <= 1020 )); then
        echo "BLOCKED: inside a7-max protected Saturday reload window ($hm CT)" >&2
        exit 3
    fi
}
check_guard_window

mkdir -p "$OUT" "$REPORTS_DIR"

# 2. Pre-flight safety audit (Control Center UI + DLL SHA-256)
cat > "$OUT/preflight_ui.py" << 'PY'
# timeout=60
import json, sys, time
sys.path.insert(0, r"C:\ats")
import ntui, runner

cc = ntui.control_center()
tabs = {el.element_info.name: el for el in cc.descendants(control_type="TabItem")}

def check_tab(name):
    tabs[name].select()
    time.sleep(0.35)
    return list(cc.descendants(control_type="DataItem"))

enabled_rows = 0
for item in check_tab("Strategies"):
    for cb in item.descendants(control_type="CheckBox"):
        if cb.get_toggle_state() != 0:
            enabled_rows += 1

positions_rows = len(check_tab("Positions"))

working_orders = 0
for item in check_tab("Orders"):
    cells = [c.window_text() or c.element_info.name or "" for c in item.children()]
    state = cells[6] if len(cells) > 6 else ""
    if state not in ("Cancelled", "Filled", "Rejected", ""):
        working_orders += 1

live_or_numeric_accounts = 0
sim_accounts = 0
for item in check_tab("Accounts"):
    cells = [c.window_text() or c.element_info.name or "" for c in item.children()]
    joined = " ".join(cells)
    acct_name = cells[4] if len(cells) > 4 else ""
    if "Simulation" in joined and acct_name.upper().startswith(("DEMO", "SIM", "PLAYBACK")):
        sim_accounts += 1
    elif acct_name:
        live_or_numeric_accounts += 1

result = {
    "desktop_ready": bool(runner.desktop_ready()),
    "enabled_strategy_rows": enabled_rows,
    "open_positions": positions_rows,
    "working_orders": working_orders,
    "live_or_plain_numeric_accounts": live_or_numeric_accounts,
    "sim_accounts": sim_accounts,
}
print("SAFETY_JSON:" + json.dumps(result))
if not result["desktop_ready"] or sim_accounts < 1 or enabled_rows or positions_rows or working_orders or live_or_numeric_accounts:
    sys.exit(2)
PY

cat > "$OUT/dll_hash.ps1" << 'PS'
$dll = Join-Path $env:USERPROFILE 'Documents\NinjaTrader 8\bin\Custom\NinjaTrader.Custom.dll'
$fe = Join-Path $env:USERPROFILE 'Documents\NinjaTrader 8\bin\Custom\Strategies\FastEval50K.cs'
$ff = Join-Path $env:USERPROFILE 'Documents\NinjaTrader 8\bin\Custom\Strategies\FastFunded50K.cs'
$dllHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $dll).Hash.ToLowerInvariant()
$feHash = if (Test-Path $fe) { (Get-FileHash -Algorithm SHA256 -LiteralPath $fe).Hash.ToLowerInvariant() } else { 'MISSING' }
$ffHash = if (Test-Path $ff) { (Get-FileHash -Algorithm SHA256 -LiteralPath $ff).Hash.ToLowerInvariant() } else { 'MISSING' }
Write-Output "DLL_SHA256=$dllHash"
Write-Output "FE_CS_SHA256=$feHash"
Write-Output "FF_CS_SHA256=$ffHash"
PS

echo "=== [Gate B ($MODE)] Step 1: Pre-flight safety & DLL baseline on a7-max ==="
PRE_SAFETY=$("$A7/job.sh" "$OUT/preflight_ui.py" 60)
echo "$PRE_SAFETY"
echo "$PRE_SAFETY" | grep -q '\[exit 0\]' || { echo "Pre-flight safety check FAILED!" >&2; exit 1; }
PRE_HASHES=$("$A7/run.sh" "$OUT/dll_hash.ps1" 2>&1 | grep -v 'CLIXML\|<Objs' || true)
echo "$PRE_HASHES"
DLL_BEFORE=$(echo "$PRE_HASHES" | awk -F= '/^DLL_SHA256=/{print $2}' | tr -d '\r')
FE_HASH=$(echo "$PRE_HASHES" | awk -F= '/^FE_CS_SHA256=/{print $2}' | tr -d '\r')
FF_HASH=$(echo "$PRE_HASHES" | awk -F= '/^FF_CS_SHA256=/{print $2}' | tr -d '\r')
[[ -n "$DLL_BEFORE" ]] || { echo "Failed to read NinjaTrader.Custom.dll hash" >&2; exit 1; }

if [[ "$MODE" == "v48-v9" ]]; then
    [[ "$FE_HASH" == "$V48_SHA" ]] || { echo "BLOCKED_AWAITING_NT8_EXPORT: FastEval50K.cs on a7-max is $FE_HASH (expected v48 $V48_SHA)" >&2; exit 2; }
    [[ "$FF_HASH" == "$V9_SHA" ]] || { echo "BLOCKED_AWAITING_NT8_EXPORT: FastFunded50K.cs on a7-max is $FF_HASH (expected v9 $V9_SHA)" >&2; exit 2; }
fi

# 3. Run fresh BarDump + Strategy Analyzer job(s) directly via C:\ats\runner.do_run
BD_RUN_ID="${RUN_TAG}_bardump_mnq1226"
FE_RUN_ID="${RUN_TAG}_fasteval_mnq1226"
FF_RUN_ID="${RUN_TAG}_fastfunded_mnq1226"
FE_CSV_WIN="C:\\ats\\results\\${FE_RUN_ID}_chain.csv"
FF_CSV_WIN="C:\\ats\\results\\${FF_RUN_ID}_chain.csv"

cat > "$OUT/run_analyzer.py" << PY
# timeout=1800
import glob, json, os, shutil, sys
sys.path.insert(0, r"C:\ats")
import ntui, runner, sa

mode = "${MODE}"
pid = ntui.nt_pid()
w = sa.get_sa(pid)

base = {
    "instrument": "MNQ 12-26",
    "bar_type": "Minute",
    "bar_value": 1,
    "trading_hours": "<Use instrument settings>",
    "backtest_type": "Backtest",
    "expected_iterations": 1,
    "fill_resolution": "Standard",
    "base_settings": {"Slippage": 0, "IsFillLimitOnTouch": False},
    "from": "05/05/2019",
    "to": "12/08/2026",
    "timeout": 900,
}

bd_spec = {**base, "run_id": "${BD_RUN_ID}", "strategy_display": "BarDump", "params": {}, "params_required": []}

if mode == "v48-v9":
    fe_spec = {
        **base,
        "run_id": "${FE_RUN_ID}",
        "strategy_display": "FastEval50K",
        "params": {
            "BacktestChain": "True",
            "Funded": "False",
            "EnableNight": "False",
            "ProfitTarget": "3025",
            "AbandonBelowRoom": "300",
            "MaxMicros": "40",
            "CostPerMicro": "2",
            "TradeLogPath": r"${FE_CSV_WIN}",
            "CashOnlyEntryPerMicro": "-1",
        },
        "bool_display": {"BacktestChain": "BacktestChain", "Funded": "Funded", "EnableNight": "EnableNight"},
        "params_required": [
            "BacktestChain", "Funded", "EnableNight", "ProfitTarget",
            "AbandonBelowRoom", "MaxMicros", "CostPerMicro", "TradeLogPath", "CashOnlyEntryPerMicro",
        ],
        "log_trades": True,
        "capture_output": True,
    }
    ff_spec = {
        **base,
        "run_id": "${FF_RUN_ID}",
        "strategy_display": "FastFunded50K",
        "params": {
            "BacktestChain": "True",
            "FundedEndDate": "2026-12-08",
            "FundedDataExceptions": "2020-09-10,2020-09-11,2020-10-23,2025-08-29",
            "MaxMicros": "40",
            "CostPerMicro": "2",
            "TradeLogPath": r"${FF_CSV_WIN}",
        },
        "bool_display": {"BacktestChain": "BacktestChain"},
        "params_required": [
            "BacktestChain", "FundedEndDate", "FundedDataExceptions", "MaxMicros", "CostPerMicro", "TradeLogPath",
        ],
        "log_trades": True,
        "capture_output": True,
    }
    specs = [("BarDump", bd_spec, ("ok", "no_trades")), ("FastEval50K", fe_spec, ("ok",)), ("FastFunded50K", ff_spec, ("ok",))]
else:
    fe_spec = {
        **base,
        "run_id": "${FE_RUN_ID}",
        "strategy_display": "FastEval50K",
        "params": {
            "BacktestChain": "True",
            "Funded": "False",
            "ProfitTarget": "3000",
            "MaxMicros": "40",
            "CostPerMicro": "2",
            "TradeLogPath": r"${FE_CSV_WIN}",
            "CashOnlyEntryPerMicro": "-1",
        },
        "bool_display": {"BacktestChain": "BacktestChain", "Funded": "Funded"},
        "params_required": [
            "BacktestChain", "Funded", "ProfitTarget", "MaxMicros",
            "CostPerMicro", "TradeLogPath", "CashOnlyEntryPerMicro",
        ],
        "log_trades": True,
        "capture_output": True,
    }
    specs = [("BarDump", bd_spec, ("ok", "no_trades")), ("FastEval50K", fe_spec, ("ok",))]

print("Archiving stale MNQ BarDump CSVs before fresh BarDump...", flush=True)
stale_dir = r"C:\ats\bardump\archive_stale"
os.makedirs(stale_dir, exist_ok=True)
for old_csv in glob.glob(r"C:\ats\bardump\MNQ_Minute1_*.csv"):
    shutil.move(old_csv, os.path.join(stale_dir, f"{os.path.basename(old_csv)}.{os.path.getmtime(old_csv):.0f}"))

for label, spec, ok_statuses in specs:
    print(f"Starting {label} run: {spec['run_id']}", flush=True)
    runner.do_run(spec, w, pid)
    meta = json.load(open(os.path.join(runner.RES, spec["run_id"], "meta.json"), encoding="utf-8"))
    print(f"{label} status={meta.get('status')} trades={meta.get('summary_total_trades')} error={meta.get('error')}", flush=True)
    if meta.get("status") not in ok_statuses:
        sys.exit(4)
PY

if (( REUSE_EXPORT == 0 )); then
echo "=== [Gate B ($MODE)] Step 2: Run fresh BarDump + Strategy Analyzer on a7-max ==="
AN_OUT=$("$A7/job.sh" "$OUT/run_analyzer.py" 1800)
echo "$AN_OUT"
echo "$AN_OUT" | grep -q '\[exit 0\]' || { echo "Analyzer run FAILED!" >&2; exit 1; }

echo "=== [Gate B ($MODE)] Step 3: Pull Analyzer receipts and matched BarDump CSV from a7-max ==="
if [[ "$MODE" == "v48-v9" ]]; then
    "$A7/get.sh" "C:/ats/bardump/MNQ_Minute1_20190505.csv" "$OUT/bardump_v48v9_mnq_1226.csv"
    "$A7/get.sh" "C:/ats/results/${FE_RUN_ID}/meta.json" "$OUT/fe_v48_meta.json"
    "$A7/get.sh" "C:/ats/results/${FE_RUN_ID}/output.txt" "$OUT/fe_v48_output.txt"
    "$A7/get.sh" "C:/ats/results/${FE_RUN_ID}_chain.csv" "$OUT/fe_v48_chain.csv"
    "$A7/get.sh" "C:/ats/results/${FF_RUN_ID}/meta.json" "$OUT/ff_v9_meta.json"
    "$A7/get.sh" "C:/ats/results/${FF_RUN_ID}/output.txt" "$OUT/ff_v9_output.txt"
    "$A7/get.sh" "C:/ats/results/${FF_RUN_ID}_chain.csv" "$OUT/ff_v9_chain.csv"
    "$A7/get.sh" "C:/ats/results/${FF_RUN_ID}_chain_payouts.csv" "$OUT/ff_v9_payouts.csv"
else
    "$A7/get.sh" "C:/ats/bardump/MNQ_Minute1_20190505.csv" "$OUT/bardump_mnq_1226.csv"
    "$A7/get.sh" "C:/ats/results/${FE_RUN_ID}/meta.json" "$OUT/fe_meta.json"
    "$A7/get.sh" "C:/ats/results/${FE_RUN_ID}/output.txt" "$OUT/fe_output.txt"
    "$A7/get.sh" "C:/ats/results/${FE_RUN_ID}_chain.csv" "$OUT/fe_chain.csv"
fi
else
echo "=== [Gate B ($MODE)] Steps 2-3: Reusing fresh local exports in $OUT ==="
fi

# 5. Post-flight safety audit + verify NinjaTrader.Custom.dll SHA-256 unchanged during Gate B
echo "=== [Gate B ($MODE)] Step 4: Post-flight safety & DLL invariance check ==="
POST_SAFETY=$("$A7/job.sh" "$OUT/preflight_ui.py" 60)
echo "$POST_SAFETY"
echo "$POST_SAFETY" | grep -q '\[exit 0\]' || { echo "Post-flight safety check FAILED!" >&2; exit 1; }
POST_HASHES=$("$A7/run.sh" "$OUT/dll_hash.ps1" 2>&1 | grep -v 'CLIXML\|<Objs' || true)
DLL_AFTER=$(echo "$POST_HASHES" | awk -F= '/^DLL_SHA256=/{print $2}' | tr -d '\r')
[[ "$DLL_BEFORE" == "$DLL_AFTER" ]] || { echo "CRITICAL: NinjaTrader.Custom.dll changed during Gate B!" >&2; exit 1; }
echo "DLL SHA-256 unchanged: $DLL_AFTER"

# 6. Run Linux Driver(s) on the EXACT matched BarDump CSV inside kernel sandbox & verify 0 diffs!
echo "=== [Gate B ($MODE)] Step 5: Verify matched BarDump parity inside sandbox.sh ==="
(cd "$VENDOR" && sha256sum -c --quiet MANIFEST.sha256) || { echo "vendor/ MANIFEST check failed" >&2; exit 1; }
"$WS/scripts/sandbox.sh" --mode=build -- env PYTHONPATH="$WS/src" \
    GATEB_WS="$WS" GATEB_STATE="$STATE" GATEB_VENDOR="$VENDOR" GATEB_REPORTS="$REPORTS_DIR" \
    GATEB_MODE="$MODE" GATEB_DLL_SHA="$DLL_AFTER" GATEB_FE_SHA="$FE_HASH" GATEB_FF_SHA="$FF_HASH" \
    GATEB_REUSED="$REUSE_EXPORT" python3 -B - << 'PY'
import json, os, subprocess
from pathlib import Path
from harness.data import load_bardump_csv, write_bars_bin
from harness.gate_b_verify import (
    compare_payout_csvs, compare_trade_csvs, verify_bar_trade_linkage, verify_meta, verify_output,
    write_gate_b_manifest,
)

ws = Path(os.environ["GATEB_WS"])
state = Path(os.environ["GATEB_STATE"])
vendor = Path(os.environ["GATEB_VENDOR"])
reports = Path(os.environ["GATEB_REPORTS"])
mode = os.environ["GATEB_MODE"]
out = state / ".build" / "gate_b"
csharp_dir = state / ".build" / "csharp"
dotnet = Path(os.environ.get("DOTNET_ROOT", Path.home() / ".dotnet-sdk")) / "dotnet"

if mode == "v48-v9":
    bars_csv = out / "bardump_v48v9_mnq_1226.csv"
    bars_bin = out / "bars_a7_bardump_v48v9.bin"
    drv_v48_csv = out / "driver_v48_bardump.csv"
    drv_v9_csv = out / "driver_v9_bardump.csv"
    drv_v9_pay = out / "driver_v9_bardump_payouts.csv"

    grid = load_bardump_csv(bars_csv)
    n_bars = write_bars_bin(grid, bars_bin, max_date="2026-12-08")
    print(f"BarDump bars.bin: {n_bars:,} bars across {len(grid.dates)} days ({grid.dates[0]}..{grid.dates[-1]})")

    r48 = subprocess.run(
        [str(dotnet), str(csharp_dir / "Driver_V48.dll"), str(bars_bin), str(drv_v48_csv),
         "--end", "2026-12-08", "--profit-target", "3025", "--abandon", "300", "--enable-night", "0",
         "--cost", "2", "--max-micros", "40"],
        capture_output=True, text=True, check=True,
    )
    print("Driver_V48:", r48.stdout.strip())
    # NinjaTrader 8 Strategy Analyzer (to=12/08/2026) omits only the final 16:00:00 bar (last bar 15:59:00, m=1379),
    # so allow exact settlement-withheld parity strictly when last_bar_m == 1379 on a 1380-minute session.
    end_idx = grid.dates.index("2026-12-08")
    last_bar_m = int(max(idx for idx, val in enumerate(grid.C[end_idx]) if val == val))
    nt8_trunc_final = (last_bar_m == 1379 and int(grid.session_end[end_idx]) == 1380)
    v9_cmd = [
        str(dotnet), str(csharp_dir / "Driver_V9.dll"), str(bars_bin), str(drv_v9_csv),
        "--end", "2026-12-08", "--exceptions", "2020-09-10,2020-09-11,2020-10-23,2025-08-29",
        "--cost", "2", "--max-micros", "40",
    ]
    if nt8_trunc_final:
        v9_cmd.append("--expect-fail")
    r9 = subprocess.run(v9_cmd, capture_output=True, text=True, check=True)
    print("Driver_V9:", r9.stdout.strip())
    drv_range_lines = [ln.strip() for ln in r9.stdout.splitlines() if ln.strip().startswith("FastFunded50K: funded range ")]
    expected_v9_range = drv_range_lines[0] if (nt8_trunc_final and len(drv_range_lines) == 1) else None

    fe_run_id = json.loads((out / "fe_v48_meta.json").read_text(encoding="utf-8")).get("run_id", "unknown")
    ff_run_id = json.loads((out / "ff_v9_meta.json").read_text(encoding="utf-8")).get("run_id", "unknown")

    checks = {
        "v48_meta": verify_meta(
            out / "fe_v48_meta.json",
            expected_strategy="FastEval50K",
            expected_instrument="MNQ 12-26",
            expected_from="2019-05-05",
            expected_to="2026-12-08",
            expected_params={
                "BacktestChain": True, "Funded": False, "EnableNight": False,
                "ProfitTarget": 3025, "AbandonBelowRoom": 300, "MaxMicros": 40, "CostPerMicro": 2,
            },
        ),
        "v48_output": verify_output(out / "fe_v48_output.txt", expected_build_prefix="FastEval50K v48"),
        "v48_bar_linkage": verify_bar_trade_linkage(bars_csv, out / "fe_v48_chain.csv"),
        "v48_trade_parity": compare_trade_csvs(out / "fe_v48_chain.csv", drv_v48_csv, is_funded=False),
        "v9_meta": verify_meta(
            out / "ff_v9_meta.json",
            expected_strategy="FastFunded50K",
            expected_instrument="MNQ 12-26",
            expected_from="2019-05-05",
            expected_to="2026-12-08",
            expected_params={
                "BacktestChain": True, "FundedEndDate": "2026-12-08",
                "FundedDataExceptions": "2020-09-10,2020-09-11,2020-10-23,2025-08-29",
                "MaxMicros": 40, "CostPerMicro": 2,
            },
        ),
        "v9_output": verify_output(
            out / "ff_v9_output.txt",
            expected_build_prefix="FastFunded50K v9",
            require_funded_complete_date="2026-12-08",
            expected_exceptions=True,
            expected_range_line=expected_v9_range,
        ),
        "v9_bar_linkage": verify_bar_trade_linkage(bars_csv, out / "ff_v9_chain.csv"),
        "v9_trade_parity": compare_trade_csvs(out / "ff_v9_chain.csv", drv_v9_csv, is_funded=True),
        "v9_payout_parity": compare_payout_csvs(out / "ff_v9_payouts.csv", drv_v9_pay, compare_markers=True),
        "a7_box_provenance": {
            "status": "PASS",
            "passed": True,
            "a7_dll_sha256_unchanged": os.environ["GATEB_DLL_SHA"],
            "a7_installed_fasteval_sha256": os.environ["GATEB_FE_SHA"],
            "a7_installed_fastfunded_sha256": os.environ["GATEB_FF_SHA"],
            "v48_export_run_id": fe_run_id,
            "v9_export_run_id": ff_run_id,
            "reused_export": os.environ["GATEB_REUSED"] == "1",
            "dll_mutated_during_gate_b": False,
            "nt8_final_bar_last_minute": last_bar_m,
            "nt8_final_bar_truncated_parity": nt8_trunc_final,
        },
    }
    all_ok = True
    for lbl, chk in checks.items():
        print(f"GateB[{lbl}]: passed={chk.get('passed')} status={chk.get('status')}")
        if not chk.get("passed"):
            print(json.dumps(chk, indent=2))
            all_ok = False
    if not all_ok:
        raise SystemExit(1)

    write_gate_b_manifest(
        reports / "gate_b_manifest.json",
        artifacts_dict={
            "bardump_mnq_1226_csv": bars_csv,
            "nt8_v48_meta_json": out / "fe_v48_meta.json",
            "nt8_v48_trades_csv": out / "fe_v48_chain.csv",
            "linux_driver_v48_trades_csv": drv_v48_csv,
            "nt8_v9_meta_json": out / "ff_v9_meta.json",
            "nt8_v9_trades_csv": out / "ff_v9_chain.csv",
            "nt8_v9_payouts_csv": out / "ff_v9_payouts.csv",
            "linux_driver_v9_trades_csv": drv_v9_csv,
            "linux_driver_v9_payouts_csv": drv_v9_pay,
            "vendor_v48_cs": vendor / "FastEval50K_v48.cs",
            "vendor_v9_cs": vendor / "FastFunded50K_v9.cs",
        },
        status="PASS",
        checks=checks,
    )
    print("Gate B (v48 + v9) PASS manifest written cleanly!")
else:
    bars_csv = out / "bardump_mnq_1226.csv"
    bars_bin = out / "bars_a7_bardump.bin"
    drv_csv = out / "driver_v45_bardump.csv"
    export_run_id = json.loads((out / "fe_meta.json").read_text(encoding="utf-8")).get("run_id", "unknown")

    grid = load_bardump_csv(bars_csv)
    n_bars = write_bars_bin(grid, bars_bin, max_date="2026-12-08")
    print(f"BarDump bars.bin: {n_bars:,} bars across {len(grid.dates)} days ({grid.dates[0]}..{grid.dates[-1]})")

    res = subprocess.run(
        [str(dotnet), str(csharp_dir / "Driver_V45.dll"), str(bars_bin), str(drv_csv),
         "--end", "2026-12-08", "--profit-target", "3000", "--abandon", "1000", "--cost", "2", "--max-micros", "40"],
        capture_output=True, text=True, check=True,
    )
    print("Driver_V45:", res.stdout.strip())

    meta_check = verify_meta(
        out / "fe_meta.json",
        expected_strategy="FastEval50K",
        expected_instrument="MNQ 12-26",
        expected_from="2019-05-05",
        expected_to="2026-12-08",
        expected_params={"BacktestChain": True, "Funded": False, "ProfitTarget": 3000, "MaxMicros": 40, "CostPerMicro": 2},
    )
    out_check = verify_output(out / "fe_output.txt", expected_build_prefix="FastEval50K v45")
    link_check = verify_bar_trade_linkage(bars_csv, out / "fe_chain.csv")
    cmp_check = compare_trade_csvs(out / "fe_chain.csv", drv_csv, is_funded=False)

    for lbl, chk in [("meta", meta_check), ("output", out_check), ("bar_linkage", link_check), ("trade_parity", cmp_check)]:
        print(f"GateB[{lbl}]: passed={chk.get('passed')} status={chk.get('status')}")
        if not chk.get("passed"):
            print(json.dumps(chk, indent=2))
            raise SystemExit(1)

    write_gate_b_manifest(
        reports / "gate_b_manifest.json",
        artifacts_dict={
            "bardump_mnq_1226_csv": bars_csv,
            "nt8_analyzer_meta_json": out / "fe_meta.json",
            "nt8_analyzer_trades_csv": out / "fe_chain.csv",
            "linux_driver_v45_trades_csv": drv_csv,
            "vendor_v45_ref_cs": vendor / "FastEval50K_v45_a7ref.cs",
            "vendor_v48_cs": vendor / "FastEval50K_v48.cs",
            "vendor_v9_cs": vendor / "FastFunded50K_v9.cs",
        },
        status="BLOCKED_AWAITING_NT8_EXPORT",
        checks={
            "nt8_engine_v45_bardump_meta": meta_check,
            "nt8_engine_v45_bardump_output": out_check,
            "nt8_engine_v45_bardump_linkage": link_check,
            "nt8_engine_v45_bardump_trade_parity": cmp_check,
            "v48_v9_installed_analyzer_export": {
                "status": "BLOCKED_AWAITING_NT8_EXPORT",
                "passed": False,
                "reason": "a7-max NinjaTrader.Custom.dll runs monitored paper/forward strategies with FastEval50K v45 installed and FastFunded50K absent; v48/v9 DLL installation is an explicit operator task.",
                "a7_dll_sha256_unchanged": os.environ["GATEB_DLL_SHA"],
                "a7_installed_fasteval_sha256": os.environ["GATEB_FE_SHA"],
                "a7_installed_fastfunded_sha256": os.environ["GATEB_FF_SHA"],
                "export_run_id": export_run_id,
                "reused_export": os.environ["GATEB_REUSED"] == "1",
                "dll_mutated": False,
            },
        },
    )
    print("Gate B manifest written cleanly!")
PY
