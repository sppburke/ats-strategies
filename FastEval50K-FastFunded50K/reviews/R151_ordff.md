**Ready after fixes.** The funded adaptation is substantially correct. I reproduced missed anomalies in sizing, slot eligibility, rollover, residual exits and historical reconciliation, plus a false alarm on delayed order-ID assignment.

The review was read-only and offline. I used no other agents, network access, live desktop jobs or strategy actions. All experimental corrections and test fixtures stayed in private RAM storage.

## 1. Scope

The supplied strategy matches R145’s corrected v4 SHA-256, `1ffa8c4fccdccfaa95380b8a6bdb6905e99aabd4b258ca1b78c6921a77e64849`.

All 22 delivered files are accounted for by `DELTA_ordff.md`. Eight are byte-identical to the approved base.

| Area | Finding |
|---|---|
| Strategy identity, state folder, build and module | Pass |
| Fixed funded mode and preset 11 | Pass |
| Format-9 record and funded startup grammar | Pass |
| Configuration and independent readback | Pass, with the documentation correction below |
| Removal of the night slot | Pass |
| Explicit account selection and same-account preflight | Pass |
| Dynamic row counts and multiple DEMO accounts | Justified, with F1–F2 below |
| Funded accounting and reconciliation | Requires F3–F6 below |
| Tests and documentation | Changes substantially match the delta |

The delta overstates property coverage. The 44 editors comprise 21 platform settings and **23 of the 27** strategy properties. `ChainStart`, `TradeLogPath`, `FundedEndDate` and `FundedDataExceptions` are omitted. All four are irrelevant to ordinary operation with `BacktestChain=False`. No additional editor is required.

The raw account-name argument and the weakened archive-presence check go beyond what the adaptation needs.

## 2. Safety and privacy

**Intervention containment passes.**

- Monitoring cannot switch a row off, close a position, cancel an order, request a HOLD or acknowledge a dialog.
- The supervised setup retains the approved New Strategy OK action.
- `fp_3_enable.py:331–332` refuses an OFF request before the only checkbox click at line 349. The apparent rollback cannot click OFF.
- The approved confirmation job is byte-identical.
- Database access remains read-only. The controller and transport retain their guard checks, bounded waits and masking pipeline.

All six desktop jobs have the required timeout on their first line.

| Job | Seconds |
|---|---:|
| Configure | 1,200 |
| Save disabled row | 180 |
| Enable | 570 |
| Confirm notice | 100 |
| Inspect | 570 |
| Observe and reconcile | 300 |

Privacy and confirmation handling require F1–F2.

## 3. Timing and funded accounting

The scheduled checks agree with v4.

| Check | Entry cutoff CT | Flat deadline CT | Check CT |
|---|---:|---:|---:|
| Morning | — | — | 08:31 |
| VORB | 10:30 | 11:15 | 11:20 |
| VBreak2 | 14:15 | 14:30 | 14:35 |

A 12:15 close correctly produces an 11:45 midday cutoff, 12:14 flat deadline and 12:19 final reconciliation. No night check is scheduled.

The following calculations agree with the C# implementation.

- Signed MNQ proceeds at two dollars per point.
- Actual verified fees separated from modeled costs.
- Same-day reconciliation preserves daily profit and model profit.
- The $300 daily cap blocks subsequent entries.
- The floor ratchets from confirmed profit at rollover, capped at +$100.
- `FAILED` and `STUCK` use the correct boundaries.
- Live operation makes no simulated payout deduction.

The running-state tests retain R148’s heartbeat, connection, history, retirement and repeated-callback checks.

## 4. Required fixes

These are the only required changes. Line numbers refer to the supplied files. I tested the combined corrections in RAM and verified that their unified diff applies cleanly.

### F1 — Remove raw account arguments and unchecked inventory output

`controller.py:48–53` accepts a raw account identifier. Hashing inside Python leaves the original argument visible in the invoking command and process arguments.

`fp_3_inspect_on.py:287` prints arbitrary strategy and instrument labels before validating them.

Keep the existing `DEMO` and `sha256:` selectors. Remove the raw alternative and the inventory dump.

### F2 — Preserve other-account identity through the notice branch

`fp_3_enable.py:419–439` detects a changed enabled account, but the notice recognizer receives only masked account labels.

I reproduced an accepted interruption with a different enabled DEMO account occupying the same row index after the click. The same problem occurs on the final rollback inspection.

Reject an invalid grid before producing a recognizable interruption, and compare the final grid using unmasked identities internally.

### F3 — Restore the frozen-history guarantee

`demo_reconcile2.py:237` skips the frozen archive when **all** of its identifiers disappear. I removed the five executions and nine orders while retaining the later history. START still issued a pin.

The selected account’s expected history must be established independently of the rows being inspected. My tested correction uses a non-private setup input, `ORD_FF_HISTORY`, whose value is `dec15` for the original archive account or `other` for another account.

This preserves support for a genuinely fresh account.

**Combined exact patch for F1–F3**

```diff
--- a/ord_ff/controller.py
+++ b/ord_ff/controller.py
@@ -49,5 +49,2 @@
-    # Accept "DEMO" (single DEMO account), pre-hashed "sha256:<64hex>", or "DEMO<digits>" (hashed immediately, never stored raw).
-    if value == "DEMO" or re.fullmatch(r"sha256:[0-9a-f]{64}", value):
-        return value
-    require(re.fullmatch(r"DEMO[0-9]+", value))
-    return "sha256:" + hashlib.sha256(value.encode()).hexdigest()
+    require(value == "DEMO" or re.fullmatch(r"sha256:[0-9a-f]{64}", value))
+    return value
@@ -108,0 +106,2 @@
+    history = os.environ.get("ORD_FF_HISTORY")
+    require(history in ("dec15", "other"))
@@ -122 +121,2 @@
-    write(folder / "preflight.json", {"rowsBefore": rows_before, "expectedRows": rows_before + 1})
+    write(folder / "preflight.json", {"rowsBefore": rows_before, "expectedRows": rows_before + 1,
+                                      "dec15": history == "dec15"})
@@ -196,0 +197 @@
+    settings["dec15"] = read(folder / "preflight.json")["dec15"]
--- a/ord_ff/demo_reconcile2.py
+++ b/ord_ff/demo_reconcile2.py
@@ -237 +237 @@
-    if (BASE_EXEC & db_exec) or (BASE_ORDERS & db_orders):
+    if SETTINGS["dec15"] or (BASE_EXEC & db_exec) or (BASE_ORDERS & db_orders):
--- a/ord_ff/fp_3_enable.py
+++ b/ord_ff/fp_3_enable.py
@@ -425 +425,3 @@
-        if problem or not valid:
+        if not valid:
+            raise Stop("grid changed or unreadable after enable")
+        if problem:
@@ -434,0 +437,3 @@
+                if sorted((r.index, r.account) for r in final[0].values()
+                          if r.account != ACCOUNT and r.state is True) != other_enabled_before:
+                    raise Stop("other enabled rows changed")
--- a/ord_ff/fp_3_inspect_on.py
+++ b/ord_ff/fp_3_inspect_on.py
@@ -287 +286,0 @@
-    print("other DEMO rows:", inv, flush=True)
```

In `RUNBOOK_ord_ff.md`, delete the raw selector option at line 13. Document the two history choices above and prefix the existing setup command with `ORD_FF_HISTORY="${HISTORY:?}"`. Use the same classification when changing size.

### F4 — Check actual funded signal eligibility and submitted size

**`state_eval.py:337–358`**

The current evaluator accepts a broad time window and any quantity below its calculated ceiling. I received `ORD OK` for all of the following.

- Two VORB submissions on one date.
- A VORB submission at 08:50.
- A VORB submission on a shortened session.
- A VBreak2 submission between eligible 30-minute bars.
- An impossible short VBreak2 target.
- A one-micro submission when preset 11 calculated five micros with `MaxMicros=40`.

V4 consumes the VORB signal once, permits its documented one- or two-minute delay, suppresses it on shortened sessions, and requires complete VBreak2 buckets. See C# lines 2711–2723, 4363–4368, 4380, 4405–4425 and 4460–4473.

`FundedSize()` at lines 2478–2503 calculates the submitted quantity. Partial fills remain legitimate. Check the submitted quantity separately from executed quantity, allowing for the two-decimal room display.

### F5 — Accept proven delayed IDs and verify residual exits

**`state_eval.py:387–430`**

V4 permits initial ID assignment after a managed return through `BindEntry()` and `Remember()` at lines 3922–3938 and 4024–4066.

I reproduced false alarms with blank initial entry and FPX return IDs followed by exact terminal callbacks and matching database orders. The patch accepts these only with later corroboration.

I also obtained `ORD OK` with a five-micro FPX order after two micros had already closed from a five-micro entry. V4 requests exactly the remaining quantity at lines 6533–6534 and 6593–6608.

Finally, an incorrect realized-model date and amount escaped detection. `BookTrade()` emits this evidence at lines 5145–5159.

### F6 — Require rollover evidence and validate startup floor

**`state_eval.py:509–588`**

The current evaluator verifies a prior-close record only if one happens to exist. Both a missing and a duplicated rollover close received `ORD OK morning`.

A startup rollover with confirmed profit of $2,100 and an unchanged floor of −$2,000 also received a pin. C# lines 5351–5362 require the new floor to be at least +$100 in that case.

I also reproduced acceptance of a missing startup reminder at exactly $500 available and a reservation with the pre-entry reconciliation removed.

**Combined exact patch for F4–F6**

```diff
--- a/ord_ff/state_eval.py
+++ b/ord_ff/state_eval.py
@@ -337 +337 @@
-def check_trade(lines, day, orders, fills, posts, cursor, before, model, daily, floor):
+def check_trade(lines, day, orders, fills, posts, cursor, before, model, daily, floor, used):
@@ -345,0 +346,12 @@
+    midnight = datetime.fromisoformat(day)
+    if slot == "open":
+        need(SETTINGS["calendar"][day] > "15:00" and st <= 400, "open settings")
+        bars = (b + lag for b in range(540, 630, 15) for lag in range(3))
+    else:
+        bars = range(690, 855, 30)
+        sl, tp = (177, 457) if side == 1 else (390, 130)
+        need(st <= sl and tg == min(2 * st, tp), "midday settings")
+    bar = next((m for m in bars if -TOL <= submitted - (midnight + m * MINUTE) <= 2 * MINUTE), None)
+    key = (day, slot, None if slot == "open" else bar)
+    need(bar is not None and key not in used, "signal timing or reuse")
+    used.add(key)
@@ -355,4 +367,5 @@
-    risk = RISK_LOCK if floor >= FLOOR_LOCK - 1e-9 else RISK_BELOW
-    max_by_risk = max(1, math.floor(risk * (room_exp + 0.01) / (st * 0.5) + 1e-9))
-    max_by_margin = math.floor((room_exp - FUNDED_MARGIN + 0.01) / (st * 0.5 + COST) + 1e-9)
-    need(room_exp > FUNDED_MARGIN - 0.01 and size <= min(MAX, max_by_risk, max_by_margin), "funded sizing")
+    risk = RISK_LOCK if floor >= FLOOR_LOCK else RISK_BELOW
+    def planned(r):
+        return min(MAX, max(1, math.floor(risk * r / (st * .5))),
+                   math.floor((r - FUNDED_MARGIN) / (st * .5 + COST)))
+    need(planned(float(room) - .005001) <= size <= planned(float(room) + .005001), "funded sizing")
@@ -386,0 +400,8 @@
+    for i, line in enumerate(lines):
+        t = line[24:]
+        if t == f"entry return {signal} " or re.fullmatch(r"FPX\d+_\S+ returned order ", t):
+            name = signal if t.startswith("entry ") else t.split()[0]
+            order, = [o for o in group if o.name == name]
+            later = (parse(ORDER_EVENT, l) for l in lines[i+1:] if l[24:].startswith("order "))
+            if any(ev[:2] == (order.id, name) and ev[4] in TERMINAL for ev in later):
+                lines[i] += order.id
@@ -393,0 +415 @@
+    requests, left = {}, qty
@@ -394,0 +417,6 @@
+        if t.startswith("applied "):
+            left = qty - int(re.fullmatch(APPLIED, t)[4])
+        m = re.fullmatch(r"exit \(.+\) checking (FPX\S+) qty (\d+) signed (-?\d+)", t)
+        if m:
+            need(int(m[2]) == left and int(m[3]) == side * left, "exit quantity")
+            requests[m[1]] = left
@@ -397,0 +426,2 @@
+            if result.startswith("returned order "):
+                need(o and requests.get(name) == o.qty, "exit quantity")
@@ -429,0 +460,3 @@
+    realized = [parse(r"realized model (\S+) " + MONEY, l) for l in lines if l[24:].startswith("realized model ")]
+    need(len(realized) == int(qty > 0) and (not qty or
+         (realized[0][0] == day and same(realized[0][1], net))), "realized model")
@@ -509 +542 @@
-    seen_initial_close = False
+    used, close_pending, last_session = set(), False, None
@@ -543,0 +577,2 @@
+        if text.startswith("prior confirmed close"):
+            need(not active and text.startswith("prior confirmed close "), "rollover close mismatch")
@@ -544,0 +580 @@
+            last_session = stamp(line)
@@ -546,0 +583,3 @@
+            if sessions:
+                need(close_pending == (day != sessions[-1]), "rollover close mismatch")
+            close_pending = False
@@ -560 +599,3 @@
-            expect_reminder = avail if avail >= PAYOUT_MIN + 0.005 else None
+            if MODE == "START":
+                avail = min(float(rec["confirmedProfit"]), float(rec["modelProfit"])) - PAYOUT_BASE
+            expect_reminder = avail if avail >= PAYOUT_MIN + (0 if MODE == "START" else .005) else None
@@ -562,0 +604,3 @@
+            need(last_session is not None and -TOL <= stamp(line) - last_session <= 2 * MINUTE + TOL,
+                 "missing entry reconciliation")
+            last_session = None
@@ -569 +613 @@
-                                                           balance, model, daily, floor)
+                                                           balance, model, daily, floor, used)
@@ -571,0 +616,2 @@
+            need(not close_pending, "rollover close mismatch")
+            close_pending = True
@@ -578,3 +624,2 @@
-                    need(not seen_initial_close and pday < FIRST and same(pprof, opening - BASE),
-                         "rollover close mismatch")
-                    seen_initial_close = True
+                    need(pday < FIRST and same(pprof, opening - BASE) and
+                         floor + .005001 >= min(float(pprof) - TRAILING, FLOOR_LOCK), "rollover close mismatch")
@@ -587,0 +633 @@
+    need(not close_pending, "rollover close mismatch")
```

Both diff blocks use zero context and apply with `git apply --unidiff-zero` from the review-pack root.

## 5. Offline verification

| Suite | Delivered | Corrected RAM copy |
|---|---:|---:|
| Ordinary funded | 50/50 | 50/50 |
| Connection histories | 307/307 | 307/307 |
| Runs | 31/31 | 31/31 |
| Reconciliation | 26/26 | 26/26 |
| Format | 6/6 | 6/6 |
| A3 notices | 19/19 | 19/19 |
| Calibration evaluator | 57/57 | 57/57 |
| Calibration morning | 3/3 | 3/3 |
| Calibration watch | 5/5 | 5/5 |
| **Total** | **504/504** | **504/504** |

All 14 Python files compiled and all six shell scripts passed syntax checks.

The additional corrected replays passed for both fee models, both size settings, long and short positions, partial entries, split brackets, residual exits, repeated midday signals and a Friday-to-Monday rollover. The rollover matrix covered 24 scheduled checks.

The adverse cases above were rejected after correction. Incorrect and uncorroborated return IDs remained disqualifying.

### Exact fixture adjustments for confirmation

The following edits reproduce the corrected test copy. They replace impossible synthetic sizing and signal assumptions and add the evidence v4 actually emits.

```bash
sed -i '
95s/250\.00/75.00/
126s/st=12, tg=20/st=60, tg=120/
128s/11:35/11:30/
170i\                self.note(end, f"exit (end of the slot) checking {exitname} qty {q} signed {side*q}")
181i\        self.note(end, f"realized model {self.day} {net:.2f}")
' ord_ff/tests/fixture.py

sed -i '
59s/PYTHONDONTWRITEBYTECODE/ORD_FF_HISTORY=getattr(self,"history","dec15"), PYTHONDONTWRITEBYTECODE/
68i\        self.history = "other" if fresh else "dec15"
199,200s/11:35/11:30/g
248s/:39:/:34:/g
255c\        self.check("open", reason="signal timing or reuse")
432c\        # With 2000 room and a 60-tick stop, five below lock, six at lock.
436c\        # At lock, six micros is the expected submitted quantity.
434,439s/qty_override=30, st=12, tg=20/qty_override=6, st=60, tg=120/
454,461c\        self.call("bash", "row_setup.sh", "raw", NAME, "50000","1","1","0.45","2",code=2)
' ord_ff/tests/test_ord.py
```

I verified that these commands produce the tested fixture and test files byte-for-byte in disposable storage.

## 6. Notes — no further review required

- **Separate-account concurrency.** The funded kit permits another enabled DEMO account. The approved evaluation kit still requires exactly one DEMO account in its database lookup. Its checks can fail on a multi-DEMO installation. Both timers also target the same desktop at overlapping times. Remove the runbook’s unconditional assurance of concurrent operation.
- Same-account exclusivity is checked at setup and switch-on. Ordinary polling does not continuously inventory the Strategies grid. Keep the account dedicated throughout the run.
- Retain R148’s conservative requirement for independent cash-only entry-debit evidence. A net-only posting can still require attention.
- The deployed guard, transport, masker, installed module, actual provider behavior and persistent user manager remain operating checks.
- R145’s supervised qualification remains outstanding. Preserve the one-micro-first sequence, subsequent multi-fill observations, rollover and recovery evidence. No scheduled type 4 drills or automated interventions are needed.

Apply F1–F6, update the matching runbook and delta statements, and confirm with the offline suites. No second review is necessary.

RESULT: ORD FF KIT READY AFTER FIXES