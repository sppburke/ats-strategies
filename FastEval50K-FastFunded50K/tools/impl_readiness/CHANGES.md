# FastEval50K dual-chain readiness

I179 section 2.6 and section 5 item 9 apply to the owner's simulated DEMO evidence. All changes are in `bot/impl_readiness/`. The reference kits, plan, masked inputs and `prev/` remain unchanged.

**Deployment boundary.** The session must replace the pending v45 SHA-256 after R161 confirms the unchanged calibration and record contract. The review uses I179's provisional 5 ms burst limit. Confirm that limit with the approved source. RUN.md specifies the expected step-12 files and the optional explicit `--swap` path to the successful receipt directory. The CLI requires v45 for current ordinary and drill qualification. Historical checks remain available independently.

**Verification.** The previous implementation failed all five new regression methods. The updated tree passed 117 readiness checks and 15 installer checks. The local masked R3 replay confirmed the measured settings. The supplied installer lacks the Analyzer CSVs for a full historical install replay. Exit 0 means no blocking automated finding for the scope. Only the owner can authorize trading.

## Per-file changes

- `checks/review.py` — Separate the two build identities, require archived v44 inputs and pass the archived R2 to calibration. Join only after the stopped swap. Route the current identity through ordinary and both drills. Evaluate a later size run only after successful D2 and a real one-micro fill.
- `checks/kits.py` — Leave a fail-closed v45 pin for the session after R161. Inherit C4, check a unique full banner, expose the fixed baseline terms and limit numeric tolerance to serialized balances.
- `checks/receipts.py` — Check the dated pins, seed, source, verified outputs and retained step 12. Dispatch the v45 flat set to recovered-state checks and keep archived rehearsal and calibration replay.
- `checks/transition.py` — Replay historical samples, database terms and raw R3 evidence separately. Match the step-12 stopped record, accepted log and heartbeat to the swap, verify both record hashes and the replacement, then check the Sunday handoff, release, clean restart and reconciliations.
- `checks/cash.py` — Reconstruct cash-only postings by credited fills, UTC sequence, elapsed burst time and exact amounts. Require the full entry debit before an exit, complete fee bursts and exact settlement. Replay the nine historical events against their ordered components.
- `checks/ordinary.py` — Bind the saved startup and clean R2 prefix to the current loaded identity, retained history and account terms. Independently validate the complete cash path alongside the adjacent trade checks. Use a separate stopped SR and final ORD archive for the post-drill run.
- `checks/recovery.py` — Validate Monday's v45 PRE profile without relabeling it for the older baseline parser. Preserve the loaded build and MVID for D1 and D2 and require uninterrupted predecessor logs.
- `checks/completion.py` — Check the later ordinary session's switch-off and matching account views. The multi-micro procedure has no removal step.
- `checks/samples.py` — Parameterize the install tag, build and loaded module. Resolve the default sample identity at call time for the installer suite.
- `checks/cases.py` — Add an optional synthetic stopped calibration with cash components, the sampled endpoints and three new orders. Retain the earlier four-order case.
- `checks/drill_samples.py` — Support the current identity and measured fee settings through both synthetic recoveries. Preserve prior fixtures and generate only switch-off receipts for the multi-micro row.
- `checks/dual_samples.py` — Build disposable v44 and v45 installation archives, five stopped runs, replacement proof, one-micro trade, Monday drills and optional later multi-fill evidence.
- `checks/test_review.py` — Add five regression methods with successful controls, cross-build substitutions, missing or changed proof, predecessor and cash mutations, later history and C4 cases.
- `checks/compare_previous.py` — Reproduce both original suites in a disposable copy of the supplied partial prev/bot tree. Run the current test driver and samples on the previous implementation without editing prev/.
- `RUN.md` — Document both archive arguments, the v45 pin gate, retained step 12, swap receipt selection, delayed-start evidence, Monday P7 scope, later full read and exit meanings.
- `READINESS.md` — Separate the historical fee measurement and v45 qualification, state the exact rollover and posting rules, and keep live emergency evidence and owner approval open.
- `TEST_RESULTS.txt` — Record direct baseline limitations, reproducible commands, previous failures, final totals and the read-only historical replay.

- `CHANGES.md` — Summarize this delivery and include unified diffs for all other changed files. The log omits its own recursive diff.

## Unified diffs

Paths are relative to the readiness tree. The before side is `prev/bot/impl_readiness/`.

### `checks/review.py`

````diff
--- a/checks/review.py
+++ b/checks/review.py
@@ -57,19 +57,21 @@
 
 def arguments(argv):
     p = Parser(add_help=False, allow_abbrev=False)
-    for key in ("install", "flat", "cal", "cal-install", "cal-flat", "b8"):
+    for key in ("install", "flat", "cal", "cal-install", "cal-flat", "b8", "swap"):
         p.add_argument("--" + key, type=Path)
     p.add_argument("--ordinary", nargs=2, action="append", default=[])
     p.add_argument("--drill", type=Path, action="append", default=[])
     return p.parse_args(argv)
 
 
-def collect(args, inspect=None):
-    from kits import data, need, number, only, read, sunday
-    from ordinary import ordinary
+def collect(args, inspect=None, *, qualification=False):
+    """Replay self-contained archives too. Current ordinary/drill qualification requires v45."""
+    from kits import data, need, number, only, state, sunday
+    from ordinary import ordinary, later_source
+    import transition
     from receipts import calibration, installed, rehearsal, signed_fees
     from recovery import before, recovery
-    from completion import admission
+    from completion import admission, attempt
 
     failed, seen, flags = set(), set(), set()
     # A rejected folder cannot be cleared by another passing attempt.
@@ -90,6 +92,8 @@
                           "signed_fees": "fees", "saved_start": "startup", "diagnostic": "P3",
                           "row_receipts": "rows", "admission": "admission", "watch": "watch",
                           "protected_wait": "bracket", "paired_reads": "watch", "control": "HOLD", "installation": "record",
+                          "historical": "calibration", "swap_proof": "swap", "retained": "retained",
+                          "recovered_flats": "flat", "bursts": "cash", "later_source": "history",
                           "restoration": "restore", "post_checks": "POST"}
                 trace, hint = exc.__traceback__, "inputs"
                 while trace:
@@ -98,33 +102,66 @@
                 inspect.add(hint)
             return None
 
-    def install_pair(i, f):
-        if not i and not f:
-            return None, None
-        got = check("I G1 R1 G3 B7", installed, i)
-        if not got:
-            return None, None
-        identity, tag = got
-        if identity[0] != "v44":
-            failed.update("I G1 R1 G3 B7".split())
-            return None, None
-        seen.add("I")
-        rid = check("F G1 G3 R1 R4", rehearsal, f, tag, identity)
-        if rid:
-            seen.add("F")
-        return identity, rid
-
-    identity, prior = install_pair(args.install, args.flat)
-    predecessor = prior
-    if args.cal_install or args.cal_flat:
-        cal_id, predecessor = install_pair(args.cal_install, args.cal_flat)
-        if not cal_id or cal_id != identity:
-            failed.update("I F C G1 R1 G3 B7".split())
-    amounts = None
-    if args.cal:
-        amounts = check("C B4 L03 L04 G3", calibration, args.cal, args.cal_flat or args.flat, identity, predecessor)
-        if amounts:
+    install_keys = "I G1 R1 G3 B7"
+    flat_keys = "F G1 G3 R1 R4"
+    cal_keys = "C B4 L03 L04 G3"
+    main = check(install_keys, installed, args.install) if args.install or args.flat else None
+    identity, tag = main or (None, None)
+    if identity and identity[0] not in ("v44", "v45"):
+        failed.update(install_keys.split())
+        identity = None
+
+    dual = bool(identity and identity[0] == "v45")
+    amounts = bridge = None
+    if dual:
+        def archived_install():
+            old, stamp = installed(args.cal_install)
+            need((old[0], stamp) == ("v44", "1217") and tag == "1218" and old[1] != identity[1])
+            return old
+
+        old = check(install_keys + " C", archived_install)
+        predecessor = check(flat_keys + " C", rehearsal, args.cal_flat, "1217", old) if old else None
+        if predecessor:
+            amounts = check(cal_keys, calibration, args.cal, args.cal_flat, old, predecessor)
+        archive = check(cal_keys, transition.historical, args.cal, args.cal_flat, old,
+                        predecessor, amounts) if amounts else None
+        if archive:
             seen.add("C")
+            swap = args.swap or (args.flat / "swap" if args.flat else None)
+            after = check("I F G1 G3 B4 R1", transition.swap_proof, swap, args.install, archive)
+            if after:
+                seen.add("I")
+                history = check(flat_keys, rehearsal, args.flat, tag, identity, archive[1], after)
+                if history:
+                    seen.add("F")
+                    bridge = (history, swap, archive)
+        if not bridge:
+            failed.update("F G1 G3 R1".split())
+            if not archive:
+                failed.add("C")
+    else:
+        # Self-contained historical replays retain their own same-build contract.
+        def install_pair(got, flat):
+            if not got or got[0][0] != "v44":
+                return None, None
+            loaded, stamp = got
+            seen.add("I")
+            rid = check(flat_keys, rehearsal, flat, stamp, loaded)
+            if rid:
+                seen.add("F")
+            return loaded, rid
+
+        old, predecessor = install_pair(main, args.flat)
+        if args.cal_install or args.cal_flat:
+            old, predecessor = install_pair(check(install_keys, installed, args.cal_install), args.cal_flat)
+            if not old or old != identity or not args.cal_flat:
+                failed.update("I F C G1 R1 G3 B7".split())
+        if args.swap or (qualification and (args.ordinary or args.drill)):
+            failed.update("I F C G1 R1 G3".split())
+        if args.cal:
+            amounts = check(cal_keys, calibration, args.cal, args.cal_flat or args.flat, old, predecessor)
+            if amounts:
+                seen.add("C")
     # Recover ordinary history from the earliest drill PRE, before fault injection.
     sources = []
     for root in args.drill:
@@ -134,10 +171,15 @@
             sources.append(((env["EVENING"], env["DRILL"]), root, env, before_db, history))
     sources.sort(key=lambda x: x[0])
     runs, terms = set(), set()
+    later = []
+    ordinary_keys = ("O ONE OPEN MID PAIR CANCEL TIME LOT PART RESID L01 L02 L03 L04 L05 L07 "
+                     "G3 R2 R3 H1 H2 B2 B7")
     for path, through in args.ordinary:
-        result = check("O ONE OPEN MID PAIR CANCEL TIME LOT PART RESID L01 L02 L03 L04 L05 L07 "
-                       "G3 R2 R3 H1 H2 B2 B7", ordinary, Path(path), through, identity,
-                       sources[0][4] if sources else [], sources[0][3] if sources else {})
+        if dual and through > sunday.DAY:
+            later.append((Path(path), through))
+            continue
+        result = check(ordinary_keys, ordinary, Path(path), through, identity,
+                       sources[0][4] if sources else [], sources[0][3] if sources else {}, bridge)
         if result:
             run, fees, observed = result
             if through == sunday.DAY and sources and sources[0][0][0] == sunday.DAY:
@@ -145,12 +187,18 @@
                     # Rollover resets dayPnl and can hide a substituted predecessor.
                     archive = Path(path) / (sunday.DAY + "_midday") / "history.before.json"
                     need(data(archive) == data(sources[0][1] / "history.before.json"))
+                    if dual:
+                        before_kv, _ = state(sources[0][1] / "prior.state")
+                        off = attempt(Path(path), "ord_one", "off")
+                        stopped, _ = state(Path(path) / (off + "_off_state.txt"))
+                        need(all(stopped[k] == v for k, v in before_kv.items() if k.startswith("log.")))
                 check("O D1 D2 HAND L08 G3", original_history)
             if through == sunday.DAY and args.cal:
                 def calibration_link():
                     plan = data(Path(path) / "expected_replacement.json")
                     need(plan["run"] == data(args.cal / "state.json")["run"])
-                    need(read(Path(path) / "cal_reconcile.txt") == read(only(args.cal, "*_reconcile_CAL_*.txt")))
+                    need((Path(path) / "cal_reconcile.txt").read_bytes() ==
+                         only(args.cal, "*_reconcile_CAL_*.txt").read_bytes())
                 check("C O B4 G3", calibration_link)
             if run in runs:
                 failed.update(("O", "B7"))
@@ -177,6 +225,10 @@
     for index, (when, root, env, pre, _) in enumerate(sources):
         kind = env["DRILL_KIND"]
         def evaluate_drill():
+            if dual:
+                need(bridge and runs and env["EVENING"] == sunday.DAY)
+                if index == 0:
+                    need(sunday.digest(env["PREV_RUN"]) in runs)
             if index == 0:
                 need(kind == "D1" and env["PREV_ROUTE"] == "ordinary")
             else:
@@ -202,6 +254,21 @@
         else:
             previous = None
             failed.add("HAND")
+
+    if later:
+        def post_drill():
+            need(previous and previous[1] == "D2" and "one" in flags and len(later) == 1)
+            folder, through = later[0]
+            logs, snap, prefix = later_source(folder, through, previous)
+            return ordinary(folder, through, identity, logs, snap, prefix)
+        result = check(ordinary_keys, post_drill)
+        if result:
+            run, fees, observed = result
+            if run in runs:
+                failed.update(("O", "B7"))
+            terms.add(fees)
+            flags.update(observed)
+            seen.update(coverage(flags))
 
     def fee_match():
         signed = signed_fees(args.b8)
@@ -242,7 +309,7 @@
             # The ordinary parser interprets offsets as desktop local time.
             os.environ["TZ"] = "America/Chicago"
             time.tzset()
-            result = collect(arguments(argv), inspect)
+            result = collect(arguments(argv), inspect, qualification=True)
     except (Exception, SystemExit):
         inspect.add("invocation")
         result = verdicts(set(), set(ITEMS))
````

### `checks/kits.py`

````diff
--- a/checks/kits.py
+++ b/checks/kits.py
@@ -31,6 +31,8 @@
 PINS = {
     "v43": "f46772fdca325e93d6ee8f8d72426de4a0f1bffe366b3060cf0edd76379ea37b",
     "v44": "5457cd1bab60d972ea15a314412b52871a8a81d1b49d9e95543cc05e005f64f4",
+    # Session replaces this only after R161 confirms the calibration and record contract.
+    "v45": "PENDING_R161_APPROVED_SHA256",
 }
 
 
@@ -43,6 +45,11 @@
     v = Decimal(str(value))
     need(v.is_finite())
     return v
+
+
+def represented(value, expected):
+    """Round-trip doubles in durable record fields only. Never round a ledger delta."""
+    need(abs(number(value) - number(expected)) < Decimal("1e-9"))
 
 
 def unique(pairs):
@@ -155,7 +162,8 @@
 
 def constants():
     # demo_reconcile2 has module-level DB/UI access. Read only these literal assignments.
-    names = {"BASE_CASH", "BASE_INSTRUMENT", "BASE_EXEC", "BASE_ORDERS", "TERMINAL", "DBSTATE"}
+    names = {"BASE_CASH", "BASE_INSTRUMENT", "BASE_EXEC", "BASE_ORDERS", "TERMINAL", "DBSTATE",
+             "BASE_EXEC_TERMS", "BASE_ORDER_TERMS", "BASE_EXEC_EXTRA", "BASE_ORDER_EXTRA"}
     tree = ast.parse(read(ORD / "demo_reconcile2.py"))
     return {n.targets[0].id: ast.literal_eval(n.value) for n in tree.body
             if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
@@ -218,7 +226,7 @@
     lo = max((i + 1 for i, s in enumerate(logs[:start]) if grammar.g_st(s)), default=0)
     pre, rows = logs[lo:start], logs[start:end]
     need(pre and rows and pre[-1][24:] == expected)
-    need([s[24:] for s in pre + rows if s[24:].startswith("FastEval50K v")] == [expected])
+    need([s[24:] for s in pre + rows if grammar.low(s).startswith("fasteval50kv")] == [expected])
     need(not any(grammar.g_su(s) for s in pre + rows[1:]))
     need([grammar.g_ws(s)[1] for s in rows if grammar.g_ws(s)] == [rid])
     need(not any(grammar.g_st(s) for s in rows[:-1]))
@@ -231,7 +239,7 @@
     need(not grammar.conn_problems(rows, scheduled=scheduled))
     need(not any(grammar.low(s).startswith(("hold:", "additionalsafetyfault:")) for s in rows))
     deferred = any(grammar.CC_RE.fullmatch(s) for s in rows)
-    need(not (scheduled and build != "v44" and deferred))
+    need(not (scheduled and build not in ("v44", "v45") and deferred))
     return deferred
 
 
````

### `checks/receipts.py`

````diff
--- a/checks/receipts.py
+++ b/checks/receipts.py
@@ -6,6 +6,7 @@
 from kits import (BASE, BOT, GUID, HEX, PINS, absent, banner, cal, data, fields, grammar, need,
                   number, offline_stage, one, only, read, receipt, segment, stage, startup, state)
 from cal_fe import evidence as session
+import transition
 
 CSV_HASH = "43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937"
 
@@ -13,9 +14,16 @@
 def installed(root):
     target = fields(root / "target.env")
     b, tag = target["BUILD"], target["TAG"]
+    need(b in PINS and re.fullmatch(HEX, PINS[b]))
+    if b in ("v44", "v45"):
+        need(target["CHECK"] == f"'FastEval50K {b}, module '")
+        need(tag == {"v44": "1217", "v45": "1218"}[b])
+    if b == "v45":
+        need(PINS[b] != PINS["v44"])
+        transition.retained(root)
     need(re.fullmatch(r"\d{4}", tag) and target["NEW"] == PINS[b] == fields(root / "pins.env")[b.upper()])
     source = root / f"FastEval50K_{b}_{tag}.cs"
-    need(hashlib.sha256(source.read_bytes()).hexdigest() == PINS[b])
+    need(not source.is_symlink() and hashlib.sha256(source.read_bytes()).hexdigest() == PINS[b])
     mvid = read(root / "10_loaded_mvid.txt").strip()
     expected = banner(b, mvid)
     need(re.fullmatch("dll module version id: " + GUID, read(root / "05_mvid.txt").strip()))
@@ -32,10 +40,13 @@
         prefix = "10_eval_" + run
         need(read(root / (prefix + "_output_verified.txt")).strip() == expected)
         meta = data(root / (prefix + "_meta.json"))
-        need(meta["run_id"].startswith("fasteval_eval_" + run + "_" + tag) and meta["strategy_display"] == "FastEval50K")
+        if run == "base":
+            need(meta["run_id"] == seed)
+        need(meta["run_id"].startswith("fasteval_eval_" + run + "_" + tag + "_") and meta["strategy_display"] == "FastEval50K")
         checks = read(root / (prefix + "_meta_check.txt")).splitlines()
         need(checks[-1] == "META: OK" and all(s.startswith("PASS ") for s in checks[:-1]))
-        need(f"PASS exactly one build line in the run's output: FastEval50K {b}, module {mvid[:8]}, Calculate=OnBarClose" in checks)
+        need(one(s for s in checks if "exactly one build line" in s) ==
+             f"PASS exactly one build line in the run's output: FastEval50K {b}, module {mvid[:8]}, Calculate=OnBarClose")
         errors = read(root / (prefix + "_ntlog_count.txt")).splitlines()
         need("relevant error lines: 0" in errors and "log acquired: True" in errors)
         lines = receipt(root / ("10_compare_" + run + ".txt"), "IDENTICAL")
@@ -48,9 +59,12 @@
     return (b, mvid), tag
 
 
-def rehearsal(root, tag, identity):
+def rehearsal(root, tag, identity, history=None, after=None):
     parser = BOT / "rehearsal_fe/state_eval.py"
     b, mvid = identity
+    if b == "v45":
+        need(tag == "1218" and history and after)
+        return transition.recovered_flats(root, identity, history, after)
     prev = []
     paths = {n: only(root, f"{tag}_sr_a{n}_*.txt") for n in (4, 7, 8, 11, 12)}
     for n, path in paths.items():
@@ -61,6 +75,8 @@
         _, rows = segment(logs, rid, banner(b, mvid), n in (8, 12))
         if n == 4:
             first, day = rid, kv["rec.lastEod"]
+            if b == "v44" and tag == "1217":
+                need(day == "2026-12-18")
         if n in (4, 11):
             startup(rows, b, False)
             args = [] if n == 4 else ["--prev-run", first, "--prev-route", "r1"]
````

### `checks/transition.py`

````diff
--- /dev/null
+++ b/checks/transition.py
@@ -0,0 +1,263 @@
+"""The only cross-build transfer. All inputs are masked local receipts."""
+from datetime import datetime, timedelta
+import ast
+import re
+
+from kits import (BASE, HEX, banner, cal, data, diagnostic, evaluator, grammar, local, need,
+                  number, one, only, read, receipt, represented, segment, startup, state, sunday, ticks)
+from cash import ENTRY, RT, SETTLED, START, bursts
+
+DATES = ("lastEod", "confirmedDate", "modelDate", "dayPnlDate")
+ACCOUNT = "view: DEMO orders 12, executions 7, cash 50542.70"
+SESSION = ("session 2026-12-21, confirmed cash 50542.70, model -22.38, floor -2000.00, "
+           "room 1977.62, daily 0.00, status trading")
+
+
+def cal_terms(lines):
+    """Project the printed CAL database rows into the later archive's column order."""
+    orders, fills = {}, {}
+    for line in lines:
+        if line.startswith("   exec "):
+            body, stamp = line[8:].split(" | time ")
+            entry, exit_, q, price, com, fee, name, oid, eid, side, instrument = ast.literal_eval(body)
+            need(eid not in fills and eid not in BASE["BASE_EXEC"])
+            fills[eid] = [int(stamp), int(entry), int(exit_), int(q), number(price), number(com),
+                          number(fee), name, oid, int(side), int(instrument)]
+        if line.startswith("   order "):
+            oid, name, action, kind, q, filled, status, oco, limit, stop, stamp, instrument, avg = ast.literal_eval(line[9:])
+            need(oid not in orders and oid not in BASE["BASE_ORDERS"])
+            orders[oid] = [name, int(action), int(kind), int(q), int(filled), int(status), oco,
+                           number(limit), number(stop), int(stamp), int(instrument), number(avg)]
+    need(len(orders) == 3 and len(fills) == 2)
+    return orders, fills
+
+
+def historical(root, flat, identity, previous, amounts):
+    """R149 sampled endpoints and raw postings are independent requirements."""
+    need(amounts == (RT, ENTRY))
+    env, st = cal.load_env(root / "cal.env"), data(root / "state.json")
+    need((env["EVENING"], env["DAY"]) == ("2026-12-17", sunday.CAL))
+    need(st["base_exec_ids"] == sorted(BASE["BASE_EXEC"]))
+    series = st["cash_series"]
+    times = [datetime.strptime(t, "%H:%M:%S") for t, _ in series]
+    need(times == sorted(set(times)))
+    endpoints = []
+    for _, amount in series:
+        if not endpoints or number(amount) != endpoints[-1]:
+            endpoints.append(number(amount))
+    need(endpoints == [START, START - ENTRY, SETTLED])
+    r2, prefix = state(only(flat, "1217_sr_a12_*.txt"))
+    kv, logs = state(only(root, "morning_sr_*_final.txt"))
+    rid = st["run"]
+    pre, rows = segment(logs, rid, banner(*identity), True)
+    need(r2["hb2.run"] == previous and logs == prefix + pre + rows)
+    starts = [s[2] for s in map(grammar.g_su, logs) if s]
+    need(len(starts) == len(set(starts)) == 3 and starts == [m[5] for m in map(grammar.g_st, logs) if m])
+    need(grammar.g_st(rows[-1]).groups() == ("True", st["entry"]["name"], "True", "True", rid))
+    lines = receipt(only(root, "*_reconcile_CAL_*.txt"), "RECONCILED")
+    orders, terms = cal_terms(lines)
+    api = evaluator(dict(START_BALANCE=str(START), MAX_MICROS="1", VERIFIED=str(RT),
+                         DEBIT=str(ENTRY), COST="2"), sunday.CAL, {})
+    fills = [api.Fill(*v[:9], eid, *v[9:]) for eid, v in terms.items()]
+    entry, close = fills
+    need(entry.price == number("27465.25") and close.price == number("27455") and close.name == "Stop loss")
+    need(set(orders) >= {entry.order, close.order} and entry.name == kv["rec.pendingSignal"])
+    need(all(x.instrument == BASE["BASE_INSTRUMENT"] for x in fills))
+    target = one(v for k, v in orders.items() if k not in (entry.order, close.order))
+    need(orders[entry.order] == [entry.name, 0, 1, 1, 1, 2, "", 0, 0, entry.ticks, entry.instrument, entry.price])
+    need(orders[close.order] == ["Stop loss", 2, 4, 1, 1, 2, entry.id, 0, entry.price - 10,
+                                 close.ticks, entry.instrument, close.price])
+    need(target == ["Profit target", 2, 0, 1, 0, 1, entry.id, entry.price + 20, 0,
+                    target[9], entry.instrument, 0] and target[9] >= entry.ticks)
+    for when, (_, value) in zip(times, series):
+        if number(value) == START - ENTRY:
+            need(ticks(entry.ticks).time() <= when.time() < ticks(close.ticks).time())
+    view, _ = cal.parse_tf(only(root, "morning_tf_*.txt"), strict=True)
+    need(sorted(x["ID"] for x in view["execs"]) == sorted(BASE["BASE_EXEC"].union(terms)))
+    need(sorted(x["ID"] for x in view["orders"]) == sorted(BASE["BASE_ORDERS"].union(orders)))
+    need(one(s[24:] for s in rows if s[24:].startswith("cash expected ")) ==
+         "cash expected NaN from 50565.08, gross -20.50, modeled net -22.50, execution fees 0, execution sequence 4")
+    need(one(s[24:] for s in rows if s[24:].startswith("cash observed ")) ==
+         "cash observed 50542.70, update 50542.70 sequence 9, pre-trade sequence 0")
+    for line in rows:
+        if line[24:].startswith("execution "):
+            eid, oid, name, action, _, _, link, _, _ = api.parse(api.EXEC, line)
+            x = one(x for x in fills if x.id == eid)
+            need((oid, name, action, link) == (x.order, x.name, "Buy" if x.entry else "Sell",
+                                               "" if x.entry else entry.name))
+    need(bursts(api, rows, fills, START, 1, 0, 4, 9, historical=True) == SETTLED)
+    return kv, logs, orders, terms
+
+
+def retained(root):
+    """Require step 12's retained ACCOUNT and inventory results plus the complete stopped SR."""
+    reconciled(root / "12_account_check.txt", "1218", "ACCOUNT")
+    lines = read(root / "12_state_check.txt").strip().splitlines()
+    need([s for s in lines if s.startswith("DEMO files now:")] == ["DEMO files now: 5"])
+    need([s for s in lines if "[exit " in s] == lines[-1:] == ["[exit 0]"])
+    need(not any(s.lstrip().startswith(("STOP", "FAIL", "Traceback", "[job.sh]")) for s in lines))
+    kv, logs = state(root / "12_retained_sr.txt")
+    need(local(kv["nowUtc"]).date().isoformat() == "2026-12-18")
+    need(kv["rec.status"] == "RECOVERY" and kv["rec.recoveryRequired"] == "1")
+    need(grammar.g_st(logs[-1]).groups() == ("True", kv["rec.pendingSignal"], "True", "True", kv["hb2.run"]))
+    return kv, logs
+
+
+def reconciled(path, date, mode):
+    lines = receipt(path, "RECONCILED")
+    # reconcile.sh prints a summary. Resolve only its constrained basename in
+    # the supplied archive, never the path on the machine that produced it.
+    refs = [s.split("/")[-1] for s in lines if s.startswith("evidence: ")]
+    if refs:
+        ref = one(refs)
+        need(re.fullmatch(date + r"_reconcile_[A-Z_]*" + mode + r"[A-Z_]*_\d{6}_\d+\.txt", ref))
+        raw = receipt(path.parent / ref, "RECONCILED")
+        need(all(s in raw for s in lines if s.startswith(("new executions ", "checks:", "view:"))))
+        lines = raw
+    need(lines[-1] == "[exit 0]" and re.fullmatch(r"checks: [1-9]\d*, failed 0",
+                                                 one(s for s in lines if s.startswith("checks:"))))
+    need(one(s for s in lines if s.startswith("new executions ")) == "new executions 0, new orders 0")
+    need(one(s for s in lines if s.startswith("view:")) == ACCOUNT)
+    return ref if refs else path.name
+
+
+def swap_proof(folder, installed, archive):
+    from impl_recrec import verify_record_recovery as verifier
+
+    kv, logs, orders, fills = archive
+    plan = data(folder / "expected_replacement.json")
+    need(plan["schema"] == "fasteval_record_recovery_plan_v1" and plan["day"] == sunday.CAL)
+    need(plan["run"] == kv["hb2.run"] and plan["pending_signal"] == kv["rec.pendingSignal"])
+    pre = plan["pre_sr"]
+    need(pre["log_count"] == len(logs) and pre["log_sha256"] == kv["log.sha256"])
+    need(pre["heartbeat"] == {k: kv["hb2." + k] for k in verifier.HB_KEYS} and pre["manual_present"] is False)
+    need(all(pre[k] == kv[k] for k in ("nowUtc", "nowUtc2")))
+    need(plan["inventory"] == dict(expected_orders=12, expected_execs=7,
+         order_ids=sorted(BASE["BASE_ORDERS"].union(orders)), exec_ids=sorted(BASE["BASE_EXEC"].union(fills))))
+    arithmetic = dict(start_cash=START, entry_price="27465.25", exit_price="27455", gross="-20.50",
+                      db_fees=0, final_cash=SETTLED, charges=RT, cal_cost_per_micro=2,
+                      verified_rt=RT, cash_only=ENTRY, b8_cost_per_micro=2)
+    need(all(number(plan["arithmetic"][k]) == number(v) for k, v in arithmetic.items()))
+    replacement = {k[4:]: v for k, v in kv.items() if k.startswith("rec.")}
+    replacement.update(status="", recoveryRequired="0", pendingSignal="", pendingDate="",
+                       confirmedProfit="-22.38", modelProfit="-22.5", dayPnl="-22.5")
+    need(plan["replacement"] == replacement)
+    need(plan["rollover_preview"] == verifier.begin_day_preview(SETTLED - START, number(-2000), sunday.CAL, sunday.DAY))
+    previous = local(kv["nowUtc2"])
+    hashes = []
+    for label, (current, history) in (("install", retained(installed)), ("pre", state(folder / "pre_sr.txt")),
+                                      ("post", state(folder / "post_sr.txt"))):
+        need(previous < local(current["nowUtc"]) <= local(current["nowUtc2"]) - timedelta(seconds=7))
+        previous = local(current["nowUtc2"])
+        need(history == logs and all(current[k] == v for k, v in kv.items()
+                                     if k.startswith(("hb", "log.", "files.", "stem."))))
+        if label != "post":
+            need({k: v for k, v in current.items() if k.startswith("rec.")} ==
+                 {k: v for k, v in kv.items() if k.startswith("rec.")})
+        if label != "install":
+            hashes.append(current["record.sha256"].lower())
+    need(hashes[0] != hashes[1])
+    for name in ("m4_rows.txt", "post_rows.txt"):
+        lines = read(folder / name).splitlines()
+        need([s for s in lines if re.fullmatch(HEX, s)] == hashes)
+    view, _ = verifier.parse_tf(folder / "pre_tf.txt")
+    need(view and not view["nonterm"] and not view["pos"] and view["cash"] == SETTLED)
+    for kind, key in (("orders", "order_ids"), ("execs", "exec_ids")):
+        need(sorted(x["ID"] for x in view[kind]) == plan["inventory"][key])
+    need(verifier.verify_post_sr(plan, folder / "post_sr.txt", False, folder / "post_tf.txt",
+                                  folder / "post_rows.txt").passed)
+    return previous
+
+
+def rolled(kv, manual=False, day=sunday.DAY, preview=None):
+    """Check the complete clean record, allowing serialization noise on computed balances."""
+    expected = dict(format="9", mode="evaluation", FundedVersion="10", start="50565.08",
+                    status="", recoveryRequired="0", pendingSignal="", pendingDate="",
+                    **dict.fromkeys(DATES, day))
+    rec = {k[4:]: v for k, v in kv.items() if k.startswith("rec.")}
+    balances = preview or dict(floor=-2000, confirmedProfit="-22.38", modelProfit="-22.38", dayPnl=0)
+    for k in ("floor", "confirmedProfit", "modelProfit", "dayPnl"):
+        represented(rec.pop(k), balances[k])
+    need(rec == expected)
+    for name in ("manual.gate", "log", "lock", "txt.heartbeat", "manual"):
+        present = name != "manual" or manual
+        need(kv["files." + name] == str(int(present)) and kv["stem." + name] == str(present))
+
+
+def recovered_flats(root, identity, history, after):
+    """A4 starts a new R1 after marked R3. A11 restarts only after that R1's clean stop."""
+    previous = history
+    runs = {m[2] for m in map(grammar.g_su, history) if m}
+    need(len(runs) == 3)
+    request = read(only(root, "1218_a6_manual_on_*.txt"))
+    requested = local(one(re.findall(r"Request creation completed at (\S+) UTC", request)))
+    for step in (4, 7, 8, 11, 12):
+        path = only(root, f"1218_sr_a{step}_*.txt")
+        kv, logs = state(path)
+        active, stopped, manual = step in (4, 11), step in (8, 12), step in (7, 8)
+        rolled(kv, manual)
+        now, end = local(kv["nowUtc"]), local(kv["nowUtc2"])
+        need(after < now <= end - timedelta(seconds=7) and now.date().isoformat() == "2026-12-20")
+        if active:
+            rid = kv["hb2.run"]
+            need(rid not in runs)
+            runs.add(rid)
+            prefix = previous
+        need(kv["hb2.run"] == rid and logs[:len(previous)] == previous)
+        pre, rows = segment(logs, rid, banner(*identity), stopped)
+        need(logs == prefix + pre + rows)
+        need(len(pre) == 3 and pre[0][24:] == "session close enabled=True, seconds=30, tick=0.25, point value=2, "
+             "fees per micro=unknown, first fill requires reconciliation")
+        need(re.fullmatch(r"trading hours .+, cash sessions \d+, ranges \d+, MaxMicros 1, quantity Strategy, "
+                          "brackets PerEntryExecution", pre[1][24:]))
+        start = datetime.fromisoformat(rows[0][:23])
+        watchdog = one(i for i, s in enumerate(rows) if grammar.g_ws(s))
+        watch = datetime.fromisoformat(rows[watchdog][:23])
+        need(datetime(2026, 12, 20, 17) <= start <= watch <= now + timedelta(seconds=2))
+        need(one(s[24:] for s in rows if s[24:].startswith("session ")) == SESSION)
+        need(re.fullmatch(r"live on MNQ (03-27|MAR27), start 50565\.08, yardstick [0-9.]+, active contract True, "
+                          "mode evaluation, status trading", one(s[24:] for s in rows[:watchdog] if s[24:].startswith("live on "))))
+        need(not any(grammar.trading(s) or grammar.c_dr(s) or grammar.low(s).startswith(
+            ("usdcashvalue", "additionalsafetyfault:")) for s in rows))
+        need(not grammar.conn_problems(rows))
+        if active:
+            need(start >= after)
+            diagnostic(path, rid, startup(rows, "v45", False))
+        transitions = [m for m in map(grammar.g_mn, rows) if m]
+        holds = [s[24:] for s in rows if grammar.low(s).startswith("hold:")]
+        if manual:
+            event = one(transitions)
+            need(event[1] == "ON" and event[3] == rid and "DEMO.manual, run=" in event[0])
+            need(requested - timedelta(seconds=2) <= local(event[2]) <= local(kv["hb1.dispatchUtc"]))
+            need(holds == ["HOLD: manual recovery, all authored order actions disabled until restart (no new entries until restart)"])
+        else:
+            need(not transitions and not holds)
+        for n, at in (("1", now), ("2", end)):
+            hb = {k[4:]: v for k, v in kv.items() if k.startswith("hb" + n + ".")}
+            need(all(hb[k] == str(v) for k, v in dict(completed=True, held=manual, manualHold=manual,
+                                                       stateOk=True, validated=True, recoveryRequired=False).items()))
+            dispatch, audit = local(hb["dispatchUtc"]), local(hb["lastCompletedAuditUtc"])
+            need(watch - timedelta(seconds=2) <= dispatch <= audit <= at + timedelta(seconds=2))
+            if stopped:
+                need(all(kv["hb1." + k] == v for k, v in hb.items()))
+                stop = datetime.fromisoformat(rows[-1][:23])
+                need(grammar.g_st(rows[-1]).groups() == ("False", "", "True", "True", rid))
+                need(min_audit <= audit <= stop + timedelta(seconds=2) and watch <= stop <= now + timedelta(seconds=2))
+            else:
+                need(at - timedelta(seconds=60) <= dispatch and (n == "1" or min_audit < dispatch))
+                min_audit = audit
+        if step == 4:
+            need(end <= requested)
+        if step == 8:
+            release = read(only(root, "1218_a10_release_*.txt"))
+            match = re.fullmatch(r"command exit 0\nremoved: DEMO\.manual while holding the instance lock "
+                                 r"\| heartbeat still since (\S+) \| gate kept: True \| lock kept: True\n?", release)
+            need(match and dispatch <= local(match[1]) <= end)
+        after, previous = end, logs
+    need(len({reconciled(only(root, f"1218_a{step}_reconcile_*.txt"), "1220", "FLAT")
+              for step in ("5", "9", "12b")}) == 3)
+    removal = read(only(root, "1218_a13_remove_*.txt")).strip().splitlines()
+    need(one(s for s in removal if s.startswith("RESULT:")) == "RESULT: old DEMO FastEval50K row removed; "
+         "rows 271 -> 270; every other row unchanged and off")
+    need([s for s in removal if "[exit " in s] == removal[-1:] == ["[exit 0]"])
+    return logs
````

### `checks/cash.py`

````diff
--- /dev/null
+++ b/checks/cash.py
@@ -0,0 +1,105 @@
+"""Independent replay of cash-only DEMO fills and their raw CashValue events."""
+from datetime import timedelta
+from decimal import Decimal
+
+from kits import local, need, number, one, ticks
+
+RT, ENTRY = Decimal("1.88"), Decimal("0.94")
+START, SETTLED = Decimal("50565.08"), Decimal("50542.70")
+COMPONENTS = tuple(map(Decimal, ("0.35", "0.19", "0.01", "0.39")))
+BURST_TICKS = 50_000  # 5 ms, measured from the first changed amount, in 100 ns units
+
+
+def posting(api, line):
+    seq, amount, utc = api.parse(api.POSTING, line)
+    api.utc_time(utc)
+    # datetime truncates the seventh fractional digit. Keep it for ordering and the bound.
+    stamp = local(utc)
+    need(stamp <= api.stamp(line) + api.TOL)
+    value = number(amount)
+    need(value == value.quantize(Decimal(".01")))
+    return int(seq), value, (stamp, int(utc[-2]))
+
+
+def elapsed(a, b):
+    return (b[0] - a[0]) // timedelta(microseconds=1) * 10 + b[1] - a[1]
+
+
+def bursts(api, lines, fills, start, side, pre, last, seq, *, orders=None, historical=False):
+    """Group fills credited before each burst. Split fees must finish before gross settlement."""
+    entries = {x.id: x for x in fills if x.entry}
+    qty = sum(x.qty for x in entries.values())
+    basis = sum(number(x.price) * x.qty for x in entries.values())
+    need(qty > 0 and all(number(x.commission) == number(x.fee) == 0 for x in fills))
+    need(pre <= last < seq)
+    seen, changes = set(), []
+    balance, net, fees_only = start, start, start
+    posted, filled, closed = pre, 0, 0
+    first = prior = credit = None
+    exit_seq = None
+    for line in lines:
+        text = line[24:]
+        if text.startswith("execution "):
+            eid, _, _, _, units, price, link, _, commission = api.parse(api.EXEC, line)
+            x = one(x for x in fills if x.id == eid)
+            need(number(price) == number(x.price) and int(units) == x.qty and number(commission) == 0)
+            if eid in seen:
+                need(not historical)
+                continue
+            seen.add(eid)
+            # Multiple executions may be credited together. Once a debit starts it
+            # must settle before another fill can explain a new movement.
+            need(first is None or balance == net)
+            first = None
+            credit = ticks(x.ticks)
+            need(abs(api.stamp(line) - credit) <= api.TOL)
+            if not link:
+                need(x.entry and not closed)
+                filled += x.qty
+                fees_only -= ENTRY * x.qty
+                net = fees_only
+            else:
+                need(x.exit and filled == qty)
+                if not closed:
+                    need(balance == start - ENTRY * qty and prior and prior[0] < credit)
+                exit_seq = posted
+                closed += x.qty
+                need(closed <= filled)
+                fees_only -= (RT - ENTRY) * x.qty
+                # Compute the exact aggregate gross at the last fill. Unequal entry
+                # prices use the linked bracket basis, or the average for FPX.
+                if closed == qty:
+                    proceeds = sum(number(y.price) * y.qty for y in fills if y.exit)
+                    net = start + side * 2 * (proceeds - basis) - RT * qty
+                else:
+                    cost = basis / qty if x.name.startswith("FPX") else number(entries[orders[x.order].oco].price)
+                    net += (side * 2 * (number(price) - cost) - (RT - ENTRY)) * x.qty
+        elif text.startswith("USD CashValue"):
+            index, value, stamp = posting(api, line)
+            if index <= pre:
+                need(not seen and value == start)
+                continue
+            need(index == posted + 1 and index <= seq and (prior is None or stamp >= prior))
+            posted, prior = index, stamp
+            if value == balance:
+                need(not historical)
+                continue
+            need(credit is not None and credit <= stamp[0] <= credit + timedelta(seconds=60))
+            if closed and value == net and net != fees_only:
+                # A single net posting, or the exact gross after a complete exit debit.
+                need(first is None or balance == fees_only)
+            else:
+                need(fees_only <= value < balance)
+                if first is None:
+                    first = stamp
+                need(elapsed(first, stamp) <= BURST_TICKS)
+            changes.append(balance - value)
+            balance = value
+            if balance == net:
+                fees_only = balance
+                first = None
+    need(seen == {x.id for x in fills} and closed == qty and exit_seq == last and posted == seq)
+    need(balance == net)
+    if historical:
+        need(changes == [*COMPONENTS, *COMPONENTS, Decimal("20.50")])
+    return net
````

### `checks/ordinary.py`

````diff
--- a/checks/ordinary.py
+++ b/checks/ordinary.py
@@ -3,8 +3,10 @@
 import re
 
 from kits import (BASE, CT, HEX, archive, banner, baseline, data, diagnostic, evaluator, grammar,
-                  local, need, number, one, read, segment, slots, startup, state, sunday, ticks)
-from completion import row_receipts
+                  local, need, number, one, read, represented, segment, slots, startup, state, sunday, ticks)
+from completion import attempt as off_attempt, row_receipts
+from cash import RT, ENTRY, START, bursts, posting
+from transition import rolled, SESSION
 from startup_pin import startup_id
 
 
@@ -90,7 +92,50 @@
     return cal, pin, days, initial, attempt
 
 
-def saved_start(root, identity, rid, logs, initial, cfg, pin, snap, reports):
+def later_source(root, through, previous):
+    """A Wednesday ORD archive and independent stopped SR must extend the settled D2."""
+    _, _, rid, hist, folder = previous
+    need(through == "2026-12-23")
+    prefix = state(folder / "installed.state")[1]
+    need(grammar.g_st(prefix[-1])[5] == rid)
+    off = off_attempt(root, "ord_multi", "off")
+    # session_off redacts numeric order IDs and some prices. Its raw log hash
+    # survives. Use a separate full masked read for the actual trade callbacks.
+    original, _ = state(root / (off + "_off_state.txt"))
+    kv, logs = state(root / "stopped.state")
+    need(local(original["nowUtc2"]) < local(kv["nowUtc"]) <= local(kv["nowUtc2"]) - timedelta(seconds=7))
+    need(all(original[k] == v for k, v in kv.items() if k.startswith(("hb", "log."))))
+    need(grammar.g_st(logs[-1])[5] == kv["hb2.run"])
+    snap = data(root / (through + "_midday") / "history.before.json")
+    need(snap["lastEod"] == through and snap["manual_ids"] == hist["manual_ids"] == data(root / "manual_ids.json"))
+    rolled(kv, day=through, preview=snap)
+    opening = baseline.rolled(hist, through)
+    return logs, snap, (prefix, opening)
+
+
+def preserved(snap, day, orders, fills):
+    for key, prior, column in (("order_terms", orders, 9), ("exec_terms", fills, 0)):
+        actual = {k: row for k, row in snap[key].items() if slots.trading_day(ticks(row[column])) < day}
+        need(actual.keys() == prior.keys())
+        for k, expected in prior.items():
+            need(len(actual[k]) == len(expected))
+            for a, b in zip(actual[k], expected):
+                need(a == b if isinstance(b, str) else number(a) == number(b))
+
+
+def opening_history(snap, archive):
+    _, _, orders, fills = archive
+    orders, fills = orders.copy(), fills.copy()
+    for key, terms in BASE["BASE_ORDER_TERMS"].items():
+        stamp, avg = BASE["BASE_ORDER_EXTRA"][key]
+        orders[key] = [*terms, stamp, BASE["BASE_INSTRUMENT"], round(avg, 6)]
+    for key, terms in BASE["BASE_EXEC_TERMS"].items():
+        stamp, fee, commission = BASE["BASE_EXEC_EXTRA"][key]
+        fills[key] = [stamp, *terms[:4], commission, fee, *terms[4:], BASE["BASE_INSTRUMENT"]]
+    preserved(snap, sunday.DAY, orders, fills)
+
+
+def saved_start(root, identity, rid, logs, initial, cfg, pin, snap, reports, bridge):
     path = root / "startup.state"
     kv, early = state(path)
     need(kv["hb2.run"] == rid and logs[:len(early)] == early and len(early) >= initial)
@@ -100,18 +145,57 @@
     need(local(kv["nowUtc2"]) >= local(kv["nowUtc"]) + timedelta(seconds=7))
     if identity[0] == "v44":
         need(startup_id(root, identity[1]) == rid)
-    if pin["day"] != sunday.DAY:
+    if identity[0] == "v45":
+        # schedule() binds attempt/config/day/MVID/evidence, and ordinary() resolves
+        # the complete run digest. Require the exact validated predecessor as well.
+        need(bridge and early == bridge[0] + pre + rows)
+        need(datetime.fromisoformat(bridge[0][-1][:23]) < datetime.fromisoformat(rows[0][:23])
+             <= local(kv["nowUtc"]) + timedelta(seconds=2))
+        need(not any(grammar.trading(s) or grammar.c_mn(s) or grammar.c_dr(s) for s in rows))
+        need(sunday.digest(rid) == pin["run"] and logs[-1] == segment(logs, rid, banner(*identity), True)[1][-1])
+        first = data(root / "evidence.json")
+        need(first["pin"] == pin and first["orders"] == (12 if pin["day"] == sunday.DAY else len(bridge[1]["order_ids"]))
+             and first["executions"] == (7 if pin["day"] == sunday.DAY else len(bridge[1]["exec_ids"])))
+        need(reports[pin["day"]]["orders"] == len(snap["order_ids"]) and
+             reports[pin["day"]]["executions"] == len(snap["exec_ids"]))
+        for n, clock in (("1", "nowUtc"), ("2", "nowUtc2")):
+            hb = "hb" + n + "."
+            need(all(kv[hb + k] == v for k, v in dict(completed="True", held="False", manualHold="False",
+                     stateOk="True", validated="True", recoveryRequired="False").items()))
+            at = local(kv[clock])
+            need(at - timedelta(seconds=60) <= local(kv[hb + "dispatchUtc"]) <=
+                 local(kv[hb + "lastCompletedAuditUtc"]) <= at + timedelta(seconds=2))
+        need(local(kv["hb1.lastCompletedAuditUtc"]) < local(kv["hb2.dispatchUtc"]))
+        if pin["day"] == "2026-12-23":
+            _, opening = bridge
+            need(cfg["MAX_MICROS"] == "40" and pin["cash"] == opening["cash"])
+            represented(pin["floor"], opening["floor"])
+            rolled(kv, day=pin["day"], preview=opening)
+            preserved(snap, pin["day"], opening["order_terms"], opening["exec_terms"])
+            folder = root / (pin["day"] + "_midday")
+            need(sunday.digest(snap) == reports[pin["day"]]["archive"])
+            row_receipts(root, "ord_multi", rid, snap, datetime.fromisoformat(read(folder / "sent").strip()))
+            return
+        need(pin["day"] == sunday.DAY and snap["manual_ids"] == {})
+        history, swap, archive = bridge
+        need((root / "expected_replacement.json").read_bytes() == (swap / "expected_replacement.json").read_bytes())
+        need(history[:len(archive[1])] == archive[1] and grammar.g_st(history[-1])[1] == "False")
+        need(one(s[24:] for s in rows if s[24:].startswith("session ")) == SESSION)
+        rolled(kv)
+        opening_history(snap, archive)
+    elif pin["day"] != sunday.DAY:
         return
     need(cfg["MAX_MICROS"] == "1" and number(cfg["DEBIT"]) >= 0)
     binding = sunday.binding(root, cfg)
     need(binding == data(root / "sunday.json"))
-    need(0 < binding["lines"] == len(early) - len(pre) - len(rows))
+    prior_length = len(bridge[2][1]) if identity[0] == "v45" else len(early) - len(pre) - len(rows)
+    need(0 < binding["lines"] == prior_length)
     previous = grammar.g_st(early[binding["lines"] - 1])
     need(previous and previous.groups() == ("True", binding["signal"], "True", "True", binding["predecessor"]))
     need(number(pin["cash"]) == number(binding["cash"]) and number(pin["floor"]) == number(binding["preview"]["floor"]))
     need(local(kv["nowUtc"]).date().isoformat() == "2026-12-20")
     for key in ("floor", "confirmedProfit", "modelProfit", "dayPnl"):
-        need(number(kv["rec." + key]) == number(binding["preview"][key]))
+        represented(kv["rec." + key], binding["preview"][key])
     need(kv["rec.lastEod"] == sunday.DAY and kv["rec.status"] == "" and kv["rec.recoveryRequired"] == "0")
     folder = root / (sunday.DAY + "_midday")
     history = data(folder / "history.before.json")
@@ -155,14 +239,44 @@
     return {"zero-debit"}
 
 
-def demonstrations(api, group, orders, fills, posts):
+def verified_cash(api, lines, posts, orders, fills, side, before, cursor):
+    """Replay all events, including idle updates and intermediate observations."""
+    expected = one(api.parse(api.EXPECTED, s) for s in lines if s[24:].startswith("cash expected "))
+    end, start, gross, net, fees, last = map(number, expected)
+    need(start == before and fees == 0)
+    observed = [api.parse(api.OBSERVED, s) for s in lines if s[24:].startswith("cash observed ")]
+    if not fills:
+        need(start == end and gross == net == 0 and all(v == start for i, v in posts.items() if i > cursor))
+        for cached, update, n, base in observed:
+            need(cursor <= int(base) <= int(n) <= len(posts) and number(cached) == start)
+            if int(n) > int(base):
+                need(number(update) == start)
+        return set()
+    seq, pre = map(int, observed[-1][2:])
+    need(cursor <= pre <= last < seq <= len(posts))
+    need(all(posts[i] == start for i in range(cursor + 1, pre + 1)))
+    index = pre
+    for cached, update, n, base in observed:
+        need(int(base) == pre and index <= int(n) <= seq)
+        index = int(n)
+        need(number(update) == number(cached) == (posts[index] if index > pre else start))
+    actual = bursts(api, lines, fills, start, side, pre, last, seq, orders={o.id: o for o in orders})
+    units = sum(x.qty for x in fills if x.entry)
+    need(actual == end == posts[seq] and gross == end - start + RT * units and net == gross - 2 * units)
+    return {"exact-debit"}
+
+
+def demonstrations(api, group, orders, fills, posts, current=False, before=None, cursor=0):
     slot, sig, side, requested, _, _, deadline, *_ = api.parse(api.SUBMIT, group[1])
     entry = one(o for o in orders if o.name == sig)
     entries = [x for x in fills if x.order == entry.id]
     exits = sorted((x for x in fills if x.order != entry.id), key=lambda x: x.ticks)
     q = sum(x.qty for x in entries)
     texts = [s[24:] for s in group]
-    flags = posting_check(api, group, posts, q, sum(number(x.commission) + number(x.fee) for x in entries))
+    if current:
+        flags = verified_cash(api, group, posts, orders, fills, int(side), before, cursor)
+    else:
+        flags = posting_check(api, group, posts, q, sum(number(x.commission) + number(x.fee) for x in entries))
     if int(requested) > q and entry.status == 1 and "cancellation requested for remaining " + sig in texts:
         if q:
             flags.add("partial-cancel")
@@ -215,12 +329,18 @@
     return flags
 
 
-def ordinary(root, through, identity, logs, snap):
+def ordinary(root, through, identity, logs, snap, bridge=None):
     cfg, fees = settings(root)
     calendar, pin, reports, initial, attempt = schedule(root, through, identity, cfg)
+    current = identity[0] == "v45"
+    if current:
+        need(fees == (RT, ENTRY, 2) and through == pin["day"] in (sunday.DAY, "2026-12-23"))
+        need([(k, t.strftime("%H:%M"), mode) for d, k, t, mode in slots.due(calendar) if d == through] ==
+             [("morning", "08:31", "CHECK"), ("night", "08:35", "CHECK"),
+              ("open", "11:20", "CHECK"), ("midday", "14:35", "ORD")])
     api = evaluator(cfg, pin["day"], calendar)
     rid = one(grammar.g_su(s)[2] for s in logs if grammar.g_su(s) and api.digest(grammar.g_su(s)[2]) == pin["run"])
-    saved_start(root, identity, rid, logs, initial, cfg, pin, snap, reports)
+    saved_start(root, identity, rid, logs, initial, cfg, pin, snap, reports, bridge)
     pre, rows = segment(logs, rid, banner(*identity), True)
     need(len(pre) == 3 and pre[0][24:].startswith("session close enabled=True, seconds=30, tick=0.25, point value=2, fees per micro="))
     need(number(pre[0].split("=")[-1]) == fees[0])
@@ -235,6 +355,8 @@
     need(not any(grammar.CC_RE.fullmatch(s) for s in rows[initial - lo:]))
     need(not any(m and "ConnectionLost" in m.group(3, 4) for m in map(grammar.CU_RE.fullmatch, rows)))
     all_orders, all_fills = archive(snap, api)
+    if current:
+        need(all(slots.trading_day(ticks(x.ticks)) <= through for x in [*all_orders.values(), *all_fills]))
     relevant = lambda t: pin["day"] <= slots.trading_day(ticks(t)) <= through
     orders = {k: v for k, v in all_orders.items() if relevant(v.ticks)}
     fills = [x for x in all_fills if relevant(x.ticks)]
@@ -242,6 +364,7 @@
     posts, active, stats = {}, [], {}
     day = None
     cursor, cash, floor = 0, pin["cash"], pin["floor"]
+    ledger, last_stamp = number(cash), None
     flags, callbacks, executions = set(), set(), set()
     for index, line in enumerate(rows, lo):
         t = line[24:]
@@ -262,7 +385,13 @@
             n, amount, utc = api.parse(api.POSTING, line)
             api.utc_time(utc)
             need(int(n) == len(posts) + 1)
-            posts[int(n)] = float(number(amount))
+            if current:
+                n, value, stamp = posting(api, line)
+                need(last_stamp is None or last_stamp <= stamp)
+                last_stamp = stamp
+                posts[n] = value
+            else:
+                posts[int(n)] = float(number(amount))
         if t.startswith("session "):
             d, *values = api.parse(api.SESSION, line)
             need(not active and d in reports and slots.trading_day(api.stamp(line)) == d)
@@ -281,18 +410,36 @@
             active.append(line)
             if t.startswith("retired "):
                 need(index < reports[day]["lines"])
-                prior = orders.copy()
+                prior, previous = orders.copy(), cursor
                 cash, model, daily, cursor = api.check_trade(active, day, orders, fills, posts, cursor,
                                                              cash, model, daily, floor)
+                used = prior.keys() - orders.keys()
+                new = demonstrations(api, active, [prior[k] for k in used], [x for x in fills if x.order in used],
+                                     posts, current, ledger, previous)
+                if current:
+                    # The adjacent v44 checker only knows endpoint ranges. Replace
+                    # that one predicate with the complete raw replay above.
+                    if "exact-debit" in new:
+                        ledger = posts[cursor]
+                        if api.EVIDENCE["issues"] == ["unexplained cash movement"]:
+                            api.EVIDENCE["issues"].pop()
                 need(not api.EVIDENCE["issues"])
-                used = prior.keys() - orders.keys()
-                new = demonstrations(api, active, [prior[k] for k in used], [x for x in fills if x.order in used], posts)
                 flags.update(new)
                 if api.MAX == 1 and "one" in new:
                     flags.update("single-" + f for f in new)
                 active = []
-        elif t.startswith(("submitting ", "closed ", "applied ", "cash expected ", "retired ", "FPX")):
+        elif t.startswith(("submitting ", "closed ", "applied ", "cash expected ", "cash observed ",
+                           "cash confirmed ", "retired ", "FPX")):
             raise ValueError()
     need(not active and not orders and stats == {k: v["slots"] for k, v in reports.items()})
-    need(all(api.same(posts[i], cash) for i in range(cursor + 1, len(posts) + 1)))
+    if current:
+        need(all(posts[i] == ledger for i in range(cursor + 1, len(posts) + 1)))
+        need(ledger == number(snap["cash"]))
+        final = data(root / (through + "_midday") / "history.before.json")
+        need(number(final["cash"]) == ledger and number(final["start"]) == START)
+        for k, amount in (("confirmedProfit", ledger - START), ("modelProfit", model),
+                          ("dayPnl", daily), ("floor", floor)):
+            represented(final[k], amount)
+    else:
+        need(all(api.same(posts[i], cash) for i in range(cursor + 1, len(posts) + 1)))
     return pin["run"], fees, flags
````

### `checks/recovery.py`

````diff
--- a/checks/recovery.py
+++ b/checks/recovery.py
@@ -4,26 +4,61 @@
 
 from kits import (HEX, absent, diagnostic, local, archive, banner, baseline, data, drill, drill_faults, evaluator, evidence,
                   fields, grammar, need, number, observations, one, only, read, receipt,
-                  segment, stage, startup, state, ticks)
+                  represented, segment, stage, startup, state, ticks)
+from cash import ENTRY, RT, START
 from receipts import accepted, stopped
 from completion import installation, restoration, row_receipts, session
 from handoff import protected_wait
 import bracket
 
 
+def monday_pre(env, snapshot):
+    """The adjacent legacy baseline validator allows v43/v44 only. Check Monday's exact profile."""
+    banner("v45", env["MVID"])
+    d1 = env["DRILL_KIND"] == "D1"
+    need(env["EVENING"] == "2026-12-21" and env["DAY"] == "2026-12-22")
+    need(env["PREV_ROUTE"] == ("ordinary" if d1 else "post_drill"))
+    need(env["AUTO_HANDOFF_OPEN"] in ("yes", "no") and env["BASE_EXEC"] == str(len(snapshot["exec_ids"])))
+    need(env["CUT_DURATION_SEC"] == "60" and env["RESTART_DOWN_SEC"] == "30")
+    need(env["FAULT_AFTER_SEC"] == "90" and env["FAULT_MAX_SEC"] == ("180" if d1 else "600"))
+    need(env["DRILL_SIDE"] == "1" and env["HOLD_MIN"] == "10")
+    schedule = ("START_BY", "PACE_UNTIL", "WINDOW_OPEN", "DRILL", "ENTRY_LATEST", "EXIT_LATEST", "END_BY")
+    need([env[k] for k in schedule] == (
+        ["18:24:30", "18:27", "18:29:30", "18:30", "18:33:00", "18:45:00", "19:00:00"] if d1 else
+        ["19:54:30", "19:57", "19:59:30", "20:00", "20:03:00", "20:15:00", "20:30:00"]))
+    baseline.validate_fees(env)
+    need((number(env["VERIFIED_RT"]), number(env["CASH_ONLY"])) == (RT, ENTRY))
+    expected = baseline.rolled(snapshot, env["DAY"])
+    need(number(env["PRE_CASH"]) == number(expected["cash"]))
+    need(number(env["START_BALANCE"]) == number(expected["start"]) == START)
+    for key, field in (("PRE_FLOOR", "floor"), ("PRE_MODEL_PROFIT", "modelProfit"),
+                       ("PRE_CONFIRMED_PROFIT", "confirmedProfit"), ("PRE_DAY_PNL", "dayPnl")):
+        represented(env[key], expected[field])
+
+
 def before(root):
     read(root / "drill.env")
     env = drill.load_env(root / "drill.env")
     a, b = (data(root / name) for name in ("pre_first.json", "pre_baseline.json"))
-    baseline.validate(env, a)
+    if env["BUILD"] == "v45":
+        monday_pre(env, a)
+    else:
+        baseline.validate(env, a)
     expected = baseline.rolled(a, env["DAY"])
     for k in ("start", "floor", "confirmedProfit", "modelProfit", "dayPnl"):
-        need(abs(number(b[k]) - number(expected[k])) < number("0.000001"))
+        if env["BUILD"] == "v45":
+            represented(b[k], expected[k])
+        else:
+            need(abs(number(b[k]) - number(expected[k])) < number("0.000001"))
         expected[k] = b[k]
     need(b == expected)
     if env["EVENING"] == "2026-12-21" or len(a["exec_ids"]) > 5 or len(a["order_ids"]) > 9:
         prior = data(root / "history.before.json")
         baseline.same_snapshot(a, prior)
+        if env["BUILD"] == "v45":
+            need(number(a["cash"]) == number(prior["cash"]))
+            for key in ("start", "floor", "confirmedProfit", "modelProfit", "dayPnl"):
+                represented(a[key], prior[key])
     kv, logs = state(root / "prior.state")
     need(kv["hb2.run"] == env["PREV_RUN"] == grammar.g_st(logs[-1])[5])
     need(all(kv["hb1." + k] == kv["hb2." + k] for k in ("dispatchUtc", "lastCompletedAuditUtc")))
@@ -251,6 +286,9 @@
     need(logs[:len(check)] == check and check[:len(early)] == early and early[:len(prior)] == prior)
     expected = banner(*identity)
     setup, start = segment(early, rid, expected, False)
+    if identity[0] == "v45":
+        need(early == prior + setup + start and len(setup) == 4)
+        need(segment(logs, rid, expected, True)[1][-1] == logs[-1])
     diagnostic(start_file, rid, startup(start, identity[0], True))
     need(rid != env["PREV_RUN"] and start[0][:10] == env["EVENING"])
     paired_reads(root, env, st, check_file, finish, ended)
````

### `checks/completion.py`

````diff
--- a/checks/completion.py
+++ b/checks/completion.py
@@ -31,7 +31,7 @@
 def row_receipts(root, name, rid, history, earliest, *, post=None, installed=None):
     previous = None
     log_hash = post["log.sha256"] if post else None
-    for mode in ("off", "remove"):
+    for mode in (("off",) if name == "ord_multi" else ("off", "remove")):
         tag = attempt(root, name, mode)
         prefix = f"{tag}_{mode}_"
 
````

### `checks/samples.py`

````diff
--- a/checks/samples.py
+++ b/checks/samples.py
@@ -23,37 +23,40 @@
     path.write_text(value if isinstance(value, str) else json.dumps(value), encoding="utf-8")
 
 
-def setup_install(root, source, csv):
+def setup_install(root, source, csv, identity=None, tag="1216"):
+    identity = identity or ID
+    build, mvid = identity
     sha = hashlib.sha256(source).hexdigest()
     dg = hashlib.sha256(csv).hexdigest()
-    put(root / "target.env", f"BUILD=v43\nTAG=1216\nNEW={sha}\n")
-    put(root / "pins.env", f"V43={sha}\n")
-    (root / "FastEval50K_v43_1216.cs").write_bytes(source)
+    put(root / "target.env", f"BUILD={build}\nTAG={tag}\nNEW={sha}\nCHECK='FastEval50K {build}, module '\n")
+    put(root / "pins.env", f"{build.upper()}={sha}\n")
+    (root / f"FastEval50K_{build}_{tag}.cs").write_bytes(source)
     put(root / "05_mvid.txt", "dll module version id: 12345678-abcd-1234-1234-123456789013")
     put(root / "05_dll.txt", "d" * 64 + " 2026-12-16")
     put(root / "05_compile.txt", "compiled: Custom.dll rewritten after 12 s\n[exit 0]\n")
     put(root / "09_snapshot_check.txt", f"snapshot FastEval50K.cs {sha[:16]} | DLL dddddddddddddddd\nSNAPSHOT OK\n")
-    put(root / "10_seed_attempt.txt", "fasteval_eval_base_1216_202612161609")
-    put(root / "10_loaded_mvid.txt", fx.MVID)
-    put(root / "10_seed_output_verified.txt", banner(*ID))
+    put(root / "10_seed_attempt.txt", f"fasteval_eval_base_{tag}_2026{tag}1609")
+    put(root / "10_loaded_mvid.txt", mvid)
+    put(root / "10_seed_output_verified.txt", banner(*identity))
     for mode in ("base", "extreme"):
         p = "10_eval_" + mode
-        put(root / (p + "_output_verified.txt"), banner(*ID))
-        put(root / (p + "_meta.json"), dict(strategy_display="FastEval50K", run_id=f"fasteval_eval_{mode}_1216_202612161609"))
-        put(root / (p + "_meta_check.txt"), "PASS exactly one build line in the run's output: FastEval50K v43, module "
-            + fx.MVID[:8] + ", Calculate=OnBarClose\nMETA: OK\n")
+        put(root / (p + "_output_verified.txt"), banner(*identity))
+        put(root / (p + "_meta.json"), dict(strategy_display="FastEval50K", run_id=f"fasteval_eval_{mode}_{tag}_2026{tag}1609"))
+        put(root / (p + "_meta_check.txt"), f"PASS exactly one build line in the run's output: FastEval50K {build}, module "
+            + mvid[:8] + ", Calculate=OnBarClose\nMETA: OK\n")
         put(root / (p + "_ntlog_count.txt"), "relevant error lines: 0\nlog acquired: True\n")
         put(root / f"10_compare_{mode}.txt", "new: 3853 rows (x) | reference: 3853 rows (y)\nheaders equal: True \n"
             "differing rows: 0, differing fields: 0\nsha256 new " + dg[:16] + " | ref 4171f99f261183e5 | identical bytes: True\nRESULT: IDENTICAL\n")
         (root / (p + ".csv")).write_bytes(csv)
 
 
-def start(rid=RID, timestamp=STAMP, scheduled=False):
+def start(rid=RID, timestamp=STAMP, scheduled=False, identity=None):
+    identity = identity or ID
     return [timestamp + s for s in
             (["Simulation drills enabled on DEMO at 18:30 Chicago, DrillOnly=True"] if scheduled else []) + [
                 "session close enabled=True, seconds=30, tick=0.25, point value=2, fees per micro=unknown, first fill requires reconciliation",
                 "trading hours ETH, cash sessions 120, ranges 125, MaxMicros 1, quantity Strategy, brackets PerEntryExecution",
-                banner(*ID),
+                banner(*identity),
                 f"startup DEMO MNQ 03-27, run={rid}, stateOk=True, orders and prices connected=True, flat=True, recovery required=False ",
                 "live on MNQ 03-27, start 50565.08, yardstick 250.00, active contract True, mode evaluation, status trading",
                 f"watchdog started, heartbeat C:\\x\\DEMO.txt.heartbeat, run={rid}"]]
````

### `checks/cases.py`

````diff
--- a/checks/cases.py
+++ b/checks/cases.py
@@ -28,7 +28,7 @@
     put(root / "cal.env", "".join(f"{k}={v}\n" for k,v in env.items()))
 
 
-def fixture(root, f, kind=None):
+def fixture(root, f, kind=None, *, r149=False):
     if kind:
         from drill_samples import drill_run
         return drill_run(root, f, kind)
@@ -47,19 +47,38 @@
     message("30:00", f"recovery marker installed for {sig}, entry cutoff CT {tag}T18:33:00")
     message("30:00", f"submitting drill entry {sig} side 1 qty 1 stop 40 target 80 ticks, CT deadline {tag}T18:40:00")
     st = dict(run=RID, start_ok=True, recon_ok=True, baseline_ok=True, flat_done=True, enable="ok", hold=None)
-    message("39:58", "cash expected NaN from 50565.08, gross 10.00, modeled net 8.00, execution fees 0, execution sequence 1")
+    if r149:
+        message("30:00", f"execution 789100_1 order 789100 {sig} Buy qty 1 price 27465.25 signal  at {tag}T18:30:00 commission 0")
+        def payments(second, index, balances):
+            for n, value in enumerate(balances, index):
+                fraction = "0150000" if n == 9 else "0000000"
+                message("30:"+second, f"USD CashValue #{n} {value} UTC 2026-12-18T00:30:{second}.{fraction}Z")
+        payments("01", 1, [50564.73, 50564.54, 50564.53, 50564.14])
+        message("30:13", f"execution 789101_1 order 789101 Stop loss Sell qty 1 price 27455 signal {sig} at {tag}T18:30:13 commission 0")
+        message("30:13", "cash expected NaN from 50565.08, gross -20.50, modeled net -22.50, execution fees 0, execution sequence 4")
+        payments("14", 5, [50563.79, 50563.60, 50563.59, 50563.20, 50542.70])
+        message("30:14", "cash observed 50542.70, update 50542.70 sequence 9, pre-trade sequence 0")
+    else:
+        message("39:58", "cash expected NaN from 50565.08, gross 10.00, modeled net 8.00, execution fees 0, execution sequence 1")
     message("39:59", "HOLD: commission unverified, reconcile calibration trade and cash manually (no new entries until restart)")
-    message("40:00", f"closed long 1 micros, 25000 -> 25005 (FPX1_{sig}), model 8.00, daily 8.00 on {DAY}")
+    if r149:
+        message("40:00", f"closed long 1 micros, 27465.25 -> 27455 (Stop loss), model -22.50, daily -22.50 on {DAY}")
+    else:
+        message("40:00", f"closed long 1 micros, 25000 -> 25005 (FPX1_{sig}), model 8.00, daily 8.00 on {DAY}")
     stage(save("sr_184010.txt", "40:10", marker=sig, held=True), "cal_done")
     logs.append(stop(RID, tag+" 18:41:00.000 ", sig))
     final = save("morning_sr_184100_final.txt", "41:00", frozen=True, marker=sig, held=True)
     st.update(entry_cash=50564.63, cash_series=[["18:30:10",50564.63],["18:40:00",f.cash]])
-    full = "new executions 2, new orders 4\n"
+    count = 3 if r149 else 4
+    if r149:
+        st.update(entry_cash=50564.14, base_exec_ids=sorted(x[9] for x in f.fills[:5]),
+                  cash_series=[["18:29:00",50565.08],["18:30:03",50564.14],["18:30:26",50542.70]])
+    full = f"new executions 2, new orders {count}\n"
     for name,x in zip(("entry", "exit"), f.fills[-2:]):
         st[name] = dict(id=x[9], order_id=x[8], name=x[7], price=str(x[4]))
         full += "   exec "+repr([str(v) for v in x[1:]])+" | time "+str(x[0])+"\n"
     filename = "1218_reconcile_CAL_090000_123.txt"
-    full += "".join("   order " + repr(list(map(str, row))) + "\n" for row in f.orders[-4:])
+    full += "".join("   order " + repr(list(map(str, row))) + "\n" for row in f.orders[-count:])
     put(root / filename, full + "checks: 172, failed 0\n" + OK + "[exit 0]\n")
     put(root / "morning_reconcile_184100.txt", OK + "evidence: /elsewhere/" + filename + "\n")
     stage(final, "stopped")
````

### `checks/drill_samples.py`

````diff
--- a/checks/drill_samples.py
+++ b/checks/drill_samples.py
@@ -14,7 +14,7 @@
 SWITCH = "manual switch present (release only after stopped reconciliation and format-9 update; RECOVERY.md 6)"
 
 
-def account(f, at, opened=False):
+def account(f, at, opened=False, open_delta=39.45):
     f.save(at.isoformat())
     rows = json.loads(read(f.root / "view.json").replace(fx.NAME, "DEMO"))["rows"]
     if opened:
@@ -22,8 +22,8 @@
             order.update(State="Working", Filled="0", **{"Avg. price": "0"})
         rows["Executions"].pop()
         rows["Positions"].append(dict(Instrument=fx.PRODUCT, Side="Long", Quantity="1"))
-        rows["Accounts"][0]["Cash value"] = f"${f.cash-39.45:.2f}"
-    cash = f.cash - 39.45 if opened else f.cash
+        rows["Accounts"][0]["Cash value"] = f"${f.cash-open_delta:.2f}"
+    cash = round(f.cash - open_delta, 2) if opened else f.cash
     view = dict(cash=cash)
     lines = []
     for key, values in rows.items():
@@ -39,6 +39,8 @@
 
 def rows(root, tag, rid, view, stopped, off, remove, archive=None):
     for mode, when in (("off", off), ("remove", remove)):
+        if tag == "ord_multi" and mode == "remove":
+            continue
         original = read(stopped)
         if mode == "remove" and tag != "ord_one":
             original = read(root / "installed.state").replace("files.manual=1", "files.manual=0").replace(
@@ -97,11 +99,12 @@
     return logs, snap
 
 
-def drill_run(root, f, kind, route="flat", *, monday=False, prior=None):
+def drill_run(root, f, kind, route="flat", *, monday=False, prior=None, identity=None):
     d1 = kind == "D1"
     tag = MONDAY if monday else "2026-12-20"
     day = "2026-12-22" if monday else MONDAY
-    build = "v44" if monday else ID[0]
+    build, mvid = identity or (CURRENT if monday else ID)
+    rt, debit = (1.88, .94) if build == "v45" else (1, .45)
     rid, sig = (RID, "FPL1_"+"e"*32) if d1 else ("d"*32, "FPL1_"+"f"*32)
     origin = datetime.fromisoformat(tag + ("T20:00" if monday and not d1 else "T18:30"))
     def t(offset):
@@ -124,20 +127,20 @@
     pre = baseline.rolled(snap, day)
     for file, value in (("history.before", snap), ("pre_first", snap), ("pre_baseline", pre)):
         put(root / (file + ".json"), value)
-    env = dict(EVENING=tag, DAY=day, DRILL_KIND=kind, MVID=ID[1], BUILD=build, H="unused", DH="unused",
+    env = dict(EVENING=tag, DAY=day, DRILL_KIND=kind, MVID=mvid, BUILD=build, H="unused", DH="unused",
                PREV_RUN=prev, PREV_ROUTE="ordinary" if d1 or prior is None else "post_drill",
                DRILL=ct(0)[:5], WINDOW_OPEN=ct(-30), ENTRY_LATEST=ct(180), EXIT_LATEST=ct(900),
                START_BY=ct(-330), END_BY=ct(1800), PACE_UNTIL=ct(-180)[:5], START_BALANCE="50565.08",
                PRE_FLOOR=pre["floor"], PRE_CONFIRMED_PROFIT=pre["confirmedProfit"], PRE_MODEL_PROFIT=pre["modelProfit"],
                PRE_DAY_PNL=pre["dayPnl"], PRE_CASH=pre["cash"], BASE_EXEC=len(pre["exec_ids"]),
-               DRILL_SIDE=1, HOLD_MIN=10, VERIFIED_RT=1, CASH_ONLY=.45, COST="2.00",
+               DRILL_SIDE=1, HOLD_MIN=10, VERIFIED_RT=rt, CASH_ONLY=debit, COST="2.00",
                FAULT_AFTER_SEC=90, CUT_DURATION_SEC=60, RESTART_DOWN_SEC=30, FAULT_MAX_SEC=180 if d1 else 600,
                AUTO_HANDOFF_OPEN="yes")
     put(root / "drill.env", "".join(f"{k}={v}\n" for k,v in env.items()))
     put(root / "workspace_saved.ok", f"preserved_ct={tag}\n")
     put(root / "owner_recovery.ok", f"supervised_ct={tag}\n")
-    logs.extend(s.replace("v43,", build+",").replace("18:30 Chicago", env["DRILL"]+" Chicago")
-                for s in start(rid, f"{t(-1200)}.000 ", True))
+    logs.extend(s.replace("18:30 Chicago", env["DRILL"]+" Chicago")
+                for s in start(rid, f"{t(-1200)}.000 ", True, (build, mvid)))
     def stage(path, label):
         put(path, f"VERDICT {label}: PASS | run {rid}\n")
     def save(offset, label=None, *, filename=None, **kwargs):
@@ -169,11 +172,11 @@
     f.order(target,"Profit target",2,0,1,1,t(close),eid,limit=25020,avg=25020)
     f.fill(order,1,1,25000,sig,0,t(0),True)
     f.fill(target,1,1,25020,"Profit target",1,t(close),False)
-    f.cash = round(f.cash+39, 2)
+    f.cash = round(f.cash+40-rt, 2)
     hist = dict(snapshot(f), lastEod=day, floor=pre["floor"], confirmedProfit=round(f.cash-50565.08, 2),
-                modelProfit=pre["modelProfit"]+38, dayPnl=pre["dayPnl"]+38)
+                modelProfit=round(pre["modelProfit"]+38, 2), dayPnl=round(pre["dayPnl"]+38, 2))
     view, flat = account(f, t(close))
-    _, intact = account(f, t(110), opened=True)
+    _, intact = account(f, t(110), opened=True, open_delta=40-rt+debit)
     put(root / name("tf", 110), intact)
     put(root / name("tf", check+10), intact if opened else flat)
     end = (("D1_OPEN_HELD" if d1 else "D2_OPEN_PROTECTED") if opened
@@ -187,7 +190,7 @@
               exit=None if opened else dict(id=xid, order_id=target, name="Profit target", time=fx.tab(fx.ticks(t(close)))),
               legs=dict(stop=loss,target=target), leg_actions=dict(stop="Sell", target="Sell"),
               check_ok=True, check_rc=0, check_verdict=verdict, post_tf_ok=True, post_open_protected=opened,
-              base_order_ids=pre["order_ids"], base_exec_ids=pre["exec_ids"], entry_cash=round(pre["cash"]-.45,2),
+              base_order_ids=pre["order_ids"], base_exec_ids=pre["exec_ids"], entry_cash=round(pre["cash"]-debit,2),
               shutdown_verified=not d1, fault_valid=True, qualified_outcome=kind,
               check_at=ct(check+8), tf_started=ct(check+10),
               fault_started=ct(120), fault_ended=ct(190), down=t(123).isoformat(),
@@ -257,7 +260,7 @@
                **{k:hist[k] for k in ("confirmedProfit","modelProfit","dayPnl")})
     put(root / "history.json", hist)
     put(root / "replacement.json", rec)
-    math = (f"drill arithmetic: kind {kind} | pre_cash {pre['cash']:.2f} | gross 40.00 | final_cash {f.cash:.2f} | charges 1.00"
+    math = (f"drill arithmetic: kind {kind} | pre_cash {pre['cash']:.2f} | gross 40.00 | final_cash {f.cash:.2f} | charges {rt:.2f}"
             + "".join(f" | new_{k} {hist[k]:.2f}" for k in ("confirmedProfit","modelProfit","dayPnl")))
     put(root / "reconcile_POST.ABC123", f"{math}\nfee_check_ok=True\nREPLACEMENT_JSON: {json.dumps(rec)}\n"
         + f"HISTORY_JSON: {json.dumps(hist)}\nRESULT: RECONCILED\n[exit 0]\n")
````

### `checks/dual_samples.py`

````diff
--- /dev/null
+++ b/checks/dual_samples.py
@@ -0,0 +1,231 @@
+"""Disposable mixed-build evidence. No private files or deployed scripts are used."""
+from datetime import datetime, timedelta
+import hashlib
+import shutil
+
+from kits import BASE, banner, data, read, slots, state, sunday
+from samples import ID, RID, SIGNAL, CONFIG, b8, fx, put, setup_install, snapshot, sr, start, stop
+from cases import fixture, tabs
+from drill_samples import account, drill_run, rows
+
+OLD = "v44", ID[1]
+NEW = "v45", "22222222-3333-4444-5555-666666666666"
+R3 = "c" * 32
+CSV = b"synthetic 3853 rows\n"
+RECON = "new executions 0, new orders 0\nview: DEMO orders 12, executions 7, cash 50542.70\nchecks: 137, failed 0\nRESULT: RECONCILED\n[exit 0]\n"
+ROLLED = dict(confirmedProfit="-22.380000000004657", modelProfit="-22.380000000004657", dayPnl=0, floor=-2000)
+SESSION = ("session 2026-12-21, confirmed cash 50542.70, model -22.38, floor -2000.00, "
+           "room 1977.62, daily 0.00, status trading")
+
+
+def digest(source):
+    return hashlib.sha256(source).hexdigest()
+
+
+def calibration(root, f):
+    f.orders, f.fills, f.cash = f.orders[:9], f.fills[:5], 50542.70
+    for row in f.orders:
+        row[-1] = round(row[-1], 6)
+    t = datetime(2026, 12, 17, 18, 30)
+    close = t + timedelta(seconds=13)
+    f.order("789100", SIGNAL, 0, 1, 1, 1, t, avg=27465.25)
+    f.order("789101", "Stop loss", 2, 4, 1, 1, close, "789100_1", stop=27455.25, avg=27455)
+    f.order("789102", "Profit target", 2, 0, 1, 0, close, "789100_1", limit=27485.25)
+    f.fill("789100", 1, 1, 27465.25, SIGNAL, 0, t, True)
+    f.fill("789101", 1, 1, 27455, "Stop loss", 1, close, False)
+    cal, flat = root / "cal", root / "old-flat"
+    fixture(cal, f, r149=True)
+    for file in list(cal.iterdir()):
+        put(file, read(file).replace("v43", "v44").replace(RID, R3))
+        if "log.sha256=" in read(file):
+            kv, logs = state(file)
+            put(file, read(file).replace(kv["log.sha256"], digest(("\n".join(logs)+"\n").encode())))
+        if file.name.startswith("1216_"):
+            file.rename(flat / file.name.replace("1216_", "1217_"))
+    return state(cal / "morning_sr_184100_final.txt")
+
+
+def swap(root, f, kv, logs):
+    folder, current = root / "swap", root / "current"
+    hb = {k[4:]: v for k, v in kv.items() if k.startswith("hb2.")}
+    marked = {k[4:]: v for k, v in kv.items() if k.startswith("rec.")}
+    clean = dict(marked, confirmedProfit="-22.38", modelProfit="-22.5", dayPnl="-22.5",
+                 status="", recoveryRequired="0", pendingSignal="", pendingDate="")
+    plan = dict(schema="fasteval_record_recovery_plan_v1", day=sunday.CAL, run=R3, pending_signal=SIGNAL,
+                pre_sr=dict(heartbeat=hb, log_count=len(logs), log_sha256=kv["log.sha256"], manual_present=False,
+                            hb_dispatch_utc=hb["dispatchUtc"], hb_audit_utc=hb["lastCompletedAuditUtc"],
+                            nowUtc=kv["nowUtc"], nowUtc2=kv["nowUtc2"]),
+                inventory=dict(expected_orders=12, expected_execs=7, order_ids=sorted(x[0] for x in f.orders),
+                               exec_ids=sorted(x[9] for x in f.fills)),
+                arithmetic=dict(start_cash="50565.08", entry_price="27465.25", exit_price="27455", gross="-20.5",
+                                db_fees="0", final_cash="50542.7", charges="1.88", cal_cost_per_micro="2",
+                                verified_rt="1.88", cash_only="0.94", b8_cost_per_micro="2"),
+                replacement=clean, rollover_preview=dict(from_day=sunday.CAL, to_day=sunday.DAY, floor="-2000",
+                    confirmedProfit="-22.38", modelProfit="-22.38", dayPnl="0", room="1977.62",
+                    status="", liveStatus="trading"))
+    put(folder / "expected_replacement.json", plan)
+    put(current / "12_state_check.txt", "DEMO files now: 5\n[exit 0]\n")
+    put(current / "12_account_check.txt", RECON)
+    for path, when, rec in ((current / "12_retained_sr.txt", "16:30", marked),
+                            (folder / "pre_sr.txt", "17:15", marked), (folder / "post_sr.txt", "17:20", clean)):
+        sr(path, logs, R3, "2026-12-18T"+when, marker=SIGNAL, held=True, override=rec,
+           frozen_at=datetime(2026,12,17,18,41))
+    for stage, letter in (("pre", "a"), ("post", "b")):
+        path = folder / (stage + "_sr.txt")
+        put(path, "record.sha256=" + letter.upper()*64 + "\n" + read(path))
+        tabs(folder / (stage + "_tf.txt"), snapshot(f))
+    put(folder / "post_rows.txt", "DEMO FastEval50K rows: 0 | rows 270\n"
+        "DEMO inventory: [(1, 'VORB Open', 'MNQ MAR27', False)]\nenabled accounts: []\n" +
+        "a"*64 + "\n" + "b"*64 + "\n[exit 0]\n")
+    shutil.copyfile(folder / "post_rows.txt", folder / "m4_rows.txt")
+
+
+def flats(folder, history):
+    logs = list(history)
+    def at(minute):
+        return datetime(2026, 12, 20, 17, minute)
+    def stamp(minute):
+        return str(at(minute)) + ".000 "
+    def save(step, minute, **kw):
+        sr(folder / f"1218_sr_a{step}_170000.txt", logs, rid, at(minute).isoformat(), override=ROLLED, **kw)
+    def begin(minute):
+        pre = start(rid, stamp(minute), identity=NEW)
+        pre.insert(4, stamp(minute) + SESSION)
+        logs.extend(pre)
+    rid = "3"*32
+    begin(3)
+    save(4, 4)
+    request = fx.iso(at(5))
+    put(folder / "1218_a6_manual_on_170500.txt", f"command exit 0\nRequest creation completed at {request} UTC for switch")
+    logs.extend([stamp(5) + "MANUAL ON UTC " + request + " C:\\x\\DEMO.manual, run=" + rid +
+                 ", HOLD, no authored orders until reconciliation and restart",
+                 stamp(5) + "HOLD: manual recovery, all authored order actions disabled until restart (no new entries until restart)"])
+    save(7, 6, held=True, manual=True)
+    logs.append(stop(rid, stamp(8)))
+    save(8, 8, frozen=True, held=True, manual=True)
+    put(folder / "1218_a10_release_171100.txt", "command exit 0\nremoved: DEMO.manual while holding the instance lock | "
+        f"heartbeat still since {fx.iso(at(8))} | gate kept: True | lock kept: True\n")
+    rid = "4"*32
+    begin(14)
+    save(11, 15)
+    logs.append(stop(rid, stamp(18)))
+    save(12, 18, frozen=True)
+    for step in ("5", "9", "12b"):
+        raw = f"1220_reconcile_RECOVERED_FLAT_172000_{len(step)}{ord(step[-1])}.txt"
+        put(folder / raw, RECON)
+        put(folder / f"1218_a{step}_reconcile_172000.txt", "command exit 0\nnew executions 0, new orders 0\n"
+            "checks: 137, failed 0\nRESULT: RECONCILED\nevidence: /elsewhere/" + raw + "\n")
+    put(folder / "1218_a13_remove_172100.txt",
+        "RESULT: old DEMO FastEval50K row removed; rows 271 -> 270; every other row unchanged and off\n[exit 0]\n")
+    return logs
+
+
+def ordinary_run(root, f, history, later=False):
+    folder = root / ("multi" if later else "one")
+    day = "2026-12-23" if later else sunday.DAY
+    rid = "9"*32 if later else fx.RID
+    size = "40" if later else "1"
+    origin = datetime.fromisoformat("2026-12-22T17:02" if later else "2026-12-20T17:40")
+    cfg = dict(CONFIG, DEBIT="0.94", VERIFIED="1.88", MAX_MICROS=size)
+    if not later:
+        for source, target in ((root / "swap/expected_replacement.json", "expected_replacement.json"),
+                               (next((root / "cal").glob("*_reconcile_CAL_*.txt")), "cal_reconcile.txt")):
+            shutil.copyfile(source, folder / target)
+            (folder / target).chmod(0o600)
+    put(folder / "manual_ids.json", {})
+    (folder / "manual_ids.json").chmod(0o600)
+    if not later:
+        put(folder / "sunday.json", sunday.binding(folder, cfg))
+    f.log, f.floor, f.seq, f.debit = list(history), -2000, 0, "0.94"
+    head = start(rid, str(origin) + ".000 ", identity=NEW)
+    head[0] = head[0].split("fees per micro=")[0] + "fees per micro=1.88"
+    head[1] = head[1].replace("MaxMicros 1", "MaxMicros "+size)
+    f.log.extend(head[:4])
+    f.session(origin, day)
+    f.log.extend(head[4:])
+    pin = dict(day=day, run=sunday.digest(rid), history="b"*64, prefix="a"*64, cash=f.cash, floor=f.floor)
+    calendar = {day:"16:00"}
+    for k, v in (("settings", cfg), ("disabled", cfg), ("pin", pin), ("calendar", calendar),
+                 ("attempt", dict(day=day, mvid=NEW[1], config=cfg, start=origin.isoformat()))):
+        put(folder / (k+".json"), v)
+    counts = {slot: dict(entries=0, micros=0, pairs=0, exits=0) for slot in slots.SLOTS}
+    before = len(f.fills)
+    def write(path, key, mode, when):
+        times = [(when+timedelta(seconds=x)).isoformat()+"-06:00" for x in (0, 7)]
+        put(path / "evidence.json", dict(day=day, mode=mode, slot=key, flags=[dict(completed=True, held=False, manualHold=False,
+            stateOk=True, validated=True, recoveryRequired=False)]*2, sampleTimes=times, auditTimes=times, positions=0,
+            working=0, holds=0, faults=0, complete=True, running=True, paired=True, issues=[], slots=counts,
+            comparisons=100, differences=0, lines=len(f.log), logDigest=sunday.digest(f.log), orders=len(f.orders),
+            executions=len(f.fills), pin=pin, reconciled=mode=="ORD", dailyMicros=sum(c["micros"] for c in counts.values()),
+            dailyExecutions=len(f.fills)-before))
+    write(folder, "start", "START", origin)
+    sr(folder / "startup.state", f.log, rid, origin.isoformat(),
+       override=dict(floor=f.floor, modelProfit=f.model, confirmedProfit=f.model))
+    for _, slot, t, mode in slots.due(calendar):
+        path = folder / (day+"_"+slot)
+        path.mkdir()
+        put(path / "due.json", dict(day=day, slot=slot, mode=mode, due=t.isoformat(), observed=t.isoformat()))
+        put(path / "summary.txt", "ORD OK "+slot+"\n")
+        put(path / "sent", (t + timedelta(seconds=30)).isoformat())
+        if slot == "midday":
+            counts[slot] = dict(entries=1, micros=5 if later else 1, pairs=2 if later else 1, exits=2 if later else 1)
+            trade(f, later)
+        write(path, slot, mode, t)
+    snap = dict(snapshot(f), lastEod=day, confirmedProfit=round(f.cash-50565.08,2),
+                modelProfit=round(f.model,2), dayPnl=f.pnl, floor=f.floor)
+    put(path / "history.before.json", snap)
+    put(path / "evidence.json", dict(data(path / "evidence.json"), archive=sunday.digest(snap)))
+    f.log.append(stop(rid, day + " 15:00:00.000 "))
+    when = datetime.fromisoformat(day+"T15:00")
+    sr(folder / "stopped.state", f.log, rid, when.isoformat(), frozen=True,
+       override={k:snap[k] for k in ("confirmedProfit","modelProfit","dayPnl","floor")})
+    rows(folder, "ord_multi" if later else "ord_one", rid, account(f, when)[0], folder / "stopped.state",
+         when, when+timedelta(minutes=2), None if later else snap)
+    if later:
+        masked = folder / "ord_multi_off_state.txt"
+        put(masked, read(masked).replace("order 79", "order [redacted]"))
+        sr(folder / "stopped.state", f.log, rid, (when+timedelta(minutes=1)).isoformat(), frozen_at=when,
+           override={k:snap[k] for k in ("confirmedProfit","modelProfit","dayPnl","floor")})
+    return f.log, snap
+
+
+def trade(f, multi):
+    n, opening = len(f.log), f.cash
+    f.trade(multi=multi)
+    qty = 5 if multi else 1
+    old = f"{f.cash:.2f}"
+    f.cash = round(f.cash - .88*qty, 2)
+    changed = []
+    for line in f.log[n:]:
+        if "USD CashValue" in line:
+            offset = 0 if "#1 " in line else 4
+            for i, debit in enumerate((.35, .54, .55, .94), 1):
+                value = opening - qty * (debit + (.94 if offset else 0))
+                changed.append(line[:24] + f"USD CashValue #{i+offset} {value:.2f} UTC " + line.split(" UTC ")[1])
+            if offset:
+                changed.append(line.replace("#2 ", "#9 ").replace(old, f"{f.cash:.2f}"))
+        else:
+            changed.append(line.replace(old, f"{f.cash:.2f}").replace("execution sequence 1","execution sequence 4")
+                           .replace(" sequence 2,", " sequence 9,").replace(f"real profit {float(old)-50565.08:.2f}",
+                                                                         f"real profit {f.cash-50565.08:.2f}"))
+    f.log[n:] = changed
+
+
+def mixed(root, f, later=False):
+    for name in ("old", "old-flat", "cal", "swap", "current", "flat", "one", "multi", "run_D1_20261221", "run_D2_20261221"):
+        (root / name).mkdir()
+    setup_install(root / "old", b"old", CSV, OLD, "1217")
+    setup_install(root / "current", b"current", CSV, NEW, "1218")
+    kv, logs = calibration(root, f)
+    swap(root, f, kv, logs)
+    prior = ordinary_run(root, f, flats(root / "flat", logs))
+    post = drill_run(root / "run_D1_20261221", f, "D1", "open", monday=True, prior=prior, identity=NEW)
+    final, _ = drill_run(root / "run_D2_20261221", f, "D2", "open", monday=True, prior=post, identity=NEW)
+    args = ["--install", str(root / "current"), "--flat", str(root / "flat"), "--cal", str(root / "cal"),
+            "--cal-install", str(root / "old"), "--cal-flat", str(root / "old-flat"), "--swap", str(root / "swap"),
+            "--b8", str(b8(root,"1.88","0.94")), "--ordinary", str(root / "one"), sunday.DAY,
+            "--drill", str(root / "run_D1_20261221"), "--drill", str(root / "run_D2_20261221")]
+    if later:
+        ordinary_run(root, f, final, later=True)
+        args += ["--ordinary", str(root / "multi"), "2026-12-23"]
+    return args
````

### `checks/test_review.py`

````diff
--- a/checks/test_review.py
+++ b/checks/test_review.py
@@ -13,6 +13,7 @@
 sys.path.insert(0, str(HERE))
 import review
 import kits
+import dual_samples as dual
 from cases import fixture
 from ordinary import ordinary
 from receipts import calibration, installed, rehearsal
@@ -182,6 +183,117 @@
                         ("v44",[pair,cleared,cleared]), ("v44",[pair.replace("live Status=Connected","live Status=?"),cleared])):
             with self.assertRaises(ValueError):
                 kits.startup(rows+tail, b, True)
+
+    def mixed(self, later=False):
+        # Only the two test-source pins and synthetic CSV digest are substituted.
+        for mock in (patch.dict(kits.PINS, v44=dual.digest(b"old"), v45=dual.digest(b"current")),
+                     patch("receipts.CSV_HASH", dual.digest(dual.CSV))):
+            mock.start()
+            self.addCleanup(mock.stop)
+        args = dual.mixed(self.root, self.db(), later)
+        # Use the original argument vocabulary for the positive control on both
+        # implementations. The previous collector must actually see the two builds.
+        index = args.index("--swap")
+        swap = self.root / "swap"
+        nested = self.root / "flat/swap"
+        swap.rename(nested)
+        rc, result = self.run_kit(args[:index] + args[index+2:])
+        nested.rename(swap)
+        self.assertEqual(rc, 1)  # still missing demonstrations
+        for key in ("I", "F", "C", "O", "ONE", "MID", "D1", "D2", "HAND", "G3", "L04", "B7"):
+            self.assertEqual(result[key], review.OK, key)
+        self.assertEqual(result["LOT"], review.OK if later else review.NO)
+        self.assertEqual(result["TIME"], review.NO)
+        self.assertEqual(self.run_kit(args), (rc, result))
+        return args
+
+    def rejected(self, args, key):
+        rc, result = self.run_kit(args)
+        self.assertEqual((rc, result[key]), (2, review.BAD))
+        self.assertNotEqual(set(result.values()), {review.BAD})  # no invocation failure
+
+    def mutate(self, args, key, path, old, new):
+        file = self.root / path
+        original = kits.read(file)
+        self.assertIn(old, original)
+        put(file, original.replace(old, new))
+        self.rejected(args, key)
+        put(file, original)
+
+    def test_v45_mixed_install_and_archives(self):
+        args = self.mixed()
+        for name, replacement in (("--cal-install", "current"), ("--install", "old"),
+                                  ("--cal-flat", "flat"), ("--flat", "old-flat")):
+            altered = list(args)
+            altered[altered.index(name)+1] = str(self.root / replacement)
+            self.rejected(altered, "F" if "flat" in name else "I")
+        for name in ("--cal-install", "--cal-flat"):
+            index = args.index(name)
+            self.rejected(args[:index] + args[index+2:], "C")
+        self.mutate(args, "I", "current/target.env", "v45", "v46")
+        self.mutate(args, "I", "old/target.env", "1217", "1218")
+        self.mutate(args, "I", "current/10_eval_base_output_verified.txt", "v45", "v44")
+        self.mutate(args, "I", "old/10_eval_extreme_output_verified.txt", "v44", "v45")
+        with patch.dict(kits.PINS, v45="unapproved"):
+            self.rejected(args, "I")
+        legacy = self.root / "other"
+        legacy.mkdir()
+        setup_install(legacy, b"other", dual.CSV)
+        with patch.dict(kits.PINS, v43=dual.digest(b"other")):
+            args[args.index("--cal-install")+1] = str(legacy)
+            self.rejected(args, "I")
+
+    def test_v45_transition_proof_and_predecessors(self):
+        args = self.mixed()
+        self.mutate(args, "C", "cal/cal.env", "2"*32, "4"*32)
+        self.mutate(args, "C", "cal/cal.env", "BASE_EXEC=5", "BASE_EXEC=7")
+        self.mutate(args, "C", "cal/state.json", '["18:30:03", 50564.14]', '["18:30:03", 50565.08]')
+        self.mutate(args, "C", "cal/morning_sr_184100_final.txt", "#3 50564.53", "#3 50564.52")
+        self.mutate(args, "I", "current/12_state_check.txt", "now: 5", "now: 0")
+        self.mutate(args, "I", "current/12_retained_sr.txt", "files.manual.gate=1", "files.manual.gate=0")
+        self.mutate(args, "F", "swap/post_sr.txt", "rec.modelProfit=-22.5", "rec.modelProfit=-22.38")
+        self.mutate(args, "F", "swap/post_rows.txt", "b"*64, "c"*64)
+        self.mutate(args, "F", "flat/1218_sr_a11_170000.txt", "3"*32, "8"*32)
+        self.mutate(args, "F", "flat/1218_sr_a7_170000.txt", "2026-12-21", "2026-12-22")
+        self.mutate(args, "O", "one/startup.state", "4"*32, "2"*32)
+        self.mutate(args, "O", "one/startup.state", "rec.modelProfit=-22.380000000004657", "rec.modelProfit=-22.37999")
+        self.mutate(args, "D2", "run_D2_20261221/drill.env", dual.NEW[1], dual.OLD[1])
+        (self.root / "swap/post_sr.txt").unlink()
+        self.rejected(args, "F")
+
+    def test_v45_burst_totals_bounds_and_corrections(self):
+        args = self.mixed()
+        prior = "run_D1_20261221/prior.state"
+        # Final balances and the independent account archive still agree in each mutation.
+        for old, new in (("#4 50541.76", "#4 50541.77"), ("#8 50540.82", "#8 50540.83"),
+                         ("#3 50542.15", "#3 50542.19"), ("#6 50541.22", "#6 50541.22001"),
+                         ("#4 50541.76 UTC 2026-12-21T17:35:00.0000000Z",
+                          "#4 50541.76 UTC 2026-12-21T17:35:00.0050001Z"),
+                         ("#5 50541.41", "#5 50542.70"), ("#9 50544.82", "#9 50544.83"),
+                         ("execution sequence 4", "execution sequence 3")):
+            self.mutate(args, "O", prior, old, new)
+
+    def test_v45_later_independent_history(self):
+        args = self.mixed(later=True)
+        self.mutate(args, "O", "multi/ord_multi_off_state.txt", "9"*32, fx.RID)
+        self.mutate(args, "O", "multi/stopped.state", "log.sha256=", "log.sha256=1")
+        put(self.root / "multi/2026-12-23_midday/history.before.json",
+            kits.read(self.root / "run_D1_20261221/history.before.json"))
+        self.rejected(args, "O")
+
+    def test_v45_c4_and_extra_banner(self):
+        with patch.dict(kits.PINS, v45=dual.digest(b"current")):
+            lines = start(identity=dual.NEW)
+            pair = STAMP + ("connection update Status=Connecting, PriceStatus=Connecting, PreviousStatus=Disconnected, "
+                            "PreviousPriceStatus=Disconnected, live Status=Connected, live PriceStatus=Connected, deferred=True")
+            clear = STAMP + "connection confirmed, deferred update cleared"
+            self.assertTrue(kits.startup(lines[3:] + [pair, clear], "v45", True))
+            for tail in ([pair], [clear], [pair, clear, clear], [pair.replace("live Status=Connected", "live Status=?"), clear]):
+                with self.assertRaises(ValueError):
+                    kits.startup(lines[3:] + tail, "v45", True)
+            for extra in (dual.OLD, dual.NEW):
+                with self.assertRaises(ValueError):
+                    kits.segment(lines + [STAMP + kits.banner(*extra)], RID, kits.banner(*dual.NEW), False)
 
     def test_no_trade_day_and_interrupted_slot(self):
         logs, snap = ordinary_day(self.root, self.db(), slot=None)
````

### `checks/compare_previous.py`

````diff
--- a/checks/compare_previous.py
+++ b/checks/compare_previous.py
@@ -1,4 +1,4 @@
-"""Run the unchanged baseline and the new regression cases with its parsers."""
+"""Run the original offline suites, then the current tests against the old checker."""
 from pathlib import Path
 import shutil
 import subprocess
@@ -8,14 +8,17 @@
 here = Path(__file__).resolve().parent
 bot = here.parents[1]
 with tempfile.TemporaryDirectory(dir=here) as scratch:
-    # The old adapter resolves the adjacent kits relative to its own file.
-    # Its original suite creates scratch directories beside itself, too.
-    base = Path(scratch)
-    for name in ("cal_fe", "ord_fe", "drills", "rehearsal_fe", "session_off"):
-        (base / name).symlink_to(bot / name, target_is_directory=True)
-    old = base / "impl_readiness"
-    shutil.copytree(bot / "prev/impl_readiness", old)
+    # The supplied prev/bot contains only impl_readiness. Copy adjacent kits
+    # so Path.resolve() in startup_pin and the installer tests stays in this tree.
+    base = Path(scratch) / "prev/bot"
+    shutil.copytree(bot.parent / "prev/bot/impl_readiness", base / "impl_readiness")
+    for name in ("cal_fe", "ord_fe", "drills", "rehearsal_fe", "session_off", "install_fe", "impl_recrec"):
+        shutil.copytree(bot / name, base / name, ignore=shutil.ignore_patterns("run_*", "__pycache__"))
     python = [sys.executable, "-IB"]
-    subprocess.run([*python, old / "checks/test_review.py"], check=True)
+    review_test = "impl_readiness/checks/test_review.py"
+    for test in (review_test, "install_fe/tests/test_flat_env.py"):
+        subprocess.run([*python, test], cwd=base, check=True)
     if "--original-only" not in sys.argv:
-        sys.exit(subprocess.call([*python, here / "regressions.py", old]))
+        for name in ("test_review.py", "samples.py", "dual_samples.py", "cases.py", "drill_samples.py"):
+            shutil.copyfile(here / name, base / "impl_readiness/checks" / name)
+        sys.exit(subprocess.call([*python, review_test], cwd=base))
````

### `RUN.md`

````diff
--- a/RUN.md
+++ b/RUN.md
@@ -1,14 +1,24 @@
 # Evening review
 
-Run this offline review on Monday 21 Dec night after the session completes the drills, performs the verified session-off inspection for each row and finishes stopped reconciliation, settlement and restoration. Keep the adjacent install, rehearsal, calibration, ordinary, drill and session_off kits in place. Use Python 3.10+ on Linux with the standard library and America/Chicago zone data. No installation, network, desktop access, shell wrappers, guard operations or account credentials are needed. The review reads files and prints fixed IDs, verdicts and counts only.
+Run this offline review on Monday 21 Dec night after the session completes the drills, performs the verified session-off inspection for each row and finishes stopped reconciliation, settlement and restoration. Keep the adjacent install, rehearsal, calibration, ordinary, drill, impl_recrec and session_off kits in place. Use Python 3.10+ on Linux with the standard library and America/Chicago zone data. No installation, network, desktop access, shell wrappers, guard operations or account credentials are needed. The review reads files and prints fixed IDs, verdicts and counts only.
 
 ## Prepare the inputs
 
-1. Use Thursday 17 Dec's v44 install and rehearsal directories. The one loaded module ID from `install_fe/10_loaded_mvid.txt` must match flat, calibration, ordinary and both drills. Preserve the original Analyzer seed through review. The FastFunded install moves to Wed 23 Dec. Keep the retained source, target and pins, step 5/9/10 files including both CSVs, and exactly one matching TAG set of the flat step files. Use the matching archive if staging has already replaced target.env. Confirm the original step receipts and compiler manifest under procedure F.
+**Scope.** Current qualification is v45 on the owner's simulated DEMO account. The session fills the pending v45 SHA-256 in `checks/kits.py` only after R161 confirms the reviewed bytes, unchanged type-4 calibration behavior and unchanged format-9 record and settlement contract. Verify provider, account, contract and fee applicability privately. If any condition is open, withhold the pin. A hash supplied by a run folder cannot approve a build.
+
+1. Keep **two** installation and rehearsal sets. Select the Thursday v44 archive with `--cal-install` and `--cal-flat` (TAG 1217, trading date Dec 18). Select Friday's retained v45 installation and Sunday's recovered flats with `--install` and `--flat` (TAG 1218, trading date Dec 21). Each needs its own target, pins, tagged source, step 5/9/10 evidence including both Analyzer CSVs, original first-attempt seed and exactly one matching flat set. The two loaded MVIDs must differ. Preserve the compiler manifests and full receipts for procedure F. Never reseed or substitute a disk MVID.
 2. Select the masked calibration run with `--cal`. Its `morning_reconcile_*.txt` points to a full `MMDD_reconcile_CAL_HHMMSS_PID.txt` in that same calibration run folder. `cal_fe/cal_morning.sh` passes this folder as `CAL_EVIDENCE_DIR`. The tool uses only the constrained basename under `--cal`. Supply the affirmative R149 report with `--b8` whenever reviewing calibration, ordinary or drill evidence. Its unique final fee verdict must match the signed B8 round turn, entry debit and model cost. The run folder must contain the original successful SRs, stage verdicts, TF and stopped receipts. Multiple final attempts require review of all attempts. Preserve the originals and use an unambiguous reviewed set.
 3. Include **every** ordinary run since calibration. For each give the last reviewed **trading date**, in Chicago time, from the independent schedule and stop timeline. A future week in calendar.json is fine. Never shorten the interval to hide a missed check. Each included open date needs all due claims, including the last ORD even on a zero-trade day. Keep the original private permissions on Sunday's plan, CAL detail and manual IDs. Preserve `sunday.json`, the complete `startup.state`, the dated JSON, summaries, `sent` receipts, final archive, both session histories and all failed claims.
 4. Include each drill directory in the same history chain. Retain the ordinary `startup.state` for D1 P3. The first drill needs the full `prior.state` taken after the ordinary stop, the two PREs and `history.before.json` from the reconciled final ORD. Keep all fault markers, raw masked reconciliations and the verified installed record. The review orders drills by `(EVENING, DRILL)`. On one evening only D1 followed by a later D2 qualifies. Require completed D1 shutdown and settlement, D1's exact run ID as D2's predecessor, `post_drill`, D1's verified `history.json` as D2's `history.before.json`, and matching terms, manual IDs and cash. Keep Monday's original sibling names. D2 also needs consent, the stopped and process evidence, D1's `d1_complete.json`, D2's `d2_start.json` and both extra-HOLD files if D1 used HOLD. Completion and start must both precede 19:15 CT. Do not source any env file. Resolve duplicate, missing or interrupted attempts with the owner before drawing conclusions.
 5. Use the [Monday checklist](READINESS.md#monday-checklist) for the HOLD, bracket, installer, release, removal and restoration receipts. Have the private independent evidence for procedures A–F available. Never export a raw log, database, account identifier, unmasked tab or key into this folder or a report.
+
+## Evidence for the transition
+
+- Friday A1 precedes the swap. Keep the retained step-12 inventory result `12_state_check.txt` with `DEMO files now: 5` and final `[exit 0]`, the full masked stopped read `12_retained_sr.txt` and `12_account_check.txt`. Require the original marked R3, same log and frozen heartbeat, retained gate and lock and no manual switch.
+- For ACCOUNT and the three TAG 1218 FLAT reconciliations, preserve the full masked result showing zero new activity, 12 orders, 7 executions, cash 50542.70, zero failed checks and successful exit. If the step file is a summary, retain its referenced full result beside it. The basename uses CT date 1218 for ACCOUNT and 1220 for Sunday FLAT. Each step must have its own receipt. Keep the private mapping to the underlying jobs. These are the input conventions for the retained kits. Missing receipts block review. Never edit an original to match them.
+- Select the **successful stopped swap** with `--swap DIR` or retain its private copy at `--flat`'s `swap/` subdirectory. Verify the wrapper's exit 0 and four console lines ending in `VERDICT RECORD_RECOVERY: PASS` privately. Keep `expected_replacement.json`, `m4_rows.txt`, both `pre_sr.txt` and `post_sr.txt` including record hashes, both TFs and `post_rows.txt`. The review replays the offline post-verifier. Never rerun the swap for evidence.
+- Verify the Sunday pre-A2 checks privately. Require A2–A13 with exactly two empty-schedule runs. A4 rolls the replacement forward once. Preserve A12's complete second stopped history through the delayed ordinary start. Confirm the single enable and startup checks completed before the first eligible signal. Compare Sunday’s private plan and CAL detail byte for byte with the selected originals and verify the original manual IDs.
+- Decision 25 waives only the independent emergency route portion of P7 for Monday's simulated drills. Document the waiver, supervision markers, all eight drill suites and remaining controls. Live G4 still needs separate independent emergency access.
 
 ## Commands
 
@@ -23,16 +33,18 @@
 ```bash
 python3 -IB checks/review.py \
   --install ../install_fe --flat ../rehearsal_fe \
+  --cal-install ../archive_1217/install_fe --cal-flat ../archive_1217/rehearsal_fe \
   --cal ../cal_fe/run_20261217 \
+  --swap ../impl_recswap/recswap/receipt-EXAMPLE \
   --b8 ../../../2026-12-08-per-future/reports/R149_cal_evidence.md \
   --ordinary ../ord_fe/run_20261220_one 2026-12-21 \
   --drill ../drills/run_D1_20261221 \
   --drill ../drills/run_D2_20261221
 ```
 
-Omit `--cal-install` and `--cal-flat` for this run. Separate archive paths must verify the same v44 loaded identity.
+For the later Tuesday session add `--ordinary ../ord_fe/run_20261222_multi 2026-12-23` only after the actual one-micro fill, reconciliations, D1 and D2 settlements and the Wednesday shutdown. Verify a fresh seven-day calendar starting with Dec 23 as the first open date and confirm the loaded module after restart. Monday's D1 PRE cannot cover later activity. Preserve the later run's own complete masked `stopped.state` taken after switch-off, its `ord_multi_off_*` receipts and manual IDs, and `2026-12-23_midday/history.before.json` with the ORD archive digest. The switch-off receipt redacts numeric IDs. The independent full read must have its exact log hash and extend D2's installed history. The later database terms must retain the settled D2 archive. Only switch-off applies to this row.
 
-The tool accepts a single installation chain for ordinary runs and drills. Do not combine unrelated state histories. The source code for parsers always comes from the adjacent kits. The paths passed as evidence are data only. The review never invokes the watch, controller, desktop reader, installer, reconciler jobs or any drill action. It replays the local state evaluators for flat and calibration, P3 on saved startup reads and the bracket view checks. It compares the saved drill state verdicts and evidence. It never executes code or follows tool paths from a run folder.
+The CLI requires the approved v44-to-v45 transition for ordinary runs and drills. Historical self-contained replays provide no current qualification. Do not combine unrelated state histories. The source code for parsers always comes from the adjacent kits. The paths passed as evidence are data only. The review never invokes the watch, controller, desktop reader, installer, reconciler jobs or any drill action. It replays the local state evaluators for flat and calibration, P3 on saved startup reads and the bracket view checks. It compares the saved drill state verdicts and evidence. It never executes code or follows tool paths from a run folder.
 
 ## Read the result
 
@@ -44,10 +56,10 @@
 |---|---|---|
 | 2 | At least one ATTENTION | Check the evidence for the first affected supporting row. A failed dependency also marks dependent items. If every row is attention, check invocation, Python, timezone data and adjacent parser availability. Review failed attempts independently. |
 | 1 | No automated contradiction, at least one non-size observation still NOT EXERCISED | Record missing events. A reported-commission or zero-debit model can leave L04 here. Document inapplicability only after B8. No supplied evidence also exits 1. |
-| 0 | Automated observations complete except any size-only or historical cases | Finish every MANUAL duty. Exit 0 grants no authorization. Only the owner can give the go for the first live trade. |
+| 0 | No blocking automated finding for this scope. Size-only and historical cases may remain open | Finish every MANUAL duty. Exit 0 grants no authorization. Only the owner can give the go for the first live trade. |
 
 RESOLVED covers the stated evidence only. A single bad run dominates later success. The tool reserves NOT EXERCISED for absent observations and routes. If an entire required run is omitted it remains a gap. A supplied but incomplete or failed run gets ATTENTION. Pre-fault closure requires stopped review and provides no drill credit. When the original bracket closes during acknowledgment or before the first independent open view, a verified recovery may still resolve D1 or D2. HAND stays NOT EXERCISED unless another drill demonstrates it. MANUAL stays pending until reviewed privately. `pending-review` counts manual, attention and missing observations except unexercised size-only or separate historical routes. Counts include related source rows and are not a defect count.
 
-The ordinary kit stores aggregates and digests. The checker joins the masked pre-drill SR to the run digest, uses the PRE order and execution term maps and rechecks each trade. Masking changes log bytes. It cannot independently reproduce the raw prefix or history hashes from a masked SR or prove object identity, unobserved callback timing, replay completeness or continuous protection. Verify the original evidence chain privately. A failed ordinary join can affect many rows at once. Check the matching install, first PRE, complete calendar, daily ORD, adverse summaries, original order history and cash sequence in that order.
+The ordinary kit stores aggregates and digests. For Sunday the checker joins the masked pre-drill SR to the run digest, uses the PRE order and execution term maps and rechecks each trade. For Tuesday it uses the later evidence above. Masking changes log bytes. It cannot independently reproduce the raw prefix or history hashes from a masked SR or prove object identity, unobserved callback timing, replay completeness or continuous protection. Verify the original evidence chain privately. A failed ordinary join can affect many rows at once. Check the matching install, first PRE, complete calendar, daily ORD, adverse summaries, original order history and cash sequence in that order.
 
 Complete B8 by hand against the preserved database evidence even when C and L04 are resolved. Finish the manual timelines and sign the applicability and approval rows last. Record the size and route restrictions for every unseen variant. Keep one micro withheld wherever a required demonstration or explicit approval is unresolved. Nothing in this folder changes any account, strategy, service, monitor or deployment.
````

### `READINESS.md`

````diff
--- a/READINESS.md
+++ b/READINESS.md
@@ -11,7 +11,7 @@
 
 ## Evidence key
 
-Paths below are relative to `bot/`. Use the same build, module and run throughout a claim. Preserve separate install sets if calibration predates an upgrade. Work from private offline copies.
+Paths below are relative to `bot/`. Keep the build, loaded module and full run identity fixed within each chain. Decisions 27–30 permit one transition. The session may pin the reviewed v45 hash only after R161 confirms unchanged calibration and record behavior. Recheck the same simulated provider, account, contract and fee configuration. Any other mismatch blocks qualification. Work from private offline copies.
 
 | Key | Kept evidence |
 |---|---|
@@ -23,14 +23,26 @@
 | D-set | Each `drills/run_D*_*/` including P-set, drill.env, state.json, complete SRs and TFs, fault and duration markers, accepted check, handoff evidence, post files, `reconcile_POST.*`, history, replacement, installed.state and restoration evidence. |
 | Independent | Kept provider statements, terminal order and execution views, recovery timeline, separate control route, owner decisions and monitoring qualification. Inspect locally. If unavailable, record the gap. |
 
+### Historical measurement and current qualification
+
+| Scope | Required continuity |
+|---|---|
+| Historical v44 | TAG 1217 install → v44 flat R1 → v44 flat R2 → marked R3 on trading date Dec 18. Keep the five baseline executions, nine baseline orders and original loaded MVID. Use the two explicit calibration archive arguments in RUN.md. |
+| Stopped transfer | Friday v45 installation step 12 retains the marked R3. Complete the verified stopped swap afterward, before any enable. Preserve all 17 fields, original account, start 50565.08, floor −2000, format 9 and FundedVersion 10. The replacement clears the marker and retains Dec 18 with confirmed −22.38, model and daily −22.50. Match the pre/post hashes, identical stopped log, heartbeat, 12 orders, 7 executions and 50542.70 cash. |
+| Current v45 | TAG 1218 install with a new loaded MVID → Sunday A2–A13 → delayed one-micro ordinary run → Monday D1 → D2. A4 rolls all four dates to Dec 21 once, with confirmed and model −22.38, daily 0 and room 1977.62. A11 and ordinary retain that state. Require exactly three stopped runs before A4, five after A12 and six starts at ordinary startup. The clean v45 R2 immediately precedes ordinary. |
+| Later size review | Require a completed one-micro fill, settled drills, independent post-restart module confirmation and a fresh calendar. For Dec 23 join D2's installed prefix and settled terms to the separate full masked stopped SR, final ORD database archive and multi switch-off views specified in RUN.md. Monday PRE ends before the drills. Missing later evidence cannot demonstrate LOT, PART or RESID. |
+
+The original B8 samples are starting cash 50565.08, entry cash 50564.14 and final cash 50542.70. Keep them separate from the nine timestamped raw postings. Each side posted 0.35, 0.19, 0.01 and 0.39, then the stop settled gross −20.50. The measured DEMO settings are VerifiedRoundTurn **1.88**, CashOnlyEntryPerMicro **0.94** and CostPerMicro **2**. A calibration stop supplies no ordinary liquidation credit.
+
 ## Monday checklist
 
 Run the review after the session completes the drills and performs the verified session-off inspection. **Exit 0 leaves manual duties and grants no authorization.** Only the owner can give the go for the first live trade. For each step check the successful command status, exact current-run verdict and matching fresh receipts. Match the full run, trading date, Chicago times and attempt tag privately. Retain failed attempts. A poll, watch, POST or transport return code alone proves nothing about qualification.
 
 - [ ] **Calibration and B8.** Match B6, the exact NORMAL cal_done verdict, B7 `morning_done`, final `RESULT: ALL CHECKS PASSED`, stopped SR and CAL detail to the signed review. Check the unique final `RESULT: FEE MODEL VERIFIED:` line in `R149_cal_evidence.md`. Require positive VerifiedRoundTurn, measured CashOnlyEntryPerMicro and CostPerMicro **2.00** throughout the signed B8, swap plan, ordinary settings and both drill environments. Monday uses cash-only posting. Stop on execution-reported fees. Finish B4 by hand.
-- [ ] **Sunday start and P3.** Match the successful swap and Sunday re-verification privately. Keep `expected_replacement.json`, `cal_reconcile.txt`, `manual_ids.json` and `sunday.json`. Replay the saved `startup.state` against the loaded MVID, pin and stopped history. Require full-ID `diag_conn.py` success with `CONNECTING AT START: no` or the single cleared v44 pair in F. D2 P3 uses D1's accepted pre-fault clean_restart SR. Never substitute a later stopped read.
+- [ ] **Sunday start and P3.** Match the successful swap and Sunday re-verification privately. Keep `expected_replacement.json`, `cal_reconcile.txt`, `manual_ids.json` and `sunday.json`. Replay the saved `startup.state` against the loaded MVID, pin and stopped history. Require full-ID `diag_conn.py` success with `CONNECTING AT START: no` or the cleared v45 C4 pair in F. D2 P3 uses D1's accepted pre-fault clean_restart SR. Never substitute a later stopped read.
 - [ ] **Ordinary shutdown.** Check morning, night, open and midday at 08:31, 08:35, 11:20 and 14:35 CT. Match each `ORD OK <slot>` to timely `due.json`, `evidence.json` and `sent`. Require morning before 08:37, night before 08:44, final reconciliation and the digest of `2026-12-21_midday/history.before.json`. Verify timer retirement independently. Compare both `ord_one_{off,remove}_history.json` views and D1’s unchanged copy to the archive. Verify the first PRE before rollover.
-- [ ] **Fault and END.** Check both supervision markers, P1–P7 including independent emergency control, ROW READY, enable, ARMED, qualified trade, READY and timed fault under the drill runbook. Require `SIMULATION CONNECTED` for D1 or `D2 restart verified` for D2 and bound markers through `fault_ended.txt`. Match the successful state check and account view to `check_at` and `tf_started` in `state.json`. Both must fall within the watch's 90-second decision window. Match `watch.log` END to POST. Accept only D1_FLAT, D1_OPEN_HELD, D1_OPEN_UNHELD, D2_FLAT_BRACKET or D2_OPEN_PROTECTED on their respective routes. D1_OPEN_HANDOFF is a HOLD code.
+- [ ] **Monday P7.** Record decision 25's waiver of the independent-route portion for the Dec 21 simulated drills only. Verify all eight drill suites, supervision markers and other controls. The waiver expires with this scope. It supplies no live G4 or independent emergency evidence.
+- [ ] **Fault and END.** Check both supervision markers, P1–P7, ROW READY, enable, ARMED, qualified trade, READY and timed fault under the drill runbook. Require `SIMULATION CONNECTED` for D1 or `D2 restart verified` for D2 and bound markers through `fault_ended.txt`. Match the successful state check and account view to `check_at` and `tf_started` in `state.json`. Both must fall within the watch's 90-second decision window. Match `watch.log` END to POST. Accept only D1_FLAT, D1_OPEN_HELD, D1_OPEN_UNHELD, D2_FLAT_BRACKET or D2_OPEN_PROTECTED on their respective routes. D1_OPEN_HANDOFF is a HOLD code.
 - [ ] **Open route only.** Match `hold.request`, the single `hold_*.txt` creation receipt, switch and `handoff.json` with actual `authorized_ct`. Require D1's running `sr_*.txt.handoff_ack.txt` and its marked SR or D2's verified stopped control with disabled row, frozen heartbeat and switch installed after shutdown. Preserve independent manual-route receipts for private review if no watch acknowledgment exists. Replay every contiguous `bracket/state_N.txt`, `state_N.verdict` and `view_N.txt` through **BRACKET CLOSED**. Confirm the original fill and cancelled sibling against POST. Never infer intervention from OPEN alone.
 - [ ] **Session off and settlement for each drill.** Match the tagged `SESSION OFF OK: <tag>`, inspection, `ALL RUNS STOPPED`, frozen run and flat account histories. Check `post_done`, `post_summary.txt` ending in `RESULT: ALL CHECKS PASSED`, current SR, TF, `post_reconcile_*.txt`, `reconcile_POST.*`, `fee_check_ok=True`, final `[exit 0]`, `history.json` and `replacement.json`.
 - [ ] **Record, release and removal.** Check `record_install/before.txt`, `record_install/readback.state`, sole `DRILL INSTALL VERIFIED` in `record_install/result.txt` and the independent `installed.state`. Match run, pending signal, stopped log, heartbeat, hashes, fields and timing. Verify the archive privately. For a switch require the summary's A10 count and digest, `release.private`, 20-second still check, exclusive removal and retained gate and lock. Check exact `ROW REMOVED OK: <tag>`, tagged removal and inventory receipts, 270 rows disabled, sole expected VORB row and final P6 `No drill rows. All 270 rows off.`
@@ -45,9 +57,9 @@
 
 | ID | Observation | One | Evidence and exact check for resolved | Not exercised or attention detail |
 |---|---|---|---|---|
-| I | Installed evaluation identity and regressions | Prerequisite | I-set. Retained source SHA-256 equals target, pin and reviewed corrected v43 or v44. Require rewrite and exit zero, valid DLL hash and file MVID, matching snapshot prefixes and success. First baseline seed and both verified outputs give the same build and loaded MVID. Both metadata checks pass, log scans acquired with zero relevant errors, both comparisons identical over 3,853 rows with zero differences and matching CSV digest. | No install gives no credit. A staged target over older outputs, stale seed or wrong CSV is attention. Finish G1 separately. |
-| F | Flat handoff, release and restart | Prerequisite | F-set. Replay the kit's flat_start, handoff_ack with A6 UTC, stopped r1 with A7 audit, clean_restart after R1 and stopped r2 with A11 audit. Require extending histories, three zero-activity reconciliations, locked removal with gate and lock kept, and row removal. | No flat run leaves the prerequisite open. A frozen heartbeat without its own valid stop fails. |
-| C | Stopped calibration consistency | Prerequisite | C-set plus F-set. Check B3 follows A11, B5 normal and no watch intervention. Replay scheduled start, cal_done and stopped r3. Require morning pass, off, stopped, flat, CAL detail bound to two fills and three or four orders. Compare charge components, prices, quantities, IDs, cash series and arithmetic as in B8 below. | No calibration stays open. Unexplained cash, changed evidence or an emergency route needs attention. Arithmetic alone cannot sign B8. |
+| I | Installed evaluation identity and regressions | Prerequisite | I-set. Retained source SHA-256 equals target, pin and the reviewed pin for each of historical v44 and current v45. Require the retained-state step-12 proof for v45. Require rewrite and exit zero, valid DLL hash and file MVID, matching snapshot prefixes and success. First baseline seed and both verified outputs give the same build and loaded MVID. Both metadata checks pass, log scans acquired with zero relevant errors, both comparisons identical over 3,853 rows with zero differences and matching CSV digest. | No install gives no credit. A staged target over older outputs, stale seed or wrong CSV is attention. Finish G1 separately. |
+| F | Flat handoff, release and restart | Prerequisite | F-set. Replay historical flat_start and recovered A4 against the full accepted stopped prefix, handoff_ack with A6 UTC, stopped r1 with A7 audit, clean_restart after R1 and stopped r2 with A11 audit. Require extending histories, three zero-activity reconciliations, locked removal with gate and lock kept, and row removal. | No flat run leaves the prerequisite open. A frozen heartbeat without its own valid stop fails. |
+| C | Stopped calibration consistency | Prerequisite | v44 C-set plus archived v44 F-set. Check B3 follows stopped A12 R2, B5 normal and no watch intervention. Replay scheduled start, cal_done and stopped r3. Require morning pass, off, stopped, flat, CAL detail bound to two fills and three orders for R149. Compare charge components, prices, quantities, IDs, cash series and arithmetic as in B8 below. | No calibration stays open. Unexplained cash, changed evidence or an emergency route needs attention. Arithmetic alone cannot sign B8. |
 | O | Complete ordinary observations and settlement | Yes | O-set plus P-set. Recompute due slots from the actual calendar, require every claim within three minutes, exact OK, advancing fresh audit pairs, no flags, holds, faults, positions, working orders or differences. Last check every day must reconcile. Match daily entries, micros, pairs and exits to each retired signal using the kit's trade checks on P-set. | Clean zero-trade coverage can resolve this row only. Lost slots, missing PRE, ledger differences or interrupted claims require attention. |
 | ONE | Filled ordinary trade at the one-micro cap | Yes | O-set and P-set. Size setting and preamble both one, one entry fill, one closing fill, balanced cash and retirement in O. | No fill or only a larger cap leaves this open. Wrong quantity fails. |
 | OPEN | Type 2 VORB | Yes | ONE in the open slot with the kit's actual cutoff and deadline. | No open fill stays open. A reservation alone is insufficient. |
@@ -71,7 +83,7 @@
 | L01 | Contradictory replacements, disappearing attachments, simultaneous amendments | Yes | O/P, C and D plus provider lifecycle trace. Use inventory procedure A. Establish each replacement's predecessor, account attachment, immutable terms and fill continuity across the managed call. | No replacement or simultaneous change leaves that variant open. Two owners, disappearing live leg or contradictory terms need attention. |
 | L02 | Historical aliases disappearing independently | Yes, including old orders | P and both D histories plus successive TFs. Use A for every formerly visible ID and alias separately through retirement. Require a documented successor or terminal explanation for each disappearance. | Stable inventories alone leave alias disappearance open. An unexplained missing canceled ID, changed history or inferred alias match fails. |
 | L03 | Split entry debits, intermediate gross and multiple partial postings | Split/gross yes, partial closes no | C, O/P, D and B8. Use B for every intermediate value and match each change to the corresponding credited quantity and provider posting sequence. Require separate signed disposition for split, gross and multiple partial paths. | Absent variants remain open. An unclassified movement, gross treated as net, or a later correction masking an earlier gap requires attention. |
-| L04 | Cash-only entry debit below configured aggregate | Yes for positive cash-only debit | O/P plus C and D fee comparison. Check every observed entry amount against pre-cash minus actual filled units times the verified debit. Require the precise aggregate before the closing callback. Reject a short debit even by one cent despite later full posting. | Reported fees, zero debit or no applicable fills leave the positive branch unexercised. Missing positive proof or inconsistent sums fail. The code's upper bound is insufficient. |
+| L04 | Cash-only entry debit below configured aggregate | Yes for positive cash-only debit | O/P plus C and D fee comparison. Require every fee burst to debit monotonically within the credited quantity and finish within 5 ms of its first change. Require the exact full entry debit before the first exit. Reject a short burst even by one cent despite later settlement. | Reported fees, zero debit or no applicable fills leave the positive branch unexercised. Missing positive proof or inconsistent sums fail. The code's upper bound is insufficient. |
 | L05 | Fee or service change after last sample | Yes | C, O/P, D and independent terminal records. Use B and C below to compare last successful queries, dispatch, later callbacks, both final views, and subsequent PRE or statement. Explain all late corrections before accepting. | No change observed leaves this interval a monitoring condition. Unknown service state, fee amendment or stale authority at dispatch fails. |
 | L06 | Concurrent callbacks and recovery after refusal | Yes | O/P and D timeline plus callback trace. Use C to establish actual overlap, exact refused call, retained reservation, authority and recovery without duplicate action. | No overlap or no refusal leaves each missing branch open. Lost callback, repeated unverified action or uncertain ownership fails. |
 | L07 | Competitive protective, FPX and platform fills | Yes, competing exits can reverse one | O/P, D, terminal provider timeline. Use C for every competing exit. Verify signed exposure at each event, final sibling and any platform-close disposition and independent flatness. | A single clean exit or sequential partial exits prove no race. Excess, reversal, two credited closes against one unit or missing final status fails. |
@@ -87,7 +99,7 @@
 |---|---|---|---|---|
 | G1 | Corrected source, assembly, loaded identity and installed regressions | Prerequisite | I and F plus procedure F. Match actual corrected source to installed-assembly receipt, installed snapshot, first loaded module, both Analyzer runs, flat, ordinary and drill starts. | No complete chain remains open. Original reviewed v43, a reseeded module or mismatched archive fails. |
 | G2 | Settle applicable later items, especially cash and competitive fills | Prerequisite | Review L01–L12, H1–H7, R2–R4 and B rows against actual events. Record each variant, evidence and signed one-micro disposition. Require verified B8 and independent protection against remaining reachable hazards. | No blanket exception for rare cases. Withhold if applicable risk lacks evidence, mitigation or explicit review. Keep size-only items conditional. |
-| G3 | Conditional startup decision C4 | Yes | F, C, O/P and D clean reads. Apply the shared grammar per full run, before fault injection. A clear startup passes. A scheduled v43 deferral fails. For v44 allow only the documented reported Connecting pair while both live values remain Connected, cleared once before activity. | Missing route stays open. Unknown/truncated read, adverse service, orphan, late or renewed clearance, connection HOLD or reused clearance fails. Follow the P3 distinction below. |
+| G3 | Conditional startup decision C4 | Yes | F, C, O/P and D clean reads. Apply the shared grammar per full run, before fault injection. A clear startup passes. A scheduled v43 deferral fails. For v44 and v45 allow only the documented reported Connecting pair while both live values remain Connected, cleared once before activity. | Missing route stays open. Unknown/truncated read, adverse service, orphan, late or renewed clearance, connection HOLD or reused clearance fails. Follow the P3 distinction below. |
 | G4 | Non-DEMO monitoring, exclusive intervention and independent emergency recovery | Prerequisite | D, HAND and separately retained qualification for the intended monitor, operator and independent route. Apply D and E. Require matching account, settings, alerts and demonstrated independent recovery while the primary path is unavailable. | Simulation alone leaves this open. A second operator, unavailable independent access, untested alert or ambiguous authority blocks use. |
 | G5 | Explicit full real-money approval | Prerequisite | Owner's decision record after G1–G4, R5 and B8 review. Verify date, exact reviewed build, intended account and route privately, cap of one, verified settings, restrictions, owner assent and required full-review approval. | No explicit approval means no trade. Code, DEMO or purchase approval, silence or an expired or different scope never qualifies. |
 
@@ -129,9 +141,9 @@
 1. Match C-set B3 through B7 by trading date, run, marker and execution IDs. Confirm the starting flat view, correct contract, two connected services, advancing audits, nine orders, five executions and starting cash 50,565.08. Verify the scheduled long one, stop 40 ticks, target 80, ten-minute hold, cost 2 and both verification inputs −1. Verify cal_done, the expected commission HOLD alone, and only the kit's narrowly timed overnight cleanup exception. Compare the stopped 17-field record, marker, inventory and log identity across both observations. Confirm the final stopped recovery decision independently.
 2. Use the preserved database evidence, including raw Orders and Executions rows from the stopped CAL job and independent archived database extract. Privately match by account, instrument, execution and order IDs against B4 tabs, B5 callbacks, B7 views and subsequent PRE. Require numeric nonnegative Commission and Fee separately. Check execution times, direction, entry/exit flags, quantity, tick prices, weighted order average and terminal OCO. Check callback commissions as observed and any later amendment. Never treat a missing component as zero.
 3. Verify signed long one before protected coverage, correct stop and target, exactly one attributed exit application, signed zero after application and before booking, then booking and commission HOLD. Check the target limit or better, execution versus order update times, every cash sequence index, realized model and absence of any late duplicate application. These address R132 F5/F6 and R134 §§3.6–3.7.
-4. In cents, calculate gross as two dollars per MNQ point times signed exit proceeds less signed entry cost. For the calibration long, gross equals twice exit minus twice entry. Compute total charges as pre-cash plus gross minus settled cash. Compute entry debit as pre-cash minus the first confirmed post-entry, pre-exit cash. Cross-check each logged USD update, cached sample, TF, both stopped views at least 15 seconds apart and the next independent opening value. Trace gross-before-net, reversals, split debits and corrections individually. Missing entry observation cannot establish a cash-only debit.
+4. In cents, calculate gross as two dollars per MNQ point times signed exit proceeds less signed entry cost. For the calibration long, gross equals twice exit minus twice entry. Compute total charges as pre-cash plus gross minus settled cash. Compute entry debit as pre-cash minus the first confirmed post-entry, pre-exit cash. For a split burst use the complete debit before exit. Cross-check each logged USD update, cached sample, TF, both stopped views at least 15 seconds apart and the next independent opening value. Trace gross-before-net, reversals, split debits and corrections individually. Missing entry observation cannot establish a cash-only debit.
 5. The Monday ordinary kit stops on reported charges. For historical comparisons of reported charges, sum Commission plus Fee per unique fill, require the sum to explain total charges and the entry components to explain entry debit. CashOnlyEntryPerMicro is −1. For cash-only, require zero reported components, a positive independently verified round turn and an observed entry debit between zero and the round turn inclusive. Do not assume half. Reject overlap, unexplained cash or a provider charge schedule inconsistent with the evidence. Require positive VerifiedRoundTurn per filled micro and the signed CostPerMicro of 2.00. Compare all O settings/readbacks and the drill fee settings. Retain the signed B8 calculation. CAL's POSTING UNVERIFIED warning remains meaningful.
-6. For ordinary partials, let F be credited filled units, X credited closed units, D the approved entry debit and R the round turn. From pre-cash add realized signed gross and subtract `(F − X) × D + X × R` for cash-only, or actual cumulative reported charges for the reported model. At final settlement subtract `F × R` exactly once. Compare every intermediate event and cached value before each authorization, including a one-cent shortfall later corrected. Check daily/model P&L separately using CostPerMicro, the session reset to confirmed profit and the rolled floor. Multiple distinct partial postings need their own explanations.
+6. For ordinary partials, let F be credited filled units, X credited closed units, D the approved entry debit and R the round turn. From pre-cash add realized signed gross and subtract `(F − X) × D + X × R` for cash-only, or actual cumulative reported charges for the reported model. At final settlement subtract `F × R` exactly once. Compare every intermediate event and cached value before each authorization, including a one-cent shortfall later corrected. Check daily/model P&L separately using CostPerMicro, the session reset to confirmed profit and the rolled floor. Use the I179 provisional 5 ms fee-burst limit, measured on raw UTC timestamps at 100 ns precision. Confirm this limit against the reviewed v45 before pinning. Gross can settle separately after the full exit fee. A single net posting must match exactly. Equal observations cannot reset the clock. Reject restorations, unexplained corrections and incomplete debits. Use exact cents for cash and fees. Only round-trip record representations may differ by less than 0.000000001. Multiple distinct partial postings need their own explanations.
 
 ### C. Reconstruct request and callback order
 
@@ -147,12 +159,12 @@
 
 ### F. Bind installed evidence and the startup decision
 
-Use the retained TAG for each installation. Compare the corrected source bytes to the reviewed pin and compiler manifest and require installed-assembly compiler receipt with zero errors, warnings and exit code. Original v43 beginning `77744951` does not qualify. Corrected v43 begins `f46772fd`. The reviewed v44 successor begins `5457cd1b` and carries C4 per R153 and backlog 8. Match step 4 placement, step 5 DLL and step 9 full snapshot, picker, first Analyzer attempt and both actual metadata, queue, property and error-window checks. Verify step 12 and A2, A3, A8, A11, A12 and A13 row receipts. The file MVID is recorded separately. The first loaded Analyzer MVID controls all subsequent start comparisons.
+Use the retained TAG for each installation. Compare the corrected source bytes to the reviewed pin and compiler manifest and require installed-assembly compiler receipt with zero errors, warnings and exit code. Original v43 beginning `77744951` does not qualify. Corrected v43 begins `f46772fd`. The reviewed v44 successor begins `5457cd1b` and carries C4 per R153 and backlog 8. Match step 4 placement, step 5 DLL and step 9 full snapshot, picker, first Analyzer attempt and both actual metadata, queue, property and error-window checks. Verify step 12 and A2, A3, A8, A11, A12 and A13 row receipts. The file MVID is recorded separately. The first loaded Analyzer MVID controls start comparisons within its own chain. Confirm v45 inherits C4 and verify R161 before relying on R149. Preserve both original seed trios.
 
-For P3 read each complete accepted startup interval from its own preamble through first successful check. Reconcile against retained diag_conn results. Unknown, startup HOLD or adverse report fails. For earlier builds the calibration runbook requires “no” at A4 and A11 and scheduled starts. A qualifying pair on earlier empty-schedule tests establishes the need for C4. Verify the v44 resolution on its own set. Exclude planned faults from startup. Never combine a clearance from another run.
+For P3 read each complete accepted startup interval from its own preamble through first successful check. Reconcile against retained diag_conn results. Unknown, startup HOLD or adverse report fails. For earlier builds the calibration runbook requires “no” at A4 and A11 and scheduled starts. A qualifying pair on earlier empty-schedule tests establishes the need for C4. Verify v44 and v45 separately on their own sets. Exclude planned faults from startup. Never combine a clearance from another run.
 
 For B7 the ordinary kit's stored digests cannot recover masked lines. Backlog 7 now records the maintenance fix as done. The current `ord_fe/state_eval.py` and `impl_livewatch/live_watch/live_eval.py` both reject a later version banner. Verify the versions actually used against the archived receipts. The ordinary kit has cases for appending a second banner at startup, appending one at a later observation and accepting a legitimate closed predecessor. This offline scan covers the supplied intervals independently of monitor version. Record missing deployed coverage under G4. No kit changes are made here.
 
 ## Source index
 
-The source letters refer to `2026-12-08-per-future/reports/` under the project root. L and G follow `R144_fasteval_live40.md` §§2.2 and 4 in order. H follows `R140_fasteval_live38.md` “Later batch before real money”. R follows `R143_fasteval_live39.md` §5, with its calibration and ordinary prerequisites in C, B4 and G1. B is `NOTES/BACKLOG_before_real_money.md` rows 1b, 1d, 2, 4 and 7. R144 §2.1 governs the corrected ordinary cash model. R153 and the deployed kit runbooks supply the subsequent v44 startup rule.
+The source letters refer to `2026-12-08-per-future/reports/` under the project root. L and G follow `R144_fasteval_live40.md` §§2.2 and 4 in order. H follows `R140_fasteval_live38.md` “Later batch before real money”. R follows `R143_fasteval_live39.md` §5, with its calibration and ordinary prerequisites in C, B4 and G1. B is `NOTES/BACKLOG_before_real_money.md` rows 1b, 1d, 2, 4 and 7. R144 §2.1 governs the corrected ordinary cash model. R153 supplies the v44 startup rule inherited by v45. I179 §2.6 and §5 item 9 cover the dual-chain review.
````

### `TEST_RESULTS.txt`

````diff
--- a/TEST_RESULTS.txt
+++ b/TEST_RESULTS.txt
@@ -1,143 +1,78 @@
-FastEval50K implementation readiness
-Local synthetic verification on 17 Dec 2026
+FastEval50K DEMO readiness, I179 section 2.6 and section 5 item 9
+17 December 2026, Python 3.12.3, offline local files only
 
-Working directory
-/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_readyfix
+Before, from prev/bot
+  python3 -IB impl_readiness/checks/test_review.py
+  python3 -IB install_fe/tests/test_flat_env.py
 
-The commands below used only the local copies and disposable synthetic files.
-No network, desktop, watcher, provider job, strategy or installer was run.
-These tests grant no authorization and do not qualify the actual session.
+Direct attempts could not run any tests. The supplied prev/bot contains only
+impl_readiness. The first command lacked cal_eval (exit 1). The second lacked
+the installer test file (exit 2). No files were added to prev/.
 
-Before-run setup
+Reproducible before and regression comparison, from bot/
+  python3 -IB impl_readiness/checks/compare_previous.py
 
-The direct command python3 -IB prev/impl_readiness/checks/test_review.py
-could not import cal_eval because the adjacent kits are one level higher.
-The comparison helper copies prev/impl_readiness unchanged into a disposable
-directory under impl_readiness/checks with links to the adjacent reference
-kits. This also keeps the old suite's temporary writes out of prev/.
-It runs the original suite, then runs the new tests with the old review,
-parsers and documents. Both versions get the same synthetic evidence.
+The helper creates a disposable prev/bot under impl_readiness/checks, copies
+the unchanged previous readiness tree and supplies the missing adjacent kits
+from bot/. It runs the two commands above there. A first baseline run using
+links to adjacent parsers produced the same totals. For the comparison, actual
+copies keep imports relative to the disposable tree.
 
-Before, original suite only
-$ python3 -IB impl_readiness/checks/compare_previous.py --original-only
-synthetic checks 31 failed 0
-Exit 0
+  Original readiness       112 run, 112 passed, 0 failed, exit 0
+  Original flat environment 15 run,  15 passed, 0 failed, exit 0
 
-Before, original suite and new cases
-$ python3 -IB impl_readiness/checks/compare_previous.py
-synthetic checks 31 failed 0
-regressions and controls 81 failures 77 errors 0
-Exit 1 as expected. All 77 regressions failed by assertion.
-All four controls passed. The individual failures are listed below.
+Next the helper copies only the new test driver and synthetic sample builders
+into that disposable tree. It reruns the readiness command on the previous
+checker. The comparison command propagates this expected nonzero result.
+  Extended readiness       117 run, 112 passed, 5 failed, exit 1
+    test_v45_c4_and_extra_banner
+    test_v45_burst_totals_bounds_and_corrections
+    test_v45_later_independent_history
+    test_v45_mixed_install_and_archives
+    test_v45_transition_proof_and_predecessors
 
-After, full suite
-$ python3 -IB impl_readiness/checks/test_review.py
-synthetic checks 112 failed 0
-Exit 0
+After, from bot/
+  python3 -IB impl_readiness/checks/test_review.py
+  synthetic checks 117 failed 0
+  117 passed, exit 0
 
-After, new cases alone
-$ python3 -IB impl_readiness/checks/regressions.py
-regressions and controls 81 failures 0 errors 0
-Exit 0
+  python3 -IB install_fe/tests/test_flat_env.py
+  Ran 15 tests
+  OK
+  15 passed, exit 0
 
-After, no evidence supplied
-$ python3 -IB impl_readiness/checks/review.py
-50 item lines plus the following summary
-SUMMARY  resolved=0  not-exercised=26  manual=24  attention=0  pending-review=41  inspect=-  EVEN EXIT 0 REQUIRES MANUAL REVIEW  NO AUTHORIZATION
-Exit 1 as expected for missing observations.
+Total after = 132 passed, 0 failed. An intermediate installer run exposed
+a fixture default that captured v43 too early. Reading the configured identity
+at call time fixed it. Both suites were rerun after the correction.
 
-Breakdown                         Cases   Before failed   After failed
-Original review                      31               0              0
-I169 R1                               4               4              0
-I169 R2                              50              50              0
-I169 R3                               7               7              0
-I169 R4                              15              15              0
-Session language and checklist        1               1              0
-Controls                              4               0              0
-Total                               112              77              0
+The five new methods include positive controls and individual adverse edits.
+The previous checker sees the mixed-build control with its original argument
+vocabulary. Current controls also exercise --swap explicitly. Only synthetic
+source pins and the synthetic CSV hash are substituted. The simulated review
+returns 1 with no ATTENTION and incomplete demonstrations. The negative cases
+require 2 and an affected row, excluding a general invocation failure.
 
-The 31 original methods retain their names. Their updated synthetic inputs
-include the current receipts. The isolated ordering test substitutes the
-admission helper. The new chain tests exercise actual admission logic.
-The combined control supplies a synthetic installed identity and exercises
-the remaining offline parsers including a zero-trade Monday. It checks that
-ONE is still unexercised and B4 stays manual.
+Local historical check from the workspace root
+cd bot
+python3 -IB - <<'PY'
+import sys
+from pathlib import Path
+sys.path.insert(0,'impl_readiness/checks')
+import receipts,transition,kits
+c, f = Path('../private/run_20261217'), Path('../private/rehearsal_fe_1217')
+i = ('v44',kits.read(Path('install_fe/10_loaded_mvid.txt')).strip())
+r = receipts.rehearsal(f,'1217',i)
+a = receipts.calibration(c,f,i,r)
+assert (*a,2) == receipts.signed_fees(Path('../private/R149_cal_evidence.md'))
+transition.historical(c,f,i,r,a)
+print('Historical flats, stopped R3, sampled cash, raw components and R149 fee comparison passed')
+PY
 
-Individual failures on the unchanged copy, all passing on the edited copy
-FAIL test_documents_session_and_receipts
-FAIL test_r1_acknowledgment_race_preserves_recovery
-FAIL test_r1_equal_authorization_time
-FAIL test_r1_no_independent_intact_view
-FAIL test_r1_post_claims_intact_after_database_exit
-FAIL test_r2_ack_absent
-FAIL test_r2_ack_different_run
-FAIL test_r2_archive_missing
-FAIL test_r2_authority_too_early
-FAIL test_r2_bracket_altered_leg
-FAIL test_r2_changed_daily_balance_before_rollover
-FAIL test_r2_changed_remove_history
-FAIL test_r2_changed_sunday_plan
-FAIL test_r2_d1_completion
-FAIL test_r2_d1_verdict
-FAIL test_r2_d2_cannot_be_first
-FAIL test_r2_d2_restarted_process
-FAIL test_r2_d2_start_binding
-FAIL test_r2_defer_d2_veto
-FAIL test_r2_deferred
-FAIL test_r2_dispatch_failed
-FAIL test_r2_extra_decision
-FAIL test_r2_extra_decision_without_request
-FAIL test_r2_extra_hold_request
-FAIL test_r2_install_log
-FAIL test_r2_install_result
-FAIL test_r2_install_run
-FAIL test_r2_late_completion
-FAIL test_r2_late_start
-FAIL test_r2_missing_hold_approval
-FAIL test_r2_missing_preinstall
-FAIL test_r2_missing_release
-FAIL test_r2_missing_restore
-FAIL test_r2_missing_startup
-FAIL test_r2_missing_view
-FAIL test_r2_missing_zero_probe
-FAIL test_r2_no_restore_after_abort
-FAIL test_r2_off_history_run
-FAIL test_r2_off_verdict
-FAIL test_r2_open_last_view
-FAIL test_r2_p3_diagnostic_adverse
-FAIL test_r2_readback_digest
-FAIL test_r2_reject_changed_pre_roll_floor
-FAIL test_r2_release_unlocked
-FAIL test_r2_remove_inventory
-FAIL test_r2_remove_switch_still_present
-FAIL test_r2_reservation
-FAIL test_r2_stale_installed_state
-FAIL test_r2_startup_prefix_collision
-FAIL test_r2_stopped_control
-FAIL test_r2_timer_receipt
-FAIL test_r2_unknown_p3
-FAIL test_r2_unmatched_calibration
-FAIL test_r2_unvalidated_predecessor
-FAIL test_r2_wrong_closing_execution
-FAIL test_r3_ambiguous_b8
-FAIL test_r3_internal_ordinary_cost
-FAIL test_r3_no_signed_b8
-FAIL test_r3_positive_reported_rt
-FAIL test_r3_signed_cost
-FAIL test_r3_signed_rt_without_ordinary
-FAIL test_r3_zero_calibration_rt
-FAIL test_r4_cal_wrong_current_end
-FAIL test_r4_conflicting_exit
-FAIL test_r4_conflicting_post_run
-FAIL test_r4_exit_zero
-FAIL test_r4_extra_fee_verdict
-FAIL test_r4_failed_verdict
-FAIL test_r4_late_morning
-FAIL test_r4_missing_paired_view
-FAIL test_r4_missing_sent
-FAIL test_r4_no_post_done
-FAIL test_r4_stale_a10
-FAIL test_r4_stale_check
-FAIL test_r4_stale_slot
-FAIL test_r4_stale_watch_end
-FAIL test_r4_wrong_paired_view
+Result
+Historical flats, stopped R3, sampled cash, raw components and R149 fee comparison passed
+
+The historical check uses the retained loaded module and both flat runs.
+It does not assert a full installed review. The supplied installer copy lacks
+both Analyzer CSVs. The approved v45 pin is intentionally pending R161.
+No remote machine, deployment, strategy, desktop, transport or live evidence
+was used. Exit 0 conveys no trading authorization.
````
