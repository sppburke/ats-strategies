# Wednesday 16 December — evening tools review

**Simulated DEMO only.** I reviewed the supplied changes read-only, offline and without other agents. R122 has finished. It approves v32 for installation, evaluation regressions and supervised empty-schedule observation, but expressly withholds calibration approval.

## 1. Decisions

| Activity | Decision |
|---|---|
| Installation at 16:00 CT | **Conditional approval** after I1–I3 below. |
| Flat-account tests A2–A13 | **Conditional approval** after successful installation qualification and F1 below. |
| Section B calibration | **NO for v32.** R122 prohibits it. The calibration tools also have independent defects. |

## 2. Review of changes 1–5

| Change | Assessment |
|---|---|
| 1. A3 chart exception | **Correct and minimal.** `enable_row.sh:33` accepts exactly the six permitted combinations. The other ten lines, notice acknowledgment and independent ON inspection remain enforced. |
| 2. Evidence prefixes | **Correct and minimal.** All four scripts change only the evidence naming and associated references. Wednesday's files use `1216_`, independently of the trading date. |
| 3. Installer | **Partly correct.** The predecessor hash, staging hash, launcher, step 1 and both regression queues are correct. First-attempt identity and archival verification need tightening. |
| 4. Runbook and checklist | **Partly correct.** The owner gate, A0b removal, December 17 trading date, A3 description and flat checklist agree with the intended sequence. A0a/A1 and section B need corrections. |
| 5. Connection diagnostics | **Syntactically compatible, insufficient for qualification.** Neither new message causes a grammar collision. The evaluator ignores adverse connection evidence that v32 can clear without a HOLD. |

### Verification

- Reproduced **22/22** archived A3 results. Additional enumeration accepted exactly six permitted lists.
- Reproduced **8/8** archival cases in memory, using the supplied mock-log substitution.
- Verified the v32 SHA-256 against R122 and `stage_v32.sh`, and the installed v31 hash against Tuesday's `target.env`.
- Both regression queues are identical to Tuesday's after substituting the new names.
- The actual 20:41 state read passes `runs_check.py`.
- Synthetic ordinary ACCOUNT, FLAT and CAL reconciliations passed **114, 132 and 213 checks**, respectively.

Desktop behavior, Windows locking and Wednesday's actual installation remain unverified. No box operation was performed.

## 3. Installation defects

### I1 — HIGH — Step 12 can archive an inconsistent diagnostic state

`install_1216/12_state_aside_v31.py:35–48`  
`RUNBOOK_1216_evening.md:27`  
`runs_check.py:53–54`

The heartbeat check is only `RUN.encode() in hb`. A0a's shutdown checker also accepts a missing heartbeat run field.

I reproduced successful archival with each of the following mutations independently.

- Heartbeat `recoveryRequired=True`.
- Heartbeat timestamp advanced beyond the documented stop.
- Heartbeat truncated immediately after its run ID.
- A different actual run ID with the expected ID retained in another field.
- An interior blank line in the record, because line 36 discards empty lines.

The exact log digest correctly rejects a changed log. It cannot establish the integrity of the other files.

**Smallest fix:** At A0a and immediately before archival, compare the complete record and heartbeat against the documented 20:41 values. Require both heartbeat samples identical, the full expected run ID, the documented audit times and flags, including `held=True`, `manualHold=False` and `recoveryRequired=False`. Preserve interior blank record lines and reject duplicate or malformed fields.

### I2 — MEDIUM — First Analyzer attempt is not permanently established

`install_1216/install_1216.sh:182–209,214–229,237–240`

The extraction expression correctly requires the expected build, GUID and calculation setting. An existing valid seed is checked by `check_meta.py:47–54`.

However, seed eligibility is determined solely by absence of `10_loaded_mvid.txt`. If the first Analyzer attempt runs but stops before extraction, a resumed attempt can establish a different original ID. A missing seed before the extreme queue likewise permits that queue to establish its own ID.

**Smallest fix:** Record the first baseline attempt ID before launching its runner. Permit exclusive seed creation only from that attempt's verified Output. Preserve its evidence. Every subsequent attempt must find the original valid seed or stop.

### I3 — MEDIUM — The installation instructions omit staging and retain Tuesday's archival criterion

`RUNBOOK_1216_evening.md:14,27–29`  
`install_1216/stage_v32.sh:6–20`  
`install_1216/install_1216.sh:24–30,249–260`

The supplied Wednesday installation directory has no `target.env`. Staging creates it, but the runbook never directs the operator to stage v32. Following the listed sequence from the supplied state stops the installer before step 1.

A1 also still requires exactly the **v3 record and log** to be moved. Wednesday's installer correctly expects four v31 files.

**Smallest fix:** Add the successful `bash I/stage_v32.sh` preparation after R122 installation approval and before A0b. Require the reviewed hash and `BUILD=v32`. Replace A1's archival criterion with the four v31 files, the `.v31_1216` suffix and zero active DEMO files.

Update `state_eval.py:40,299` to identify Wednesday's loaded-ID file consistently with the checklist.

## 4. Flat-account qualification

### F1 — HIGH — A genuine adverse connection report can receive a clean verdict

`log_grammar.py:43–57`  
`state_eval.py:134–168,185–218,249–293,340–358`  
`v32/FastPass50K_v32.cs:4491–4503,4543–4561`

I replayed the exact v32 message forms against ordinary synthetic state reads. The B3 column below includes the required predecessor-route correction.

| Connection evidence | A4 | A7 | A8 | A11 | A12 | B3 | B5 | B6 stopped |
|---|---|---|---|---|---|---|---|---|
| Documented Connecting pair, then clearance | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| Explicit Disconnected report deferred, then clearance | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| Deferred report without clearance | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| Connected report with live status Disconnected | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| Connection HOLD followed by clearance | FAIL | FAIL | Exit 3 | FAIL | Exit 3 | FAIL | FAIL | Exit 3 |

The last row is correct. A clearance cannot erase an actual logged HOLD or additional safety fault from the existing evaluation.

The preceding adverse cases are the problem. R122 §2.4 independently demonstrates that explicit disconnections can produce clearance without a HOLD. The ordinary evaluator then certifies the run.

`state_read.ps1:28–44` correctly preserves these messages. `runs_check.py` can still establish shutdown, which is a separate determination from clean settlement.

**Smallest fix:** Add a shared connection-history check for each qualification interval, including the predecessor at restart.

- For Wednesday's observation-only flat runs, permit deferral only for the documented Connecting/Connecting pair with both live values Connected.
- Require any permitted deferrals to be followed by the clearance before successful qualification.
- Reject other adverse reports, unavailable live services, unresolved deferrals and unexplained clearances.
- For a scheduled calibration, reject any deferred connection exception.
- Preserve exit 3 when shutdown is proven but ordinary settlement fails. Keep emergency shutdown verification available.

The first successful flat clearance establishes that the observed startup exception settled. It cannot prove that genuine interruptions are reliably detected.

**A2–A13 are acceptable after I1–I3 and F1**, with `DrillOnly=True`, an empty schedule, the fresh $50,565.08 baseline and the existing A-abort procedure.

## 5. Section B defects

These findings include the calibration checks explicitly deferred by R112 §4. They do not block Wednesday's empty-schedule observation.

| Severity | File and lines | Reproduced scenario and smallest fix |
|---|---|---|
| **HIGH B1** | `RUNBOOK_1216_evening.md:72,77–78,86–90`; `state_eval.py:193,263,287–293` | B3's documented command always fails the required predecessor-route check. The unmarked scheduled handoff rejects its legitimate drill authorization. The abort and missed-entry stopped commands omit their required route. Add `--prev-route r2` at B3, `--drill 18:30` to unmarked scheduled handoffs, and `--route emergency` to both exceptional stopped commands. |
| **HIGH B2** | `state_eval.py:287–305` | After correcting B3's arguments, scheduled startup passed with a reservation, an order observation or a second drill authorization. Apply the existing flat-history predicate to scheduled clean startup too, allowing exactly its one authorized preamble drill line. |
| **HIGH B3** | `demo_reconcile2.py:330–357,402–409`; `FastPass50K_v32.cs:1914–1924,4384–4387` | A submission at 18:30:00, fill at 18:30:09 and timed exit at 18:40:00 reconciled successfully. The effective deadline is 18:40:09. Require the logged fill-based deadline to agree with the execution and verify FPX request, order and fill chronology against it. |
| **HIGH B4** | `demo_reconcile2.py:344–374,419–452` | CAL accepted `FPX7`, a Limit FPX, a second attempt one second after refusal, and an additional malformed uncertain outcome. Require sequential FPX1/FPX2, the expected Sell 1 Market terms, strict recognition of every outcome candidate, and proven zero-fill refusal with the 30-second retry interval. |
| **HIGH B5** | `demo_reconcile2.py:365–371,423–457` | B5, B6 and CAL accepted a closing execution attributed to a different signal and a booked close preceding its execution observation. CAL also accepted a nonzero database commission against zero logged commission. Check the entry/closer signal fields, booking order, individual reported commissions and aggregate fee evidence against the corresponding records. Retain `POSTING UNVERIFIED`. |
| **HIGH B6** | `demo_reconcile2.py:308–314,468–479`; `RUNBOOK_1216_evening.md:75` | A safety fault appended after the accepted R3 stop still yielded RECONCILED. Pass B6's accepted count and digest into CAL, require the stop to remain the final line and recheck the complete log through the second account read. |
| **HIGH B7** | `RUNBOOK_1216_evening.md:71–72,84–115`; `enable_row.sh:13,43,50`; `pos_close_close.py:21–28,254–267` | Desktop jobs can outlast the abort deadlines. A manual acknowledgment can satisfy the protection condition without establishing completed shutdown. The fallback Close checks execution IDs and aggregate account balance without independently checking current database orders for competing requests. Establish an independent clock-driven abort path and require OFF, verified shutdown and stopped reconciliation unconditionally. For this calibration, remove the automated residual Close fallback and retain the supervised owner-only route. |

### Calibration decision

**Do not run B1–B6 on Wednesday with v32**, regardless of section A's outcome.

R122 §5 requires the successor to incorporate §§2.4–2.7 and §§3.1–3.7 before calibration. It must then receive fresh compilation, loaded-module identification, evaluation regression qualification and supervised flat testing. Section B additionally requires F1 and B1–B7 above to be corrected and negatively retested.

## 6. Required fixes

- **Installation:** I1, I2, I3.
- **Flat qualification:** successful corrected installation and F1.
- **Calibration:** B1–B7, F1 and separate approval of the corrected strategy successor under R122.

**RESULT: READY AFTER FIXES**