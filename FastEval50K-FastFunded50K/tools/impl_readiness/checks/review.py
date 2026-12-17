"""One offline evidence pass. See RUN.md. Output vocabulary is independent of input text."""
import argparse
from collections import Counter
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import os
from pathlib import Path
import re
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

OK, NO, BAD, MAN = "RESOLVED", "NOT EXERCISED", "ATTENTION", "MANUAL"
ITEMS = """
I F C O ONE OPEN MID PAIR CANCEL TIME LOT PART RESID D1 D2 HAND
L01 L02 L03 L04 L05 L06 L07 L08 L09 L10 L11 L12
G1 G2 G3 G4 G5 H1 H2 H3 H4 H5 H6 H7 R1 R2 R3 R4 R5 B1b B1d B2 B4 B7
""".split()
HUMAN = set("L01 L02 L03 L05 L06 L07 L08 L11 L12 G1 G2 G4 G5 H1 H2 H3 H4 R1 R4 R5 B1b B1d B2 B4".split())
# Only observations structurally unavailable at one micro can be carried to a larger size.
LATER = set("LOT PART RESID R3 L09 L10 H5 H6 H7".split())


def verdicts(seen, failed):
    result = {}
    for key in ITEMS:
        if key in failed:
            result[key] = BAD
        elif key in HUMAN:
            result[key] = MAN
        elif key in seen:
            result[key] = OK
        else:
            result[key] = NO
    return result


def coverage(flags):
    required = dict(ONE={"one"}, OPEN={"single-open"}, MID={"single-midday"},
                    PAIR={"single-working", "single-sibling"}, CANCEL={"entry-cancel"},
                    TIME={"single-timed"}, LOT={"prices", "pairs"}, PART={"partial-cancel"},
                    RESID={"residual"}, L04={"exact-debit"})
    seen = {k for k, v in required.items() if flags >= v}
    if seen >= {"ONE", "PAIR", "CANCEL", "TIME"}:
        seen.add("R2")
    if seen >= {"LOT", "PART", "RESID"}:
        seen.add("R3")
    return seen


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError()


def arguments(argv):
    p = Parser(add_help=False, allow_abbrev=False)
    for key in ("install", "flat", "cal", "cal-install", "cal-flat"):
        p.add_argument("--" + key, type=Path)
    p.add_argument("--ordinary", nargs=2, action="append", default=[])
    p.add_argument("--drill", type=Path, action="append", default=[])
    return p.parse_args(argv)


def collect(args, inspect=None):
    from kits import need, number
    from ordinary import ordinary
    from receipts import calibration, installed, rehearsal
    from recovery import before, recovery

    failed, seen, flags = set(), set(), set()
    # A rejected folder cannot be cleared by another passing attempt.
    def check(keys, fn, *params):
        try:
            return fn(*params)
        except (Exception, SystemExit) as exc:
            failed.update(keys.split())
            if inspect is not None:
                # Map only known internal stages to fixed public labels. Never render exceptions.
                labels = {"installed": "install", "rehearsal": "flat", "calibration": "calibration",
                          "calibration_amounts": "cash", "fee_match": "fees", "schedule": "calendar",
                          "report": "slot", "ordinary": "ordinary", "posting_check": "cash",
                          "check_trade": "trade", "demonstrations": "callbacks", "segment": "run",
                          "startup": "startup", "before": "PRE", "complete_history": "history",
                          "evaluate_drill": "drill", "fault_times": "timing", "working_pair": "bracket",
                          "restart": "restart", "post_trade": "POST", "stopped": "stop"}
                trace, hint = exc.__traceback__, "inputs"
                while trace:
                    hint = labels.get(trace.tb_frame.f_code.co_name, hint)
                    trace = trace.tb_next
                inspect.add(hint)
            return None

    def install_pair(i, f):
        if not i and not f:
            return None, None
        got = check("I G1 R1 G3 B7", installed, i)
        if not got:
            return None, None
        identity, tag = got
        if identity[0] != "v44":
            failed.update("I G1 R1 G3 B7".split())
            return None, None
        seen.add("I")
        rid = check("F G1 G3 R1 R4", rehearsal, f, tag, identity)
        if rid:
            seen.add("F")
        return identity, rid

    identity, prior = install_pair(args.install, args.flat)
    predecessor = prior
    if args.cal_install or args.cal_flat:
        cal_id, predecessor = install_pair(args.cal_install, args.cal_flat)
        if not cal_id or cal_id != identity:
            failed.update("I F C G1 R1 G3 B7".split())
    amounts = None
    if args.cal:
        amounts = check("C B4 L03 L04 G3", calibration, args.cal, args.cal_flat or args.flat, identity, predecessor)
        if amounts:
            seen.add("C")
    # Recover ordinary history from the earliest drill PRE, before fault injection.
    sources = []
    for root in args.drill:
        snap = check("D1 D2 L08 R4 G3", before, root)
        if snap:
            env, before_db, history = snap
            sources.append(((env["EVENING"], env["DRILL"]), root, env, before_db, history))
    sources.sort(key=lambda x: x[0])
    runs, terms = set(), set()
    for path, through in args.ordinary:
        result = check("O ONE OPEN MID PAIR CANCEL TIME LOT PART RESID L01 L02 L03 L04 L05 L07 "
                       "G3 R2 R3 H1 H2 B2 B7", ordinary, Path(path), through, identity,
                       sources[0][4] if sources else [], sources[0][3] if sources else {})
        if result:
            run, fees, observed = result
            if run in runs:
                failed.update(("O", "B7"))
            runs.add(run)
            terms.add(fees)
            flags.update(observed)
            seen.update(("O", "B7"))
    seen.update(coverage(flags))
    if args.ordinary and sources:
        from kits import evaluator, grammar
        def complete_history():
            # Every ordinary startup since calibration in this stored history needs a folder.
            api = evaluator(dict(START_BALANCE="50565.08", MAX_MICROS="1", VERIFIED="0",
                                 DEBIT="-1", COST="2"), "", {})
            logs = sources[0][4]
            expected = []
            for i, s in enumerate(logs):
                start = grammar.g_su(s)
                if start and i >= 3 and re.search(r"fees per micro=[0-9.]+$", logs[i-3]):
                    if i < 4 or not grammar.g_dr(logs[i-4]):
                        expected.append(api.digest(start[2]))
            need(len(expected) == len(runs) and set(expected) == runs)
            need(api.digest(sources[0][2]["PREV_RUN"]) in runs)
        check("O R2 R3 B7 G3", complete_history)
    previous = None
    for index, (when, root, env, pre, _) in enumerate(sources):
        kind = env["DRILL_KIND"]
        def evaluate_drill():
            if index == 0:
                need(env["PREV_ROUTE"] == "ordinary")
            else:
                # Only a completed recovery (including stopped and POST) can be the predecessor.
                need(previous is not None)
                earlier, prior_kind, rid, hist = previous
                need(earlier < when)
                if earlier[0] == when[0]:
                    need((prior_kind, kind) == ("D1", "D2"))
                need(env["PREV_RUN"] == rid and env["PREV_ROUTE"] == "post_drill")
                need(all(hist[k] == pre[k] for k in ("exec_terms", "order_terms", "manual_ids", "cash")))
            return recovery(root, identity)
        result = check(kind + " L08 L11 R4 H3 G3", evaluate_drill)
        if result:
            _, rid, hist, handed = result
            previous = (when, kind, rid, hist)
            seen.add(kind)
            if handed:
                seen.add("HAND")
        else:
            previous = None
            failed.add("HAND")

    def fee_match():
        need(len(terms) == 1)
        rt, debit, _ = next(iter(terms))
        if args.cal:
            need(amounts is not None and amounts == (rt, debit))
        for _, _, env, _, _ in sources:
            need((number(env["VERIFIED_RT"]), number(env["CASH_ONLY"])) == (rt, debit))
    if terms:
        check("C O L03 L04 L05 B4 R2", fee_match)
    if {"I", "F", "C", "O", "D1", "D2"} <= seen:
        seen.add("G3")
    # Blocking findings also reach their source rollups. No summary ever grants authority.
    for key, children in (
            ("H1", "L01 L02"), ("H2", "LOT PART RESID L07"), ("H3", "L05 L06 L08"),
            ("H4", "L03 L04"), ("R1", "I F G1"), ("R2", "O ONE PAIR CANCEL TIME"),
            ("R3", "LOT PART RESID"), ("R4", "D1 D2 HAND L06 L08"),
            ("B1b", "H1 H2 H3 H4 H5 H6 H7"), ("B2", "OPEN MID R2 R3 R4"),
            ("G2", "B1b B2 B4 B7 G3"), ("R5", "G1 G2 G3 G4 G5"), ("B1d", "R5 L11 L12")):
        if failed.intersection(children.split()):
            failed.add(key)
    return verdicts(seen, failed)


def main(argv):
    inspect = set()
    zone = os.environ.get("TZ")
    try:
        with redirect_stderr(StringIO()), redirect_stdout(StringIO()):
            # The ordinary parser interprets offsets as desktop local time.
            os.environ["TZ"] = "America/Chicago"
            time.tzset()
            result = collect(arguments(argv), inspect)
    except (Exception, SystemExit):
        inspect.add("invocation")
        result = verdicts(set(), set(ITEMS))
    finally:
        if zone is None:
            os.environ.pop("TZ", None)
        else:
            os.environ["TZ"] = zone
        if hasattr(time, "tzset"):
            time.tzset()
    for key in ITEMS:
        print(f"{key}  {result[key]}")
    counts = Counter(result.values())
    pending = sum(v != OK and not (k in LATER and v == NO) for k, v in result.items())
    print(f"SUMMARY  resolved={counts[OK]}  not-exercised={counts[NO]}  manual={counts[MAN]}  "
          f"attention={counts[BAD]}  pending-review={pending}  "
          f"inspect={','.join(sorted(inspect)) or '-'}  NO AUTHORIZATION")
    return 2 if counts[BAD] else 1 if any(v == NO and k not in LATER for k, v in result.items()) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
