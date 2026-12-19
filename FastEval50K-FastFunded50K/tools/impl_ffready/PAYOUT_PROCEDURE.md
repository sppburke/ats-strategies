# FastFunded50K v6 | Stopped payout reconciliation

**Owner only. No request, debit, state change or restart has been made.** Keep a separate cycle ledger from the first funded trading date. Prepare the reconciliation **before the first deduction**, stop after session close **before requesting**, then wait for independently verified posting **before changing either profit field**. Stay stopped throughout uncertainty. This procedure covers a LucidPro $50K funded account on the agreed preset, through the transfer decision. No real debit belongs in DEMO.

### Why the stop matters

[R145 §6](../../../2026-12-08-per-future/reports/R145_ff4_tools.md), [backlog 1e](../../../NOTES/BACKLOG_before_real_money.md) and [C6/P8](../../../NOTES/GOLIVE_1216.md) apply. In [v6](../impl_ff6/FastFunded50K.cs#L2660), `FundedDayEnd()` runs only in the historical Analyzer chain. It ratchets the floor, tests simulated cycle profit and best day, caps simulated payments, checks remaining profit above the floor and resets simulated cycle variables. **Format 9 stores no cycle start, best day, qualifying-day count, payout number, approval, deduction or idempotency record.**

In ordinary operation [ReconcileCore](../impl_ff6/FastFunded50K.cs#L5589) uses `x = min(modelProfit, confirmedProfit)`, both relative to the original baseline. At `x ≥ 4,600` it may print the amount above 2,100 + 2,000. This reminder can recur. It neither caps a request nor checks eligibility, changes cash, books a payout or authorizes an edit. An external cash movement can trigger `cash changed outside a trade` or an immediate discrepancy and **`HOLD: unexplained cash difference, reconcile account history`**. Keep that HOLD. Never auto-accept a withdrawal-shaped difference, relax the $0.005 reconciliation tolerance, change the baseline, move the floor down or restart to clear an unexplained debit.

## 1. Verify the agreement

Owner compares each item at checkout, at funded upgrade **before trading**, and again against the current agreement, amendments, dashboard objectives and statement before each request. Save accepted versions privately. Enter the actual clause/date, dashboard observation and result per row. **All accepted terms and account-specific values below are unknown until verified.** These are offline captures, not a determination of current eligibility. Resolve any missing or conflicting requirement with the firm in writing before relying on it. Stop for review if the setup or model is incompatible.

| Check | Captured evidence for comparison | Owner verification still required | Clause / result |
|---|---|---|---|
| Product and cohort | F, U, A Exhibit A. Simulated LucidPro $50K funded with payout consequences, 4 minis or 40 micros, no size ramp in F. U offers optional DLL. A lists $1,200 fixed and 60% peak EOD profit scaling. | Verify issue/reset cohort, exact product, TDV/NT, approved MNQ size, fees and **DLL OFF** carried through upgrade. Preset 11 has no daily loss cap. Reconcile any mandatory DLL or scaling language. | Unknown |
| Permission and trading conduct | T permits compliant automation. A §1(c) requires written notice and prior approval, permits testing and excludes third-party software. Owner accepted 14 Dec replies. A §§1–2 and H cover prohibited conduct. | Confirm accepted terms permit the owner's software and host. Verify prior replies remain applicable. No conflicting prop exposure, hedging, HFT, abusive fills or microscalping. Review the published trigger of over 50% of profit from trades held ≤5 seconds. Verify no violations, excluded trades, suspensions or adjustments. | Unknown |
| Hours and activity | H, A Exhibit A and §5. Published daily close before 16:45 Eastern, normal reopen 18:00 Eastern and earlier holiday deadlines. H specifies a net gain or loss of at least $1 within 30 calendar days. | Verify time zone, date boundaries, holiday, inactivity and forfeiture terms. Owner stays off shortened sessions. Check the inactivity clock even while paused. | Unknown |
| Loss limit | D and A Exhibit A. $2,000 trailing loss limit from highest closing balance, initial floor $48,000, trail threshold $52,100, lock at $50,100. Reaching the limit can breach. | Confirm lock with dashboard and prior closes. Exact equality, open-equity/intraday enforcement, sampling and order of EOD, deduction and risk checks are unknown. Do not assume a debit resets the high-water mark. | Unknown |
| Cycle profit | P, minimum profit goal $500 per cycle. Requirements reset after approved payout. | Verify start and reset event, date/time zone, included net results, treatment of fees, losses, adjustments, denied requests and pending days. Tie to dashboard. | Unknown |
| Best day | P, C and A Exhibit A, largest daily profit ≤40% of cycle profit. C changes 35% to 40% for purchases/resets from 28 Nov 2025 15:00 EST. | Confirm cohort, net basis, rounding at equality and reset. Include losing days. Never use cumulative account profit in the denominator after a reset. | Unknown |
| Required days | P gives no separate day test. Storefront says three days (L line 139). A Exhibit A requires five separate ≥$100 days on $50K, reset after payout. Earlier April 2025 Pro Exhibit A required five ≥$200 days, ten trading days and 35%. | **Unresolved.** Record actual minimum trading days, qualifying days, daily threshold, net basis and reset. Check the count independently. Silence does not establish zero. Three days can follow from 40% alone. Do not discard an agreement requirement because the dashboard omits it. | Unknown |
| Firm buffer | P and A, required balance $52,100 = $50,000 + $2,000 + $100. No payout from inside the buffer. | Confirm actual protected balance, pre/post tests and any other restrictions. The strategy adds its own $2,000 reserve separately. | Unknown |
| Request amounts | P details $500 minimum, $2,000 maximum first, $2,500 thereafter, with balances below. F says “No simulated payout caps”. | Resolve this conflict. Verify request increments, per-cycle, cumulative and count limits. Do not assume uncapped withdrawals. | Unknown |
| Timing and finality | P allows requests any eligible day, final on submission, no edits or cancellations. U assigns regular EOD to DLL OFF. Intraday on-demand is tied to DLL ON. F mentions dashboard updates 5–30 min after close of a trade. | Verify EOD availability, current objective refresh, time zone, cutoffs and trading restrictions. Wait for completed EOD evidence regardless of any timer. No trading pending or during deduction. | Unknown |
| Split and posting | P, A §4 and L lines 106–108. Published 90% trader / 10% firm. P lists an older first-$10,000 exception for purchases/resets before 28 Nov 2025 15:00 EST. No definitive gross-to-ledger example in the capture. | Verify gross request, approved amount, expected account debit, actual debit, net receipt, fee allocations, currency and rounding separately. Do not infer a ledger debit from the split. | Unknown |
| Processing | P describes deduction within minutes **of approval** and disbursement within two business days. A §4(d) references a processor and dashboard fees. M lists methods. | Confirm KYC, tax and processor requirements, eligible method, fees, approval time, clearing and disbursement. Approval delay and exact charges unknown. No forecast is proof of posting. | Unknown |
| Transition | X, L lines 166–168 and A §5(e). Payout five is the published maximum level. Earlier review is discretionary. At least one payout for an eligible account. Published cashout election window 24 hours after move notice. | Check each notice promptly, applicable deadline, treatment of remaining balances, cashout basis and disposition of other accounts. At five or any earlier transition, stay off for separate agreement, fees, margins, scaling, rules and explicit approval. No automatic LucidLive use. | Unknown |

**Offline source key.** The local [rules folder](../../rules/) contains [P · Pro payouts, 21 Oct 2026](../../rules/12890092-lucidpro-payouts.txt), [C · consistency](../../rules/12890109-lucidpro-consistency-percentage.txt), [F · funded overview](../../rules/12890069-lucidpro-funded-account.txt), [D · drawdown](../../rules/12890136-lucidpro-drawdown.txt), [U · customization](../../rules/16226068-lucidpro-customization.txt) and [T · other activities](../../rules/11404728-other-trading-activities.txt). The local `lucid_agreement.txt` is **LucidFlex**. Exclude its schedule.

[Saturday checklist §A](../../../NOTES/SATURDAY_1219.md) identifies the companion capture `/mnt/data/prop-firm-plan-2026-12-02-evidence/firm-rules/`. L is `lucid-report.md`. Under `pages/lucid/notes/`, A is the **28 Nov 2025 Pro** `agreement.txt` §§1,4,5 and Exhibit A lines 484–560. The older document is `historical-pro-official.txt` lines 521–548. H uses articles 11404729, 11404632, 11404734, 11404736 and 11404742. M is 12890325 (payout methods). X is 16558826 (new live structure). These are reference documents until compared with the terms actually accepted.

## 2. Keep a cycle ledger outside strategy state

Open the first cycle at verified funded inception. For later cycles preserve the prior approved deduction and verified post-debit opening balance. Confirm the firm's exact reset boundary first. Use a private, dated worksheet, one row per firm trading date including zero and losing days. Crosswalk to CT dates where necessary.

| Trading date | Opening USD | Gross from fills | Actual fees | Eligible daily net | Modeled net | Closing USD | Qualifying day? | Cycle net | Best day | Dashboard agrees? |
|---|---|---|---|---|---|---|---|---|---|---|
| ___ | ___ | ___ | ___ | ___ | ___ | ___ | ___ | ___ | ___ | ___ |

Match executions, charges and cash postings to statement and NT. Track all exclusions separately. Sum **eligible daily net** since reset and take its largest positive day. For the captured rules require cycle net ≥$500 and `5 × best day ≤ 2 × cycle net` without rounding. Independently verify each applicable day count and dashboard eligibility. `dayPnl` uses modeled costs and its $300 cutoff only stops further entries. It cannot certify cycle profit, consistency or days. Never treat a payout as a trading loss.

### Amount check before requesting

For the reference settings let `C` be verified pre-debit cash, `P` confirmed profit, `M` model profit, `S` original start and `X = min(P,M)`. Require `C = S + P`. The published buffer alone leaves $52,100. The owner also retains the model's $2,000 reserve, so the plan leaves **at least $54,100** in cash and at least $4,100 relative profit on both ledgers. Require sufficient room above the locked floor too.

| Gross debit, assuming request equals debit | Captured minimum balance | Plan minimum cash and matching model-equivalent balance |
|---|---:|---:|
| $500 minimum | $52,600 | $54,600 |
| $2,000 first maximum | $54,100 | $56,100 |
| $2,500 subsequent maximum | $54,600 | $56,600 |

For the simple single-debit case the upper bound is `min(verified request cap, C − 54,100, X − 4,100)`. Require a verified amount within the agreement limits, at least $500 and no more than that bound. If request and account debit differ, or charges have additional legs, stop this simple procedure and obtain a reconciled, reviewed breakdown before proceeding. Do not estimate from a net receipt.

## 3. Stop before the request

1. **Owner, after session close.** Wait for terminal fills, OCO cancellations, all fees, settled USD cash and final dashboard objectives. Confirm the one intended funded identity privately in Control Center and independently in the provider view. Verify all instruments flat, no working, pending, uncertain or competing orders, no unresolved reservation, dispute, transition, unexplained cash or recovery. Reconcile the high-water floor including the just-finished close. A first crossing that has yet to ratchet in state needs separate resolution before this locked-floor procedure.
2. Check the exact funded instance, startup identity, last successful monitor evidence, run and advancing heartbeat. Disable the exact row while flat, verify the matching final watchdog stop with no recovery, valid state and validation, no subsequent startup, identical heartbeat on two reads ≥7 s apart and no other writer or restart automation. Reconfirm flat and terminal independently. Retire or account for scheduled polls during planned downtime. Neither a stopped timer nor a silent heartbeat proves shutdown.
3. If intervention was needed, stop the payout workflow. Follow [owner handoff](../impl_livehandoff/HANDOFF_LIVE.md) for **FastFunded50K**. A normal clean stop does not require fabricating a switch. For an actual handoff use the gated request, fresh matching acknowledgment, two advancing held/manual audits and independent control. Keep the switch throughout shutdown and reconciliation. With NT open capture the verified stop using the funded `-CheckStop` step and retain that same console. Resolve actual orders and any pending marker separately under [RECOVERY §§1–6](../impl_ff4/RECOVERY.md). Restart this checklist only after full resolution.
4. Close NT before durable backups or replacement. Preserve the original 17-key record, log, heartbeat, gate, lock, any switch and temporary or prior files, statement, last observed NT cash, execution evidence, cycle ledger and dashboard in a private verified backup. Record hashes and times privately. Check the pre-state against §4. Do not alter it in anticipation. Keep the strategy disabled on every platform reopening.
5. Complete §§1–2, including transition check, and review the projected debit against both ledgers. Record payout ordinal, cycle boundary, requested gross, expected debit, estimated split and fees, pre-balances and a single pending entry in the private payout journal. If anything is unknown that affects compliance, eligibility or balance, **do not submit**.
6. Only the owner may make the final request. Record submission time and track the same request through decision and posting. No trading, second request, preemptive edit or cycle reset while pending. If denied, verify no debit, no changed objectives or reset, preserve the denial and recheck cash and state before considering any separately authorized restart.

## 4. Reconcile the stopped record

1. **After approval and actual posting**, obtain the itemized firm debit, statement and dashboard before/after cash. Read independent NT USD `CashValue` while the strategy stays disabled, reopening NT with all rows off if necessary. Verify no activity in the interval and continued flatness in both views. Close NT again before any replacement. Recheck unchanged stop evidence, source state hash and exclusive ownership. Reconcile the processor receipt separately when available.
2. Establish the positive exact USD deduction `D` from the posted item. Require `firm_before = NT_before = S + P`, `firm_after = NT_after` and `D = firm_before − firm_after = NT_before − NT_after`. Require a single explained debit, no simultaneous fees, reversals or missing history. Check the journal for prior application. Approval alone, a matching net difference with unexplained postings, or an already-adjusted record cannot authorize subtraction. If the debit happened unexpectedly while running, preserve the HOLD and investigate as a recovery incident first.
3. **17-field checklist.** Compare a private working copy of `Documents\NinjaTrader 8\FastFunded50K\<stem>.txt` against the exact original and the reconstructed ledger. Require exactly one instance of every case-sensitive key, no extras, finite invariant numeric values, and one `key=value` per line. [v6 LoadState and SaveState](../impl_ff6/FastFunded50K.cs#L4939) define the fields. The right column applies only to this clean payout case.

| Keys | Verify before change | Authorized payout-only difference |
|---|---|---|
| `format`, `account`, `mode`, `FundedVersion` | 9, exact original identity verified locally, funded, 11 | Preserve all four |
| `start`, `floor` | Original positive baseline and relative ratcheted floor. For this payout path require 50000 and already locked +100, corroborated by EOD history and provider. | Preserve both. Never lower, reset or force a lock |
| `confirmedProfit` | P equals NT cash less original start | **P − D**, equal to verified post-cash less start |
| `modelProfit` | M from prior day confirmed anchor plus current modeled net, including any earlier documented adjustments | **M − D**. Preserve M − P |
| `dayPnl` | That trading day's modeled trading result | Preserve, even if nonzero or ≥300 |
| `lastEod`, `confirmedDate`, `modelDate`, `dayPnlDate` | Same valid reconciled CT trading date, YYYY-MM-DD | Preserve all four. No artificial rollover to request or posting date |
| `status`, `recoveryRequired`, `pendingSignal`, `pendingDate` | Empty, 0, empty, empty | Preserve all four. RECOVERY, FAILED, STUCK or any marker blocks this procedure |

For used-fixture reconstruction outside a payout use the same schema with the independently established original baseline and actual ratcheted floor (−2,000 through +100 at defaults). Reconstruct modeling by date using [DEMO plan §6](DEMO_PLAN_ff.md#6-evidence-worksheet). A marked record belongs to the recovery protocol. Never convert it into a clean record by clearing flags alone.

4. Have the owner recompute the two fields independently and review the complete diff. Recheck the balance minimums and `P − D > floor`. Keep the new values precise, without currency symbols, thousands separators or rounding away a discrepancy. Leave the other 15 fields identical. If any comparison fails, leave the original intact and stay stopped.
5. Only after all checks pass, under exclusive stopped ownership and with NT closed, stage the candidate privately on the same volume. Preserve original encoding, line endings and key spelling. Flush and reread it, verify the original remains unchanged and replace the single verified record atomically, retaining the private original. Never edit in place or touch another bot's state. Reopen the saved file read-only and verify the two-field diff, original and new hashes, 17 keys and balances. On interruption check the actual result against both hashes before any further action. Never replay the debit or blindly restore a pre-debit balance.
6. Mark that posted deduction applied **once** in the outside journal. Retain submission, approval, posting, application and settlement dates separately, together with gross, actual deduction, fees and actual receipt. Record reset evidence and start the next ledger at verified post-debit cash only when the firm confirms the applicable cycle boundary. If the next cycle, payment or adjustment is ambiguous, keep the row off.

### Worked synthetic example

Opening start $50,000, locked floor +$100, pre-cash $54,650, P $4,650, M $4,649.50, dayPnl $929.50. Five eligible daily nets of $930 give a $4,650 cycle and 20% best day. Suppose the separately approved request and both posted cash differences are exactly $500. Post-cash is **$54,150**, confirmedProfit **$4,150**, modelProfit **$4,149.50**, dayPnl still **$929.50**. The $0.50 difference remains. A hypothetical $450 receipt before processor fees does not change the $500 account debit.

## 5. Release and verify

1. Check for a move-to-live notice or fifth payout again. If either applies, **stop here**. Escalate the notice and any election deadline promptly to the owner. Obtain separate approval before any LucidLive use.
2. Verify correct disabled row, absent intervening writer, reconciliation sign-off and owner restart authorization. If a manual handoff exists, use only the funded release step in the same owner console after verified stop capture. Require the full 20-second stationary check under existing exclusive instance lock and gate. Remove only the verified switch through the helper. Retain gate and lock. Any refusal or lost proof requires stopped review.
3. Preserve the prior monitoring evidence and archive both the old masked log and its pinned state together for a deliberate new run per the watch guide. Start with a separately authorized flat observation while flat in a verified session. Use `DrillOnly=true`, blank times and drill account, cap 1 and both fee inputs −1 for this observation. [Validate](../impl_ff6/FastFunded50K.cs#L4862) rejects a cash-only entry setting here. Require new run, verified loaded v6, funded 11, both services connected, current contract, no marker, clean watchdog and two advancing validated audits. Observe a clean reconciliation at **exact post-debit cash**. At the same date the two adjusted profits, daily and floor must persist. On a genuine new date verify one prior close, floor still locked, model reanchored to confirmed and daily reset to zero.
4. Stop the observation cleanly, recheck evidence, approved size and fees, restore ordinary settings only under owner authorization and verify a new clean monitored startup. No entry through a HOLD or unresolved finding. Preserve all evidence and stay stopped on any mismatch.

## 6. Optional offline arithmetic check

[payout_check.py](payout_check.py) compares the simple single-gross-debit case in integer USD cents. It reads one redacted JSON document on standard input and prints a fixed result. No file access to NT, no writing, no request and no approval. Keep full records private. Strip the identity field completely from each 16-key projection and verify identity separately. Do not supply raw state, IDs, names, paths, references or login data.

For a future authorized offline check use `python3 -B payout_check.py < private_projection.json`. Use only when the last day's firm net matches the day's actual cash change, without outside adjustments. The model must equal confirmed profit less that day's actual net plus dayPnl. Supply exactly these keys.

| Input | Meaning |
|---|---|
| `phase`, `payout`, `request` | `"plan"` before the request or `"posted"` for the candidate comparison, ordinal 1–5, requested cents |
| `cycle_open`, `daily` | Verified cycle-opening cash in cents and ascending unique `["YYYY-MM-DD", net_cents]` pairs. Include losses and the final reconciled date. |
| `firm_before`, `nt_before`, `before` | Pre-cash in cents from each source and redacted record projection. Use integers for format, FundedVersion and recoveryRequired. Use cents for start, floor, profits and dayPnl. Other values are strings. |
| Posted phase only · `posted_debit`, `firm_after`, `nt_after`, `after` | Positive posted debit and independently observed post-cash values in cents, plus candidate projection under the same schema |

Synthetic posted example matching §4 and the [test fixture](test_payout_check.py). For a plan comparison change the phase to `"plan"` and omit all four posted-only fields.

```json
{
  "phase": "posted", "payout": 1, "request": 50000, "cycle_open": 5000000,
  "daily": [["2026-12-07", 93000], ["2026-12-08", 93000], ["2026-12-09", 93000],
            ["2026-12-10", 93000], ["2026-12-11", 93000]],
  "firm_before": 5465000, "nt_before": 5465000,
  "before": {
    "format": 9, "mode": "funded", "FundedVersion": 11, "start": 5000000,
    "floor": 10000, "status": "", "recoveryRequired": 0, "pendingSignal": "", "pendingDate": "",
    "lastEod": "2026-12-11", "confirmedDate": "2026-12-11",
    "modelDate": "2026-12-11", "dayPnlDate": "2026-12-11",
    "confirmedProfit": 465000, "modelProfit": 464950, "dayPnl": 92950
  },
  "posted_debit": 50000, "firm_after": 5415000, "nt_after": 5415000,
  "after": {
    "format": 9, "mode": "funded", "FundedVersion": 11, "start": 5000000,
    "floor": 10000, "status": "", "recoveryRequired": 0, "pendingSignal": "", "pendingDate": "",
    "lastEod": "2026-12-11", "confirmedDate": "2026-12-11",
    "modelDate": "2026-12-11", "dayPnlDate": "2026-12-11",
    "confirmedProfit": 415000, "modelProfit": 414950, "dayPnl": 92950
  }
}
```

Exit 0 means only that the submitted arithmetic matches the captured model. Exit 1 indicates a discrepancy. Exit 2 indicates invalid input. Treat any failure or missing result as HOLD for review. It cannot prove completeness, actual stop, agreement, qualifying days, identity, fee allocation, unique prior application or authorization. Sub-cent data, differing reset boundaries, mixed postings and changed terms require independent review. See [TEST_RESULTS.txt](TEST_RESULTS.txt) for verification status.
