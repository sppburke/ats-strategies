"""check_meta.py <meta.json> <queue.json> <not before 'YYYY-MM-DD HH:MM'> <output.txt> <build vNN> <module version id>:
R101 7.2 / R102-R105 7.4 - the Analyzer run's metadata must be fresh (parsed times), successful, on the queued strategy class,
instrument, dates, bar type and period, trading hours, fill resolution and base settings, with tick replay off, Last data, Backtest
type, every queued strategy setting applied and read back in the property grid, no strategy error in the NinjaTrader log, and the
run's own NinjaScript output must hold exactly one "FastFunded50K <build>, module <id>, Calculate=OnBarClose" (the loaded build)."""
import json, re, sys
from datetime import datetime, timedelta
meta = json.load(open(sys.argv[1])); q = json.load(open(sys.argv[2]))[0]; since = sys.argv[3]
out_path, build, mvid = sys.argv[4], sys.argv[5], sys.argv[6]
res = []
def ok(name, cond, detail=""): res.append((bool(cond), name, detail))
def same(a, b):
    if isinstance(a, bool) or isinstance(b, bool) or str(b) in ("True", "False"): return str(a) == str(b)
    try: return float(a) == float(b)
    except (TypeError, ValueError): return str(a) == str(b)
def parse(s, fmt):
    try: return datetime.strptime(str(s), fmt)
    except (TypeError, ValueError): return None
started = parse(meta.get("started"), "%Y-%m-%d %H:%M:%S"); finished = parse(meta.get("finished"), "%Y-%m-%d %H:%M:%S")
earliest = parse(since, "%Y-%m-%d %H:%M")
ok("run id", meta.get("run_id") == q["run_id"], meta.get("run_id"))
now = datetime.now()   # this machine runs on Central time, as the box clock the runner stamps (memory: times in CT)
ok("fresh (parsed: started >= %s, finished after started, neither in the future)" % since,
   started and earliest and finished and started >= earliest and finished >= started and finished <= now + timedelta(minutes=2),
   (meta.get("started"), meta.get("finished")))
ok("status ok, no error", meta.get("status") == "ok" and not meta.get("error"), (meta.get("status"), meta.get("error")))
ok("strategy class", meta.get("param_class") == [q["strategy_display"]], meta.get("param_class"))
ok("instrument applied", meta.get("instrument_applied") in ("MNQ DEC26", "MNQ 12-26") and q["instrument"] == "MNQ 12-26", meta.get("instrument_applied"))
ok("dates applied", meta.get("from_applied") == q["from"] and meta.get("to_applied") == q["to"], (meta.get("from_applied"), meta.get("to_applied")))
for key in ("bar_type", "bar_value", "trading_hours", "fill_resolution"):
    ok(key + " applied", same(meta.get(key + "_applied"), q[key]), (meta.get(key + "_applied"), q[key]))
base = meta.get("base_settings_applied") or {}
for key, value in q.get("base_settings", {}).items():
    ok("base %s=%s" % (key, value), key in base and same(base[key], value), base.get(key, "<absent>"))
ok("tick replay off", meta.get("tick_replay_applied") is False, meta.get("tick_replay_applied"))
sa = meta.get("settings_actual") or {}
if isinstance(sa, str):
    import ast
    try: sa = ast.literal_eval(sa)
    except Exception: sa = {}
ok("settings_actual recorded", isinstance(sa, dict) and len(sa) > 10, type(sa).__name__)
ok("data type Last", sa.get("BarsPeriodPropertyGridEditorPDEX_PDEX_MarketDataType") == "Last", sa.get("BarsPeriodPropertyGridEditorPDEX_PDEX_MarketDataType"))
ok("backtest type Backtest", sa.get("StrategyAnalyzerTabPropertiesPropertyGridEditorBacktestType") == "Backtest", sa.get("StrategyAnalyzerTabPropertiesPropertyGridEditorBacktestType"))
calc = {k: v for k, v in sa.items() if "Calculate" in k}
if calc: ok("calculate on bar close", all(str(v).replace(" ", "").lower() == "onbarclose" for v in calc.values()), calc)
# R105 7.3/7.4: the loaded build, its module id and Calculate come from the run's own State.DataLoaded message.
ok("--build vNN and module id given", re.fullmatch(r"v\d+", build) and re.fullmatch(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", mvid), (build, mvid))
ok("output captured without error", meta.get("output_lines") is not None and not any(isinstance(n, dict) and "output_capture_error" in n for n in meta.get("notes") or []),
   meta.get("output_lines"))
try: out = [l.strip() for l in open(out_path, encoding="utf-8", errors="replace").read().splitlines()]
except OSError: out = []
bl = [l for l in out if l.startswith("FastFunded50K v")]
ok("exactly one build line in the run's output: FastFunded50K %s, module %s, Calculate=OnBarClose" % (build, mvid[:8]),
   len(bl) == 1 and bl[0] == "FastFunded50K %s, module %s, Calculate=OnBarClose" % (build, mvid), [l[:90] for l in bl[:3]])
# R104 7.4: the contract and the dates the run actually used (property grid), not only the applied fields.
ok("actual MNQ contract", sa.get("textBox") in ("MNQ DEC26", "MNQ 12-26"), sa.get("textBox"))
for key, field in (("From", "from"), ("To", "to")):
    ok("actual " + key, sa.get("NinjaScriptBasePropertyGridEditorPDEX_" + key) == q[field], sa.get("NinjaScriptBasePropertyGridEditorPDEX_" + key))
# R103 7.4: the recorded property grid must agree with the queue and the applied values wherever it records them.
GRID = "FastFunded50KPropertyGridEditorPDEX_"
for k, v in q["params"].items():   # R105 7.4: every queued setting must be read back in the grid (v3's 16 settings were all recorded on 14 Dec)
    ok("property grid %s=%s" % (k, v), GRID + k in sa and same(sa[GRID + k], v), sa.get(GRID + k, "<absent>"))
def same_date(val, ymd):
    if val is None: return False
    s = str(val).strip()
    for fmt in ("%m/%d/%Y", "%Y-%m-%d", "%m/%d/%Y %I:%M:%S %p", "%m/%d/%Y %H:%M:%S", "%m/%d/%Y %I:%M %p", "%m/%d/%Y %H:%M"):
        d = parse(s, fmt)
        if d and d.strftime("%Y-%m-%d") == ymd and (d.hour, d.minute, d.second) == (0, 0, 0): return True
    return False
ok("property grid default ChainStart=2019-11-25", same_date(sa.get(GRID + "ChainStart"), "2019-11-25"), sa.get(GRID + "ChainStart", "<absent>"))
for k, v in (("MaxMicros", 40), ("CostPerMicro", 2), ("TrailingDrawdown", 2000), ("FloorLock", 100)):
    ok("property grid default %s=%s" % (k, v), GRID + k in sa and same(sa[GRID + k], v), sa.get(GRID + k, "<absent>"))
for key, want in (("BarsPeriodPropertyGridEditorPDEX_PDEX_Value", q["bar_value"]), ("PART_editor", q["bar_type"]),
                  ("StrategyBasePropertyGridEditorPDEX_OrderFillResolution", q["fill_resolution"]),
                  ("StrategyBasePropertyGridEditorPDEX_TradingHoursInstance", q["trading_hours"]),
                  ("StrategyBasePropertyGridEditorPDEX_IsTickReplay", False),
                  ("StrategyBasePropertyGridEditorPDEX_Slippage", q.get("base_settings", {}).get("Slippage", 0)),
                  ("StrategyBasePropertyGridEditorPDEX_IsFillLimitOnTouch", q.get("base_settings", {}).get("IsFillLimitOnTouch", False))):
    ok("property grid %s" % key.split("PDEX_")[-1], key in sa and same(sa[key], want), sa.get(key, "<absent>"))
ok("nothing missing or mismatched", meta.get("params_missing") == [] and meta.get("param_mismatch") == {} and meta.get("settings_off", {}) == {},
   (meta.get("params_missing"), meta.get("param_mismatch"), meta.get("settings_off")))
# R105 7.4: no strategy error in the NinjaTrader log during the run (counts only; log lines are never printed)
errs = meta.get("ntlog_errors") or []
rel = [l for l in errs if "FastFunded50K" in str(l) or "|3|" in str(l) or "Error on calling" in str(l)]
ok("no strategy or error-level line in the NinjaTrader log during the run", not rel, "%d relevant of %d recorded lines" % (len(rel), len(errs)))
applied = meta.get("params_applied") or {}
for k, v in q["params"].items():
    ok("applied %s=%s" % (k, v), k in applied and same(applied[k], v), applied.get(k, "<absent>"))
for good, name, detail in res: print(("PASS " if good else "FAIL ") + name + ("" if good else "  -> " + str(detail)[:160]))
bad = [n for g, n, _ in res if not g]
print("META:", "OK" if not bad else "NOT OK (%d)" % len(bad)); sys.exit(0 if not bad else 1)
