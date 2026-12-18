# FastEval50K v45 changes

[Final strategy](FastEval50K.cs) · [Scenarios and results](SCENARIOS.md) · [Offline harness](v45_harness.zip) · [R161 review](R161_v45_review.md)

Round 1 grouped the verified cash debits for each side of an ordinary reservation and checked the complete fee and gross sequence at settlement. Round 2 implements the owner's decisions 32–34. In the ordinary replay the recorded stop settles once at **50542.70**. The simulated timer and slot-end alternatives each dispatch one managed exit (FPX). The original unverified calibration remains in recovery.

| File | SHA-256 |
| --- | --- |
| [v44](FastEval50K_v44_original.cs) | `5457cd1bab60d972ea15a314412b52871a8a81d1b49d9e95543cc05e005f64f4` |
| [Reviewed round 1](FastEval50K_v45r1_reviewed.cs) | `d6dac7df59863b61ed3bdf08341f4d5d55a3cfe1ec41b949d6ed058321ae3e7a` |
| [Final v45](FastEval50K.cs) | `9ced66e4d72468a2720c21391d43ec8c8a0e4e0980052a201ef106f8e63ae53c` |

## Round 2 source delta

Line numbers refer to the two v45 files above. The harness compares every byte outside the changed spans in `check45.py`. The [round-1 notes](CHANGES_v45r1.md) describe the preceding v44 changes.

| Reviewed lines | Final lines | Change |
| --- | --- | --- |
| 1–3 | [1–5](FastEval50K.cs#L1) | Summarize both rounds. |
| After 213 and 284 | [216](FastEval50K.cs#L216), [288](FastEval50K.cs#L288) | Track the provisional reduction and confirming samples per ordinary reservation. |
| After 394, 458–459, 566 | [399–446](FastEval50K.cs#L399), [510–520](FastEval50K.cs#L510), [627–633](FastEval50K.cs#L627) | Prove a temporary bracket observation, check its use and retain duplicate evidence. |
| After 669 | [737–774](FastEval50K.cs#L737) | Separate an isolated PositionAccount reduction from evidence of a close. |
| 683, 691–753 | [784–877](FastEval50K.cs#L784) | Track a split entry and the deferred hint. Test completeness, time and disqualification on cache reads as well as callbacks. |
| 830, 862 | [953](FastEval50K.cs#L953), [985–986](FastEval50K.cs#L985) | Withhold ordinary managed dispatch during incomplete entry posting or unconfirmed position recovery. |
| 1736–1737 | [1860–1862](FastEval50K.cs#L1860) | Share the existing stop and target name predicate with the ordinary evidence checks. |
| 3980–3982, 6122–6123 | [4106–4110](FastEval50K.cs#L4106), [6250–6253](FastEval50K.cs#L6250) | Bind only on a first managed callback. Retain Initialized observations from inspection and allow the account row to advance ahead of its callback. |
| 5513–5514 | [5640–5642](FastEval50K.cs#L5640) | Assess strategy and direct row evidence before classifying PositionAccount. |
| 6597, 6670, 6700 | [6727](FastEval50K.cs#L6727), [6801–6803](FastEval50K.cs#L6801), [6833–6843](FastEval50K.cs#L6833) | Reset confirmation on disagreement or failed checks. Require two clean timer samples before release. |
| 6712–6719, 6745, 6814 | [6855–6864](FastEval50K.cs#L6855), [6890–6891](FastEval50K.cs#L6890), [6960](FastEval50K.cs#L6960) | Identify a timer pass and exclude callback, bar and synchronous repeat passes from the count. |

### 32 · Temporary bracket IDs

The accepted pattern is a 32-hex Initialized ID followed by a shorter decimal provider ID, as in the [17 December log](evidence_1217/cal_state_read_after_b6_masked.txt#L112). The first managed observation may be Submitted, Accepted or Working. Both snapshots must refer to the identical order object with the same instrument, name, action, current entry signal, quantity, order type and prices. Fills and average fill prices must be zero. The established OCO must be present and agree with any initial OCO.

The check includes the callback arguments, the handle before and after logging, frozen views and unbound evidence. Reused IDs, competing rows and incompatible observations block approval. Only the earlier frozen observation gets credit. Its temporary ID never goes into the set used to prove provider orders or executions. The existing [blank-ID rule](FastEval50K.cs#L4089), sibling, lot, execution and terminal checks remain in force.

### 33 · PositionAccount recovery

The exception applies to a decline from a previously observed full PositionAccount quantity when the strategy and direct instrument row both match the ledger, with no foreign exposure or independent close evidence. An isolated decline remains a dispatch veto. A corroborating reduction or closing evidence promotes the outstanding lower bound into `minimumClosed` using `Math.Max`. Agreement never reduces that minimum. Actual executions still have to cover it.

**Confirmation requires two consecutive agreeing watchdog samples.** The [existing timer](FastEval50K.cs#L4718) runs every five seconds. This gives one nominal interval between confirming observations and normally five to ten seconds from restoration to release. Counting timer dispatches prevents the repeated reads within a single audit from confirming their own result. The period is sample-based. Dispatcher delays can change elapsed time. A fresh discrepancy resets the count. Clean order and execution reconciliation, accounted rows and safe protection are required. Unfilled working protection is expected. A closing attempt, cancellation evidence, fill, execution, stop trigger or close hint precludes this release.

### 34 · Incomplete multi-debit entry fees

The window remains **5 ms inclusive**, measured by `Stopwatch.GetTimestamp()` from the first distinct debit on each side. The four recorded components on each side share an embedded timestamp. Gross follows the exit fees by about 14.51 ms. That observation supports a short window and does not establish a provider timing guarantee.

After a second debit the entry posting must equal `filledQty × CashOnlyEntryPerMicro` within 0.005. The code remembers whether v44 would have set the second-change hint. Until the total qualifies, FPX and managed cancellation are withheld. On expiry or disqualification the next observation restores that hint, even if the cached value is unchanged. Duplicate reads never restart the clock. An increase in filled quantity changes the required total within the original window.

A single posting keeps its prior behavior. No independent hint is cleared. Only a completed entry burst collapses intermediate entry balances for [partial-close matching](FastEval50K.cs#L898). The ordered exit-fee and gross checks, [v44 cash fallback](FastEval50K.cs#L887), [fee agreement](FastEval50K.cs#L5172), [booking](FastEval50K.cs#L5182) and [final commit checks](FastEval50K.cs#L5289) remain in place. R161's split partial-close, half-cent precision and cache-ordering backlog remains open.

## Cumulative v44 to v45 log-text audit

Roslyn compared all **795 string literal tokens** in order as C# 7.3. Exactly 793 match v44 byte for byte. The two replacements below include a trailing space. Round 1 and final v45 match on all 795. **No log line was added or removed.**

| Site | v44 exact literal | Final v45 exact literal |
| --- | --- | --- |
| DataLoaded `Print` | [1897](FastEval50K_v44_original.cs#L1897) `"FastEval50K v44, module "` | [2090](FastEval50K.cs#L2090) `"FastEval50K v45, module "` |
| StartLive `Note` | [4489](FastEval50K_v44_original.cs#L4489) `"FastEval50K v44, module "` | [4685](FastEval50K.cs#L4685) `"FastEval50K v45, module "` |

Both sites emit `FastEval50K v45, module <id>, Calculate=OnBarClose`. After those substitutions, Roslyn found identical arguments and order for all 97 `Hold`, 9 `LatchFromWorker`, 43 `LoseOwnership`, 50 `Note` and 6 `Print` calls. The change, exit and queue calls also match. See `receipts/literals.log` and `receipts/supplements.log`. The [cash event text](FastEval50K.cs#L5123), numbering, timestamps, Output prefix, paths and HOLD wrappers are unchanged. The existing messages appear when their conditions occur, so the successful and blocked paths can emit different sequences.

## Calibration evidence for v45

The [masked reconciliation](evidence_1217/cal_reconcile_CAL_masked.txt), [timestamped events](evidence_1217/cal_state_read_after_b6_masked.txt#L109) and [R149 reconstruction](R149_cal_evidence.md) support **`VerifiedRoundTurn=1.88`, `CashOnlyEntryPerMicro=0.94` and `CostPerMicro=2`** for the owner's simulated DEMO model. Both execution rows report zero commission and fee. Cash charged 0.35 + 0.19 + 0.01 + 0.39 on each side. Gross was −20.50, actual cash moved from 50565.08 to 50542.70 (−22.38), and modeled and daily P&L were −22.50. The CAL receipt alone qualifies its arithmetic as posting unverified. The retained cash events establish the timing and entry allocation.

Calibration and DrillOnly behavior are unchanged. The [type-4 exclusion](FastEval50K.cs#L3047), [cash bypass](FastEval50K.cs#L883), [format 9 reader and writer](FastEval50K.cs#L4799) and [drill cash handling](FastEval50K.cs#L5030) are preserved. The shared watchdog passes timer origin for ordinary confirmation only. All 29 strategy properties, defaults and funded calculations are unchanged. The harness supplies the verified settings explicitly.

The actual unverified drill retained its commission HOLD, subsequent cash-confirmation timeout and stopped `RECOVERY` marker. The offline verified ordinary commit does not modify that record or resolve its recovery requirement. No provider connection or NinjaTrader installation was used.
