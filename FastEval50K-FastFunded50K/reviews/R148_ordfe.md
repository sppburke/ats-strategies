# Ordinary DEMO kit review — v43

**Ready after the fixes below.** The principal defect is a deterministic false alarm on normal trading sessions. I also reproduced missed order and connection anomalies, and false alarms on legitimate repeated callbacks.

The review was read-only and offline. No agents, network access, desktop jobs, timer installations or strategy actions were used.

## 1. Scope

**Pass.** All 23 delivered files are accounted for in `DELTA.md`, including the tests and documentation.

| Component | Independent comparison |
|---|---|
| Configuration and save | Both retain the approved 46-property sequence. The ordinary settings, fee inputs and diagnostic reductions match the delta. |
| Enable | The only difference from R139's `fp_3_enable_cal.py` is redaction of other account labels. |
| Inspection | The obsolete switching implementation was removed. The approved inspection remains. |
| Notice recognition | Identical to the extracted R138 and R139 predicates. |
| Log grammar | Byte-identical to both approved copies. |
| Reconciliation | The complete grid reader, frozen baseline, material comparisons and repeated account/database comparisons retain their approved implementations. |
| Controller, evaluator and schedule | Substantial new implementations, explicitly identified in the delta. |

The supplied v43 source matches the stated SHA-256. Both copies of `DELTA.md` are identical.

I found no concealed behavioral change in a copied file. The defects below concern the new evaluation logic and residual diagnostic output.

## 2. Safety

**Pass on intervention containment.** Privacy needs the small correction in F5.

- No monitoring path switches a row off, submits or cancels an order, closes a position, requests a HOLD, removes a manual switch or acknowledges a dialog.
- The supervised setup deliberately presses New Strategy OK after verifying the settings. The enable workflow retains the approved notice acknowledgment.
- `fp_3_enable.py:320–321` refuses `desired=False` before reaching the click. Its apparent rollback call cannot dispatch an OFF click.
- Database access uses `mode=ro` and SELECT queries. Account inspection changes window placement, focus and selected tabs only.

All six desktop jobs have their timeout on line one.

| Job | Timeout |
|---|---:|
| Configure | 1,200 s |
| Save disabled row | 180 s |
| Enable | 570 s |
| Confirmation | 100 s |
| Inspect | 570 s |
| Observe/reconcile | 300 s |

The controller checks anticipated guard overlap, the external guard is checked again by the transport, and the masked pipeline uses `pipefail`. The kit introduces no encoded PowerShell payload.

The deployed guard, masker and transport are external dependencies absent from the review pack. Their native behavior and internal command construction remain unverified.

## 3. Timing and reconciliation

The normal schedule agrees with v43's slot constants, entry cutoffs and exit deadlines.

| Check | Entry cutoff CT | Flat deadline CT | Check CT |
|---|---:|---:|---:|
| Morning | — | 08:30 | 08:31 |
| Strategy 6 | 08:00 | 08:30 | 08:35 |
| VORB | 10:30 | 11:15 | 11:20 |
| VBreak2 | 14:15 | 14:30 | 14:35 |

The inclusive morning guard is handled correctly. A 12:15 close produces an 11:45 midday cutoff, 12:14 flat deadline and 12:19 reconciliation.

The signed-fill arithmetic, two-dollar point value, separation of actual fees from modeled cost, 17-field format-9 record, four trading dates and daily floor calculation agree with v43, subject to F1.

The existing evaluator correctly detected the supplied HOLD, additional fault, stale and stalled heartbeat, changed run, working order, open position, adverse connection and reconciliation cases. The additional cases below exposed gaps.

The timer uses a persistent absolute-path service, run-specific locking and per-slot claims. Repeated installation, contiguous calendar extension, conflicting dates, weekends, closed dates, interrupted claims and missed checks behaved as intended.

## 4. Required fixes

These are the only required changes. The patches below use the supplied file versions. I tested their combined effect in memory and checked that the unified diff applies cleanly.

### F1 — Same-day reconciliation causes false alarms

**`ord_fe/state_eval.py:452–460`**

V43 calls `Reconcile(date)` before an eligible entry at line 2650. A successful reconciliation writes another session record at lines 5349–5350. Only a change of trading date invokes `BeginDay` and resets daily profit.

The evaluator currently advances the floor, resets the model and daily profit, and appends another trading date for every session record.

I reproduced the failure for both sizes and fee models. A single additional legitimate pre-entry reconciliation causes `session history`. Following an earlier trade, it also produces incorrect balance findings.

```diff
--- a/ord_fe/state_eval.py
+++ b/ord_fe/state_eval.py
@@ -454,8 +454,10 @@
             day, *numbers = parse(SESSION, line)
-            if sessions:
-                floor = max(floor, min(balance - BASE - 2000, 100))
-            model, daily = balance - BASE, 0
-            need(trading_day(stamp(line)) == day and amounts(numbers, [balance, model, floor, model - floor, 0]),
-                 "session balances")
-            sessions.append(day)
+            if not sessions or day != sessions[-1]:
+                if sessions:
+                    floor = max(floor, min(balance - BASE - 2000, 100))
+                model, daily = balance - BASE, 0
+                sessions.append(day)
+            room = min(model, balance - BASE) - floor
+            need(trading_day(stamp(line)) == day and
+                 amounts(numbers, [balance, model, floor, room, daily]), "session balances")
         if text.startswith("recovery marker"):
```

### F2 — Repeated callbacks and unmatched order evidence

**`ord_fe/state_eval.py:357–360, 443–472`**

V43 explicitly accepts consistent terminal callbacks after retirement at lines 3186–3210 and consistent duplicate execution callbacks at lines 3640–3670.

The evaluator reports these as orphan activity. Conversely, I obtained `ORD OK` with each of the following additions to otherwise clean evidence.

- An FPX settlement without a corresponding order.
- An FPX settlement reporting the wrong executed quantity.
- An additional unmatched FPX refusal.
- An unmatched pending exit, duplicate execution identifier or retained working order.

Accept previously matched, unchanged callbacks, keeping conflicting callbacks disqualifying. Check the additional outcome forms against the actual reservation.

```diff
--- a/ord_fe/state_eval.py
+++ b/ord_fe/state_eval.py
@@ -358,2 +358,19 @@
                 for l in lines if re.match(r"FPX\S* (?:returned|submission uncertain)", l[24:])]
+    attempts = {o.name: o for o in others if o.name.startswith("FPX")}
+    need(len(returned) <= 2, "exit attempts")
+    for t in texts:
+        if t.startswith("FPX"):
+            name, _, result = t.partition(" ")
+            o = attempts.get(name)
+            need(o and (result == f"returned order {o.id}" or
+                        result == f"settled, terminal={o.filled} executed={o.filled}" or
+                        (o.status == 1 and result.startswith("refused, "))), "exit outcome")
+        elif t.startswith("pending "):
+            need(any(t == f"pending {x.id} awaiting entry executions" for x in exits), "pending exit")
+        elif t.startswith("retaining account evidence "):
+            name, oid, status, n = re.fullmatch(
+                r"retaining account evidence (.+?) (\S*) (\w+) filled (\d+)", t).groups()
+            need(any(o.name == name and (not oid or oid == o.id) and int(n) <= o.filled and
+                     (status not in TERMINAL or (DBSTATE[o.status] == status and int(n) == o.filled))
+                     for o in group), "unpaired order")
     initial = order_events(lines, group, signal)
@@ -443,2 +460,3 @@
     EVIDENCE["slots"] = {k: dict(entries=0, micros=0, pairs=0, exits=0) for k in SLOTS}
+    seen_ids, repeats = set(), set()
     sessions = []
@@ -451,2 +469,15 @@
         text = line[24:]
+        if text.startswith("execution "):
+            seen_ids.add(parse(EXEC, line)[0])
+            if text in repeats:
+                continue
+            repeats.add(text)
+        elif text.startswith("duplicate execution "):
+            need(text.removeprefix("duplicate execution ") in seen_ids, "unpaired execution")
+        elif text.startswith("order "):
+            ev = parse(ORDER_EVENT, line)[:-1]
+            if ev[0] and ev[4] in TERMINAL:
+                if ev in repeats:
+                    continue
+                repeats.add(ev)
         if text.startswith("session "):
@@ -471,3 +502,3 @@
         elif text.startswith(("submitting ", "entry return ", "execution ", "applied ", "retired ", "closed ",
-                              "cash expected ", "cash confirmed ", "order ", "FPX")):
+                              "cash expected ", "cash confirmed ", "order ", "FPX", "pending ", "retaining account evidence ")):
             issue("orphan trade event")
```

Also close the reverse database-link check. I reproduced a successful START with a prior execution whose order was missing from both views.

```diff
--- a/ord_fe/demo_reconcile2.py
+++ b/ord_fe/demo_reconcile2.py
@@ -227,2 +227,3 @@
     ok("unique database execution IDs", len(db_exec) == len(ex)); ok("unique database order IDs", len(db_orders) == len(od))
+    ok("every execution has an order", all(str(r[8]) in db_orders for r in ex))
     ok("5 baseline executions present", BASE_EXEC <= db_exec, sorted(BASE_EXEC - db_exec))
```

### F3 — Late settlement can escape the post-slot check

**`ord_fe/state_eval.py:319, 345, 350`**

A night position still open at 08:35, closed at 08:36 and inspected at 08:37 received `ORD OK night`. The three-minute start tolerance permits this delayed inspection. The ledger currently bounds activity only by retirement.

Cap order and execution evidence at the scheduled post-slot check, retaining the existing two-second tolerance and the five-minute settlement allowance.

```diff
--- a/ord_fe/state_eval.py
+++ b/ord_fe/state_eval.py
@@ -319,2 +319,3 @@
     submitted = stamp(lines[1])
+    by = min(stamp(lines[-1]), after_guard(flat + 5 * MINUTE)) + TOL
     need(marker == (signal, cutoff.isoformat()) and deadline == flat.isoformat() and
@@ -344,3 +345,3 @@
              (not xs or same(o.average, sum(x.qty * x.price for x in xs) / o.filled, 1e-6)) and
-             submitted - TOL <= local_ticks(o.ticks) <= stamp(lines[-1]) + TOL, "order evidence")
+             submitted - TOL <= local_ticks(o.ticks) <= by, "order evidence")
         for x in xs:
@@ -349,3 +350,3 @@
                  (x.entry, x.exit) == ((1, 0) if o == entry else (0, 1)) and
-                 submitted - TOL <= local_ticks(x.ticks) <= stamp(lines[-1]) + TOL and
+                 submitted - TOL <= local_ticks(x.ticks) <= by and
                  (o != entry or local_ticks(x.ticks) < cutoff), "execution terms")
```

### F4 — A reported previous connection loss can escape detection

**`ord_fe/state_eval.py:170`**

The shared approved grammar deliberately ignores the two previous-status fields. I reproduced `ORD OK` with an in-run update reporting a previous `ConnectionLost` and presently connected services.

Keep the approved grammar unchanged. Add this ordinary-run check after watchdog startup.

```diff
--- a/ord_fe/state_eval.py
+++ b/ord_fe/state_eval.py
@@ -170,2 +170,6 @@
     need(not conn_problems(segment, scheduled=True), "connection")
+    for line in logs[watchdog + 1:]:
+        m = CU_RE.fullmatch(line)
+        if m and "ConnectionLost" in m.group(3, 4):
+            issue("connection")
     need(not any(c_mn(l) or c_dr(l) for l in logs[lo:]), "manual or drill")
```

### F5 — Remove private values from failure diagnostics

The normal monitoring evidence is appropriately restricted. Three inherited UI failure paths can still send an unexpected account selection or arbitrary window titles into the box output stream. The local DEMO substitution does not cover arbitrary other account identifiers. The external masker's coverage cannot be established from this pack.

Remove the values at source while preserving the exact approved interruption recognizer.

```diff
--- a/ord_fe/fp_1_configure_v18.py
+++ b/ord_fe/fp_1_configure_v18.py
@@ -122,3 +122,3 @@
                     return got
-                raise RuntimeError("item %r selected but the value reads %r" % (text, got))
+                raise RuntimeError("selection readback mismatch") from None
     try: el.collapse()
--- a/ord_fe/fp_2_press_ok_v18.py
+++ b/ord_fe/fp_2_press_ok_v18.py
@@ -289,3 +289,3 @@
         if new:
-            raise Stop(f"new NinjaTrader window(s) left open after OK: {new!r}; save unconfirmed")
+            raise Stop("new window after OK, save unconfirmed")
         if dialog_handle not in now:
--- a/ord_fe/fp_3_enable.py
+++ b/ord_fe/fp_3_enable.py
@@ -288,2 +288,7 @@
 
+def safe_titles(names):
+    allowed = {"Chart - ES MAR27", "Chart - NQ MAR27", "Order Confirmation"}
+    return repr([n if n in allowed else "<other>" for n in names])
+
+
 def visible_windows(ntui, pid):
@@ -318,3 +323,3 @@
     if existing or not cc.is_enabled():
-        raise Stop("NinjaTrader dialog blocks the switch: " + repr(existing))
+        raise Stop("NinjaTrader dialog blocks the switch: " + safe_titles(existing))
     if not desired:   # R139 note 5, calibration copy: no automated switch-off (owner 16 Dec: "Auto watch, you switch off")
@@ -350,3 +355,3 @@
         if dialogs:
-            raise Stop("new NinjaTrader window(s) left open: " + repr(dialogs))
+            raise Stop("new NinjaTrader window(s) left open: " + safe_titles(dialogs))
         try:
```

## 5. Offline tests

I reran the available cases using in-memory scratch storage and adapted filesystem and subprocess plumbing to honor the read-only instruction.

| Suite | Result |
|---|---:|
| Ordinary supplied cases | 33/33 |
| R139 calibration evaluator | 57/57 |
| R139 morning | 3/3 |
| R139 watch | 5/5 |
| **Total independently rerun** | **98/98** |
| Ordinary cases with proposed fixes in memory | 33/33 |

All 14 delivered Python files compiled. All six delivered shell scripts passed `bash -n`.

The additional patched replays passed for long and short trades with one and 40 micros, both fee models, repeated same-day reconciliations, legitimate repeated callbacks, conflicting callbacks, unmatched exit evidence, late settlement, previous connection loss and a Friday-to-Monday rollover. The rollover exercise included all eight scheduled checks.

**Verification limitation.** The reported 487 cases cannot all be reproduced from this folder. `tests/approved.sh` requires `impl_toolsfe/offline_tests.py` and its original fixtures, which are absent. Accordingly, 389 reported regression cases remain independently unverified. The approved R139 suites were available separately.

For the implementation session's confirmation, add the same-day reconciliation records to `tests/fixture.py:107` immediately before installing the synthetic reservation. Preserve the existing model, daily profit and floor in those records. The present fixture omits the v43 behavior responsible for F1.

## 6. Notes — no further review required

- VORB's actual breakout evaluation starts at 09:00 and is suppressed on shortened cash sessions. VBreak2 also requires a completed 30-minute bucket. The runbook describes the broader slot eligibility windows. The normal check times remain correct.
- The calendar is an explicit operating input. An unusual close between 08:00 and 08:05 could schedule a check too close to the guard for the bounded job to start. Verify such exceptional calendar entries separately.
- Cash-only reconciliation intentionally requires independent entry-debit evidence. A net-only posting can therefore require attention even where v43 has retired the trade. Retain the documented conservative treatment pending the owner's calibration evidence.
- The starting inventory, actual fee postings, installed module identity, desktop behavior and user-manager persistence remain operational checks.
- The one-micro-first sequence and owner-only switch-off boundary are correctly documented. No additional intervention tooling is needed.

Apply F1–F5 and confirm with the offline tests and the identified regression cases. No second review is necessary.

RESULT: ORD KIT READY AFTER FIXES