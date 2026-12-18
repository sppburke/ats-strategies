"""Read-only adapters to the adjacent kits. Never import the desktop jobs."""
import ast
from contextlib import redirect_stdout, redirect_stderr
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from io import StringIO
import json
from pathlib import Path
import re
import runpy
import sys
from types import SimpleNamespace
from zoneinfo import ZoneInfo

BOT = Path(__file__).resolve().parents[2]
ORD = BOT / "ord_fe"
sys.dont_write_bytecode = True
sys.path[:0] = [str(BOT / d) for d in ("cal_fe", "drills", "rehearsal_fe", "ord_fe", "")]
import cal_eval as cal
import drill_eval as drill
import baseline
import evidence
import observations
import log_grammar as grammar
import slots
import sunday

CT = ZoneInfo("America/Chicago")
HEX = r"[a-f0-9]{64}"
GUID = r"[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}"
PINS = {
    "v43": "f46772fdca325e93d6ee8f8d72426de4a0f1bffe366b3060cf0edd76379ea37b",
    "v44": "5457cd1bab60d972ea15a314412b52871a8a81d1b49d9e95543cc05e005f64f4",
    # Session replaces this only after R161 confirms the calibration and record contract.
    "v45": "PENDING_R161_APPROVED_SHA256",
}


def need(ok):
    if not ok:
        raise ValueError("inconsistent evidence")


def number(value):
    v = Decimal(str(value))
    need(v.is_finite())
    return v


def represented(value, expected):
    """Round-trip doubles in durable record fields only. Never round a ledger delta."""
    need(abs(number(value) - number(expected)) < Decimal("1e-9"))


def unique(pairs):
    result = {}
    for k, v in pairs:
        need(k not in result)
        result[k] = v
    return result


def read(path):
    need(path.is_file() and not path.is_symlink())
    return path.read_text(encoding="utf-8-sig")


def absent(path):
    need(not path.exists() and not path.is_symlink())


def local(value):
    """Convert a UTC receipt timestamp to the naive CT used in the kits."""
    need(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,7})?(?:Z|\+00:00)", value))
    return drill.utc(value).astimezone(CT).replace(tzinfo=None)


def data(path):
    def invalid(_):
        raise ValueError()
    return json.loads(read(path), object_pairs_hook=unique, parse_constant=invalid)


def fields(path):
    return unique(line.split("=", 1) for line in read(path).splitlines()
                  if line and not line.startswith("#") and "=" in line)


def one(items):
    item, = items
    return item


def only(folder, pattern):
    return one(folder.glob(pattern))


def receipt(path, expected):
    lines = read(path).rstrip().splitlines()
    need([s for s in lines if s.startswith("RESULT:")] == ["RESULT: " + expected])
    need(not any(s.lstrip().startswith(("FAIL", "STOP", "[job.sh] still running", "Traceback ")) for s in lines))
    exits = [s for s in lines if "[exit " in s]
    need(not exits or exits == lines[-1:] == ["[exit 0]"])
    return lines


def stage(path, name, rid):
    lines = read(path).splitlines()
    need([s for s in lines if s.startswith("VERDICT")] == lines[-1:] == [f"VERDICT {name}: PASS | run {rid}"])
    need(all(s.startswith(("PASS ", "accepted audit (the next stop's --min-audit): ",
                           "A10 release argument (log lines:digest): ")) for s in lines[:-1]))


def diagnostic(path, rid, deferred):
    """Replay P3 from the retained read. The kit prints its verdict to stdout only."""
    script = BOT / "cal_fe/diag_conn.py"
    argv, search = sys.argv, sys.path[:]
    out, err = StringIO(), StringIO()
    try:
        sys.argv = [str(script), str(path), rid]
        with redirect_stdout(out), redirect_stderr(err):
            try:
                runpy.run_path(str(script))
            except SystemExit as exc:
                need(exc.code == 0)
            else:
                raise ValueError()
    finally:
        sys.argv, sys.path[:] = argv, search
    lines = out.getvalue().splitlines()
    expected = "CONNECTING AT START: " + ("yes" if deferred else "no")
    need(not err.getvalue() and [s for s in lines if s.startswith("CONNECTING AT START")] == lines[-1:] == [expected])
    need(one(s for s in lines if s.startswith("run ")).startswith(f"run {rid[:8]}: "))


def offline_stage(script, path, name, day, *args):
    """The two flat/CAL CLI parsers read one file, print details and exit. Discard both streams."""
    need(script in (BOT / "rehearsal_fe/state_eval.py", BOT / "cal_fe/tools/state_eval.py"))
    argv, search = sys.argv, sys.path[:]
    try:
        sys.argv = [str(script), name, str(path), "--day", day, *args]
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                runpy.run_path(str(script))
            except SystemExit as e:
                need(e.code == 0 and not err.getvalue())
                rid = state(path)[0]["hb2.run"]
                verdict = f"VERDICT {name}: PASS | run {rid}"
                lines = out.getvalue().splitlines()
                need([s for s in lines if s.startswith("VERDICT")] == lines[-1:] == [verdict])
                return
        raise ValueError()
    finally:
        sys.argv, sys.path[:] = argv, search


def ticks(value):
    absolute = datetime.min.replace(tzinfo=timezone.utc) + timedelta(microseconds=int(value) // 10)
    return absolute.astimezone(CT).replace(tzinfo=None)


def constants():
    # demo_reconcile2 has module-level DB/UI access. Read only these literal assignments.
    names = {"BASE_CASH", "BASE_INSTRUMENT", "BASE_EXEC", "BASE_ORDERS", "TERMINAL", "DBSTATE",
             "BASE_EXEC_TERMS", "BASE_ORDER_TERMS", "BASE_EXEC_EXTRA", "BASE_ORDER_EXTRA"}
    tree = ast.parse(read(ORD / "demo_reconcile2.py"))
    return {n.targets[0].id: ast.literal_eval(n.value) for n in tree.body
            if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
            and n.targets[0].id in names}


BASE = constants()


def drill_faults():
    # drill_state_eval is a CLI. Read its regex literals without entering the CLI.
    tree = ast.parse(read(BOT / "drills/drill_state_eval.py"))
    node = one(n for n in tree.body if isinstance(n, ast.Assign) and
               getattr(n.targets[0], "id", None) == "D1_ALLOWED_FAULTS")
    return tuple(re.compile(ast.literal_eval(call.args[0])) for call in node.value.elts)


def evaluator(config, day, calendar):
    """Recreate the ordinary kit's evaluator namespace without the desktop wrapper."""
    settings = dict(config, first=day, pin={}, slot="start", calendar=calendar)
    init = dict(BASE, SETTINGS=settings, DAY=day, MODE="ORD", SIGF=grammar.SIGF,
                datetime=datetime, timedelta=timedelta, re=re, session=slots.session,
                after_guard=slots.after_guard, trading_day=slots.trading_day, MINUTE=slots.MINUTE)
    api = runpy.run_path(str(ORD / "state_eval.py"), init_globals=init)
    # The original converts UTC ticks in the desktop's local zone. Reviewers can be anywhere.
    api["check_trade"].__globals__["local_ticks"] = ticks
    api["EVIDENCE"]["slots"] = {k: dict.fromkeys(("entries", "micros", "pairs", "exits"), 0)
                                for k in slots.SLOTS}
    return SimpleNamespace(**api)


def state(path, parser=drill):
    lines = read(path).splitlines()
    kv, _ = parser.parse_sr(path)
    need(kv and kv["hb1.run"] == kv["hb2.run"] and re.fullmatch(grammar.RUNID, kv["hb2.run"]))
    logs = [s[5:] for s in lines if s.startswith("log: ")]
    need(logs and kv["log.since"] == "" and kv["log.terminated"] == "True")
    need(kv["log.sent"] == kv["log.count"] == str(len(logs)) and re.fullmatch(HEX, kv["log.sha256"]))
    need(not any(grammar.malformed(s) for s in logs))
    for key, pred in (("startup", grammar.g_su), ("drill", grammar.g_dr), ("manualOn", grammar.g_mn)):
        count = sum(bool(pred(s)) and (key != "manualOn" or pred(s)[1] == "ON") for s in logs)
        need(kv["id." + key] == f"{count}/{count}")
    need(kv["records"] == kv["recmeta.accountLines"] == "1" and kv["recmeta.lines"] == "17"
         and kv["recmeta.accountMatchesStem"] == "True" and kv["rec.format"] == "9"
         and kv["rec.mode"] == "evaluation" and kv["rec.FundedVersion"] == "10")
    return kv, logs


def banner(build, mvid):
    need(build in PINS and re.fullmatch(GUID, mvid))
    return f"FastEval50K {build}, module {mvid}, Calculate=OnBarClose"


def segment(logs, rid, expected, stopped):
    """Only the specified run. Do not count legitimate preambles of previous instances."""
    start = one(i for i, s in enumerate(logs) if grammar.g_su(s) and grammar.g_su(s)[2] == rid)
    stop = [i for i, s in enumerate(logs) if grammar.g_st(s) and grammar.g_st(s)[5] == rid]
    end = one(stop) + 1 if stopped else len(logs)
    need(stopped or not stop)
    lo = max((i + 1 for i, s in enumerate(logs[:start]) if grammar.g_st(s)), default=0)
    pre, rows = logs[lo:start], logs[start:end]
    need(pre and rows and pre[-1][24:] == expected)
    need([s[24:] for s in pre + rows if grammar.low(s).startswith("fasteval50kv")] == [expected])
    need(not any(grammar.g_su(s) for s in pre + rows[1:]))
    need([grammar.g_ws(s)[1] for s in rows if grammar.g_ws(s)] == [rid])
    need(not any(grammar.g_st(s) for s in rows[:-1]))
    return pre, rows


def startup(rows, build, scheduled):
    need(build in PINS and grammar.g_su(rows[0]).groups()[2:5] == ("True", "True", "True"))
    need(rows[0].endswith("recovery required=False "))
    need(not grammar.conn_problems(rows, scheduled=scheduled))
    need(not any(grammar.low(s).startswith(("hold:", "additionalsafetyfault:")) for s in rows))
    deferred = any(grammar.CC_RE.fullmatch(s) for s in rows)
    need(not (scheduled and build not in ("v44", "v45") and deferred))
    return deferred


def archive(snapshot, api):
    """Restore the kit's DB row types from the drill's masked term maps."""
    orders = {key: api.Order(key, *row) for key, row in snapshot["order_terms"].items()}
    fills = [api.Fill(*row[:9], key, *row[9:]) for key, row in snapshot["exec_terms"].items()]
    need(sorted(orders) == snapshot["order_ids"] and sorted(x.id for x in fills) == snapshot["exec_ids"])
    need(BASE["BASE_EXEC"] <= set(snapshot["exec_ids"]) and BASE["BASE_ORDERS"] <= set(orders))
    for x in fills:
        need(x.order in orders and x.id.startswith(x.order + "_") and x.instrument == BASE["BASE_INSTRUMENT"])
        need(x.qty > 0 and x.price > 0 and x.commission >= 0 and x.fee >= 0)
    for o in orders.values():
        need(o.instrument == BASE["BASE_INSTRUMENT"] and o.status in BASE["DBSTATE"])
        need(sum(x.qty for x in fills if x.order == o.id) == o.filled)
    return orders, fills
