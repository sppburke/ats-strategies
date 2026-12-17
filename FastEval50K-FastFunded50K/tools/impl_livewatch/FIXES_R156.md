# R156 fixes for live_watch

Only the live watcher, its synthetic tests and its runbook changed. The strategies, handoff tools, dispatcher, service templates and deployment files are unchanged. The ordinary evaluators in `../ord_fe` and `../ord_ff` supplied the log, callback and cash checks. The watcher uses the strategy’s terminal callbacks and executions because the restricted reader has no database access.

## Offline comparison

| Suite | Reviewed | Fixed |
|---|---:|---:|
| Original test methods 01–15 | 15/15 passed | 15/15 passed |
| Added test methods 16–26 | 0/11 passed | 11/11 passed |
| All test methods | 15/26 passed | 26/26 passed |
| Regression cases inside the added methods | 0/74 passed | 74/74 passed |
| Additional control cases inside those methods | 9/9 passed | 9/9 passed |
| unittest result | `FAILED (failures=74)` | `OK` |

The 74 failures count individual cases, including subtests. The 26 methods are the units counted by `Ran 26 tests`. The reviewed run took 167.873 seconds and exited 1. The fixed run took 168.349 seconds and exited 0.

I compared the original kit with `../review_livetools/live_watch/` before editing. The two were identical. For the baseline I copied the reviewed directory into local scratch space, overlaid only the same test files used for the fixed run and verified all production files against the reviewed directory. The fixed run used the working kit directly.

```bash
python3 -B .offline/reviewed/live_watch/tests/test_live_watch.py
python3 -B live_watch/tests/test_live_watch.py
```

Both runs used Python 3.12.3, `~/.local/pwsh/pwsh` 7.4.6 with `DOTNET_ROOT=~/.dotnet-sdk`, and the offline SSH and wake stubs. Temporary files stayed under `impl_livewatch`. A test-only local library omitted automatic mounts from drive enumeration because PowerShell startup waited on an unavailable removable drive. No deployed code uses the library. The tests used synthetic data throughout. There was no network or host access. These runs do not exercise Windows NTFS or an installed NinjaTrader instance.

The fixture now emits the initial flat exposure, writes the actual synthetic paths to its disk log and resolves the test directories before invoking the reader. Test 13 replays the real heartbeat sampling interval and ages at 11:20 CT in the SSH stub so that the result is independent of the time of day. Shell syntax, Python compilation and PowerShell parsing also passed.

## Regression evidence

Each row names the test method and cases in `live_watch/tests/test_live_watch.py`. Grouped cases each produced the result shown. The table omits synthetic values and private paths. `ATTENTION` in an evaluator row means a nonzero exit with the indicated reason among the reported reasons. Reader refusals contain only the protocol and a static error, with empty stderr.

| Method | Synthetic case | Reviewed result | Fixed result |
|---|---|---|---|
| 16 | `wrong_case` with `Account=` | Raw token exposed | Static refusal |
| 16 | `startup_spaces` with a different account containing spaces | Raw token exposed | Static refusal |
| 16 | `heartbeat_name` with a different filename | Filename exposed | Static refusal |
| 16 | `bad_value` with unexpected record text | Raw token exposed | Static refusal |
| 16 | `heartbeat_dir`, `manual_dir` with matching basenames in another directory | Reader exited 0 | Static refusal |
| 16 | `duplicate_account`, `stem_mismatch` | Reader exited 0 | Static refusal |
| 16 | `linked_log`, `hardlinked_record`, `linked_dir` | Reader exited 0 | Static refusal |
| 16 | `hb_duplicate` in nine lines, `hb_bool`, `hb_extra` | Reader exited 0 | Static refusal |
| 17 | `no_exposure` | LIVE OK | ATTENTION, open position |
| 17 | `no_orders`, `terminal_qty`, `missing_terminal`, `wrong_execution_id` | LIVE OK | ATTENTION, order evidence |
| 17 | Blank ID with `other_oco` or `different_terms` | LIVE OK | ATTENTION, working order |
| 17 | `orphan_fill`, `orphan_cash` | LIVE OK | ATTENTION, orphan trade event |
| 17 | `duplicate_submission`, `missing_submission` | LIVE OK | ATTENTION, open reservation |
| 18 | `Tru` for each of `held`, `manualHold` and `recoveryRequired`, plus `extra`, each tested in samples 1 and 2 | LIVE OK | ATTENTION, heartbeat flags |
| 18 | Expected HOLD with `no_line`, `substring`, `unrecognized`, `not_held` or `only_one_held` | LIVE OK | ATTENTION, HOLD |
| 18 | Matching HOLD with missing `exposure` | LIVE OK | ATTENTION, open position |
| 19 | `initial_prior_close` before the first session followed by the allowed C4 pair | ATTENTION, connection problem | LIVE OK |
| 19 | `same_ms_loss` immediately after watchdog start | LIVE OK | ATTENTION, connection problem |
| 19 | `preamble_hold`, `preamble_loss`, `wrong_contract`, `wrong_status` | LIVE OK | ATTENTION, build or settings mismatch |
| 19 | `bad_month` | LIVE OK | ATTENTION, log grammar |
| 20 | `pinned_max` with four micros against one | LIVE OK | ATTENTION, record inconsistent |
| 20 | `oversize_fill` | LIVE OK | ATTENTION, order evidence |
| 20 | `no_cash`, `no_postings`, `no_observation`, `execution_sequence`, `missing_applied` | LIVE OK | ATTENTION, record inconsistent |
| 20 | Unexplained `intermediate` posting later corrected | LIVE OK | ATTENTION, unexplained cash change |
| 20 | `duplicate_confirmation`, `late_observation` | LIVE OK | ATTENTION, model inconsistent |
| 21 | Empty status at exact `pass` threshold or new-day `replace` threshold breach | LIVE OK | ATTENTION, record inconsistent |
| 21 | Funded `intraday_low_room` above the floor | ATTENTION, funded room | LIVE OK |
| 21 | Funded `low_room_rollover` followed by a gain | LIVE OK | ATTENTION, funded room |
| 22 | Morning and night at 08:29, open at 11:14, midday at 14:29, close at 08:31 and 15:34:55 CT | LIVE OK | ATTENTION, slot boundary |
| 23 | `missing_log` with changed remote history, `missing_state`, `edited_log`, `fresh_read` with changed history | LIVE OK | ATTENTION, log history changed |
| 24 | `authorized_restart` after a stopped run with a manual handoff | ATTENTION, manual or drill | LIVE OK |
| 25 | Wake stub exits 19 after a successful check | LIVE OK with exit 1 | `LIVE ATTENTION FastEval50K morning: session notification failed` with exit 1 |
| 26 | `mkdir` in an unwritable directory and `write` to a blocked wake status path | No status line | ATTENTION, evidence unavailable, empty stderr |

Both copies passed the nine added controls. Test 17 accepts a unique `same_oco` match and an identical `duplicate_terminal`. Test 18 still refuses `recovery` during an expected HOLD. Test 19 accepts `repeated` qualifying reports and matching `march_alias` contracts, and refuses `late_clearance` after activity and clearance after `rollover`. Test 24 refuses a `current` manual transition and a `historical_mismatch`. The existing Sunday evening startup check also passed. Test 25 verifies the 24 December reminder, wake log, return code and updated summary.

Three additional offline checks ran outside the suite totals.

| Check | Reviewed | Fixed |
|---|---|---|
| A wrong manual directory in the prefix skipped by an incremental read | Accepted the matching basename | Static refusal before any payload |
| A blocked `evidence.json` write on 23 December | Invalid payload, reminder lost | Evidence unavailable, reminder preserved |
| Direct C4 grammar checks | Accepted shared deferral, refused clearance after an order or watchdog stop | Same outcomes |

## Operational details

- The last completed audit must follow the CT boundary for its trading date. Morning and night use 08:30, open uses 11:15, midday uses 14:30 and close uses 15:35. The Sunday evaluation startup exception uses the 17:00 reopen.
- The masked cache digest covers the exact saved bytes, including the trailing newline. An incomplete pair or an old state without the digest raises ATTENTION. At offset zero an existing pin requires an unchanged whole log because the reader provides no raw prefix digest there.
- The runbook now specifies an absolute `LIVE_ENV` path, the Wednesday 23 December check for first activation after 08:31 CT and the single deferral shared by repeated qualifying reports.

## Unified diffs

Each diff is relative to `../review_livetools/live_watch/` and uses paths rooted at `impl_livewatch`. The eight patches were applied to a local copy of the reviewed kit and compared byte for byte with the working files.

### `live_watch/RUNBOOK_live_watch.md`

````diff
--- a/live_watch/RUNBOOK_live_watch.md
+++ b/live_watch/RUNBOOK_live_watch.md
@@ -80,9 +80,9 @@
    - `state FastEval50K` returns `LIVE`-masked output (never any real account ID, stem, or owner username).
    - Interactive SSH (`ssh ... livewatch_ro@<host>`), `whoami`, `state FastEval50K -1`, `state FastEval50K 0; whoami`, `sftp`, and port forwarding are all denied (`REFUSED: disallowed request`).
 5. **Check `shortened.txt` against CME's holiday calendar:**
-   Confirm `2026-12-24` and add any upcoming CME Equity Index Futures ETH early-close dates.
+   Confirm `2026-12-24` and add any upcoming CME Equity Index Futures ETH early-close dates. **If first activation is Wednesday 23 December 2026 after 08:31 CT**, check the calendar before enabling monitoring. The morning reminder for 24 December has already passed. Verify flatness and zero working orders, then manually switch the row off before 17:00 CT on 23 December and leave it off for the shortened session.
 6. **Install and enable the systemd user timers (only when ready to monitor a live session):**
-   Substitute `__LIVE_WATCH_DIR__` (absolute path to deployed `live_watch/`) and `__LIVE_ENV_PATH__` (e.g. `~/.config/live_watch/live.env`) when copying templates from `live_watch/systemd/` into `~/.config/systemd/user/`, then reload and enable:
+   When copying templates from `live_watch/systemd/` into `~/.config/systemd/user/`, substitute the absolute path to the deployed `live_watch/` for `__LIVE_WATCH_DIR__` and the absolute path to the private configuration for `__LIVE_ENV_PATH__`. For example, use `Environment=LIVE_ENV=/home/OWNER/.config/live_watch/live.env` with the actual home directory. Systemd leaves a leading `~` literal in this value. Then reload and enable the timers.
    - For **`FastEval50K`** (all 5 checks, including Sunday `17:05 CT` night-slot start):
      ```bash
      systemctl --user daemon-reload
@@ -131,7 +131,7 @@
 2. **Single valid live account & masking:** Exactly one live stem exists in `Documents\NinjaTrader 8\<Bot>\` (no `0`/multiple stems, no `DEMO*`, `Sim*`, or plain-numeric stems or `account=` values), `account=` sanitizes to the filename stem, raw box-side startup/watchdog/manual identity fractions are `N/N`, and all stem/account/path strings were replaced by `LIVE` / safe tokens on the VPS.
 3. **Fresh, advancing watchdog:** Two shared-read heartbeat samples taken `>= 7s` apart are both fresh (`<= 30s` old, within `2s` forward tolerance), strictly advancing (`d1 <= c1 < d2 <= c2`), newer than the prior check's last audit (no replay), from the pinned `run` ID, with `completed=True`, `stateOk=True`, `validated=True`, `held=False`, `manualHold=False`, `recoveryRequired=False`.
 4. **Append-only log integrity & exact grammar:** On incremental reads (`state <Bot> <offset>`), the VPS `log.prefix_sha256` matches the prior check's full-log line hash; every log line passes `log_grammar.py`; the active run has valid build/settings preamble (`Calculate=OnBarClose`, `>= 120` cash sessions, `>= 10` ranges, no startup warnings), no `watchdog stopped`, no `HOLD:` (unless explicitly expected), no `additional safety fault:`, no `MANUAL` switch or `Simulation drills`, no `FPX exhausted`, and no `cash changed outside a trade`.
-5. **Permitted startup connection pair only:** Only fully `Connected` connection updates and at most one startup `Connecting/Connecting` deferral (`live Status=Connected`, `live PriceStatus=Connected`, `deferred=True`, within `60s` of `watchdog started`, before any trade/rollover/prior check) cleared once by `connection confirmed, deferred update cleared` are accepted. Any later `Connecting/Connecting` pair, uncleared deferral, `ConnectionLost`, `Disconnected`, or `?` live status fails with `connection problem`.
+5. **Startup connection check.** v44 and v5 allow repeated qualifying `Connecting/Connecting` reports before the first watchdog timer check to share one deferral. Each report must show `live Status=Connected`, `live PriceStatus=Connected` and `deferred=True`. The watcher requires a single `connection confirmed, deferred update cleared` within 60 seconds of watchdog start, before any trade, subsequent rollover or prior check. The initial reconciliation of a prior trading date is part of startup. All other updates must be fully `Connected`. A renewed or uncleared deferral, a loss after watchdog start, or an unavailable live service raises `connection problem`.
 6. **Strategy-reported flatness & zero working orders after slot end:** `recoveryRequired=0`, empty `pendingSignal`/`pendingDate`, no unretired `recovery marker`, zero net signed executions, all logged order callbacks in terminal state (`Filled`/`Cancelled`, none `Rejected`), latest `signed strategy ...` is all-zero `agree`, and no unresolved `account obstacle`.
 7. **Record, model, and evaluation/funded consistency:** All 17 format-9 keys are present and unchanged during the 7-second read; `mode`/`FundedVersion` match (`evaluation`/`10` for `FastEval50K`, `funded`/`11` for `FastFunded50K`); all four dates match the current CT trading day; trade-by-trade cash, modeled net, daily P&L, EOD floor ratchet, and funded payout reminders match `<stem>.txt`; no unexpected terminal status (`PASSED`/`FAILED`/`REPLACE`/`STUCK`) and no `night` entry on `FastFunded50K`. Optional `source.sha256`, `dll.sha256`, build, MVID, start balance, verified fee, and `MaxMicros` match if pinned in `live.env`.
 8. **Shortened-session check:** `shortened.txt` parsed cleanly; the current trading date is not a shortened day; on `morning` the day before a shortened date, `LIVE REMINDER: <date> shortened, switch the row off before 17:00 CT` is emitted and delivered via `wake.sh`.
````

### `live_watch/live_check.sh`

````diff
--- a/live_watch/live_check.sh
+++ b/live_watch/live_check.sh
@@ -136,19 +136,20 @@
   check_dir="$parent"
 done
 
-mkdir -p -m 700 "$LIVE_RUN_DIR/$BOT/checks"
 BOT_RUN_DIR="$LIVE_RUN_DIR/$BOT"
+mkdir -p -m 700 "$BOT_RUN_DIR/checks" 2>/dev/null || fail_early "evidence unavailable"
 
 # Serialize checks per bot
-exec 9> "$BOT_RUN_DIR/.lock"
+{ exec 9> "$BOT_RUN_DIR/.lock"; } 2>/dev/null || fail_early "evidence unavailable"
 flock -w 30 9 || fail_early "check lock busy"
 
 STAMP=$(TZ=America/Chicago date '+%Y%m%d_%H%M%S')
 CHECK_DIR="$BOT_RUN_DIR/checks/${STAMP}_${SLOT}_$$"
-mkdir -p -m 700 "$CHECK_DIR"
+mkdir -m 700 "$CHECK_DIR" 2>/dev/null || fail_early "evidence unavailable"
 RAW_OUT="$CHECK_DIR/state_read.txt"
 SSH_ERR="$CHECK_DIR/ssh_stderr.log"
 WAKE_LOG="$CHECK_DIR/wake.log"
+{ exec 7> "$RAW_OUT" 8> "$SSH_ERR"; } 2>/dev/null || fail_early "evidence unavailable"
 
 # Determine incremental line offset from persisted state.json (0 on fresh run)
 SINCE_LINE=0
@@ -194,8 +195,9 @@
   -i "$LIVE_SSH_KEY" \
   -p "$LIVE_SSH_PORT" \
   -- "${LIVE_SSH_USER}@${LIVE_SSH_HOST}" \
-  "$REMOTE_CMD" > "$RAW_OUT" 2> "$SSH_ERR"
+  "$REMOTE_CMD" >&7 2>&8
 SSH_RC=$?
+exec 7>&- 8>&-
 set -e
 
 EVAL_ARGS=(
@@ -220,7 +222,7 @@
 [[ -n "${LIVE_NOW_UTC:-}" ]] && EVAL_ARGS+=(--now-utc "$LIVE_NOW_UTC")
 
 set +e
-EVAL_OUT=$("$PYTHON_BIN" -IB "$KIT_DIR/live_eval.py" "${EVAL_ARGS[@]}" < "$RAW_OUT" 2> "$CHECK_DIR/eval_stderr.log")
+EVAL_OUT=$({ "$PYTHON_BIN" -IB "$KIT_DIR/live_eval.py" "${EVAL_ARGS[@]}" < "$RAW_OUT" 2> "$CHECK_DIR/eval_stderr.log"; } 2>/dev/null)
 EVAL_RC=$?
 set -e
 
@@ -240,10 +242,23 @@
 fi
 
 set +e
-wake_notify "$WAKE_MSG" "$WAKE_LOG"
+wake_notify "$WAKE_MSG" "$WAKE_LOG" 2>/dev/null
 WAKE_RC=$?
 set -e
-printf '%d\n' "$WAKE_RC" > "$CHECK_DIR/wake_status.txt"
+if ! printf '%d\n' "$WAKE_RC" 2>/dev/null > "$CHECK_DIR/wake_status.txt"; then
+  STATUS_LINE="LIVE ATTENTION ${BOT} ${SLOT}: evidence unavailable"
+  EVAL_RC=1
+elif (( WAKE_RC != 0 && EVAL_RC == 0 )); then
+  STATUS_LINE="LIVE ATTENTION ${BOT} ${SLOT}: session notification failed"
+fi
+
+if [[ "$STATUS_LINE" != "${EVAL_OUT%%$'\n'*}" ]]; then
+  # Preserve the evaluator JSON and wake log separately from the outward result.
+  if ! printf '%s\n' "$STATUS_LINE" ${REMINDER_LINE:+"$REMINDER_LINE"} 2>/dev/null > "$CHECK_DIR/summary.txt"; then
+    STATUS_LINE="LIVE ATTENTION ${BOT} ${SLOT}: evidence unavailable"
+    EVAL_RC=1
+  fi
+fi
 
 printf '%s\n' "$STATUS_LINE"
 if [[ -n "$REMINDER_LINE" ]]; then
````

### `live_watch/live_eval.py`

````diff
--- a/live_watch/live_eval.py
+++ b/live_watch/live_eval.py
@@ -12,6 +12,7 @@
   LIVE REMINDER: <date> shortened, switch the row off before 17:00 CT
 """
 import argparse
+from collections import namedtuple
 from datetime import date, datetime, timedelta, timezone
 import hashlib
 import json
@@ -70,10 +71,21 @@
 ]
 HB_FLAGS = ("completed", "held", "manualHold", "stateOk", "validated", "recoveryRequired")
 HB_ALL = set(HB_FLAGS) | {"run", "dispatchUtc", "lastCompletedAuditUtc"}
+COMMISSION_HOLD = ("HOLD: commission unverified, reconcile calibration trade and cash manually "
+                   "(no new entries until restart)")
+SLOT_BOUNDARY = {"morning": (8, 30), "night": (8, 30), "open": (11, 15),
+                 "midday": (14, 30), "close": (15, 35)}
 TERMINAL_ORDER_STATES = {"Cancelled", "Filled", "Rejected"}
+TRADE_EVENTS = ("submitting ", "entry return ", "execution ", "applied ", "retired ", "closed ",
+                "cash expected ", "cash observed ", "cash confirmed ", "order ", "FPX", "pending ",
+                "retaining account evidence ")
+Order = namedtuple("Order", "oid name link action status qty filled stop limit oco")
+Fill = namedtuple("Fill", "eid oid name action link qty price fee time")
 TRAILING = 2000.0
 FLOOR_LOCK = 100.0
 FIRM_PASS_PROFIT = 3000.0
+DEAD_ROOM = 60.0
+ABANDON_BELOW_ROOM = 1000.0
 STUCK_ROOM = 400.0
 FUNDED_DAY_CAP = 300.0
 PAYOUT_MIN = 500.0
@@ -128,6 +140,7 @@
     + NUM
     + r"$"
 )
+APPLIED_RE = re.compile(r"applied (\S+) on (\S+), entry qty (\d+), closed (\d+), remaining (\d+)")
 ORDER_RE = re.compile(
     r"order (\S*) (.+?) \((\S*)\) (\w+) (\w+) qty (\d+) filled (\d+) stop "
     + NUM
@@ -209,6 +222,9 @@
         "heartbeat flags",
         "audit replay",
         "sample interval",
+        "slot boundary",
+        "orphan trade event",
+        "order evidence",
         "HOLD",
         "manual HOLD",
         "safety fault",
@@ -355,6 +371,76 @@
     return int(m.group(1)), int(m.group(2))
 
 
+def reconcile_orders(tr, need):
+    """Use terminal callbacks in this reservation in place of the ordinary evaluator's DB rows."""
+    signal = tr["signal"]
+    entry_action, exit_action = ("Buy", "Sell") if tr["side"] == 1 else ("SellShort", "BuyToCover")
+    orders = {}
+    last_event = {}
+    blank = []
+    for index, o in enumerate(tr["orders"]):
+        if not o.oid:
+            blank.append((index, o))
+            continue
+        prev = orders.get(o.oid)
+        if prev:
+            need(prev.status not in TERMINAL_ORDER_STATES and compatible_order(prev, o), "order evidence")
+        orders[o.oid] = o
+        last_event[o.oid] = index
+
+    unresolved = sum(o.status not in TERMINAL_ORDER_STATES for o in orders.values())
+    for index, event in blank:
+        # Never collapse two same-named protective legs. An initially absent ID
+        # or OCO is usable only when exactly one identified order fits all terms.
+        matches = [o for o in orders.values() if compatible_order(event, o)]
+        if (len(matches) != 1 or event.status in TERMINAL_ORDER_STATES
+                or last_event[matches[0].oid] <= index):
+            unresolved += 1
+            need(False, "order evidence")
+
+    entries = [o for o in orders.values() if o.name == signal]
+    need(len(entries) == 1, "order evidence")
+    if len(entries) == 1:
+        entry = entries[0]
+        need(entry.qty == tr["qty_req"] and not entry.oco and len(tr["returns"]) == 1, "order evidence")
+        for index, returned in tr["returns"]:
+            need(returned == entry.oid or (not returned and last_event[entry.oid] >= index), "order evidence")
+
+    fills = tr["execs"]
+    entry_fills = {x.eid: x for x in fills if not x.link}
+    for x in fills:
+        o = orders.get(x.oid)
+        need(o and (o.name, o.action, o.link) == (x.name, x.action, x.link), "order evidence")
+        if x.link:
+            need(sum(-f.qty if f.link else f.qty for f in fills if f.time <= x.time) >= 0,
+                 "record inconsistent")
+    for o in orders.values():
+        filled = sum(x.qty for x in fills if x.oid == o.oid)
+        need(o.filled == filled and 0 <= filled <= o.qty and
+             o.status == ("Filled" if filled == o.qty else "Cancelled"), "order evidence")
+        if o.name == signal:
+            need(not o.link and o.action == entry_action, "order evidence")
+        else:
+            need(o.link == signal and o.action == exit_action, "order evidence")
+            if o.name in ("Stop loss", "Profit target"):
+                need(o.oco in entry_fills and o.qty <= entry_fills[o.oco].qty, "order evidence")
+            else:
+                need(not o.oco and re.fullmatch(r"FPX[1-9]\d*_" + signal, o.name), "order evidence")
+    for eid in entry_fills:
+        pair = [o for o in orders.values() if o.oco == eid]
+        need(len(pair) == 2 and {o.name for o in pair} == {"Stop loss", "Profit target"}
+             and sum(o.filled > 0 for o in pair) <= 1, "order evidence")
+    return unresolved
+
+
+def compatible_order(old, new):
+    protective = old.name in ("Stop loss", "Profit target")
+    return ((old.name, old.link, old.action, old.stop, old.limit) ==
+            (new.name, new.link, new.action, new.stop, new.limit)
+            and (not old.oco or old.oco == new.oco) and old.filled <= new.filled
+            and (old.qty >= new.qty if protective else old.qty == new.qty))
+
+
 def evaluate(args, raw_text: str):
     issues = []
 
@@ -368,6 +454,21 @@
         if not cond:
             add(code)
         return bool(cond)
+
+    def check_status(profit, floor, status, new_day=False):
+        # NextStatus checks the pass and floor thresholds at every confirmation.
+        # Low room matters only when BeginDay makes its decision.
+        room = profit - floor
+        if args.bot == "FastEval50K" and profit >= FIRM_PASS_PROFIT - 1e-6:
+            need(status == "PASSED", "record inconsistent")
+        elif profit <= floor:
+            need(status == "FAILED", "floor breached")
+        elif new_day and args.bot == "FastFunded50K" and room < STUCK_ROOM:
+            need(status == "STUCK", "funded room")
+        elif new_day and args.bot == "FastEval50K" and room < ABANDON_BELOW_ROOM:
+            need(status == ("FAILED" if room < DEAD_ROOM else "REPLACE"), "record inconsistent")
+        elif status == "PASSED" or (new_day and status in ("STUCK", "FAILED", "REPLACE")):
+            add("record inconsistent")
 
     if args.now_utc:
         local_now_utc = parse_utc(args.now_utc)
@@ -515,8 +616,6 @@
     for idk in ("id.startup", "id.watchdog", "id.manual"):
         fr = parse_frac(kv.get(idk))
         need(fr is not None and fr[0] == fr[1], "identity mismatch")
-        if idk == "id.manual" and fr is not None:
-            need(fr[1] == 0, "manual or drill")
     need(kv.get("id.drill") == "0", "manual or drill")
 
     # Load previous private run state if --run-dir provided
@@ -526,15 +625,23 @@
         run_dir = Path(args.run_dir)
         state_file = run_dir / "state.json"
         masked_log_file = run_dir / "masked_log.txt"
-        if state_file.is_file():
+        if any(p.exists() or p.is_symlink() for p in (state_file, masked_log_file)):
             try:
+                if not all(p.is_file() and not p.is_symlink() for p in (state_file, masked_log_file)):
+                    raise ValueError()
                 prev_state = json.loads(state_file.read_text(encoding="utf-8"))
-                if masked_log_file.is_file():
-                    raw_prev = masked_log_file.read_text(encoding="utf-8")
-                    prev_logs = raw_prev.splitlines() if raw_prev else []
-            except Exception:
+                raw_prev = masked_log_file.read_bytes()
+                prev_logs = raw_prev.decode("utf-8").splitlines()
+                if not (prev_state["bot"] == args.bot and len(prev_logs) == prev_state["log_lines"] > 0
+                        and hashlib.sha256(raw_prev).hexdigest() == prev_state["masked_log_sha256"]
+                        and re.fullmatch(SHA256_RE, prev_state["log_all_lines_sha256"])
+                        and re.fullmatch(SHA256_RE, prev_state["run_sha256"])
+                        and parse_utc(prev_state["last_audit_utc"])):
+                    raise ValueError()
+            except (OSError, ValueError, KeyError, TypeError):
                 add("log history changed")
-                prev_state = None
+                evidence["verdict"] = "ATTENTION"
+                return evidence, None
 
     # Record checks
     rec = {k[4:]: v for k, v in kv.items() if k.startswith("rec.") and k not in ("rec.sha256", "rec.changed")}
@@ -601,7 +708,11 @@
     need(not hb_missing, "heartbeat missing")
     rid = ""
     audits = []
+    held_samples = []
     if not hb_missing:
+        for prefix in ("hb1.", "hb2."):
+            keys = {k[len(prefix):] for k in kv if k.startswith(prefix)}
+            need(keys - {"sha256", "ageSeconds"} == HB_ALL, "heartbeat flags")
         h1 = {k: kv.get("hb1." + k) for k in HB_ALL}
         h2 = {k: kv.get("hb2." + k) for k in HB_ALL}
         hb_complete = all(v not in (None, "") for v in list(h1.values()) + list(h2.values()))
@@ -631,16 +742,27 @@
                     audits.append((d_dt, c_dt))
 
                 # Flag checks
+                need(all(h[k] in ("True", "False") for k in HB_FLAGS), "heartbeat flags")
+                held_samples.append(h["held"])
                 need(h["completed"] == "True" and h["stateOk"] == "True" and h["validated"] == "True", "heartbeat flags")
                 if h["manualHold"] == "True":
                     add("manual HOLD")
-                if h["held"] == "True" and not args.expected_hold:
-                    add("HOLD")
                 if h["recoveryRequired"] == "True":
                     add("recovery required")
 
             if len(audits) == 2:
                 need(audits[0][1] < audits[1][0], "heartbeat stalled")
+                # Require a fresh post-boundary audit of this trading date. The
+                # Sunday night timer watches startup at the preceding 17:00 reopen.
+                day = datetime.fromisoformat(vps_day)
+                hour, minute = SLOT_BOUNDARY[args.slot]
+                boundary = day.replace(hour=hour, minute=minute)
+                if (args.slot == "night" and args.bot == "FastEval50K"
+                        and local_now_ct.weekday() == 6 and local_now_ct.hour >= 17):
+                    boundary = day - timedelta(hours=7)
+                audit_ct = audits[-1][1].astimezone(CT).replace(tzinfo=None)
+                need(day.weekday() < 5 and boundary < audit_ct and trading_day_ct(audit_ct) == vps_day,
+                     "slot boundary")
                 if prev_state and prev_state.get("last_audit_utc"):
                     prev_audit = parse_utc(prev_state["last_audit_utc"])
                     if prev_audit is not None:
@@ -652,6 +774,7 @@
     full_logs = []
     prev_lines_count = 0
     if not log_missing:
+        need(bool(re.fullmatch(SHA256_RE, kv.get("log.all_lines_sha256", ""))), "log history changed")
         need(kv.get("log.terminated") == "True", "log truncated")
         need(kv.get("log.since_beyond_eof") == "False", "log history changed")
         need(kv.get("log.outputCapped") == "False", "log output capped")
@@ -668,8 +791,13 @@
             if since_n == 0:
                 full_logs = list(received_logs)
                 need(len(full_logs) == total_n, "log truncated")
-                if prev_state and prev_state.get("log_lines", 0) > 0:
-                    prev_lines_count = int(prev_state["log_lines"])
+                if prev_state:
+                    # No raw prefix digest at offset zero. Only an unchanged
+                    # whole log can prove continuity with an existing pin.
+                    need(full_logs == prev_logs and
+                         kv.get("log.all_lines_sha256") == prev_state["log_all_lines_sha256"],
+                         "log history changed")
+                    prev_lines_count = len(prev_logs)
             else:
                 if prev_state and len(prev_logs) == since_n == int(prev_state.get("log_lines", -1)):
                     need(
@@ -684,6 +812,8 @@
                     full_logs = list(received_logs)
 
     evidence["counts"]["logLines"] = len(full_logs)
+    manual_count = sum(c_mn(l) for l in full_logs)
+    need(parse_frac(kv.get("id.manual")) == (manual_count, manual_count), "identity mismatch")
 
     # Full log grammar and run interval analysis
     start_idx = None
@@ -744,7 +874,8 @@
         + r"), Calculate=OnBarClose$"
     )
     build_m = re.fullmatch(build_pat, pre[-1]) if pre else None
-    need(len(pre) >= 3 and build_m is not None, "build or settings mismatch")
+    need(len(pre) == 3 and pre[0].startswith("session close enabled=")
+         and pre[1].startswith("trading hours ") and build_m is not None, "build or settings mismatch")
     if build_m:
         if args.expected_build:
             need(build_m.group(1) == args.expected_build, "build or settings mismatch")
@@ -760,7 +891,7 @@
             r"session close enabled=True, seconds=(\d+), tick=0\.25, point value=2, fees per micro=(.+)",
             s1_lines[0],
         )
-        need(m_s1 is not None and 1 <= int(m_s1.group(1)) <= 59, "build or settings mismatch")
+        need(m_s1 is not None and m_s1.group(1) == "30", "build or settings mismatch")
         if m_s1:
             fee_str = m_s1.group(2)
             if fee_str != "unknown, first fill requires reconciliation":
@@ -770,6 +901,7 @@
                     need(same(verified_fee, args.expected_verified_fee, 1e-9), "build or settings mismatch")
             elif args.expected_verified_fee is not None and args.expected_verified_fee >= 0:
                 add("build or settings mismatch")
+    max_micros = 0
     if len(s2_lines) == 1:
         m_s2 = re.fullmatch(
             r"trading hours .+US Index Futures ETH.+, cash sessions (\d+), ranges (\d+), MaxMicros (\d+), quantity Strategy, brackets PerEntryExecution",
@@ -779,17 +911,21 @@
             m_s2 is not None and int(m_s2.group(1)) >= 120 and int(m_s2.group(2)) >= 10,
             "build or settings mismatch",
         )
-        if m_s2 and args.expected_max_micros is not None:
-            need(int(m_s2.group(3)) == args.expected_max_micros, "build or settings mismatch")
+        if m_s2:
+            max_micros = int(m_s2.group(3))
+            need(max_micros > 0, "build or settings mismatch")
+            if args.expected_max_micros is not None:
+                need(max_micros == args.expected_max_micros, "build or settings mismatch")
     need(
         not any(p.startswith("warning: ") for p in pre),
         "build or settings mismatch",
     )
 
     # Startup and live-on checks
+    contract = re.escape(g_su(segment[0]).group(1))
     need(
         re.fullmatch(
-            r"startup LIVE MNQ (?:\d\d-\d\d|(?:MAR|JUN|SEP|DEC)\d\d), run="
+            r"startup LIVE MNQ " + contract + r", run="
             + re.escape(rid)
             + r", stateOk=True, orders and prices connected=True, flat=True, recovery required=False ",
             segment[0][24:],
@@ -798,11 +934,13 @@
         "build or settings mismatch",
     )
 
-    live_lines = [l[24:] for l in full_logs[start_idx:watchdog_idx] if l[24:].startswith("live on ")]
+    live_lines = [l[24:] for l in segment if l[24:].startswith("live on ")]
+    startup_lines = [l[24:] for l in full_logs[start_idx:watchdog_idx]]
+    startup_sessions = [SESSION_RE.fullmatch(l) for l in startup_lines if l.startswith("session ")]
     expected_mode_text = "evaluation" if args.bot == "FastEval50K" else "funded 11"
     live_m = (
         re.fullmatch(
-            r"live on MNQ (?:\d\d-\d\d|(?:MAR|JUN|SEP|DEC)\d\d), start "
+            r"live on MNQ " + contract + r", start "
             + MONEY
             + r", yardstick ([0-9.]+), active contract True, mode "
             + re.escape(expected_mode_text)
@@ -814,6 +952,10 @@
     )
     need(
         live_m is not None
+        and live_lines[0] in startup_lines
+        and len(startup_sessions) == 1 and startup_sessions[0] is not None
+        and live_m.group(3) == startup_sessions[0].group(7)
+        and live_m.group(3) in ("trading", args.expected_status)
         and finite_float(live_m.group(2)) is not None
         and float(live_m.group(2)) > 0
         and (start_val is None or same(live_m.group(1), start_val)),
@@ -838,12 +980,10 @@
     evidence["counts"]["connections"] = sum(1 for l in segment if c_cn(l))
 
     if args.expected_hold:
-        if len(hold_lines) == 1 and args.expected_hold.lower() in hold_lines[0].lower():
-            pass
-        elif hold_lines:
-            add("HOLD")
+        need(args.expected_hold == "commission unverified" and hold_lines == [COMMISSION_HOLD]
+             and held_samples == ["True", "True"], "HOLD")
     else:
-        need(not hold_lines, "HOLD")
+        need(not hold_lines and "True" not in held_samples, "HOLD")
 
     need(not fault_lines, "safety fault")
     need(not any(c_mn(l) or c_dr(l) for l in full_logs[lo:]), "manual or drill")
@@ -882,9 +1022,10 @@
                     posts[seq_i] = val_f
 
     # Track order states, executions, exposure, reservations, and accounting
-    order_states = {}  # key -> latest state
-    blank_oid_keys = {}  # (name, link, action) -> key
-    seen_execs = {}  # eid -> (signed_qty, qty, price, fee, is_entry)
+    working_orders = 0
+    seen_terminal = set()
+    seen_execs = {}
+    used_orders = set()
     net_signed_qty = 0
     latest_exposure = None
     open_obstacle_pos = False
@@ -898,7 +1039,7 @@
     daily = 0.0
     cursor = 0
     active_trade = None  # dict when between recovery marker and retired
-    close_pending = False
+    close_pending = None
     expect_reminder = None
     last_session_avail = None
     trades_count = 0
@@ -936,7 +1077,7 @@
             if args.expected_status != st_tok:
                 add(f"status {st_tok}")
 
-        if txt.startswith("signed strategy "):
+        if low(line).startswith("signedstrategy"):
             latest_exposure = line
             if not re.fullmatch(EXPO_FLAT, line) and active_trade is None:
                 add("open position")
@@ -948,59 +1089,62 @@
         elif txt.startswith("account obstacle: unresolved order "):
             open_obstacle_ord = True
 
+        # Like the ordinary ledger, allow only exact execution repeats and
+        # identical identified terminal callbacks outside the reservation.
+        if txt.startswith("duplicate execution "):
+            need(txt.removeprefix("duplicate execution ") in seen_execs, "orphan trade event")
+            continue
         if txt.startswith("order "):
             m = ORDER_RE.fullmatch(txt)
             if not m:
                 add("log grammar")
-            else:
-                oid, oname, olink, oact, ostate, _oqty, _ofill, _ostop, _olim, oerr, _oco, _ots = m.groups()
-                if ostate == "Rejected" or oerr != "NoError":
-                    add("order rejected")
-                sig_key = (oname, olink, oact)
-                if oid:
-                    if sig_key in blank_oid_keys and blank_oid_keys[sig_key] in order_states:
-                        del order_states[blank_oid_keys.pop(sig_key)]
-                    order_states[("id", oid)] = ostate
-                else:
-                    bk = ("blank", oname, olink, oact)
-                    blank_oid_keys[sig_key] = bk
-                    order_states[bk] = ostate
+                continue
+            oid, name, link, action, status, qty, filled, stop, limit, error, oco, _ = m.groups()
+            if status == "Rejected" or error != "NoError":
+                add("order rejected")
+            event = Order(oid, name, link, action, status, int(qty), int(filled), float(stop), float(limit), oco)
+            if oid and status in TERMINAL_ORDER_STATES:
+                if event in seen_terminal:
+                    continue
+                seen_terminal.add(event)
+            need(0 <= event.filled <= event.qty and event.qty > 0 and oid not in used_orders, "order evidence")
+            if active_trade is not None:
+                active_trade["orders"].append(event)
 
         if txt.startswith("execution "):
             m = EXEC_RE.fullmatch(txt)
             if not m:
                 add("log grammar")
-            else:
-                eid, _oid, ename, eact, eqty_s, eprice_s, esig, _ets, efee_s = m.groups()
-                eqty = int(eqty_s)
-                eprice = finite_float(eprice_s)
-                efee = finite_float(efee_s)
-                if eprice is None or efee is None or eqty <= 0:
-                    add("record inconsistent")
-                elif eid not in seen_execs:
-                    sgn = eqty if eact in ("Buy", "BuyToCover") else -eqty
-                    net_signed_qty += sgn
-                    is_entry = esig == ""
-                    seen_execs[eid] = (sgn, eqty, eprice, efee, is_entry, ename)
-                    if active_trade is not None:
-                        active_trade["execs"].append((eid, sgn, eqty, eprice, efee, is_entry))
-                else:
-                    prev_e = seen_execs[eid]
-                    sgn = eqty if eact in ("Buy", "BuyToCover") else -eqty
-                    need(
-                        prev_e[0] == sgn
-                        and prev_e[1] == eqty
-                        and same(prev_e[2], eprice, 1e-7)
-                        and same(prev_e[3], efee, 1e-7),
-                        "record inconsistent",
-                    )
+                continue
+            eid, oid, name, action, qty, price, link, when, fee = m.groups()
+            if eid in seen_execs:
+                need(seen_execs[eid] == txt, "record inconsistent")
+                continue
+            seen_execs[eid] = txt
+            dt = datetime.fromisoformat(when.replace("Z", "+00:00"))
+            if dt.tzinfo:
+                dt = dt.astimezone(CT).replace(tzinfo=None)
+            fill = Fill(eid, oid, name, action, link, int(qty), float(price), float(fee), dt)
+            need(fill.qty > 0 and math.isfinite(fill.price) and fill.price > 0
+                 and math.isfinite(fill.fee) and fill.fee >= 0, "record inconsistent")
+            net_signed_qty += fill.qty if action in ("Buy", "BuyToCover") else -fill.qty
+            if active_trade is not None:
+                need(active_trade["expected"] is None, "record inconsistent")
+                active_trade["execs"].append(fill)
+
+        if txt.startswith(TRADE_EVENTS):
+            if active_trade is None:
+                add("orphan trade event")
+                continue
+            if not txt.startswith("submitting "):
+                need(active_trade["side"] is not None, "open reservation")
 
         if txt.startswith("prior confirmed close"):
             m = PRIOR_CLOSE_RE.fullmatch(txt)
             if not m or active_trade is not None or close_pending:
                 add("record inconsistent")
             else:
-                close_pending = True
+                close_pending = m.groups()
                 pday, pprof = m.groups()
                 if sessions and balance is not None and start_val is not None:
                     need(pday == sessions[-1] and same(pprof, balance - start_val), "record inconsistent")
@@ -1019,6 +1163,13 @@
             need(trading_day_ct(line_ts(line)) == sday, "record inconsistent")
             if start_val is not None:
                 need(same(srm, min(smod, scash - start_val) - sfl), "model inconsistent")
+                new_day = bool(close_pending) or (not sessions and args.bot == "FastFunded50K")
+                check_status(scash - start_val, sfl, sstat, new_day)
+                if close_pending:
+                    pday, pprof = close_pending
+                    need(pday < sday and same(pprof, scash - start_val)
+                         and sfl + .005001 >= min(float(pprof) - TRAILING, FLOOR_LOCK),
+                         "record inconsistent")
             if not sessions:
                 balance = scash
                 model = smod
@@ -1026,10 +1177,10 @@
                 daily = sdp
                 cur_day = sday
                 sessions.append(sday)
-                close_pending = False
+                close_pending = None
             elif sday != sessions[-1]:
                 need(close_pending, "record inconsistent")
-                close_pending = False
+                close_pending = None
                 if start_val is not None and balance is not None and floor is not None:
                     floor = max(floor, min(balance - start_val - TRAILING, FLOOR_LOCK))
                     model = balance - start_val
@@ -1061,7 +1212,7 @@
                 if sstat == "trading" and avail >= PAYOUT_MIN + 0.005:
                     expect_reminder = avail
 
-        elif txt.startswith("recovery marker installed for "):
+        elif txt.startswith("recovery marker"):
             m = MARKER_RE.fullmatch(txt)
             if not m or active_trade is not None or cur_day is None:
                 add("open reservation")
@@ -1071,7 +1222,10 @@
                     "slot": None,
                     "side": None,
                     "qty_req": None,
+                    "orders": [],
+                    "returns": [],
                     "execs": [],
+                    "applied": {},
                     "expected": None,
                     "confirmed": None,
                     "closed": None,
@@ -1085,7 +1239,9 @@
                     add("log grammar")
                 else:
                     tslot, tsig, tside, tsize, _tst, _ttg, _tdl, tc0, tm0, tr0 = m.groups()
-                    need(tsig == active_trade["signal"], "open reservation")
+                    need(active_trade["side"] is None and tsig == active_trade["signal"], "open reservation")
+                    need(1 <= int(tsize) <= max_micros and tsig.startswith("FPL" if tside == "1" else "FPS"),
+                         "record inconsistent")
                     if args.bot == "FastFunded50K":
                         need(tslot != "night", "night slot entry")
                         need(daily < FUNDED_DAY_CAP, "funded daily cap")
@@ -1099,27 +1255,44 @@
                             and same(tr0, min(model, balance - start_val) - floor),
                             "model inconsistent",
                         )
+            elif txt.startswith("entry return "):
+                prefix = "entry return " + active_trade["signal"] + " "
+                need(txt.startswith(prefix), "order evidence")
+                active_trade["returns"].append((len(active_trade["orders"]), txt.removeprefix(prefix)))
+            elif txt.startswith("applied "):
+                m = APPLIED_RE.fullmatch(txt)
+                applied = active_trade["applied"]
+                exits = {x.eid: x for x in active_trade["execs"] if x.link}
+                if not m or m[1] not in exits or m[1] in applied or active_trade["expected"]:
+                    add("record inconsistent")
+                else:
+                    key, day, qty, total, left = m.groups()
+                    applied[key] = exits[key]
+                    closed = sum(x.qty for x in applied.values())
+                    need(day == cur_day and closed == int(total) <= int(qty) <= (active_trade["qty_req"] or 0)
+                         and int(left) == int(qty) - closed, "record inconsistent")
             elif txt.startswith("cash expected "):
                 m = EXPECTED_RE.fullmatch(txt)
-                if m:
+                if m and active_trade["expected"] is None:
                     active_trade["expected"] = m.groups()
                 else:
                     add("model inconsistent")
             elif txt.startswith("cash confirmed "):
                 m = CONFIRMED_RE.fullmatch(txt)
-                if m:
+                if m and active_trade["expected"] and active_trade["confirmed"] is None:
                     active_trade["confirmed"] = m.groups()
                 else:
                     add("model inconsistent")
             elif txt.startswith("closed "):
                 m = CLOSE_RE.fullmatch(txt)
-                if m:
+                if (m and active_trade["expected"] and active_trade["closed"] is None
+                        and not active_trade["confirmed"]):
                     active_trade["closed"] = m.groups()
                 else:
                     add("model inconsistent")
             elif txt.startswith("cash observed "):
                 m = OBSERVED_RE.fullmatch(txt)
-                if m:
+                if m and active_trade["expected"] and not active_trade["confirmed"]:
                     active_trade["observed"] = m.groups()
                 else:
                     add("model inconsistent")
@@ -1133,18 +1306,24 @@
                         add(f"status {rstat}")
                     # Validate trade arithmetic against running balance/model/daily
                     tr = active_trade
-                    ent = [e for e in tr["execs"] if e[5]]
-                    ext = [e for e in tr["execs"] if not e[5]]
-                    eq = sum(e[2] for e in ent)
-                    xq = sum(e[2] for e in ext)
+                    working_orders += reconcile_orders(tr, need)
+                    used_orders.update(o.oid for o in tr["orders"] if o.oid)
+                    ent = [e for e in tr["execs"] if not e.link]
+                    ext = [e for e in tr["execs"] if e.link]
+                    eq = sum(e.qty for e in ent)
+                    xq = sum(e.qty for e in ext)
                     need(eq == xq, "open position")
+                    need(set(tr["applied"]) == {e.eid for e in ext}, "record inconsistent")
+                    need(eq <= (tr["qty_req"] or 0), "order evidence")
+                    need(eq or not tr["closed"], "model inconsistent")
                     if tr["side"] is not None and balance is not None and model is not None and start_val is not None:
                         side = tr["side"]
-                        paid = sum(e[2] * e[3] for e in ent)
-                        recv = sum(e[2] * e[3] for e in ext)
+                        before = balance
+                        paid = sum(e.qty * e.price for e in ent)
+                        recv = sum(e.qty * e.price for e in ext)
                         gross = (recv - paid) * side * 2.0
                         modeled_net = gross - eq * cost_per_micro
-                        rep_fees = sum(e[4] for e in tr["execs"])
+                        rep_fees = sum(e.fee for e in tr["execs"])
                         new_model = model + modeled_net
                         new_daily = daily + modeled_net
                         if tr["expected"] is not None:
@@ -1158,6 +1337,9 @@
                             )
                             if verified_fee is not None:
                                 need(same(ecash, balance + gross - eq * verified_fee), "record inconsistent")
+                                need(same(rep_fees, eq * verified_fee), "record inconsistent")
+                            elif eq:
+                                add("record inconsistent")
                             exp_cash_val = float(ecash)
                         else:
                             add("model inconsistent")
@@ -1177,11 +1359,13 @@
                             add("model inconsistent")
                             balance = exp_cash_val
 
+                        check_status(balance - start_val, floor, rstat)
                         if eq > 0:
                             if tr["closed"] is not None:
-                                cdir, cunits, cep, cxp, _ccloser, cmod2, cdaypnl, cdate = tr["closed"]
+                                cdir, cunits, cep, cxp, closer, cmod2, cdaypnl, cdate = tr["closed"]
                                 need(
                                     cdir == ("long" if side == 1 else "short")
+                                    and tr["applied"] and closer == next(reversed(tr["applied"].values())).name
                                     and int(cunits) == eq
                                     and same(cep, paid / eq, 1e-6)
                                     and same(cxp, recv / eq, 1e-6)
@@ -1192,18 +1376,25 @@
                                 )
                             else:
                                 add("model inconsistent")
-                            if tr["observed"] is not None:
+                            if tr["observed"] and tr["expected"]:
                                 ocached, oupd, oseq_s, opre_s = tr["observed"]
                                 oseq, opre = int(oseq_s), int(opre_s)
-                                need(
-                                    same(ocached, balance)
-                                    and same(oupd, balance)
-                                    and cursor <= opre < oseq,
-                                    "record inconsistent",
-                                )
-                                if posts:
-                                    need(oseq in posts and same(posts[oseq], balance), "record inconsistent")
-                                cursor = oseq
+                                if need(cursor <= opre <= int(eseq) < oseq <= len(posts), "record inconsistent"):
+                                    need(same(ocached, balance) and same(oupd, balance)
+                                         and same(posts.get(oseq), balance), "record inconsistent")
+                                    need(all(same(posts.get(n), before) for n in range(cursor + 1, opre + 1)),
+                                         "unexplained cash change")
+                                    # CashPathAgrees: a later correction cannot erase an unexplained debit.
+                                    debit = sum(e.fee for e in ent)
+                                    path = [posts.get(n, math.nan) for n in range(opre + 1, oseq + 1)]
+                                    need(all(before - debit - .005001 <= val <= before + .005001 or
+                                             balance - .005001 <= val <= balance + rep_fees + .005001
+                                             for val in path), "unexplained cash change")
+                                    if same(before, balance):
+                                        need(any(not same(val, before) for val in path[:-1]), "unexplained cash change")
+                                    cursor = oseq
+                            else:
+                                add("record inconsistent")
                         model = new_model
                         daily = new_daily
                         trades_count += 1
@@ -1216,9 +1407,10 @@
     need(not close_pending, "record inconsistent")
 
     # Post-slot / flat / working-order checks
-    working_orders = [k for k, st in order_states.items() if st not in TERMINAL_ORDER_STATES]
+    if active_trade is not None:
+        working_orders += reconcile_orders(active_trade, need)
     evidence["counts"]["trades"] = trades_count
-    evidence["counts"]["workingOrders"] = len(working_orders)
+    evidence["counts"]["workingOrders"] = working_orders
     evidence["counts"]["netSignedQty"] = net_signed_qty
 
     if active_trade is not None:
@@ -1227,7 +1419,7 @@
         add("working order")
     if net_signed_qty != 0 or open_obstacle_pos:
         add("open position")
-    if latest_exposure is not None and not re.fullmatch(EXPO_FLAT, latest_exposure):
+    if latest_exposure is None or not re.fullmatch(EXPO_FLAT, latest_exposure):
         add("open position")
 
     # Final reconciliation of running ledger vs durable format-9 record
@@ -1251,15 +1443,10 @@
         need(model_ok, "model inconsistent")
         if posts:
             need(
-                all(same(posts[n], balance) for n in range(cursor + 1, len(posts) + 1)),
+                all(same(posts.get(n), balance) for n in range(cursor + 1, len(posts) + 1)),
                 "unexplained cash change",
             )
-        if rec_status == "":
-            need(conf_profit > floor_val, "floor breached")
-            if args.bot == "FastEval50K":
-                need(conf_profit < FIRM_PASS_PROFIT + 0.005, "record inconsistent")
-            else:
-                need(conf_profit - floor_val >= STUCK_ROOM - 0.005, "funded room")
+        check_status(conf_profit, floor_val, rec_status)
     else:
         add("record inconsistent")
 
@@ -1341,21 +1528,27 @@
     evidence, next_state = evaluate(args, raw_text)
     status_line, reminder = format_output(args.bot, args.slot, evidence["issues"], evidence["reminder"])
 
-    if args.evidence_dir:
-        ev_dir = Path(args.evidence_dir)
-        ev_dir.mkdir(parents=True, exist_ok=True)
-        os.chmod(ev_dir, 0o700)
-        atomic_write(ev_dir / "evidence.json", json.dumps(evidence, indent=2, sort_keys=True) + "\n")
-        summary_text = status_line + ("\n" + reminder if reminder else "") + "\n"
-        atomic_write(ev_dir / "summary.txt", summary_text)
-
-    if args.run_dir and next_state is not None:
-        run_dir = Path(args.run_dir)
-        run_dir.mkdir(parents=True, exist_ok=True)
-        os.chmod(run_dir, 0o700)
-        full_logs = next_state.pop("full_logs")
-        atomic_write(run_dir / "masked_log.txt", "\n".join(full_logs) + ("\n" if full_logs else ""))
-        atomic_write(run_dir / "state.json", json.dumps(next_state, indent=2, sort_keys=True) + "\n")
+    try:
+        if args.evidence_dir:
+            ev_dir = Path(args.evidence_dir)
+            ev_dir.mkdir(parents=True, exist_ok=True)
+            os.chmod(ev_dir, 0o700)
+            atomic_write(ev_dir / "evidence.json", json.dumps(evidence, indent=2, sort_keys=True) + "\n")
+            summary_text = status_line + ("\n" + reminder if reminder else "") + "\n"
+            atomic_write(ev_dir / "summary.txt", summary_text)
+
+        if args.run_dir and next_state is not None:
+            run_dir = Path(args.run_dir)
+            run_dir.mkdir(parents=True, exist_ok=True)
+            os.chmod(run_dir, 0o700)
+            full_logs = next_state.pop("full_logs")
+            cache_text = "\n".join(full_logs) + "\n"
+            next_state["masked_log_sha256"] = sha256_text(cache_text)
+            atomic_write(run_dir / "masked_log.txt", cache_text)
+            atomic_write(run_dir / "state.json", json.dumps(next_state, indent=2, sort_keys=True) + "\n")
+    except OSError:
+        status_line = f"LIVE ATTENTION {args.bot} {args.slot}: evidence unavailable"
+        evidence["verdict"] = "ATTENTION"
 
     print(status_line)
     if reminder:
````

### `live_watch/live_state_read.ps1`

````diff
--- a/live_watch/live_state_read.ps1
+++ b/live_watch/live_state_read.ps1
@@ -54,6 +54,18 @@
     return (Get-BytesSha256Hex -Bytes $bytes)
 }
 
+function Assert-UnlinkedPath {
+    param([string]$LiteralPath)
+    $path = [System.IO.Path]::GetFullPath($LiteralPath)
+    while ($path) {
+        $item = Get-Item -LiteralPath $path -Force -ErrorAction Stop
+        if (($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -or $item.LinkType) {
+            throw 'linked input'
+        }
+        $path = [System.IO.Path]::GetDirectoryName($path)
+    }
+}
+
 function Read-AllBytesShared {
     param([string]$LiteralPath)
     $share = [System.IO.FileShare]::ReadWrite -bor [System.IO.FileShare]::Delete
@@ -61,6 +73,7 @@
         $fs = $null
         $ms = $null
         try {
+            Assert-UnlinkedPath $LiteralPath
             $fs = [System.IO.FileStream]::new(
                 $LiteralPath,
                 [System.IO.FileMode]::Open,
@@ -89,7 +102,7 @@
         [byte[]]$Bytes
     )
     if ($Bytes.Length -eq 0) { return ,@() }
-    $text = [System.Text.Encoding]::UTF8.GetString($Bytes)
+    $text = [System.Text.UTF8Encoding]::new($false, $true).GetString($Bytes)
     if ($text.Length -gt 0 -and [int][char]$text[0] -eq 0xFEFF) {
         $text = $text.Substring(1)
     }
@@ -184,7 +197,11 @@
 }
 
 # --- 1. Discover single live account stem (refuse 0, >1, DEMO*, Sim*, digits-only) ---
+Assert-UnlinkedPath $stateDir
 $items = @(Get-ChildItem -LiteralPath $stateDir -Force -ErrorAction Stop)
+foreach ($item in $items) {
+    if ($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) { throw 'linked input' }
+}
 $files = @($items | Where-Object { -not $_.PSIsContainer } | Sort-Object -Property Name)
 $dirs = @($items | Where-Object { $_.PSIsContainer })
 
@@ -285,17 +302,40 @@
 $rawAccount = ''
 $accountLines = 0
 $recBadLines = 0
+$number = '^-?[0-9]+(?:\.[0-9]+)?(?:[Ee][+-]?[0-9]+)?$'
+$dateField = '^\d{4}-\d\d-\d\d$'
+$recordPatterns = @{
+    format = '^9$'
+    account = '^[^\p{Cc}\p{Zl}\p{Zp}]+$'
+    mode = '^(evaluation|funded)$'
+    FundedVersion = '^(10|11)$'
+    start = $number
+    floor = $number
+    status = '^(PASSED|FAILED|REPLACE|STUCK|RECOVERY)?$'
+    lastEod = $dateField
+    confirmedProfit = $number
+    confirmedDate = $dateField
+    modelProfit = $number
+    modelDate = $dateField
+    dayPnl = $number
+    dayPnlDate = $dateField
+    recoveryRequired = '^[01]$'
+    pendingSignal = '^(FP[LS]\d+_[0-9a-f]{32})?$'
+    pendingDate = '^(\d{4}-\d\d-\d\d)?$'
+}
+$seen = @{}
 foreach ($rl in $recLines) {
-    $eqCount = ([regex]::Matches($rl, '=')).Count
-    if ($eqCount -ne 1) {
-        $recBadLines++
-        continue
-    }
-    if ($rl -clike 'account=*') {
+    if ($rl -cnotmatch '^([a-zA-Z]+)=([^=]*)$') { throw 'invalid record' }
+    $key = $Matches[1]
+    $value = $Matches[2]
+    if ($key -cnotin $recordPatterns.Keys -or $seen.ContainsKey($key) -or
+        $value -cnotmatch $recordPatterns[$key]) {
+        throw 'invalid record'
+    }
+    $seen[$key] = $true
+    if ($key -ceq 'account') {
         $accountLines++
-        if ($accountLines -eq 1) {
-            $rawAccount = $rl.Substring(8)
-        }
+        $rawAccount = $value
     }
 }
 
@@ -310,9 +350,10 @@
     exit 1
 }
 
-$accountMatchesStem = $false
-if ($accountLines -eq 1 -and -not [string]::IsNullOrEmpty($rawAccount)) {
-    $accountMatchesStem = ((ConvertTo-SafeStem -AccountName $rawAccount) -ceq $stem)
+$accountMatchesStem = [string]::Equals((ConvertTo-SafeStem $rawAccount), $stem, [StringComparison]::Ordinal)
+if ($seen.Count -ne $recordPatterns.Count -or $accountLines -ne 1 -or
+    [string]::IsNullOrWhiteSpace($rawAccount) -or -not $accountMatchesStem) {
+    throw 'invalid record'
 }
 
 # --- 3. Build sanitizer (masks paths, raw account name, and stem to LIVE) ---
@@ -384,31 +425,28 @@
     $res.missing = $false
     $res.sha256 = Get-BytesSha256Hex -Bytes $bytes
     $lines = Split-PhysicalLines -Bytes $bytes
+    $flags = @('completed','held','manualHold','stateOk','validated','recoveryRequired')
+    $keys = $flags + @('dispatchUtc','lastCompletedAuditUtc','run')
+    if ($lines.Count -ne $keys.Count) { throw 'invalid heartbeat' }
     foreach ($l in $lines) {
-        if ($l -eq '') { continue }
-        $idx = $l.IndexOf('=')
-        if ($idx -gt 0) {
-            $k = $l.Substring(0, $idx)
-            $v = ConvertTo-MaskedText -InputText $l.Substring($idx + 1)
-            $res.fields[$k] = $v
-        }
-    }
-    if ($res.fields.Contains('run')) {
-        $res.run = [string]$res.fields['run']
-    }
-    if ($res.fields.Contains('lastCompletedAuditUtc')) {
-        $auditDt = Parse-UtcIso -Value ([string]$res.fields['lastCompletedAuditUtc'])
-        if ($null -ne $auditDt) {
-            $ageSec = ($SampleUtc - $auditDt).TotalSeconds
-            $res.age = $ageSec.ToString('F2', [System.Globalization.CultureInfo]::InvariantCulture)
-        }
-        else {
-            $res.age = 'invalid'
-        }
-    }
-    else {
-        $res.age = 'invalid'
-    }
+        if ($l -cnotmatch '^([a-zA-Z]+)=([^=]+)$') { throw 'invalid heartbeat' }
+        $k = $Matches[1]
+        $v = $Matches[2]
+        if ($k -cnotin $keys -or $res.fields.Contains($k)) { throw 'invalid heartbeat' }
+        if ($k -cin $flags) {
+            if ($v -cnotin @('True','False')) { throw 'invalid heartbeat' }
+        }
+        elseif ($k -ceq 'run') {
+            if ($v -cnotmatch '^[0-9a-f]{32}$') { throw 'invalid heartbeat' }
+        }
+        elseif ($null -eq (Parse-UtcIso $v)) {
+            throw 'invalid heartbeat'
+        }
+        $res.fields[$k] = $v
+    }
+    $res.run = $res.fields['run']
+    $auditDt = Parse-UtcIso $res.fields['lastCompletedAuditUtc']
+    $res.age = ($SampleUtc - $auditDt).TotalSeconds.ToString('F2', [System.Globalization.CultureInfo]::InvariantCulture)
     return $res
 }
 
@@ -429,6 +467,7 @@
 $recBytes2 = Read-AllBytesShared -LiteralPath $recPath
 $recSha2 = Get-BytesSha256Hex -Bytes $recBytes2
 $recChanged = ($recSha1 -cne $recSha2)
+if ($recChanged -or $hb1.run -cne $hb2.run) { throw 'unstable input' }
 
 # --- 5. NinjaTrader process and installed source/DLL hashes ---
 $ntProcs = @(Get-Process -Name 'NinjaTrader' -ErrorAction SilentlyContinue)
@@ -484,39 +523,43 @@
         $logPrefixSha256 = Get-Utf8Sha256Hex -Text ($prefixSlice -join "`n")
     }
 
-    $hbEndWin = '\' + $stem + '.txt.heartbeat'
-    $hbEndPosix = '/' + $stem + '.txt.heartbeat'
-    $mnEndWin = '\' + $stem + '.manual'
-    $mnEndPosix = '/' + $stem + '.manual'
-
+    $stamp = '^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d{3} '
+    $startup = $stamp + 'startup (.+) MNQ (?:03-27|MAR27), run=([0-9a-f]{32}), stateOk=(?:True|False), orders and prices connected=(?:True|False), flat=(?:True|False), recovery required=(?:False (?:FP[LS]\d+_[0-9a-f]{32})?|True FP[LS]\d+_[0-9a-f]{32} \d{4}-\d\d-\d\d)$'
+    $watchdog = $stamp + 'watchdog started, heartbeat (.+), run=([0-9a-f]{32})$'
+    $manual = $stamp + 'MANUAL (?:ON|OFF) UTC \d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{7}Z (.+), run=([0-9a-f]{32}), HOLD, no authored orders until reconciliation and restart$'
+    # Check every raw identity, including the part skipped by an incremental read.
     foreach ($rawLine in $allLogLines) {
-        if ($rawLine -cmatch '^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{3} startup (.+?) MNQ (?:\d\d-\d\d|(?:MAR|JUN|SEP|DEC)\d\d), run=([0-9a-f]{32})\b') {
+        if ($rawLine -imatch '^\S+\s+\S+\s+startup|\bstartup\s+.*\bMNQ') {
+            if ($rawLine -cmatch ($stamp + 'startup requires connected order and price services$')) { continue }
+            if ($rawLine -cnotmatch $startup -or
+                -not [string]::Equals($Matches[1], $rawAccount, [StringComparison]::Ordinal)) {
+                throw 'invalid startup identity'
+            }
             $idSuTot++
-            if ($Matches[1] -ceq $rawAccount) { $idSuOk++ }
+            $idSuOk++
             $logLatestStartupRun = $Matches[2]
         }
-        elseif ($rawLine -cmatch '^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{3} startup (\S+) ') {
-            $idSuTot++
-            if ($Matches[1] -ceq $rawAccount) { $idSuOk++ }
-        }
-        if ($rawLine -cmatch '^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{3} watchdog started, heartbeat (.+), run=[0-9a-f]{32}$') {
+        if ($rawLine -imatch 'watchdog\s*start|,\s*heartbeat\s') {
+            if ($rawLine -cnotmatch $watchdog -or $Matches[2] -cne $logLatestStartupRun -or
+                -not [string]::Equals($Matches[1], $hbPath, [StringComparison]::Ordinal)) {
+                throw 'invalid watchdog identity'
+            }
             $idWsTot++
-            $p = $Matches[1]
-            if ($p -ieq $hbPath -or $p.EndsWith($hbEndWin, [System.StringComparison]::OrdinalIgnoreCase) -or $p.EndsWith($hbEndPosix, [System.StringComparison]::OrdinalIgnoreCase)) {
-                $idWsOk++
+            $idWsOk++
+        }
+        if ($rawLine -imatch '\bmanual\s*(?:on|off)\b') {
+            if ($rawLine -cnotmatch $manual -or $Matches[2] -cne $logLatestStartupRun -or
+                -not [string]::Equals($Matches[1], $manualPath, [StringComparison]::Ordinal)) {
+                throw 'invalid manual identity'
             }
-        }
-        if ($rawLine -cmatch 'MANUAL (?:ON|OFF) UTC \S+ (.+), run=\S+, HOLD') {
             $idMnTot++
-            $p = $Matches[1]
-            if ($p -ieq $manualPath -or $p.EndsWith($mnEndWin, [System.StringComparison]::OrdinalIgnoreCase) -or $p.EndsWith($mnEndPosix, [System.StringComparison]::OrdinalIgnoreCase)) {
-                $idMnOk++
-            }
-        }
-        if ($rawLine -cmatch 'Simulation drills enabled on ') {
-            $idDrTot++
-        }
-    }
+            $idMnOk++
+        }
+        if ($rawLine -imatch 'Simulation\s*drills\s*enabled') {
+            throw 'unexpected drill identity'
+        }
+    }
+    if (-not $hb2.missing -and $logLatestStartupRun -cne $hb2.run) { throw 'invalid run identity' }
 
     if (-not $logBeyondEof -and $SinceLine -lt $logCount) {
         $sentBytes = 0
@@ -569,8 +612,6 @@
 Write-Output "recmeta.accountLines=$accountLines"
 Write-Output "recmeta.accountMatchesStem=$accountMatchesStem"
 foreach ($rl in $recLines) {
-    $eqCount = ([regex]::Matches($rl, '=')).Count
-    if ($eqCount -ne 1) { continue }
     if ($rl -clike 'account=*') {
         Write-Output 'rec.account=LIVE'
     }
````

### `live_watch/log_grammar.py`

````diff
--- a/live_watch/log_grammar.py
+++ b/live_watch/log_grammar.py
@@ -10,7 +10,7 @@
 TS = r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d{3} "
 RUNID = r"[0-9a-f]{32}"
 SIGF = r"FP[LS]\d+_[0-9a-f]{32}"
-CONTRACT = r"(?:\d\d-\d\d|(?:MAR|JUN|SEP|DEC)\d\d)"
+CONTRACT = r"(?:03-27|MAR27)"
 PATH = r"(?=[^,\s])(?:(?!run=)[^,])+"
 
 GR_SU = (
@@ -185,7 +185,7 @@
 
     Permits only fully Connected updates and, during initial startup (before order/trade
     activity, rollover, or prior checks, and within startup_window_sec of watchdog start),
-    a single deferred Connecting/Connecting update while both live services read Connected,
+    one or more deferred Connecting/Connecting reports while both live services read Connected,
     followed by one 'connection confirmed, deferred update cleared' clearance.
     Any later Connecting/Connecting pair or adverse connection report is refused.
     """
@@ -193,6 +193,7 @@
     open_ = False
     cleared = False
     past_start = False
+    watchdog_started = False
     sessions_seen = 0
 
     for idx, line in enumerate(lines):
@@ -201,6 +202,11 @@
         if "connectionlost,orders" in b or "orderorpriceconnectionunavailable" in b:
             out.append("connection loss logged")
         if not c_cn(line):
+            if g_ws(line):
+                watchdog_started = True
+            # BeginDay may close the prior date at startup, before session one.
+            if b.startswith("priorconfirmedclose") and (sessions_seen or watchdog_started):
+                past_start = True
             if line[24:].startswith("session "):
                 sessions_seen += 1
                 if sessions_seen >= 2:
@@ -213,7 +219,6 @@
                     "order",
                     "execution",
                     "watchdogstopped",
-                    "priorconfirmedclose",
                 )
             ):
                 past_start = True
@@ -227,7 +232,7 @@
             st, pst, pv, ppv, lst, lpst, d = m.groups()
             if (lst, lpst) != ("Connected", "Connected"):
                 out.append("live service not Connected")
-            elif watchdog_ts is not None and ts is not None and ts > watchdog_ts and "ConnectionLost" in (pv, ppv):
+            elif watchdog_started and "ConnectionLost" in (pv, ppv):
                 out.append("ConnectionLost after watchdog start")
             elif d == "True":
                 if (st, pst) != ("Connecting", "Connecting"):
````

### `live_watch/tests/fixture.py`

````diff
--- a/live_watch/tests/fixture.py
+++ b/live_watch/tests/fixture.py
@@ -119,6 +119,7 @@
             t,
             f"startup {self.raw_account} MNQ 03-27, run={self.rid}, stateOk=True, orders and prices connected=True, flat=True, recovery required=False ",
         )
+        self.note(t, "signed strategy 0, PositionAccount 0, account row 0, ledger 0, other exposure False: agree")
         self.emit_session(t, self.day, rollover=False)
         mode_txt = "evaluation" if self.bot == "FastEval50K" else "funded 11"
         stat_txt = self.status or "trading"
@@ -353,9 +354,11 @@
         (state_dir / f"{self.stem}.txt.heartbeat").write_text(
             self.heartbeat_text(hb_dispatch_utc, hb_audit_utc), encoding="utf-8"
         )
-        (state_dir / f"{self.stem}.log").write_text(
-            "\n".join(self.log) + ("\n" if self.log else ""), encoding="utf-8"
-        )
+        # The reader verifies the actual path in the log, including the directory.
+        disk_log = "\n".join(self.log) + ("\n" if self.log else "")
+        disk_log = disk_log.replace(self._win_hb_path(), str(state_dir / f"{self.stem}.txt.heartbeat"))
+        disk_log = disk_log.replace(self._win_manual_path(), str(state_dir / f"{self.stem}.manual"))
+        (state_dir / f"{self.stem}.log").write_text(disk_log, encoding="utf-8")
         (state_dir / f"{self.stem}.lock").write_bytes(b"")
         if self.gate_present:
             (state_dir / f"{self.stem}.manual.gate").write_bytes(b"")
````

### `live_watch/tests/stub_ssh.py`

````diff
--- a/live_watch/tests/stub_ssh.py
+++ b/live_watch/tests/stub_ssh.py
@@ -159,6 +159,16 @@
             out = out.replace("nt.running=False\n", "nt.running=True\n").replace(
                 "nt.processCount=0\n", "nt.processCount=1\n"
             )
+            # Replay the real sampling interval and heartbeat ages at the synthetic slot time.
+            from datetime import datetime
+            first = re.search(r"^nowUtc=(.+)$", out, re.M)
+            if first:
+                shift = datetime.fromisoformat(env["LIVE_NOW_UTC"]) - datetime.fromisoformat(first[1])
+                def shifted(m):
+                    dt = datetime.fromisoformat(m[2]) + shift
+                    return m[1] + dt.strftime("%Y-%m-%dT%H:%M:%S.%f") + "0Z"
+                out = re.sub(r"^((?:nowUtc2?|hb[12]\.(?:dispatchUtc|lastCompletedAuditUtc))=)(.+)$",
+                             shifted, out, flags=re.M)
         sys.stdout.write(out)
         sys.stderr.write(p.stderr)
         return p.returncode
````

### `live_watch/tests/test_live_watch.py`

````diff
--- a/live_watch/tests/test_live_watch.py
+++ b/live_watch/tests/test_live_watch.py
@@ -515,7 +515,7 @@
 
     # ---- 10. Real pwsh: live_state_read.ps1 valid shared-read, 7s advancing hb, masking, SinceLine ----
     def test_10_pwsh_live_state_read_shared_and_masked(self):
-        nt_dir = self.tmp / "nt_vps"
+        nt_dir = (self.tmp / "nt_vps").resolve()
         now_utc = datetime.now(timezone.utc)
         now_ct = now_utc.astimezone(CT).replace(tzinfo=None)
         day = (now_ct + timedelta(minutes=420)).date().isoformat()
@@ -627,7 +627,7 @@
         ]
         for label, entries, want_err, secrets in cases:
             with self.subTest(case=label):
-                nt_dir = self.tmp / f"bad_{label}"
+                nt_dir = (self.tmp / f"bad_{label}").resolve()
                 sdir = nt_dir / "FastEval50K"
                 sdir.mkdir(parents=True)
                 for stem, acct in entries:
@@ -658,7 +658,7 @@
                     self.assertNotIn(sec, p.stdout, f"Stem/account {sec} leaked in {label}")
 
         # Also test 1 valid .txt plus stray second stem .log -> ambiguous_stems
-        nt_dir = self.tmp / "bad_stray_log"
+        nt_dir = (self.tmp / "bad_stray_log").resolve()
         sdir = nt_dir / "FastEval50K"
         sdir.mkdir(parents=True)
         (sdir / "SYNTH_MAIN.txt").write_text("format=9\naccount=SYNTH_MAIN\n", encoding="utf-8")
@@ -783,9 +783,9 @@
 
     # ---- 13. Full end-to-end pipeline: live_check.sh -> stub_ssh -> REAL pwsh dispatch -> live_state_read -> live_eval -> stub_wake ----
     def test_13_end_to_end_through_real_pwsh_dispatch(self):
-        nt_dir = self.tmp / "e2e_nt"
+        nt_dir = (self.tmp / "e2e_nt").resolve()
         now_utc = datetime.now(timezone.utc)
-        now_ct = now_utc.astimezone(CT).replace(tzinfo=None)
+        now_ct = datetime(2026, 12, 21, 11, 20)
         day = (now_ct + timedelta(minutes=420)).date().isoformat()
         start_ct = (now_ct - timedelta(minutes=10)).strftime("%Y-%m-%dT%H:%M:%S")
         fx = LiveFixture(bot="FastEval50K", build="v44", day=day, start_ct=start_ct, startup_conn_pair=True)
@@ -953,6 +953,315 @@
         self.assertEqual(p6.returncode, 1)
         self.assertIn("HOLD", p6.stdout)
 
+    # R156. Each case starts from its own baseline unless testing cache continuity.
+    def check_case(self, label, fx, reason=None, *, slot="open", at="2026-12-21T11:20:00",
+                   config=None, **kwargs):
+        self.run_dir = self.tmp / label
+        self.write_live_env(config)
+        result = self.run_check(slot, fx.bot, datetime.fromisoformat(at), fx, **kwargs)
+        if reason is None:
+            self.assertEqual((result.returncode, result.stdout.strip()), (0, f"LIVE OK {fx.bot} {slot}"))
+        else:
+            self.assertEqual(result.returncode, 1, result.stdout)
+            self.assertTrue(result.stdout.startswith(f"LIVE ATTENTION {fx.bot} {slot}: "), result.stdout)
+            self.assertIn(reason, result.stdout)
+
+    def test_16_reader_refuses_before_output(self):
+        now = datetime.now(timezone.utc)
+        for case in ("wrong_case", "startup_spaces", "heartbeat_name", "heartbeat_dir",
+                     "manual_dir", "duplicate_account", "stem_mismatch", "bad_value", "linked_log",
+                     "hardlinked_record", "linked_dir", "hb_duplicate", "hb_bool", "hb_extra"):
+            with self.subTest(case=case):
+                fx = LiveFixture()
+                nt = (self.tmp / case).resolve()
+                if case == "manual_dir":
+                    fx.note(fx.start_dt, f"MANUAL ON UTC {fmt_utc7(now)} OTHER/{STEM}.manual, "
+                            f"run={RID}, HOLD, no authored orders until reconciliation and restart")
+                state = fx.write_disk(nt, now, now)
+                rec, log, hb = (state / f"{STEM}.{suffix}" for suffix in ("txt", "log", "txt.heartbeat"))
+                secret = "SYNTH OTHER ACCOUNT"
+                if case == "wrong_case":
+                    rec.write_text(rec.read_text().replace("account=", "Account="))
+                    secret = RAW_ACCOUNT
+                elif case == "startup_spaces":
+                    log.write_text(log.read_text().replace(RAW_ACCOUNT, secret))
+                elif case == "heartbeat_name":
+                    secret = "OTHER_PRIVATE_FILE"
+                    log.write_text(log.read_text().replace(STEM, secret))
+                elif case == "heartbeat_dir":
+                    log.write_text(log.read_text().replace(str(hb), "OTHER/" + hb.name))
+                elif case == "duplicate_account":
+                    rec.write_text(rec.read_text() + f"account={secret}\n")
+                elif case == "stem_mismatch":
+                    rec.write_text(rec.read_text().replace(RAW_ACCOUNT, secret))
+                elif case == "bad_value":
+                    rec.write_text(rec.read_text().replace("status=\n", f"status={secret}\n"))
+                elif case == "linked_log":
+                    log.symlink_to(log.rename(nt / "other.log"))
+                elif case == "hardlinked_record":
+                    os.link(rec, nt / "other.txt")
+                elif case == "linked_dir":
+                    state.symlink_to(state.rename(nt / "other"), target_is_directory=True)
+                elif case == "hb_duplicate":
+                    hb.write_text(hb.read_text().replace("manualHold=False", "held=True"))
+                elif case == "hb_bool":
+                    hb.write_text(hb.read_text().replace("held=False", "held=Tru"))
+                elif case == "hb_extra":
+                    hb.write_text(hb.read_text() + "extra=True\n")
+                p = subprocess.run(
+                    [PWSH_BIN, "-NoProfile", "-NonInteractive", "-File", str(KIT_DIR / "live_state_read.ps1"),
+                     "-Bot", fx.bot, "-SampleWaitSeconds", "0", "-NinjaTraderDir", str(nt)],
+                    env=pwsh_env(), capture_output=True, text=True, timeout=20,
+                )
+                self.assertFalse(secret in p.stdout + p.stderr, "synthetic token exposed")
+                self.assertEqual(p.returncode, 1, "reader accepted invalid input")
+                self.assertEqual(p.stderr, "")
+                self.assertRegex(p.stdout, r"\Aprotocol=live_state_read.v1\nerror=[a-z_]+\n\Z")
+
+    def test_17_flatness_orders_and_reservations(self):
+        for case, reason in (
+            ("no_exposure", "open position"), ("no_orders", "order"), ("other_oco", "working order"),
+            ("orphan_fill", "orphan trade event"), ("orphan_cash", "orphan trade event"),
+            ("duplicate_submission", "open reservation"), ("missing_submission", "open reservation"),
+            ("terminal_qty", "order"), ("missing_terminal", "order"), ("wrong_execution_id", "order"),
+            ("same_oco", None), ("different_terms", "working order"), ("duplicate_terminal", None),
+        ):
+            with self.subTest(case=case):
+                fx = LiveFixture()
+                if case == "no_exposure":
+                    fx.log = [l for l in fx.log if not l[24:].startswith("signed strategy ")]
+                elif case == "orphan_fill":
+                    fx.note(fx.start_dt, f"order EXTRA SYNTH () Buy Filled qty 1 filled 1 stop 0 limit 0 "
+                            f"error NoError  OCO  at {fmt_utc7(ct_to_utc(fx.start_dt))}")
+                elif case == "orphan_cash":
+                    fx.note(fx.start_dt, "cash confirmed 50000.00, real profit 0.00, model 0.00, sizing 0.00")
+                elif case == "missing_submission":
+                    # No balance movement to expose an empty reservation indirectly.
+                    sig = "FPL1_" + RID
+                    fx.note(fx.start_dt, f"recovery marker installed for {sig}, entry cutoff CT 2026-12-21T10:30:00")
+                    fx.note(fx.start_dt, f"retired {sig}, flat and cleaned up, recovery marker cleared, status trading")
+                else:
+                    fx.trade()
+                    i = next(i for i, l in enumerate(fx.log) if l[24:].startswith("submitting "))
+                    if case == "no_orders":
+                        fx.log = [l for l in fx.log if not l[24:].startswith("order ")]
+                    elif case in ("other_oco", "same_oco", "different_terms"):
+                        for n, line in enumerate(fx.log):
+                            if "Stop loss" in line and "Sell Working" in line:
+                                fx.log[n] = line.replace("order TDV-ORD-SL1 ", "order  ")
+                            elif "Sell Cancelled" in line:
+                                if case == "other_oco":
+                                    fx.log[n] = line.replace("OCO TDV-ORD-E1_1", "OCO OTHER")
+                                if case == "different_terms":
+                                    fx.log[n] = line.replace("stop 24995", "stop 24994")
+                    elif case == "duplicate_submission":
+                        fx.log.insert(i, fx.log[i])
+                    elif case == "terminal_qty":
+                        fx.log = [l.replace("Buy Filled qty 2 filled 2", "Buy Filled qty 2 filled 1") for l in fx.log]
+                    elif case == "missing_terminal":
+                        fx.log = [l for l in fx.log if "Buy Filled" not in l]
+                    elif case == "wrong_execution_id":
+                        fx.log = [l.replace("_1 order TDV-ORD-TP1", "_1 order OTHER") for l in fx.log]
+                    elif case == "duplicate_terminal":
+                        fx.log.append(next(l for l in fx.log if "Buy Filled" in l))
+                self.check_case(case, fx, reason)
+
+    def test_18_heartbeat_and_hold(self):
+        for n in (1, 2):
+            for key in ("held", "manualHold", "recoveryRequired", "extra"):
+                with self.subTest(sample=n, key=key):
+                    fx = LiveFixture()
+                    raw = fx.render_state_read(datetime(2026, 12, 21, 11, 20))
+                    field = f"hb{n}.{key}="
+                    raw = raw + field + "True\n" if key == "extra" else raw.replace(field + "False", field + "Tru")
+                    self.check_case(f"hb{n}_{key}", fx, "heartbeat flags", raw_override=raw)
+        for case in ("no_line", "substring", "unrecognized", "not_held", "only_one_held",
+                     "recovery", "exposure"):
+            with self.subTest(case=case):
+                fx = LiveFixture()
+                reason = "commission unverified"
+                text = reason + ", reconcile calibration trade and cash manually (no new entries until restart)"
+                if case == "substring":
+                    text = "other " + text
+                if case != "no_line":
+                    fx.note(fx.start_dt, "HOLD: " + text)
+                if case == "unrecognized":
+                    reason = "commission"
+                if case != "not_held":
+                    fx.hb_overrides["held"] = "True"
+                if case == "recovery":
+                    fx.recovery_required = "1"
+                if case == "exposure":
+                    fx.log = [l for l in fx.log if "signed strategy " not in l]
+                raw = fx.render_state_read(datetime(2026, 12, 21, 11, 20))
+                if case == "only_one_held":
+                    raw = raw.replace("hb2.held=True", "hb2.held=False")
+                want = {"recovery": "recovery required", "exposure": "open position"}.get(case, "HOLD")
+                self.check_case(case, fx, want, config={"LIVE_EXPECTED_HOLD": reason}, raw_override=raw)
+
+    def test_19_startup_boundaries(self):
+        for case, reason in (
+            ("initial_prior_close", None), ("repeated", None), ("same_ms_loss", "connection problem"),
+            ("preamble_hold", "build or settings mismatch"), ("preamble_loss", "build or settings mismatch"),
+            ("wrong_contract", "build or settings mismatch"), ("bad_month", "log grammar"),
+            ("wrong_status", "build or settings mismatch"), ("march_alias", None),
+            ("late_clearance", "connection problem"), ("rollover", "connection problem"),
+        ):
+            with self.subTest(case=case):
+                fx = LiveFixture(startup_conn_pair=True)
+                ts = fx.log[0][:24]
+                if case == "initial_prior_close":
+                    i = next(i for i, l in enumerate(fx.log) if l[24:].startswith("session 2026"))
+                    fx.log.insert(i, ts + "prior confirmed close 2026-12-18 profit 0.00")
+                elif case == "repeated":
+                    fx.log.insert(-1, fx.log[-2])
+                elif case == "same_ms_loss":
+                    fx.log[-2:] = [ts + "connection update Status=Connected, PriceStatus=Connected, "
+                                   "PreviousStatus=ConnectionLost, PreviousPriceStatus=Connected, "
+                                   "live Status=Connected, live PriceStatus=Connected, deferred=False"]
+                elif case.startswith("preamble"):
+                    fx.log.insert(1, ts + ("HOLD: unexpected" if case == "preamble_hold"
+                                          else "connection lost, orders unavailable"))
+                elif case == "wrong_contract":
+                    fx.log = [l.replace("live on MNQ 03-27", "live on MNQ MAR27") for l in fx.log]
+                elif case in ("bad_month", "march_alias"):
+                    fx.log = [l.replace("03-27", "99-27" if case == "bad_month" else "MAR27") for l in fx.log]
+                elif case == "wrong_status":
+                    fx.log = [l.replace("status trading", "status STUCK") if "live on " in l else l for l in fx.log]
+                elif case == "late_clearance":
+                    fx.log.insert(-1, ts + "order activity")
+                elif case == "rollover":
+                    fx.log.insert(-1, ts + "prior confirmed close 2026-12-21 profit 0.00")
+                self.check_case(case, fx, reason)
+
+    def test_20_cash_and_quantity(self):
+        for case, reason in (
+            ("pinned_max", "record inconsistent"), ("oversize_fill", "order"),
+            ("no_cash", "record inconsistent"), ("no_postings", "record inconsistent"),
+            ("no_observation", "record inconsistent"), ("intermediate", "unexplained cash change"),
+            ("execution_sequence", "record inconsistent"), ("duplicate_confirmation", "model inconsistent"),
+            ("late_observation", "model inconsistent"), ("missing_applied", "record inconsistent"),
+        ):
+            with self.subTest(case=case):
+                fx = LiveFixture(max_micros=1 if case == "pinned_max" else 40)
+                fx.trade(qty=4)
+                if case == "oversize_fill":
+                    fx.log = [l.replace("qty 4 stop", "qty 1 stop") for l in fx.log]
+                if case in ("no_cash", "no_postings"):
+                    fx.log = [l for l in fx.log if "USD CashValue " not in l]
+                if case in ("no_cash", "no_observation"):
+                    fx.log = [l for l in fx.log if "cash observed " not in l]
+                if case == "no_observation":
+                    # All available postings agree with final cash but the observation is absent.
+                    fx.log = [l.replace("#1 49998.00", f"#1 {fx.cash:.2f}") for l in fx.log]
+                if case == "intermediate":
+                    fx.log = [l.replace("#1 49998.00", "#1 51000.00") for l in fx.log]
+                if case == "execution_sequence":
+                    fx.log = [l.replace("execution sequence 1", "execution sequence 2") for l in fx.log]
+                if case == "duplicate_confirmation":
+                    fx.log.insert(-1, fx.log[-2])
+                if case == "late_observation":
+                    fx.log[-2], fx.log[-3] = fx.log[-3], fx.log[-2]
+                if case == "missing_applied":
+                    fx.log = [l for l in fx.log if not l[24:].startswith("applied ")]
+                self.check_case(case, fx, reason, config={"LIVE_EXPECTED_MAX_MICROS": str(fx.max_micros)})
+
+    def test_21_terminal_thresholds(self):
+        with self.subTest(case="pass"):
+            self.check_case("pass", LiveFixture(opening_cash=53000, opening_floor=100), "record inconsistent")
+        with self.subTest(case="replace"):
+            fx = LiveFixture(opening_cash=48999)
+            fx.emit_session(datetime(2026, 12, 21, 17, 1), "2026-12-22", rollover=True)
+            self.check_case("replace", fx, "record inconsistent", at="2026-12-22T11:20:00")
+        fx = LiveFixture(bot="FastFunded50K", opening_cash=48400)
+        fx.trade(qty=1, exit_price=24995)
+        with self.subTest(case="intraday_low_room"):
+            self.check_case("intraday", fx)
+        with self.subTest(case="low_room_rollover"):
+            fx.emit_session(datetime(2026, 12, 21, 17, 1), "2026-12-22", rollover=True)
+            fx.trade(qty=4, exit_price=25010)
+            self.check_case("rollover", fx, "funded room", at="2026-12-22T11:20:00")
+
+    def test_22_premature_audits(self):
+        for slot, time in (("morning", "08:29:00"), ("night", "08:29:00"), ("open", "11:14:00"),
+                           ("midday", "14:29:00"), ("close", "08:31:00"), ("close", "15:34:55")):
+            with self.subTest(slot=slot, time=time):
+                self.check_case(slot + time, LiveFixture(), "slot boundary", slot=slot,
+                                at="2026-12-21T" + time)
+
+    def test_23_cache_pair_and_digest(self):
+        for case in ("missing_log", "missing_state", "edited_log", "fresh_read"):
+            with self.subTest(case=case):
+                fx = LiveFixture()
+                self.check_case(case, fx)
+                bot_dir = self.run_dir / fx.bot
+                log = bot_dir / "masked_log.txt"
+                if case == "missing_log":
+                    log.unlink()
+                elif case == "missing_state":
+                    (bot_dir / "state.json").unlink()
+                elif case == "edited_log":
+                    log.write_bytes(log.read_bytes().replace(b"ranges 25", b"ranges 26"))
+                if case != "edited_log":
+                    fx.log[1] = fx.log[1].replace("ranges 25", "ranges 26")
+                self.check_case(case, fx, "log history changed", slot="midday",
+                                at="2026-12-21T14:35:00", dynamic_slice=case != "fresh_read")
+
+    def test_24_historical_manual(self):
+        prior = LiveFixture()
+        prior.note(prior.start_dt, f"MANUAL ON UTC {fmt_utc7(ct_to_utc(prior.start_dt))} "
+                   f"{prior._win_manual_path()}, run={RID}, HOLD, no authored orders until reconciliation and restart")
+        with self.subTest(case="current"):
+            self.check_case("current", prior, "manual or drill")
+        prior.note(prior.start_dt, f"watchdog stopped, recovery required=False , stateOk=True, validated=True, run={RID}")
+        fx = LiveFixture()
+        fx.log = [l.replace(RID, "b" * 32) for l in prior.log] + fx.log
+        with self.subTest(case="authorized_restart"):
+            self.check_case("restart", fx)
+        with self.subTest(case="historical_mismatch"):
+            raw = fx.render_state_read(datetime(2026, 12, 21, 11, 20))
+            self.check_case("mismatch", fx, "identity mismatch", raw_override=raw.replace("id.manual=1/1", "id.manual=0/1"))
+
+    def test_25_wake_failure(self):
+        self.write_live_env()
+        wake = self.tmp / "fail.sh"
+        wake.write_text('echo secret_stderr_marker >&2\nexit 19\n')
+        fx = LiveFixture(day="2026-12-23", start_ct="2026-12-22T17:02:00")
+        p = self.run_check("morning", fx.bot, datetime(2026, 12, 23, 8, 31), fx,
+                           extra_env={"LIVE_WAKE_BIN": str(wake)})
+        self.assertEqual(p.returncode, 1)
+        self.assertEqual(p.stdout.splitlines(), [
+            "LIVE ATTENTION FastEval50K morning: session notification failed",
+            "LIVE REMINDER: 2026-12-24 shortened, switch the row off before 17:00 CT",
+        ])
+        directory = next(self.run_dir.rglob("evidence.json")).parent
+        self.assertEqual((directory / "wake_status.txt").read_text(), "19\n")
+        self.assertIn("secret_stderr_marker", (directory / "wake.log").read_text())
+        self.assertEqual((directory / "summary.txt").read_text(), p.stdout)
+
+    def test_26_evidence_failures(self):
+        for case in ("mkdir", "write"):
+            with self.subTest(case=case):
+                self.run_dir = self.tmp / case
+                self.write_live_env()
+                fx = LiveFixture()
+                bot_dir = self.run_dir / fx.bot
+                checks = bot_dir / "checks"
+                checks.mkdir(parents=True)
+                env = {}
+                if case == "mkdir":
+                    checks.chmod(0o500)
+                    self.addCleanup(checks.chmod, 0o700)
+                else:
+                    # Simulate an I/O failure after the check directory was created.
+                    wake = self.tmp / "block_write.sh"
+                    wake.write_text(f'for dir in "{checks}"/*; do mkdir "$dir/wake_status.txt"; done\n')
+                    env["LIVE_WAKE_BIN"] = str(wake)
+                p = self.run_check("open", fx.bot, datetime(2026, 12, 21, 11, 20), fx, extra_env=env)
+                self.assertEqual(p.returncode, 1)
+                self.assertEqual(p.stdout, "LIVE ATTENTION FastEval50K open: evidence unavailable\n")
+                self.assertEqual(p.stderr, "")
+
 
 if __name__ == "__main__":
     unittest.main(verbosity=2)
````
