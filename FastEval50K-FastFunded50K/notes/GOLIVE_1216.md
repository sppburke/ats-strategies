# Go-Live Blocker Analysis: FastEval50K (Evaluation) and FastFunded50K (Funded)

**Date:** 2026-12-16 (US Central)  
**Scope:** Every blocker between "the DEMO one-micro calibration (`FastEval50K v41`) has passed" and "the first real session" for:
1. **`FastEval50K`** on a **LucidPro $50K Evaluation** account, and
2. **`FastFunded50K`** on the subsequent **LucidPro $50K Funded** account.

**Basis:** Facts strictly from the project files, strategy source (`impl_v41`, `impl_v42`, `impl_ff3`), reviews (`R137`, `R140`, `RFF2`, `R105`), captured firm documents (`prop-firm-plan-2026-12-02.md`, `prop-firm-redo4-2026-12-14.md`, and captured Lucid help/agreement files), and operational tools (`install_fe`, `impl_toolsff/install_ff`, `rehearsal_fe`, `cal_fe`, `box/watch`). Items not established by the files are marked **`unknown`** with what would establish them. No account numbers, personal names, e-mail addresses, or credentials appear in this report.

**Current baseline (2026-12-16 morning):**
- `FastEval50K v41` (`impl_v41/FastEval50K.cs`, approved by `R140` for regressions, flat tests, and the first one-micro DEMO calibration only) is scheduled for 16:00 CT install and 18:30 CT calibration tonight (`NOTES/PLAN_1216_today.md:3-5,21-29`).
- `FastEval50K v42` (`impl_v42/FastEval50K.cs`, `sha256 4d1c88b9...`) has just been written offline to generalize live protections to ordinary multi-micro trades (`impl_v42/CHANGES.md:3,7`), without installed NinjaTrader 8.1.9.1 compilation, review (`R143`), or funded fork (`impl_v42/CHANGES.md:7,51`).
- `FastFunded50K v3` (`impl_ff3/FastFunded50K.cs`, `sha256 489aca7f...`) is forked from `v41` + `RFF2 §3` (historical Analyzer fixes only; live funded use remains explicitly withheld pending ordinary multi-micro protections; `impl_ff3/CHANGES.md:5,129`).

---

## 1. Code Blockers

### C1. Ordinary multi-micro live protections missing in `FastEval50K v41` and `FastFunded50K v3` (`FastFunded50K v4` not yet forked)
- **Applies to:** Eval + Funded
- **What it is:** In `FastEval50K v41` and `FastFunded50K v3`, most live-safety invariants (order/execution inventory checks, cash reconciliation before/after fills, OCO sibling verification, stop/target quote verification, duplicate/late fill retention, partial-FPX allocation, concurrency/reconnect replay, and used-account startup guards) are gated behind `pType == 4` / `DrillOnly` (one-micro drills). Ordinary trades (types 1, 2, 3 up to 40 micros) carry reproduced HIGH defects. `impl_v42/FastEval50K.cs` implements `RFF2 §§4–5` and `R135/R137 §§2.7–2.9` for ordinary types 1–3, but (a) is not yet compiled against installed NT 8.1.9.1 or reviewed (`R143`), and (b) explicitly excludes the funded fork (`FastFunded50K v4` does not exist yet).
- **Evidence:** `NOTES/BACKLOG_before_real_money.md:11-13` (items 1b, 2, 3); `reports/R140_fasteval_live38.md:129-137,156`; `reports/RFF2_fastfunded50k_v2.md:383-730` (§§4–5, HIGH defects 4.1–4.7); `reports/R137_fasteval_live37.md:628-643` (§2.9); `bot/impl_v42/CHANGES.md:3,7,51`; `bot/impl_ff3/CHANGES.md:5,125-129`.
- **Why it blocks:** `R140` approves `v41` only for the one-micro DEMO calibration (`R140:156`); `RFF2` and `impl_ff3/CHANGES.md:129` withhold live funded use until `RFF2 §§4–5` are generalized to ordinary multi-micro trades. Running `v41` or `ff3` on real multi-micro orders exposes the account to competing orders, false zero-fill retirement, unverified protective pairs, and dropped executions when `Execution.Commission` throws (`impl_v41/FastEval50K.cs:2830`).
- **Smallest change or step:** Finish `FastEval50K v42` with the short code-round additions in Section 2, compile on NT 8.1.9.1, pass review (`R143`), and fork `FastFunded50K v4` from that finalized `v42` base (retaining `RFF1b §§4.2, 5.2–5.5, 5.7`, `RFF2 §3`, preset 11, and `FastFunded` namespace/state separation).
- **Who does it:** Code round.
- **Timing:** `v42` additions can be applied **now in parallel** with tonight's DEMO calibration (finalize after `B8` calibration evidence + `diag_conn.py` check); `FastFunded50K v4` fork **must wait** until the `v42` base is finalized so both bots share one code base (`NOTES/BACKLOG_before_real_money.md:5-6`).

### C2. Fee verification (`VerifiedRoundTurn = -1`) and `CashOnly` mode restricted strictly to one-micro DEMO drills
- **Applies to:** Eval + Funded
- **What it is:** Two coupled blockers:
  1. `VerifiedRoundTurn` defaults to `-1` (`impl_v41:1220`, `impl_v42:1798`, `impl_ff3:1219`). When `-1`, `BookTrade()` sets `expectedNetCash = double.NaN` and immediately latches `HOLD: commission unverified, reconcile calibration trade and cash manually` after the first filled trade (`impl_v41:4124,4138`; `impl_v42:4899,4925`), preventing further entries and keeping `recoveryRequired=1`.
  2. `CashOnly` (`impl_v41:4103-4106`, `impl_v42:4878-4881`, `impl_ff3:4205-4208`) is hardcoded to `pType == 4 && CashOnlyEntryPerMicro >= 0`, and `Validate()` (`impl_v41:3719-3723`, `impl_v42:4444-4448`, `impl_ff3:3821-3825`) HOLDS with `"invalid cash-only calibration"` whenever `CashOnlyEntryPerMicro != -1` unless `DrillOnly && MaxMicros == 1 && !Funded && !string.IsNullOrEmpty(DrillTimes)`. Thus, for all ordinary trades (`pType` 1/2/3 in eval or funded), `CashOnly` is always `false` and `FeesAgree()` (`impl_v42:4883-4891`) requires `Math.Abs(reportedFees - filledQty * VerifiedRoundTurn) <= 0.005`.
- **Evidence:** `impl_v41/FastEval50K.cs:1220,1223,3717-3723,4103-4116,4124-4141`; `impl_v42/FastEval50K.cs:1798,1801,4442-4448,4878-4891,4899-4928`; `impl_ff3/FastFunded50K.cs:1219,1222,3819-3825,4205-4218,4226-4243`; `bot/impl_v41/RECOVERY.md:287-295`; `2026-12-13-results/demo_trial/STATE.md:29`; `bot/rehearsal_fe/demo_reconcile2.py:13-14`; `firm-rules/pages/lucid/notes/11508978-approved-products-and-commissions.txt:13`; `firm-rules/lucid-report.md:219,260`.
- **Why it blocks:**
  - Lucid publishes $0.50/side ($1.00 round turn) simulated commission for MNQ (`11508978-approved-products-and-commissions.txt:13`), but actual all-in per-MNQ charges on Lucid's Tradovate/CQG feed and whether Tradovate/CQG reports them in `Execution.Commission` or only debits `CashValue` (as NinjaTrader Simulation did on 15 Dec: `Execution.Commission == 0`, $1.88/RT in `CashValue`, `demo_reconcile2.py:13-14`) are **`unknown`** (established by observing the first live fill on a Lucid Tradovate/CQG account).
  - If Tradovate/CQG reports `Execution.Commission == 0` while deducting fees from `CashValue`, **every ordinary trade in both `FastEval50K` and `FastFunded50K` will HOLD** with `"execution commissions differ from verified fees, reconcile manually"` unless `CashOnly` is enabled for ordinary trades!
- **Smallest change or step:**
  - *Code:* Generalize `CashOnly` (`CashOnlyEntryPerMicro >= 0`) and `Validate()` in `v42` (and `FastFunded50K v4`) so `CashOnlyEntryPerMicro >= 0` with `VerifiedRoundTurn > 0 && CashOnlyEntryPerMicro <= VerifiedRoundTurn` is allowed for ordinary trades (`pType` 1/2/3) in both evaluation and funded modes (keeping `-1` as the default so explicit opt-in is required).
  - *Config/Procedure:* Keep `VerifiedRoundTurn = -1` for the very first fill on Lucid, inspect `CashValue` + `Execution.Commission`, reconcile manually, then set `VerifiedRoundTurn` (and `CashOnlyEntryPerMicro` if `Execution.Commission == 0`) for subsequent trades.
- **Who does it:** Code round (generalizing `CashOnly`) + configuration / owner procedure (setting the verified value after Lucid trade 1).
- **Timing:** The `CashOnly` code generalization can join **`v42` now in parallel**; setting `VerifiedRoundTurn` **must wait** for the first fill on Lucid's Tradovate/CQG connection (DEMO calibration establishes Simulation's fee, NOT Lucid's).

### C3. Account selection: no DEMO-only refusal on ordinary trades, but NO live-account safety guard against attaching to the owner's live brokerage account or wrong prop account
- **Applies to:** Eval + Funded
- **What it is:**
  - **Does code refuse a non-DEMO account for ordinary trades?** **No.** The `^DEMO[0-9]+$` + `"Simulation"` check exists *only* inside `DrillAllowed()` (`impl_v41:1888-1899`, `impl_v42:2466-2477`, `impl_ff3:1968-1979`), which runs only when `DrillTimes` is non-empty or `type == 4`. For ordinary trading (`DrillOnly=false`, `DrillTimes=""`, `DrillAccount=""`), both bots accept any `Account.Name`.
  - **The real code gap:** `StartLive()` (`impl_v41:3627-3638`, `impl_v42:4353-4364`, `impl_ff3:3729-3740`) only checks `Account != null && !string.IsNullOrWhiteSpace(Account.Name) && IndexOfAny('=','\r','\n') < 0`. Nothing in code enforces the owner's hard rule `"Never use the account whose name is a plain number"` (`NOTES/FASTEVAL50K_STATE.md:181`), nor prevents accidentally enabling `FastEval50K` on a funded account, `FastFunded50K` on an eval account, or either bot on `DEMO` or the personal live brokerage account if a row's Account dropdown is mis-selected.
- **Evidence:** `impl_v41/FastEval50K.cs:1881-1899,3627-3638`; `impl_v42/FastEval50K.cs:2459-2477,4353-4364`; `impl_ff3/FastFunded50K.cs:1961-1979,3729-3740`; `NOTES/FASTEVAL50K_STATE.md:181`; `2026-12-13-results/demo_trial/STATE.md:5`.
- **Why it blocks:** On `a7-max` (if shared) or any NinjaTrader instance logged into both brokerage and prop/sim connections, a single wrong click in NinjaTrader's virtualized Account dropdown (`rehearsal_fe/fp_1_configure_v18.py:87`) could attach a 40-micro strategy directly to the owner's plain-numeric live personal account or cross-attach eval/funded bots.
- **Smallest change or step:** In `StartLive()` of `v42` (and `FastFunded50K v4`), hard-refuse plain-numeric account names (`Regex.IsMatch(Account.Name, @"\A[0-9]+\z")`) unconditionally (zero new properties), and optionally add an explicit `AllowedAccount` (or `TargetAccount`) exact-match check so ordinary live entries require the operator to name the intended account explicitly in strategy settings (mirroring `DrillAccount`).
- **Who does it:** Code round.
- **Timing:** Can join **`v42` now in parallel**.

### C4. Startup `Connecting / Connecting` deferral restricted to empty-schedule `DrillOnly=true` starts
- **Applies to:** Eval + Funded
- **What it is:** `OnConnectionStatusUpdate` (`impl_v41:5866-5871`, `impl_v42:6719-6724`, `impl_ff3:5969-5975`) sets `defer = true` on a startup `Connecting / Connecting` event **only** when `DrillOnly && string.IsNullOrEmpty(DrillTimes)`. Any ordinary live start (`DrillOnly=false`) or scheduled drill immediately calls `ConnectionLost(...)` and latches a permanent HOLD if NinjaTrader delivers `Connecting / Connecting` right after enable.
- **Evidence:** `impl_v41/FastEval50K.cs:5866-5882`; `impl_v42/FastEval50K.cs:6719-6734`; `impl_ff3/FastFunded50K.cs:5969-5985`; `NOTES/BACKLOG_before_real_money.md:15` (item 5); `2026-12-14-fast-pass/HANDOVER_1215_evening.md:92-97,137-139`; `reports/R140_fasteval_live38.md:152`; `reports/R137_fasteval_live37.md:896-908`.
- **Why it blocks:** On 15 Dec, 2 of 2 starts of `v31` on `a7-max` Simulation received `Connecting / Connecting` ~5 s after startup and held permanently (`HANDOVER_1215_evening.md:92-95`). Whether `a7-max` still emits this event tonight, and whether Lucid's Tradovate/CQG connection emits a startup `Connecting` update when a strategy is enabled, are both **`unknown`** (established by tonight's A4/A11 `diag_conn.py` output on DEMO and an empty-schedule `DrillOnly=true` observation start on Lucid's Tradovate/CQG connection). If it occurs on either connection, ordinary live starts cannot run without a code fix.
- **Smallest change or step:** If `diag_conn.py` (tonight or on Lucid flat start) reports `CONNECTING AT START: yes`, inspect the logged `PreviousStatus`/`live Status` evidence (`v42:6735-6739`) and extend the verified-Connected-live pre-first-timer deferral to ordinary starts while keeping genuine disconnects latched.
- **Who does it:** Code round (conditional).
- **Timing:** **Must wait** for tonight's A4/A11 `diag_conn.py` evidence (and later re-verify on the Lucid Tradovate/CQG flat observation start before real entries).

### C5. `impl_v42` `ReconcileCore` immediate `!ValidCash(cash)` HOLD makes the 60-second cash wait unreachable
- **Applies to:** Eval + Funded
- **What it is:** In `impl_v41/FastEval50K.cs:4376-4390`, immediate HOLD on `!ValidCash(cash)` applied only when `DrillOnly` was true, letting ordinary starts fall through to the 60-second `CashSeconds` wait (`"waiting for account cash"`). When `impl_v42/FastEval50K.cs:5174-5186` removed the `DrillOnly` guard on line 5174 (`if (!ValidCash(cash) || (lastEodDate != DateTime.MinValue && !IdleCashMatches(cash))) { Hold(...); return false; }`), lines 5180–5186 (`if (!ValidCash(cash)) { ... CashSeconds ... }`) became dead code.
- **Evidence:** `impl_v42/FastEval50K.cs:5173-5186` vs. `impl_v41/FastEval50K.cs:4375-4390`.
- **Why it blocks:** On a live broker connection (Tradovate/CQG), if `Account.Get(AccountItem.CashValue, Currency.UsDollar)` transiently returns `NaN` or `<= 0` at startup or session transition before the provider's cash item arrives, `v42` will immediately latch a permanent `"unexplained cash difference, reconcile account history"` HOLD instead of waiting up to 60 s (`CashSeconds`), or will fail to distinguish missing cash from a true balance mismatch.
- **Smallest change or step:** In `impl_v42/FastEval50K.cs:5174-5186`, evaluate the 60-second `!ValidCash(cash)` wait (lines 5180–5186) *before* checking `lastEodDate != DateTime.MinValue && !IdleCashMatches(cash)` (or explicitly require valid cash at startup without misreporting it as an unexplained cash difference).
- **Who does it:** Code round.
- **Timing:** Can join **`v42` now in parallel** before `R143`.

### C6. Post-payout cash deduction in `FastFunded50K` triggers `unexplained cash difference` HOLD; live payout-eligibility metrics are untracked
- **Applies to:** Funded (blocks resuming after Payout 1; live eligibility reminder is approximate from Session 1)
- **What it is:**
  1. When Lucid approves a payout, funds are deducted from the funded account balance within minutes (`rules/12890092-lucidpro-payouts.txt:115`). In live mode, `FastFunded50K` (`impl_ff3:4538-4545`, and even more strictly `impl_v42:5175` `IdleCashMatches`) rejects any difference `> $0.005` between `startBalance + confirmedProfit` and observed `CashValue` with `"unexplained cash difference, reconcile account history"`.
  2. `FundedDayEnd()` (`impl_ff3:1765-1780`) is Analyzer-only. Live format-9 state does NOT persist `fCycleStart`, `fBestDay`, `fPayouts`, or payout debits; live `Reconcile` (`impl_ff3:4562-4564`) only prints a reminder (`x - Buffer - fReserve >= 500`) telling the operator to verify `$500` cycle profit and `<= 40%` best day manually.
  3. Neither `impl_ff3/RECOVERY.md` nor `impl_v41/RECOVERY.md` documents the exact stopped-state edit required after a Lucid payout deduction.
- **Evidence:** `impl_ff3/FastFunded50K.cs:1765-1780,4538-4545,4562-4564`; `impl_v42/FastEval50K.cs:5174-5179,5234-5242`; `impl_ff3/RECOVERY.md:92,96-104`; `rules/12890092-lucidpro-payouts.txt:114-119`.
- **Why it blocks:** Does not block funded Session 1 before Payout 1, **but blocks restarting `FastFunded50K` after Payout 1** (it will HOLD immediately on the lower post-payout balance unless `<stem>.txt` is updated safely while stopped). Automatically accepting arbitrary cash drops in code would be unsafe (could hide an unexplained debit/trade), so the strategy should keep holding on unexplained drops while providing a clean, documented stopped reconciliation procedure.
- **Smallest change or step:** Keep the cash-mismatch HOLD intact; document the exact stopped post-payout `<stem>.txt` update procedure (lowering `confirmedProfit` and `modelProfit` by the verified payout debit, keeping `start=50000` and locked `floor=100`, with zero open orders/positions) in `FastFunded50K`'s `RECOVERY.md` (see Procedure P8).
- **Who does it:** Procedure / documentation (no unsafe live code relaxation).
- **Timing:** Can be written **now in parallel**; required before Payout 1.

### C7. Rule-parameter and market-behavior alignment vs. captured LucidPro rules
- **Applies to:** Eval + Funded
- **What it is:** Audit of code constants/logic against every captured LucidPro $50K rule:
  1. **Profit target ($3,000 rule vs. $3,025 owner cushion):** LucidPro $50K eval target is `$3,000` (`rules/12890029-lucidpro-evaluation-account.txt:28-29`). Owner chose `$3,025` (`NOTES/FASTEVAL50K_STATE.md:24`, `LOG.md:2177`, `impl_v41/NOTES.md:17`). Code defaults `ProfitTarget = 3000` (`impl_v41:1199`, `impl_v42:1777`), while `FirmPassProfit = 3000.0` (`impl_v41:95,4339`; `impl_v42:94,5130`) sets `status = "PASSED"` once `confirmedProfit >= 3000.0`. Leaving `ProfitTarget` at default `3000` violates the owner's `$3,025` decision (config blocker G1). Also, if NinjaTrader `CashValue` exceeds `$53,000.00` before delayed Lucid fees settle, the bot stops at `PASSED` (`3000.0`), so the owner must confirm pass on Lucid's dashboard before closing out.
  2. **Daily Loss Limit (DLL):** LucidPro $50K offers optional DLL (`$1,200` fixed eval; `$1,200` fixed then 60% peak EOD scaling funded) or **DLL OFF** (`rules/16226068-lucidpro-customization.txt:21-29`; `firm-rules/pages/lucid/notes/12890122-lucidpro-daily-loss-limit.txt:10-34`). **Neither `FastEval50K` nor `FastFunded50K` enforces a DLL** (`fDayLossCap = 0` in preset 11, `impl_ff3:1789`). Purchasing with DLL ON would breach the account; DLL OFF is mandatory (Procedure P3).
  3. **EOD trailing drawdown & intraday breach unknown:** LucidPro $50K MLL is `$2,000` EOD trailing locking at `$50,100` above `$52,100` (`rules/12890136-lucidpro-drawdown.txt:29-32`). Code (`TrailingDrawdown=2000`, `FloorLock=100`, `floorRel = Math.Max(floorRel, Math.Min(confirmedProfit - TrailingDrawdown, FloorLock))` at `impl_v42:5145`) matches EOD ratchet and conservatively sizes against intraday touch; whether LucidPro actually breaches intraday on open equity is **`unknown`** (`firm-rules/lucid-report.md:82,256`, established by Lucid checkout agreement / support).
  4. **Shortened / holiday sessions:** LucidPro requires all positions closed before **4:45 PM EST (15:45 CT)** normally and **before market close on holidays with altered closing times** (`firm-rules/pages/lucid/notes/11404729-allowed-trading-times.txt:10-15`; `historical-pro-official.txt:157-164`). In code, VORB suppresses entries when `shortened` (`sessionEnd <= 15:00 CT`, `impl_v41:3435,3447`), **but Strategy 6 (night) and VBreak2 (midday) do NOT check `shortened`** (`impl_v41:3340-3381,3502-3541`) — they depend solely on NinjaTrader's `CME US Index Futures ETH` template accurately reporting `sessionEnd` (`EntryCutoff = sessionEnd - 30 min`, `liveExitDeadline = sessionEnd - 1 min`, platform exit `30 s`). If NinjaTrader's template omits a holiday early close (e.g., Dec 24), a trade could stay open past exchange close.
  5. **Near-pass tight targets vs. Lucid microscalping rule:** Lucid prohibits >50% of profits from trades held `<= 5 seconds` (`firm-rules/pages/lucid/notes/11404742-prohibited-microscalping.txt:14`). In `FastEval50K` (`impl_v41:1827-1832`), when `ProfitTarget - x` is very small, `tg` can shrink down to `1` tick (`if (st < 2 || tg < 1) return`), which can fill in `< 5 s`. Because the trade would be the final tiny fill near `$3,025`, its share of total `$3,000` profit is tiny, *unless* repeated tiny fills occur; worth noting operationally (no code change needed unless the owner wants a minimum `tg`).
  6. **Unresolved LucidPro Funded minimum-days conflict in captured docs:** Help Center (`rules/12890092-lucidpro-payouts.txt`) lists `$500` cycle profit, `40%` consistency, `$52,100` buffer, and no minimum-days test; storefront card says `Days to Payout: 3`; Nov 2025 dashboard PDF (`lucid-report.md:139,259`) says 5 separate days `>= $100`; Apr 2025 Pro PDF (`historical-pro-official.txt:521-548`) says 5 days `$200`, 10 trading days, `35%` CP. **`Unknown`** which minimum-days rule applies to a Dec 2026 LucidPro funded account (established by reading the checkout/funded agreement and live dashboard objectives). Preset 11 matches the Help Center rules (`$500` min payout, `40%` best day, `$2,100` buffer, `$2,000` reserve, `$2,000`/`$2,500` payout caps, `40` micros immediately, `impl_ff3:1765-1820`).
  7. **Analyzer-only conservative items (`R140` / `RFF2 §3.6`):** Historical evaluation duplicate-execution suppression (`impl_v41:3302-3318`), funded synchronous FPX binding refusal (`impl_ff3:1919-1942,2828`), and partial entry cancellation (`impl_ff3:2528-2529`) affect `BacktestChain` only and do not block live execution.
- **Evidence:** All files and lines cited inline above.
- **Why it blocks:** Wrong `ProfitTarget` or DLL ON breaches the plan/account; an unverified holiday template risks a rule breach on Dec 24; unverified minimum-day rules could cause a premature funded payout request.
- **Smallest change or step:** Configuration (`ProfitTarget=3025`), purchase option (`DLL OFF`), operator holiday/dashboard checks (Procedures P3, P6, P8). No historical algorithm change required (changing S6/VBreak2 holiday filtering in `BacktestChain` would break Analyzer parity).
- **Who does it:** Configuration + owner by hand.
- **Timing:** Holiday check and agreement verification **at purchase / before Dec 24**; `ProfitTarget=3025` at eval row setup.

### C8. `FastFunded50K` cosmetic identity prefixes and unused evaluation properties (minor hygiene / monitoring hazard)
- **Applies to:** Funded
- **What it is:** In `impl_ff3/FastFunded50K.cs`, `Description` (`line 1176`), `AccountStartBalance` help (`line 6182`), and six Output/chart prefixes (`lines 1257, 1292, 1332, 6134, 6143, 6162`) still print `"FastEval50K"` or evaluation wording (`impl_ff3/CHANGES.md:123`; `reports/RFF2_fastfunded50k_v2.md:64`). Also, unused evaluation properties (`ProfitTarget`, `AbandonBelowRoom`, `DeadRoom`, `NewAccountDelayMinutes`, `ShareNight`, `ShareOpen`, `ShareMidday`, `Drill*`) remain visible in the property grid (`impl_ff3:6190-6280`), even though `FundedSize` ignores `ShareOpen`/`ShareMidday` and uses hardcoded `fShareOpen=0.30, fShareMid=0.20` (`impl_ff3:1785,1803`).
- **Evidence:** `impl_ff3/CHANGES.md:117-124`; `impl_ff3/FastFunded50K.cs:1176,1257,1292,1332,1785,6134,6143,6162,6182,6190-6280`; `reports/RFF2_fastfunded50k_v2.md:64`.
- **Why it blocks:** Does not break execution, but monitoring/log parsers checking `FastFunded50K:` in Output could miss `FastEval50K:` lines, and an operator editing `ShareOpen`/`ShareMidday` could falsely assume they control funded sizing. (Note: `install_ff`'s `check_funded.py` currently matches the literal `"FastEval50K: funded range COMPLETE..."` per `install_ff/RUNBOOK_ff.md:33`, so do NOT change that Output prefix until `check_funded.py` is updated alongside `FastFunded50K v4`.)
- **Smallest change or step:** Clean up the six prefixes/descriptions in `FastFunded50K v4` (and update `check_funded.py` in lockstep), or explicitly document the quirk in the live funded watcher.
- **Who does it:** Code round (`FastFunded50K v4`) + tool change (`check_funded.py` if prefixes change).
- **Timing:** Can be done with the **`FastFunded50K v4`** fork (must wait until after Thursday's `v3` Analyzer check so `install_ff` isn't broken mid-flight).

### C9. Unverified Tradovate/CQG provider semantics against `v42` `IdleHistory` invariants
- **Applies to:** Eval + Funded
- **What it is:** `impl_v42/FastEval50K.cs:1029-1036,1055-1059` (`IdleHistory`) requires every execution in `Account.Executions` on an ordinary run (`!authorizedOnly`) to have a non-null `e.Order`, finite `PriorFee(e)`, and remain present in `Account.Executions` (`initialExec.Keys` / `retiredExecRows` must never disappear while the strategy runs).
- **Evidence:** `impl_v42/FastEval50K.cs:1022-1060,1072-1092,1312-1317`.
- **Why it blocks:** It is **`unknown`** whether NinjaTrader's Tradovate/CQG adapter (a) keeps `e.Order != null` on prior fills after a strategy restart or reconnect, and (b) retains or prunes prior-day rows in `Account.Orders`/`Account.Executions` across the 17:00 CT session rollover while a strategy stays enabled across days. If Tradovate/CQG prunes prior-day rows at 17:00 CT or leaves `e.Order == null` on historical fills, `v42` will safely HOLD (`"unexplained account history"`) instead of trading unguarded — halting multi-day unattended operation until investigated.
- **Smallest change or step:** Established by observing a live flat/post-trade restart and a 17:00 CT rollover on the Lucid Tradovate/CQG account (Procedure P5). No speculative code change before observing actual provider behavior; if Tradovate/CQG prunes prior-day rows on session rollover, disable/re-enable cleanly at session boundaries or handle verified rollover pruning in a targeted follow-up.
- **Who does it:** Observation during Lucid staged start (owner + agent log review).
- **Timing:** **Must wait** until Lucid Tradovate/CQG connection is live.

---

## 2. Short, Exact Code-Round List (To Join the Current Multi-Micro Round `v42`)

Keep the current multi-micro round (`impl_v42`, before `R143` and before forking `FastFunded50K v4`) minimal and exact so no extra code round is needed before real money:

1. **Generalize `CashOnlyEntryPerMicro` / `CashOnly` to ordinary trades (eval + funded) [C2]:**
   - `impl_v42/FastEval50K.cs:4444-4448` (`Validate`): remove `!DrillOnly || MaxMicros != 1 || Funded || string.IsNullOrEmpty(DrillTimes)` so `CashOnlyEntryPerMicro >= 0` is valid whenever `VerifiedRoundTurn > 0 && CashOnlyEntryPerMicro <= VerifiedRoundTurn` (keep `-1` as default).
   - `impl_v42/FastEval50K.cs:4878-4881` (`CashOnly`): change `pType == 4 && CashOnlyEntryPerMicro >= 0` to `CashOnlyEntryPerMicro >= 0` (ensure `BookTrade` / `FeesAgree` / `ambiguousCash` continue checking `reportedFees == 0` and `possibleEntry = filledQty * CashOnlyEntryPerMicro` for ordinary trades as well).
2. **Add hard plain-numeric account refusal (+ optional explicit `AllowedAccount` guard) [C3]:**
   - `impl_v42/FastEval50K.cs:4353-4357` (`StartLive`): refuse any `Account.Name` matching `@"\A[0-9]+\z"` with a HOLD (`"plain numeric account refused"`), enforcing the owner's hard rule in code with zero new properties. (If the owner also approves adding 1 public property, add `LiveAccount` / `AllowedAccount` requiring exact `Account.Name` match on ordinary starts.)
3. **Fix `ReconcileCore` dead-code 60-second cash wait [C5]:**
   - `impl_v42/FastEval50K.cs:5173-5186`: move the `!ValidCash(cash)` 60-second wait block (lines 5180–5186) *above* the `lastEodDate != DateTime.MinValue && !IdleCashMatches(cash)` check (lines 5174–5179) so transient unavailable cash waits up to `CashSeconds` instead of immediately latching `"unexplained cash difference"`.
4. **Conditional — Startup `Connecting / Connecting` deferral for ordinary starts [C4]:**
   - *Include ONLY IF* tonight's A4/A11 `diag_conn.py` prints `CONNECTING AT START: yes` (otherwise leave `impl_v42:6719-6724` untouched until Lucid flat start tests it).
5. **Fork `FastFunded50K v4` from the finalized `v42` base [C1, C8]:**
   - Apply the exact `impl_ff3` funded transformation (`NinjaTrader.NinjaScript.Strategies.FastFunded.FastFunded50K`, `Funded => true`, `FundedVersion => 11`, `FastFunded50K` state/export root, `RFF1b §§4.2, 5.2–5.5, 5.7`, `RFF2 §3`) onto finalized `v42` so both bots share the exact same reviewed multi-micro live engine (and optionally clean up the 6 `FastEval50K` Output/description prefixes in lockstep with `check_funded.py`).

---

## 3. Configuration (Complete Live Property & Platform Specification)

### G3. NinjaTrader Platform & Data-Series Settings (Both Bots)
Validated by `Validate()` (`impl_v41:3708-3737`, `impl_v42:4433-4462`, `impl_ff3:3810-3839`) and `fp_1_configure_v18.py:31-52`:

| Setting | Required Value (Eval & Funded) | Evidence / Note |
|---|---|---|
| Instrument | `MNQ 03-27` (front contract; roll on NT rollover date while flat) | `fp_1_configure_v18.py:32`; rolled 2026-12-14 (`LOG.md`) |
| Bars Type / Value / Market Data | `Minute` / `1` / `Last` (secondary 59-min `Last` added in `Configure`) | `impl_v42:1806,4437-4438` |
| Trading Hours | `<Use instrument settings>` (must match `US Index Futures ETH` on both series) | `impl_v42:4456-4459` |
| Break at EOD (`IsStableSession`) | `True` | `fp_1_configure_v18.py:37` |
| Load Data Based On / Days to load | `Days` / **`300`** (minimum; needs >=120 full VORB cash sessions & >=10 cash ranges) | `fp_1_configure_v18.py:38-39`; `impl_v42:4469-4471`; `prop-firm-plan-2026-12-02.md:130` |
| Account | Exact LucidPro Evaluation account (for `FastEval50K`) or LucidPro Funded account (for `FastFunded50K`) — **never** `DEMO`, **never** plain-numeric account | `NOTES/FASTEVAL50K_STATE.md:181` |
| Calculate | `On bar close` (`OnBarClose`) | `impl_v42:1754,4435` |
| Start behavior | `Wait until flat` (`WaitUntilFlat`) | `impl_v42:1766,4435` |
| Realtime error handling | `StopCancelClose` | `impl_v42:1769,4436` |
| Time in force | `GTC` | `impl_v42:1767,4436` |
| Exit on session close / Seconds | `True` / `30` (validated `1..59`) | `impl_v42:1758-1759,4440-4441` |
| Stop & target submission | `Per entry execution` (`PerEntryExecution`) | `impl_v42:1768,4460` |
| Order quantity | `Strategy` (`SetOrderQuantity.Strategy`) | `impl_v42:1764,4460` |
| Entries per direction / Entry handling | `1` / `Unique entries` | `impl_v42:1756-1757` |
| Bars required to trade / Max lookback | `20` / `TwoHundredFiftySix` | `impl_v42:1755,1762` |
| Fill limit on touch / Include commission / Slippage | `False` / `False` / `0` (backtest fields; `TraceOrders` forced `True` in live) | `impl_v42:1760-1761,1765,1805` |
| NT Platform options | Time zone: Central (`America/Chicago`); Merge policy: `MergeBackAdjusted`; On connection loss: `Recalculate` | `2026-12-13-results/demo_trial/STATE.md:17` |

### G1 & G2. Complete Strategy Properties: `FastEval50K` (All 29) and `FastFunded50K` (All 27 + 2 Fixed)
Source of defaults and order: `impl_v41:1195-1223,6064-6198`; `impl_v42:1773-1801,6922-7056`; `impl_ff3:1194-1222,6168-6297`. Bold = **differs from code default or DEMO calibration**.

| # | Property | Code Default | `FastEval50K` (Eval Start) | `FastFunded50K` (Funded Start) | Notes / Evidence |
|---:|---|---|---|---|---|
| 1 | `BacktestChain` | `False` | `False` | `False` | Live mode (`impl_v42:1773`) |
| 2 | `ChainStart` | `2019-11-25` | `2019-11-25` (unused) | `2019-11-25` (unused) | Analyzer only |
| 3 | `TradeLogPath` | `""` | `""` (unused) | `""` (unused) | Analyzer only |
| 4 | `AccountStartBalance` | `50000` | **`50000`** | **`50000`** | Fresh LucidPro $50K balance (`impl_v41/NOTES.md:17`; `impl_ff3:4531-4536` HOLDS if `0` or `\|cash-start\| > 0.005`) |
| 5 | `FloorOverride` | `0` | `0` | `0` | Mandatory `0` on fresh funded start (`impl_ff3:4532`) |
| 6 | `ProfitTarget` | `3000` | **`3025`** | `3000` (unused) | **Must override default `3000` -> `3025`** per owner decision (`FASTEVAL50K_STATE.md:24`, `impl_v41/NOTES.md:17`) |
| 7 | `TrailingDrawdown` | `2000` | `2000` | `2000` | LucidPro $50K EOD MLL (`rules/12890136-lucidpro-drawdown.txt:29`) |
| 8 | `FloorLock` | `100` | `100` | `100` | Locks at `$50,100` (`rules/12890136-lucidpro-drawdown.txt:30-32`) |
| 9 | `AbandonBelowRoom` | `1000` | `1000` | `1000` (unused) | Eval marks `REPLACE` at EOD when room `< $1,000` (`impl_v42:5135`) |
| 10 | `DeadRoom` | `60` | `60` | `60` (unused) | Eval marks `FAILED` at EOD when room `< $60` (`impl_v42:5134`); funded uses internal `StuckRoom = 400` |
| 11 | `NewAccountDelayMinutes` | `30` | `30` (unused) | `30` (unused) | Analyzer only |
| 12 | `Funded` | `False` | `False` | *(private fixed `true`)* | Removed from `FastFunded50K` properties (`impl_ff3:6221`) |
| 13 | `FundedVersion` | `10` | `10` (unused) | *(private fixed `11`)* | Preset 11: VORB+VBreak2 only, 7.5% -> 10% at lock, `$300` day cap, `$2,100` buffer, `$2,000` reserve (`impl_ff3:1784-1816,6222`) |
| 14 | `MaxMicros` | `40` | **`40`** *(use `1` on first Lucid fee-discovery trade if desired)* | **`40`** | Differs from DEMO calibration (`1`); LucidPro $50K allows 40 micros immediately in eval & funded (`12890029:32`, `12890069:32,47`) |
| 15 | `CostPerMicro` | `2.0` | `2.0` | `2.0` | Modeled RT commission + slippage (`prop-firm-redo4-2026-12-14.md:45`); confirm unchanged after real fee check |
| 16 | `ShareNight` | `0.20` | `0.20` | `0.20` (unused) | Eval S6 sizing (`impl_v41:1820`); S6 disabled in funded preset 11 |
| 17 | `ShareOpen` | `0.30` | `0.30` | `0.30` (unused) | Funded uses hardcoded `fShareOpen=0.30` (`impl_ff3:1785`) |
| 18 | `ShareMidday` | `0.20` | `0.20` | `0.20` (unused) | Funded uses hardcoded `fShareMid=0.20` (`impl_ff3:1785`) |
| 19 | `DrillTimes` | `""` | `""` | `""` | Empty disables scheduled drills (`impl_v42:2492`) |
| 20 | `DrillSide` | `0` | `0` | `0` | Unused when `DrillTimes=""` |
| 21 | `DrillStopTicks` | `40` | `40` | `40` | Unused when `DrillTimes=""` |
| 22 | `DrillTargetTicks` | `80` | `80` | `80` | Unused when `DrillTimes=""` |
| 23 | `DrillHoldMinutes` | `10` | `10` | `10` | Unused when `DrillTimes=""` |
| 24 | `DrillAccount` | `""` | **`""`** | **`""`** | Must be empty (NOT `DEMO`) |
| 25 | `DrillOnly` | `False` | **`False`** *(use `True` during initial flat observation start)* | **`False`** *(use `True` during initial flat observation start)* | Must be `False` for live trading (was `True` in DEMO calibration) |
| 26 | `VerifiedRoundTurn` | `-1` | **`unknown`** *(start at `-1` for Lucid trade 1, then set verified USD/micro RT)* | **`unknown`** *(verify same fee on funded connection; confirm or set from Lucid funded trade 1)* | **Blocker C2:** Lucid publishes `$1.00` RT MNQ simulated fee (`11508978:13`), but actual all-in USD charge on Tradovate/CQG is **unknown** until first Lucid fill |
| 27 | `FundedEndDate` | `""` | `""` (unused) | `""` (unused) | Funded Analyzer only |
| 28 | `FundedDataExceptions` | `""` | `""` (unused) | `""` (unused) | Funded Analyzer only |
| 29 | `CashOnlyEntryPerMicro` | `-1` | **`unknown`** *(`-1` if Tradovate populates `Execution.Commission`; else verified entry debit after C2 code fix)* | **`unknown`** *(same)* | **Blocker C2:** **unknown** whether Tradovate/CQG reports fees in `Execution.Commission` or cash-only until Lucid trade 1 |

- **Blocker summary (G1, G2, G3):**
  - **Who does it:** Configuration (owner by hand in New Strategy dialog, or generalized row-setup tool if built).
  - **Timing:** Static settings can be prepared as a checklist **now in parallel**; `VerifiedRoundTurn` and `CashOnlyEntryPerMicro` **must wait** for the first fill on Lucid's Tradovate/CQG connection; funded row setup **must wait** until the eval passes and Lucid provisions the funded account.

---

## 4. Installation and Connection Blockers

### I1. Target machine and NinjaTrader instance undecided
- **Applies to:** Eval + Funded
- **What it is:** It is **`unknown`** which machine and NinjaTrader instance will run the real LucidPro account: (a) existing `a7-max` (with Multi-Provider Mode turned ON alongside `"Simulation"`, the plain-numeric account, live ES/NQ MAR27 forward capture charts, paper label indicator, and 269 Playback rows), or (b) a separate dedicated Windows machine / VPS.
- **Evidence:** `2026-12-13-results/demo_trial/STATE.md:5` (Multi-Provider Mode is OFF on `a7-max`, logged into `"Simulation"` which also exposes the plain-numeric account); `NOTES/FASTEVAL50K_STATE.md:181-182` ("No windows on the owner's desktop (quantum)"); `bot/install_fe/install_fe.sh:44-66,124-148` (compiles/restarts on `a7-max` close forward/paper charts and require zero enabled strategy rows across all 271 rows); `2026-12-08-per-future/LOG.md:1509` (NT on `a7-max` previously hit 15.8 GB RAM); `firm-rules/pages/lucid/notes/tradovate-prop-guide.html.txt:31,62,111` (connecting a Tradovate prop account alongside an existing connection requires Multi-Provider Mode or a separate NT login).
- **Why it blocks:** On `a7-max`, turning on Multi-Provider Mode has never been tested with the existing forward-capture and paper jobs or `DEMO` visibility, and any future strategy compile on `a7-max` requires disabling every live strategy row first. Conversely, a dedicated Windows host/VPS must be provisioned, licensed/installed with NinjaTrader Desktop, loaded with 300+ days of `MNQ 03-27` history, and secured.
- **Smallest change or step:** Owner decides host (`a7-max` Multi-Provider vs. dedicated Windows host/VPS); if `a7-max`, test Multi-Provider Mode during a maintenance break with all rows off to confirm forward/paper charts remain intact; if dedicated host, provision NT Desktop and verify 300+ days `MNQ 03-27` ETH data + Central timezone + `MergeBackAdjusted`.
- **Who does it:** Owner by hand (decision + host/NT login setup).
- **Timing:** Decision can be made **now in parallel**; Multi-Provider test or new-host setup can run **in parallel** before purchasing LucidPro.

### I2. Lucid Tradovate/CQG (`TDV/NT`) connection never configured or tested
- **Applies to:** Eval + Funded
- **What it is:** Neither `FastEval50K` nor `FastFunded50K` has ever connected to Lucid's Tradovate/CQG feed. Specific **`unknown`** items on this connection: (a) whether NinjaTrader `8.1.9.1` is accepted by Lucid/Tradovate Prop (`firm-rules/lucid-report.md:260`: `"supported NinjaTrader build: Not found"`), (b) exact Tradovate connection name string in `liveConnection.Options.Name`, (c) exact order/execution ID format (Simulation uses `\d{6,}` / `\d{6,}_\d+`), (d) whether `CashValue` updates cleanly in `Currency.UsDollar`, (e) whether `Execution.Commission` reports fees or `0`, and (f) whether startup emits `Connecting / Connecting`.
- **Evidence:** `firm-rules/lucid-report.md:213,217,260`; `prop-firm-redo4-2026-12-14.md:315,476` ("not yet run with this class"); `bot/impl_v41/NOTES.md:34-35`; `firm-rules/pages/lucid/notes/tradovate-prop-guide.html.txt:20-91`.
- **Why it blocks:** Cannot receive live MNQ quotes/bars or submit orders without a working, verified TDV/NT (CQG) connection and signed CME non-professional data agreements.
- **Smallest change or step:** At purchase select **TDV/NT**; owner signs into Tradovate web first (mandatory for new Lucid users, `lucid-report.md:213`), signs CME market data agreements, adds the Tradovate connection in NinjaTrader Desktop (typing credentials directly), and runs an empty-schedule `DrillOnly=true` flat observation start to verify every unknown above with zero order authority.
- **Who does it:** Owner by hand (login/agreements/connection) + agent review of masked observation output.
- **Timing:** **Must wait** for LucidPro purchase (and host decision I1).

### I3. Installers (`install_fe` and `install_ff`) cannot upgrade `v41 -> v42` or deploy to a non-`a7-max` / live Lucid host as written
- **Applies to:** Eval + Funded
- **What it is:**
  - `bot/install_fe/install_fe.sh` hardcodes `a7-max` (`$T`), requires zero enabled strategy rows, checks `FastPass50K.cs` (`lines 73-75`), pins only `v39/v40/v41` (`stage_fe.sh:5-13`), **refuses to overwrite an existing `FastEval50K.cs` whose SHA-256 differs from `NEW`** (`install_fe.sh:77-78`: `throw 'existing FastEval50K.cs is not NEW'` — so installing `v42` over tonight's `v41` will FAIL at step 4!), runs DEMO-only `12_state_check.py` (which requires exactly one `DEMO\d+` account in SQLite and refuses `DEMO.*` files, `12_state_check.py:8-11,29-30`), and does not key `10_loaded_mvid.txt` by build/TAG (`impl_toolsff/DELTA_ff.md:68`).
  - `bot/impl_toolsff/install_ff/` is strictly a diagnostic Analyzer-check installer on `a7-max` (`RUNBOOK_ff.md:3`: "No flat tests, no DEMO row, no live or simulated trading"), pins only `v2`/`v3`, and similarly refuses to overwrite an existing `FastFunded50K.cs` with a different hash (`RUNBOOK_ff.md:41` — so installing `v4` over `v3` needs a pin/update).
- **Evidence:** `bot/install_fe/install_fe.sh:23-25,68-87,124-148`; `bot/install_fe/stage_fe.sh:5-13`; `bot/install_fe/12_state_check.py:8-11,29-30`; `bot/impl_toolsff/DELTA_ff.md:68`; `bot/impl_toolsff/install_ff/RUNBOOK_ff.md:3,14,22,41`.
- **Why it blocks:** Neither `FastEval50K v42` nor `FastFunded50K v4` can be installed onto `a7-max` (over `v41` / `v3`) without updating the installers' source-replacement check and build pins; and if a separate Windows host/VPS is chosen (I1), `a7-max` installers do not target it at all (manual NinjaScript Editor import/compile is needed instead).
- **Smallest change or step:** On `a7-max`: small delta update to `install_fe` (accept pinned `V41` as existing `FastEval50K.cs` to replace with pinned `V42`) and `install_ff` (accept pinned `V3` to replace with pinned `V4`). On a separate host: owner copies the verified `.cs` files into `Documents\NinjaTrader 8\bin\Custom\Strategies\`, compiles in NinjaScript Editor, and verifies SHA-256 + `FastEval50K v42, module <id>` / `FastFunded50K v4, module <id>` in Output.
- **Who does it:** Tool change (for `a7-max` upgrade) or owner by hand (if separate host).
- **Timing:** Tool delta can be drafted **now in parallel**; pins **must wait** for `v42` / `v4` review hashes.

### I4. All `rehearsal_fe` scripts hardcode `DEMO\d+`, `"Simulation"`, `FastEval50K`, 271 rows, `BASE_CASH=50565.08`, drill settings, and DEMO-only masking
- **Applies to:** Eval + Funded
- **What it is:** Every operational helper in `bot/rehearsal_fe/` refuses or misbehaves on a real LucidPro account and on `FastFunded50K`:
  - Hardcoded `_demo()` requiring exact regex `DEMO\d+` in SQLite: `fp_1_configure_v18.py:8-15`, `fp_2_press_ok_v18.py:8-15`, `fp_3_enable.py:6-13`, `fp_4_disable.py`, `fp_3_inspect_on/off.py`, `fp_5_*.py`, `demo_reconcile2.py:41-48`, `tabs_full.py:8-15`, `order_cancel_any.py:9-16`, `pos_close_close.py:12-19`.
  - Hardcoded `Connection == "Simulation"`: `demo_reconcile2.py:125`, `tabs_full.py:92`, `order_cancel_any.py:93`, `pos_close_close.py:105`.
  - Hardcoded `FastEval50K` state folder and `DEMO\d+` filename glob: `state_read.ps1:2,5,8`, `manual_on.ps1:5-6`, `manual_release.ps1:8,10-11,16`.
  - Hardcoded `EXPECTED_ROWS = 271`, 2-row DEMO inventory, and exact 11-line regex: `fp_3_enable.py:25-30`, `enable_row.sh:24-37`.
  - Hardcoded drill settings (`MaxMicros=1`, `ProfitTarget=3000`, `DrillOnly=True`, `VerifiedRoundTurn=-1`): `fp_1_configure_v18.py:56,62,76-79`.
  - Hardcoded DEMO baseline (`BASE_CASH=50565.08`, 9 orders, 5 executions, `mode=evaluation`, `FundedVersion=10`, order-ID `\d{6,}`): `demo_reconcile2.py:12-34,249,296`, `tabs_full.py:116-117`, `state_eval.py:82,319-327`, `log_grammar.py:14,16`.
  - **Privacy masking gap:** `sed -E 's/DEMO[0-9]+/DEMO/g'` (`FASTEVAL50K_STATE.md:179`) does **NOT** mask Lucid/Tradovate account names! Any agent-readable box command touching a Lucid account would leak the real account ID unless a Lucid-account mask is added.
  - *(Minor housekeeping)* ~33 scripts still reference `/tmp/claude-1000/.../a7` instead of `/mnt/data/orderflox-research/box/a7` (`NOTES/BACKLOG_before_real_money.md:16`, `FASTEVAL50K_STATE.md:194-196`).
- **Evidence:** All files and lines cited inline above.
- **Why it blocks:** None of the rehearsal/reconcile/handoff tools can configure, inspect, reconcile, or mask a LucidPro evaluation or funded account without leaking the account ID or aborting with `STOP`.
- **Smallest change or step:** Either (a) the owner configures, enables, disables, and inspects the Lucid rows **by hand** in NinjaTrader Control Center (using direct host commands from `RECOVERY.md` for handoff/reconciliation, keeping agents out of live accounts completely), **or** (b) build a minimal, parameterized, account-masked read-only state reader + live watcher for `FastEval50K` / `FastFunded50K` (delta-reviewed before use).
- **Who does it:** Owner by hand (for UI row ops) + optional small tool change (masked read-only monitor).
- **Timing:** Can be decided and built **now in parallel** (masking pattern for Lucid account ID finalized once account is provisioned).

### I5. `cal_fe` calibration watch is strictly single-trade DEMO drill tooling
- **Applies to:** Eval + Funded
- **What it is:** `bot/cal_fe/cal_watch.sh`, `cal_eval.py`, `cal_morning.sh`, and `enable_cal.sh` hardcode a single 1-micro long `FPL1_<hex>` drill (`cal_eval.py:27-30`), `DEMO` tab regex (`cal_eval.py:75,86`), `START_CASH`, `BASE_EXEC`, fixed 40/80 ticks, and expected `commission unverified` HOLD.
- **Evidence:** `bot/cal_fe/cal_eval.py:2-4,27-30,40-41,75,86`; `bot/cal_fe/RUNBOOK_cal_fe.md:1-63`.
- **Why it blocks:** Cannot be pointed at real multi-slot (`S6`/`VORB`/`VBreak2`), multi-micro, multi-day trading on LucidPro.
- **Smallest change or step:** Do not reuse `cal_fe` for live sessions; replace with a dedicated live watcher (see M1).
- **Who does it:** Tool change (see M1).
- **Timing:** Can be built **now in parallel**.

---

## 5. Procedures (Owner's Operational Steps & Gaps)

### P1. Lucid written automation consent scope & missing email confirmation
- **Applies to:** Eval + Funded
- **What it is:** On 14 Dec 10:45/10:48 CT, Lucid chat approved `"your AI-generated Automated Strategy"` under §1(c) of the LucidFlex agreement. At 17:49 CT, to the owner's follow-up (*"Does your written consent also cover LucidPro $50K accounts, for both the evaluation and the funded account, and all automated strategies I have built myself?"*), Lucid replied only: **`"Yes, the previous answer applies to the LucidPro $50k account."`** It did not confirm `"all automated strategies I have built myself"` (specifically both the 3-slot `FastEval50K` — which includes a re-implementation of ATS Strategy 6 alongside VORB and VBreak2 — and `FastFunded50K`, nor multiple accounts), and the requested email copy is not confirmed in the files.
- **Evidence:** `prop-firm-plan-2026-12-02.md:39-40,166-174,648-653`; `prop-firm-redo4-2026-12-14.md:11,34,357,374,475,482`; `2026-12-13-results/sim101/STATE.md:35-39`; `firm-rules/pages/lucid/notes/historical-pro-official.txt:54-66` (§1(c) bars any third-party-owned/developed automation and requires prior written approval).
- **Why it blocks:** Payout denial or account termination risk on funded upgrade/payout if Lucid views Strategy 6 / a second bot (`FastFunded50K`) or multiple accounts as outside the single-strategy consent.
- **Smallest change or step:** Owner obtains explicit written confirmation (chat transcript + email) from Lucid stating that prior approval covers all self-authored automated strategies (`FastEval50K` and `FastFunded50K`) across LucidPro $50K evaluation and funded accounts (and replacement/multiple accounts if applicable), without disclosing strategy alpha (`FASTEVAL50K_STATE.md:177`), and saves the email/transcript offline.
- **Who does it:** Owner by hand.
- **Timing:** Can be done **now in parallel**; must complete **before real-money purchase**.

### P2. Route exclusivity (anti-hedging compliance) and upfront fee budget decision
- **Applies to:** Eval + Funded
- **What it is:**
  1. Lucid strictly prohibits hedging (simultaneous opposing positions on the same or correlated instruments such as MNQ/NQ/MES/ES) **across accounts and even across different firms** (`firm-rules/pages/lucid/notes/11404734-prohibited-hedging.txt:13-37`; `prop-firm-redo4-2026-12-14.md:373`).
  2. Average eval cost to pass is ~2.4 accounts (`~$380` at `$156.10` with VAULT; 6 accounts `~$937`; `2026-12-14-fast-pass/README.md:39-40`; `prop-firm-redo4-2026-12-14.md:377`). The owner must commit to a fee cap beforehand.
- **Evidence:** `firm-rules/pages/lucid/notes/11404734-prohibited-hedging.txt:13-37`; `prop-firm-plan-2026-12-02.md:214`; `prop-firm-redo4-2026-12-14.md:372-381`; `2026-12-14-fast-pass/README.md:39-40`.
- **Why it blocks:** Running `FastEval50K` alongside a VORB LucidFlex account (or running two evals / eval + funded concurrently when their slots or signals diverge) risks an automatic hedging breach and payout forfeiture.
- **Smallest change or step:** Owner confirms running **one** MNQ/NQ/MES/ES prop bot at a time (no concurrent opposing eval/funded/Flex account) and sets the evaluation fee budget before buying Eval 1.
- **Who does it:** Owner by hand.
- **Timing:** Can be decided **now in parallel**; required before purchase.

### P3. Purchase of LucidPro $50K (DLL OFF, TDV/NT) & checkout/funded agreement verification
- **Applies to:** Eval (purchase) + Funded (upgrade agreement)
- **What it is:** Storefront returned HTTP 403 on 15 Dec (`prop-firm-plan-2026-12-02.md:600,662`), `lucid_eval_agreement.txt` in `rules/` is 0 bytes, `rules/lucid_agreement.txt` is the **LucidFlex** agreement, and VAULT 30% promo expiry (`$223 -> $156.10`) is **`unknown`** (`firm-rules/price-tables.md:5`; `prop-firm-plan-2026-12-02.md:626`). Also `unknown` until checkout/upgrade: exact current LucidPro evaluation & funded agreement terms (specifically minimum-days rule, intraday vs. EOD breach wording, §1(c) automation clause).
- **Evidence:** `NOTES/FASTEVAL50K_STATE.md:28,181` (agents pay for nothing; owner decides again after drills pass); `rules/16226068-lucidpro-customization.txt:21-29`; `firm-rules/lucid-report.md:17,139,213,256-260`; `firm-rules/price-tables.md:5`.
- **Why it blocks:** Wrong options (DLL ON or non-TDV/NT platform) make the account incompatible with the bots; unverified checkout terms leave minimum-days and breach rules unknown.
- **Smallest change or step:** After all pre-purchase gates pass, owner opens Lucid checkout by hand, verifies current price/terms, selects **LucidPro $50K**, **Daily Loss Limit: OFF**, **Platform: TDV/NT (CQG)**, reads and saves the checkout agreement (and later the funded agreement upon upgrade) into private local records, and completes payment by hand.
- **Who does it:** Owner by hand.
- **Timing:** **Must wait** for all pre-purchase gates (R1, R3, R5, R6, P1, P2, I1).

### P4. Owner-only Tradovate first login, CME agreements, and NinjaTrader credentials entry
- **Applies to:** Eval + Funded
- **What it is:** New Lucid users must log into Tradovate first (even when trading on NinjaTrader), sign CME non-professional market data agreements, and enter Lucid/Tradovate credentials into NinjaTrader Desktop.
- **Evidence:** `NOTES/FASTEVAL50K_STATE.md:182` ("The owner types any Lucid credentials; agents never see or store them"); `firm-rules/lucid-report.md:213,217`; `firm-rules/pages/lucid/notes/tradovate-prop-guide.html.txt:20-91`.
- **Why it blocks:** No live data or order routing until CME agreements are signed and NinjaTrader is authenticated to Tradovate/CQG.
- **Smallest change or step:** Owner completes Tradovate first login + CME agreements in a browser, then enters credentials directly into NinjaTrader Desktop (Connections -> configure Tradovate) without sharing credentials with any agent or file.
- **Who does it:** Owner by hand.
- **Timing:** **Must wait** for purchase (P3) and host decision (I1).

### P5. Staged first start & Lucid fee discovery (before full 40-micro trading)
- **Applies to:** Eval (mandatory), and Funded (observation start + verify fee parity on funded trade 1)
- **What it is:** A three-stage first start is required on the brand-new Lucid account because Tradovate/CQG connection behavior and actual all-in MNQ fees are `unknown` until observed:
  1. **Stage 1 — Flat observation start (`DrillOnly=True`, `DrillTimes=""`, `AccountStartBalance=50000`, `FloorOverride=0`):** Verify loaded build/module line (`FastEval50K v42` / `FastFunded50K v4`), green connection, whether `Connecting / Connecting` fires, `CashValue == 50000.00` USD, `MNQ 03-27` with `>= 120` cash sessions and `yardstick > 0`, `initialOrders == 0 && initialExec == 0`, advancing heartbeats, and clean stop (`watchdog stopped`).
  2. **Stage 2 — First real trade fee discovery (`DrillOnly=False`, `VerifiedRoundTurn=-1`, `CashOnlyEntryPerMicro=-1`, `MaxMicros=1` recommended for trade 1, `ProfitTarget=3025` on eval):** Allow one ordinary trade to open and close; the bot will intentionally HOLD after closing (`"commission unverified, reconcile calibration trade and cash manually"`). Disable row, inspect Control Center / Tradovate statement and SQLite/cash postings to establish exact `VerifiedRoundTurn` and whether `Execution.Commission` is non-zero or cash-only (`CashOnlyEntryPerMicro`), check `e.Order != null` / ID formats, and reconcile `<stem>.txt` (`recoveryRequired=0`, updated `confirmedProfit` and `modelProfit`) while stopped (`RECOVERY.md` §6).
  3. **Stage 3 — Verified full-size live run (`MaxMicros=40`, `VerifiedRoundTurn=<verified>`, `CashOnlyEntryPerMicro=<verified or -1>`):** Re-enable and verify clean startup, reconciled balance match, and advancing heartbeats (also observe first 17:00 CT rollover for C9).
- **Evidence:** `impl_v42/FastEval50K.cs:4393-4430,4899-4928,5189-5193`; `bot/impl_v41/RECOVERY.md:240-307`; `bot/impl_ff3/RECOVERY.md:10-20,92-104`; `2026-12-14-fast-pass/HANDOVER_1215_evening.md:139`.
- **Why it blocks:** Jumping straight to `MaxMicros=40` with `VerifiedRoundTurn=-1` still stops after trade 1 on HOLD (while risking 40 micros before Tradovate/CQG execution/order behavior is ever seen); guessing `$1.00` without verifying risks immediate `"execution commissions differ"` HOLD on trade 1 if fees differ by even `$0.01` or post cash-only.
- **Smallest change or step:** Execute Stages 1 -> 2 -> 3 on the LucidPro eval account (and Stage 1 + fee confirmation on the LucidPro funded account).
- **Who does it:** Owner by hand (UI/reconciliation) + agent verification of masked outputs.
- **Timing:** **Must wait** for P4 (connected Lucid account) and R3/R4 (installed approved `v42` / `v4`).

### P6. Daily checks, holiday/early-close checks, rollover, and inactivity checks
- **Applies to:** Eval + Funded
- **What it is:** Required recurring owner checks not enforced automatically across all slots:
  - **Pre-session:** Before `17:00 CT` (eval, S6 night slot) or before `08:30 CT` (funded, VORB open): connection green, flat, zero working orders, active contract (`MNQ 03-27`), heartbeat advancing, no HOLD/terminal status.
  - **Post-slot / pre-cutoff:** Check Control Center Positions & Orders tabs after slot flats (`08:35`, `11:20`, `14:35`, and **`15:35 CT`** — 10 min before Lucid's `15:45 CT` cutoff; funded has no `08:35` slot).
  - **Holiday / early-close days (e.g., Dec 24, 2026):** Verify NinjaTrader's `CME US Index Futures ETH` template reflects the early close; because S6 and VBreak2 do not check `shortened` (C7.4), supervise from 15 min before exchange close or disable the bot for shortened holiday sessions (`prop-firm-plan-2026-12-02.md:251`; `11404729-allowed-trading-times.txt:15`).
  - **Rollover:** Roll contract on NinjaTrader's rollover date while flat (next after 2026-12-14 is March 2027).
  - **Inactivity:** Ensure at least one trade with `>= $1` net P&L every 30 calendar days so Lucid does not delete the account (`firm-rules/pages/lucid/notes/11404632-inactivity-policy.txt:11`).
- **Evidence:** `bot/impl_v41/RECOVERY.md:106-119,200-239`; `impl_v41/FastEval50K.cs:37-45,3340-3541`; `firm-rules/pages/lucid/notes/11404729-allowed-trading-times.txt:10-15`; `11404632-inactivity-policy.txt:11`; `prop-firm-plan-2026-12-02.md:251`.
- **Why it blocks:** Missing a holiday early close or post-cutoff residual position breaches Lucid's flat-by-close rule; 30 days inactive forfeits the account.
- **Smallest change or step:** Write a short daily & holiday operator checklist and execute it every trading day.
- **Who does it:** Owner by hand (assisted by live watcher M1 once built).
- **Timing:** Checklist can be written **now in parallel**; executed daily from Session 1.

### P7. Switch-off, evaluation end (`PASSED` / `FAILED` / `REPLACE`), and funded account transition
- **Applies to:** Eval -> Funded
- **What it is:** Operator procedure when stopping or finishing an account:
  - **Switch-off:** Disable the strategy row, wait for `watchdog stopped` in `.log`, and **independently verify Positions and Orders tabs in Control Center (and Tradovate)** are flat with zero working orders (disabling a row does not reliably cancel/flatten all exposure, `RECOVERY.md:3,126`).
  - **`PASSED`:** Confirm pass on Lucid's dashboard (do not rely solely on `CashValue >= $53,000` if delayed fees exist), wait for Lucid funded upgrade (5–30 min, `rules/12890029-lucidpro-evaluation-account.txt:46`), complete KYC and read/sign the funded agreement (`lucid-report.md:106,203`), confirm **new funded account** appears in NinjaTrader, and attach **`FastFunded50K`** (never reuse `FastEval50K` state files, `impl_ff3/RECOVERY.md:10`).
  - **`FAILED` / `REPLACE`:** Disable row, verify flat, check fee budget (P2), purchase/reset next evaluation account (if resetting an existing account ID in-place, archive old `FastEval50K/<stem>.*` files first so stale balance/floor state is not loaded, and verify `initialOrders == 0 && initialExec == 0`!).
- **Evidence:** `bot/impl_v41/RECOVERY.md:3,126,240-260`; `bot/impl_ff3/RECOVERY.md:10-20`; `rules/12890029-lucidpro-evaluation-account.txt:46`; `firm-rules/lucid-report.md:106,203`.
- **Why it blocks:** Reusing stale state on a reset account corrupts floor/baseline or latches HOLD; leaving a strategy enabled during funded transition or without confirming dashboard pass risks unwanted entries.
- **Smallest change or step:** Follow the exact switch-off / transition checklist above.
- **Who does it:** Owner by hand.
- **Timing:** Executed at end of each eval / before starting funded.

### P8. Funded payout procedure, post-payout state adjustment, and LucidLive stop gate
- **Applies to:** Funded
- **What it is:**
  1. **Before requesting a payout:** Verify on Lucid's funded dashboard: cycle profit `>= $500`, best day `<= 40%` of cycle profit, any dashboard minimum-day requirement met (see C7.6), and post-payout balance preserves `$52,100` buffer + bot's `$2,000` reserve (`impl_ff3:1772,4562-4564`; `rules/12890092-lucidpro-payouts.txt:19-45`).
  2. **During payout:** Disable `FastFunded50K` after session close **before** submitting the payout request (`12890092-lucidpro-payouts.txt:118-119`: funds deduct within minutes; do not trade while payout is pending/deducting).
  3. **After payout deduction (resolves C6):** Confirm the exact deducted USD amount on Lucid dashboard AND in NinjaTrader `CashValue`, verify flat & zero orders, then while `FastFunded50K` is stopped, update `Documents\NinjaTrader 8\FastFunded50K\<stem>.txt` lowering `confirmedProfit` and `modelProfit` by the exact deducted payout (keeping `start=50000`, locked `floor=100`, `recoveryRequired=0`), then re-enable and confirm clean `Reconcile` (`confirmed cash` matches new balance).
  4. **LucidLive transition:** After the 5th payout (or earlier at Lucid risk team's discretion), Lucid transitions the account to LucidLive (`lucid-report.md:166`; `historical-pro-official.txt` §5(e)). **Stop the bot and review live-account rules/fees/margins before trading LucidLive.**
- **Evidence:** `rules/12890092-lucidpro-payouts.txt:19-45,114-119`; `impl_ff3/FastFunded50K.cs:1772,4538-4564`; `firm-rules/lucid-report.md:166`; `firm-rules/pages/lucid/notes/historical-pro-official.txt` §5(e).
- **Why it blocks:** Trading during a payout deduction or restarting without adjusting `<stem>.txt` latches `"unexplained cash difference"` HOLD (or risks breaching the post-payout buffer); unreviewed LucidLive transition changes contract/fee/margin terms.
- **Smallest change or step:** Document this exact procedure in `FastFunded50K/RECOVERY.md` and follow it at every payout.
- **Who does it:** Documentation (now) + owner by hand (at each payout).
- **Timing:** Documentation can be written **now in parallel**; executed at Payout 1+.

---

## 6. Monitoring and Emergency Blockers

### M1. No continuous live monitoring or alerting for `FastEval50K` or `FastFunded50K`
- **Applies to:** Eval + Funded (especially critical for Eval's overnight Strategy 6 slot `17:00–08:30 CT`)
- **What it is:**
  - `ats-watch.service` (`/mnt/data/orderflox-research/box/watch/ats_watch.py:5-27,79-88`) monitors **only** the paper test, forward labels, rollover watch, and `ats-paper-rdp-hidden.service`. It does **not** watch `FastEval50K`, `FastFunded50K`, their heartbeats, HOLDs, exposures, or the Lucid connection.
  - `cal_fe/cal_watch.sh` watches only the single 18:30 DEMO one-micro calibration drill (I5).
  - Consequently, for real sessions — including **overnight Strategy 6 trades (`17:00–08:30 CT`)** — nothing alerts the owner on a stale heartbeat, HOLD, connection loss, `refused, FPX exhausted`, `PASSED`/`FAILED`/`REPLACE`/`STUCK`, or unclosed exposure past slot end (`08:30`, `11:15`, `14:30`, `15:30 CT`).
- **Evidence:** `/mnt/data/orderflox-research/box/watch/ats_watch.py:5-27,79-88`; `bot/cal_fe/cal_eval.py:2-4,27-30`; `impl_v41/FastEval50K.cs:37-45`; `bot/impl_v41/RECOVERY.md:155-199`.
- **Why it blocks:** An unattended overnight connection loss, unclosed position after `FPX exhausted`, or missed `15:30 CT` flat can blow the `$2,000` MLL or breach Lucid's `15:45 CT` cutoff before the owner notices.
- **Smallest change or step:** Build a lightweight, read-only live watcher (running on `quantum` or the strategy host, masking the Lucid account ID) that polls `<stem>.txt.heartbeat`, `<stem>.log` (counts/status/HOLD/FPX/terminal flags only), and Control Center / host health, alerting the owner immediately on: stale heartbeat (`> 30 s`), any HOLD / disconnect / `FPX exhausted`, terminal status (`PASSED`/`FAILED`/`REPLACE`/`STUCK`), or non-flat exposure after slot flat times (`08:31`, `11:16`, `14:31`, `15:31 CT`).
- **Who does it:** Tool change (with delta review R6).
- **Timing:** Can be built and tested offline **now in parallel**; deploy before first unattended live session.

### M2. Non-DEMO manual handoff & release scripts do not exist
- **Applies to:** Eval + Funded
- **What it is:** `bot/rehearsal_fe/manual_on.ps1:5-6` and `manual_release.ps1:8,10-11,16` hardcode `FastEval50K` and `DEMO\d+` filenames. They cannot place or clear a `.manual` / `.manual.gate` handoff on a Lucid account or in `Documents\NinjaTrader 8\FastFunded50K\`.
- **Evidence:** `bot/rehearsal_fe/manual_on.ps1:1-20`; `bot/rehearsal_fe/manual_release.ps1:1-25`; `bot/impl_v41/RECOVERY.md:57-105,240-265`.
- **Why it blocks:** During an emergency, fumbling a hand-typed PowerShell `.manual` / `.manual.gate` lock-and-create command on the host wastes critical seconds and risks violating the `RECOVERY.md` §2 gate protocol (creating `.manual` while an order is mid-dispatch).
- **Smallest change or step:** Either prepare parameterized host-side `manual_on.ps1` / `manual_release.ps1` accepting `-Bot FastEval50K|FastFunded50K` and reading the account stem without printing it, OR keep the exact pre-tested `RECOVERY.md` §2/§6 PowerShell snippets saved locally on the host for the owner to run directly.
- **Who does it:** Tool change (small) or owner host preparation.
- **Timing:** Can be prepared **now in parallel**.

### M3. Independent emergency cancel/close route not established or verified on Lucid
- **Applies to:** Eval + Funded
- **What it is:**
  - `bot/rehearsal_fe/order_cancel_any.py:9-16,93` and `pos_close_close.py:12-19,105` hardcode `DEMO\d+` and `"Simulation"`, and `pos_close_close.py`'s real Close-confirmation dialog format remains unverified (`bot/impl_v41/RECOVERY.md:139`; `bot/impl_v41/R105_twenty-fifth_review.md` §7.10).
  - `RECOVERY.md:5,74` explicitly requires: *"Confirm an independent order-control route before any exposed drill."* Remember that manual HOLD suppresses strategy timed/emergency exits (`cal_eval.py:9-10`, `RECOVERY.md:126`), leaving the operator responsible for cancelling working orders and flattening any open position.
- **Evidence:** `bot/impl_v41/RECOVERY.md:3-5,74,126,139`; `bot/rehearsal_fe/order_cancel_any.py:9-16,93`; `bot/rehearsal_fe/pos_close_close.py:12-19,105`; `bot/impl_v41/R105_twenty-fifth_review.md` §7.10.
- **Why it blocks:** If NinjaTrader freezes, RDP drops, or `FPX exhausted` triggers with 40 micros open (`$80/point`), the owner must be able to cancel orders and flatten the Lucid account within seconds even without NinjaTrader UI.
- **Smallest change or step:** Owner verifies two independent emergency kill paths before Session 1: (1) direct NinjaTrader Control Center Orders/Positions tabs (manual Cancel / Close), AND (2) **Tradovate web/mobile app** logged into the Lucid account as an out-of-band kill switch (confirming the Flatten / Cancel All controls are visible and accessible on the owner's phone/browser — without placing orders until needed).
- **Who does it:** Owner by hand.
- **Timing:** **Must wait** for Lucid purchase & Tradovate login (P3, P4); verify before Stage 2 (first live trade).

---

## 7. Review and Verification Gates Already Decided

Every gate below is already committed by owner decisions in `NOTES/FASTEVAL50K_STATE.md`, `NOTES/BACKLOG_before_real_money.md`, `NOTES/PLAN_1216_today.md`, `reports/R140_fasteval_live38.md`, and `reports/RFF2_fastfunded50k_v2.md`:

### R1. DEMO calibration completion (`B0`–`B7`) and `B8` hand evidence check
- **Applies to:** Eval + Funded
- **What it is:** Tonight's `FastEval50K v41` install (`A0`–`A1`), flat tests (`A2`–`A13` + `diag_conn.py` `CONNECTING AT START: no`), 18:30 CT one-micro calibration (`B0`–`B5`), owner Thursday morning manual switch-off (`B6`), morning checks (`B7`), and `B8` independent review checking commissions and cash **by hand against SQLite** (required because stopped CAL reconciliation has known limits `R132 F5/F6`, `R134 3.6/3.7`).
- **Evidence:** `NOTES/PLAN_1216_today.md:19-29`; `NOTES/BACKLOG_before_real_money.md:14` (item 4); `bot/cal_fe/RUNBOOK_cal_fe.md:63`.
- **Why it blocks:** Establishes whether `Connecting / Connecting` still occurs on `a7-max`, confirms the end-to-end live order/cash/state lifecycle on NT 8.1.9.1, and releases `a7-max` (zero enabled rows) for Thursday's 16:00 break.
- **Smallest change or step:** Run `PLAN_1216_today.md` through `B8` (`ALL CHECKS PASSED`).
- **Who does it:** Scheduled run + owner (`B6`) + review (`B8`).
- **Timing:** In flight tonight (16 Dec) through Thursday morning (17 Dec).

### R2. `R142` review (`FastFunded50K v3` + `install_ff`) and Thursday 16:00 installed Analyzer check
- **Applies to:** Funded
- **What it is:** Single Codex review (`R142`) of `impl_ff3/FastFunded50K.cs` (`v3`) + `impl_toolsff/install_ff/`, followed by Thursday 16:00 CT compilation and historical Analyzer verification on `a7-max` matching the preset-11 reference (`3,173` trades, `45` payouts, `$110,612.00`, `0` differences; fallback `v2` if `R142` rejects `v3`).
- **Evidence:** `NOTES/FASTEVAL50K_STATE.md:112-114,135-136`; `NOTES/PLAN_1216_today.md:36-40`; `bot/impl_toolsff/install_ff/RUNBOOK_ff.md:3,32-33`.
- **Why it blocks:** Confirms `FastFunded50K` compiles cleanly in NinjaTrader 8.1.9.1 alongside `FastEval50K` and reproduces the exact backtest economics in the installed Strategy Analyzer.
- **Smallest change or step:** Complete `R142` today and execute `RUNBOOK_ff.md` in Thursday's 16:00 CT break (after owner switches off tonight's calibration row).
- **Who does it:** Review (`R142`) + install run (Thursday 16:00 CT).
- **Timing:** `R142` runs **now in parallel**; Thursday 16:00 install **must wait** for `R142` and `B6` (calibration row off).

### R3. Finalized `FastEval50K v42` box compile, single full-approval review (`R143`), install, and evaluation regressions
- **Applies to:** Eval (and base for Funded `v4`)
- **What it is:** Apply Section 2 items (`C2`, `C3`, `C5`, and conditional `C4`) onto `impl_v42/FastEval50K.cs`, compile against installed NT 8.1.9.1 assemblies, pass one full review (`R143`) approving `v42` for **real-money ordinary multi-micro evaluation use** (not just one-micro drill), install in a 16:00–16:50 CT break, and pass both evaluation Analyzer regressions (`3,853` trades identical).
- **Evidence:** `NOTES/FASTEVAL50K_STATE.md:24,110-114,126,143` ("full approval before any real money"); `NOTES/BACKLOG_before_real_money.md:5-6,11-12`; `reports/R140_fasteval_live38.md:129-137,156`.
- **Why it blocks:** Hard owner rule: full approval before real money; `v41` is approved only for the one-micro DEMO calibration.
- **Smallest change or step:** Finalize `v42` after `B8`/`diag_conn.py` -> compile on box -> `R143` full-approval pass -> install & regression check.
- **Who does it:** Code round + review (`R143`) + install.
- **Timing:** Section 2 code edits **now in parallel**; final pack/`R143` **waits for** `B8` + `diag_conn.py` evidence (`BACKLOG:5`); install **waits for** `R143` and a 16:00–16:50 CT break.

### R4. `FastFunded50K v4` fork, compile, single full-approval live review, and installed Analyzer check
- **Applies to:** Funded
- **What it is:** Fork `FastFunded50K v4` from the finalized `v42` base (bringing `RFF2 §§4–5` ordinary multi-micro protections + Section 2 additions into `FastFunded50K` while preserving preset 11, `RFF1b`, and `RFF2 §3`), compile against NT 8.1.9.1, pass **one full review** approving live real-money funded use, and pass the installed Analyzer check (`3,173` trades, `45` payouts, `$110,612.00`, `0` differences).
- **Evidence:** `NOTES/FASTEVAL50K_STATE.md:126,143`; `NOTES/BACKLOG_before_real_money.md:5-6,13`; `bot/impl_ff3/CHANGES.md:5,129`; `reports/RFF2_fastfunded50k_v2.md:721-730`.
- **Why it blocks:** `FastFunded50K v3` explicitly withholds live funded use (`impl_ff3/CHANGES.md:129`); real funded trading requires full live review approval on the multi-micro base.
- **Smallest change or step:** Fork `v4` once `v42` is locked -> compile -> one live review -> install & Analyzer parity check.
- **Who does it:** Code round + review + install.
- **Timing:** **Must wait** for `v42` base to lock (can run in parallel with LucidPro evaluation trading if desired — does NOT block starting the evaluation, only blocks starting the funded account!).

### R5. Multi-micro / ordinary DEMO qualification and owner's `"All drills"` decision
- **Applies to:** Eval + Funded
- **What it is:** Two open qualification obligations on `DEMO` after `v42` (and `v4`) install:
  1. **Ordinary multi-micro qualification on DEMO (`BACKLOG` item 2):** Tonight's calibration exercises only a 1-micro `pType == 4` drill on `v41`. `v42` must pass flat tests (`A2`–`A13`) and ordinary multi-micro observation/qualification on `DEMO` (`MaxMicros > 1`, `DrillOnly=False`, verified Simulation fee) so real Strategy 6 / VORB / VBreak2 entries, brackets, partial fills, and exits are verified live on NT 8.1.9.1 (`BACKLOG:12`).
  2. **Owner's `"All drills"` decision (`FASTEVAL50K_STATE.md:24`; `LOG.md:2180`):** Previously covered live failure drills on DEMO (connection cut and NinjaTrader restart during a DEMO trade). It is **`unknown`** whether the owner still requires live box connection-cut and NT-restart drills on `v42` before buying LucidPro, or accepts `v42`'s offline harness (`656` groups / `2,940` checks) + flat + ordinary DEMO run.
- **Evidence:** `NOTES/FASTEVAL50K_STATE.md:24` (`"All drills"`, `"Fix, drill, then buy"`); `NOTES/BACKLOG_before_real_money.md:12`; `bot/impl_v42/CHANGES.md:50,72` ("local test results establish no installed assembly, provider, filesystem or real-money qualification").
- **Why it blocks:** Owner rule `"Fix, drill, then buy"` and `"Purchase: After the drills pass"`.
- **Smallest change or step:** Run `v42` flat tests + ordinary multi-micro DEMO session (and `v4` DEMO flat/ordinary session before funded), and ask the owner once whether live box disconnect/restart drills are still required or waived after `v42` ordinary DEMO passes.
- **Who does it:** Owner decision + DEMO qualification run.
- **Timing:** Question to owner can be asked **after `B8`**; DEMO qualification **must wait** for `v42` install (R3) (and `v4` install R4 for funded).

### R6. Delta review of any new/modified live tools + owner's explicit purchase / go-live decision
- **Applies to:** Eval + Funded
- **What it is:** Any modified installer (`install_fe` for `v42`, `install_ff` for `v4`) or new live monitoring/handoff script (M1, M2, I3) requires a delta-only review under `FASTEVAL50K_STATE.md:145-152`. Finally, purchase and first real start require an explicit owner decision (`FASTEVAL50K_STATE.md:28,186`: `"Purchase: After the drills pass — the owner decides again. Nothing is bought by an agent."`).
- **Evidence:** `NOTES/FASTEVAL50K_STATE.md:28,145-152,186`; `bot/cal_fe/RUNBOOK_cal_fe.md:22`.
- **Why it blocks:** Standing governance rules prohibit unreviewed live tools and any unapproved purchase or real-money activation.
- **Smallest change or step:** Run single delta review on any live tool changes; present final go-live packet (R1, R3, R5, P1, P2, I1 complete) to owner for final purchase/enable authorization.
- **Who does it:** Review (delta) + owner by hand (final approval).
- **Timing:** Tool delta review **in parallel** once tool changes are drafted; owner go-live decision **waits for** R1, R3, R5, P1, P2, I1 (and R4 for funded).

---

## 8. Consolidated Unknowns Register

| # | Unknown | Cited Gap | What Establishes It |
|---:|---|---|---|
| U1 | Actual all-in MNQ round-turn fee on LucidPro Tradovate/CQG (`VerifiedRoundTurn`) | Published `$1.00` RT simulated (`11508978:13`), unverified all-in (`lucid-report.md:219,260`) | First filled trade on LucidPro Tradovate/CQG + manual statement/`CashValue` reconciliation (P5 Stage 2) |
| U2 | Whether Lucid Tradovate/CQG populates `Execution.Commission` or debits `CashValue` cash-only | Simulation posted `0` (`demo_reconcile2.py:13-14`); Tradovate not yet tested (`prop-firm-redo4:315,476`) | First filled trade on LucidPro Tradovate/CQG (P5 Stage 2) |
| U3 | Whether `Connecting / Connecting` fires on `a7-max` tonight or on Lucid Tradovate/CQG at enable | Observed on `v31` 15 Dec (`HANDOVER_1215:92-95`); tonight & Tradovate untested | Tonight's A4/A11 `diag_conn.py` + Lucid Stage 1 flat observation start |
| U4 | Target host / NinjaTrader instance (`a7-max` Multi-Provider Mode vs. dedicated Windows host/VPS) | `a7-max` has Multi-Provider OFF (`demo_trial/STATE.md:5`); no live host decided | Owner decision (I1) + host/Multi-Provider verification |
| U5 | Whether NinjaTrader `8.1.9.1` is accepted by Lucid/Tradovate Prop | `lucid-report.md:260` ("supported NinjaTrader build: Not found") | Owner logging into Tradovate connection in NT `8.1.9.1` (or checking Lucid support) |
| U6 | Tradovate/CQG order/execution ID format, `e.Order != null` on restart, and 17:00 CT history pruning (`IdleHistory`) | Only Simulation tested (`v42:1022-1092`) | Lucid Stage 1–3 observation (restart after trade 1 + overnight rollover) |
| U7 | Current LucidPro $50K checkout price, VAULT promo validity, and exact Dec 2026 checkout/funded agreement text | Storefront 403 on 15 Dec (`prop-firm-plan:600,662`); `lucid_eval_agreement.txt` is 0 bytes | Owner viewing live Lucid checkout and saving checkout + funded agreements (P3) |
| U8 | Exact LucidPro Funded minimum-days payout rule (0 vs. 3 vs. 5 days `$100` vs. 5 days `$200` / 10 days) and intraday vs. EOD breach enforcement | Conflicting Help Center, storefront, and Apr/Nov 2025 PDFs (`lucid-report.md:82,139,256,259`) | Reading checkout/funded agreement and live LucidPro dashboard objectives (P3, P8) |
| U9 | Whether Lucid's written automation consent covers *both* `FastEval50K` (3-slot incl. Strategy 6) and `FastFunded50K` + replacement/multiple accounts | 14 Dec 17:49 reply omitted "all automated strategies I have built myself"; email unconfirmed (`prop-firm-plan:649`) | Follow-up written confirmation (chat + email) from Lucid support (P1) |
| U10 | Whether owner still requires live box disconnect & NT-restart DEMO drills on `v42` ("All drills") before purchase | `FASTEVAL50K_STATE.md:24` ("All drills") vs. `v42` offline harness (`2,940` checks) | Explicit owner decision after `B8` (R5) |

---

## 9. One-Page Summary Table

| ID | Scope | Group | Blocker | Smallest Resolution | Actor | Timing (Now vs. Waits For) | In `v42` Round? |
|---|---|---|---|---|---|---|---|
| **C1** | Eval + Funded | Code | Ordinary multi-micro live protections missing in `v41` & `ff3`; `FastFunded50K v4` not forked | Finalize `v42` (Sec 2), compile/review (`R143`), then fork `FastFunded50K v4` from `v42` | Code round | `v42` **now**; `v4` waits for `v42` lock | **YES (`v42` + `v4` fork)** |
| **C2** | Eval + Funded | Code / Config | `VerifiedRoundTurn=-1` HOLDS after trade 1; `CashOnly` restricted to `pType==4` DEMO drills | Generalize `CashOnly` to ordinary eval/funded trades in `v42`; set verified fee after Lucid trade 1 | Code round + Config | Code **now**; fee value waits for Lucid trade 1 | **YES (must join `v42`)** |
| **C3** | Eval + Funded | Code | No guard preventing attachment to plain-numeric live brokerage account or wrong prop account | Hard-refuse `^[0-9]+$` `Account.Name` in `StartLive()` (+ optional `AllowedAccount`) | Code round | **Now** in parallel | **YES (must join `v42`)** |
| **C4** | Eval + Funded | Code | Startup `Connecting / Connecting` deferral restricted to empty-schedule `DrillOnly=true` | If `diag_conn.py` prints `yes` tonight (or on Lucid), extend deferral to ordinary starts | Code round (cond.) | **Waits for** tonight's A4/A11 `diag_conn.py` | **Conditional on A4/A11** |
| **C5** | Eval + Funded | Code | `impl_v42` `ReconcileCore:5174` immediate `!ValidCash` HOLD makes 60 s wait dead code | Move 60 s `!ValidCash` wait (`5180–5186`) before `IdleCashMatches` (`5174–5179`) | Code round | **Now** in parallel | **YES (must join `v42`)** |
| **C6** | Funded | Code / Proc | Payout deduction causes `unexplained cash difference` HOLD; live cycle/best-day untracked | Keep safe HOLD; document exact stopped `<stem>.txt` post-payout adjustment in `RECOVERY.md` | Procedure / Doc | **Now** in parallel (needed before Payout 1) | No |
| **C7** | Eval + Funded | Code / Rules | `ProfitTarget` default `3000` (need `3025`); no DLL modeled; S6/VBreak2 ignore `shortened`; min-days conflict | Config `3025`; buy DLL OFF; holiday supervision (Dec 24); check dashboard/agreement | Config + Owner | Checklist **now**; agreement at P3 | No |
| **C8** | Funded | Code (minor) | `FastFunded50K` keeps `FastEval50K` Output/help strings & unused eval properties | Clean up 6 strings in `FastFunded50K v4` (with `check_funded.py`) or match in watcher | Code round (`v4`) | **Waits for** Thu `v3` Analyzer check | `v4` fork only |
| **C9** | Eval + Funded | Code / Conn | `Unknown` whether Tradovate/CQG keeps `e.Order != null` or prunes prior-day rows at 17:00 CT | Observe on Lucid Stage 1–3 (restart + 17:00 rollover); adapt only if provider trips `IdleHistory` | Observation | **Waits for** Lucid connection (P4/P5) | No (observe first) |
| **G1** | Eval | Config | Live `FastEval50K` properties not pinned (`ProfitTarget=3025`, `MaxMicros=40`, `DrillOnly=False`, `VerifiedRoundTurn=?`) | Apply Sec 3 table (`G1`); fill `VerifiedRoundTurn`/`CashOnlyEntryPerMicro` after trade 1 | Configuration | Static **now**; fee waits for Lucid trade 1 | No |
| **G2** | Funded | Config | Live `FastFunded50K` properties not pinned (`AccountStartBalance=50000`, `FloorOverride=0`, `MaxMicros=40`, `VerifiedRoundTurn=?`) | Apply Sec 3 table (`G2`); confirm fee parity on funded account | Configuration | **Waits for** eval pass & funded provisioning | No |
| **G3** | Eval + Funded | Config | NT platform & data-series settings (`MNQ 03-27`, `300+` days, `ETH`, Central, `MergeBackAdjusted`, `Recalculate`) | Verify all Sec 3 (`G3`) settings on target live NT host before Stage 1 | Configuration | **Waits for** host (I1) & CME data (P4) | No |
| **I1** | Eval + Funded | Install / Conn | Target host & NT instance undecided (`a7-max` Multi-Provider ON vs. separate Windows host/VPS) | Owner chooses host; test Multi-Provider on `a7-max` or provision dedicated NT host | Owner by hand | **Now** in parallel | No |
| **I2** | Eval + Funded | Install / Conn | Lucid `TDV/NT` (CQG) connection & NT `8.1.9.1` compatibility never tested | Select `TDV/NT`, Tradovate first login, CME agreements, NT connect, flat Stage 1 check | Owner by hand | **Waits for** purchase (P3) & host (I1) | No |
| **I3** | Eval + Funded | Install / Tool | `install_fe` (`line 78`) refuses overwrite of `v41` by `v42`; `install_ff` diagnostic-only; `a7-max`-only | Small delta update to `install_fe`/`install_ff` for `v42`/`v4` pins (or manual compile on separate host) | Tool change / Owner | Draft **now**; pins wait for `v42`/`v4` hashes | No |
| **I4** | Eval + Funded | Install / Tool | All `rehearsal_fe` scripts hardcode `DEMO\d+`, `"Simulation"`, `FastEval50K`, 271 rows, `50565.08`, DEMO-only mask | Operate Lucid rows manually in NT UI + add Lucid account-ID masking to any read-only tool | Owner + Tool change | **Now** in parallel | No |
| **I5** | Eval + Funded | Install / Tool | `cal_fe` is single-trade 1-micro DEMO drill tooling only | Do not reuse for live; build live watcher (M1) | Tool change | **Now** in parallel | No |
| **P1** | Eval + Funded | Procedure | Lucid written consent omits "all self-built strategies" (`FastEval50K` + `FastFunded50K`) & email copy | Owner obtains & saves explicit written chat + email consent covering both bots & accounts | Owner by hand | **Now** in parallel (before P3) | No |
| **P2** | Eval + Funded | Procedure | Anti-hedging exclusivity (no concurrent VORB Flex / opposing MNQ-ES accounts) & eval fee budget | Owner commits to single-account exclusivity and upfront eval fee cap | Owner by hand | **Now** in parallel (before P3) | No |
| **P3** | Eval -> Funded | Procedure | Purchase LucidPro $50K (**DLL OFF**, **TDV/NT**); verify current price/promo & save checkout/funded agreements | Owner purchases by hand after pre-purchase gates; saves checkout & funded agreements | Owner by hand | **Waits for** R1, R3, R5, R6, P1, P2, I1 | No |
| **P4** | Eval + Funded | Procedure | Owner-only Tradovate first login, CME non-pro data agreements, credentials typed into NT only by owner | Owner logs into Tradovate first, signs CME agreements, enters credentials directly in NT | Owner by hand | **Waits for** P3 & I1 | No |
| **P5** | Eval + Funded | Procedure | Staged first start on Lucid (flat observation -> 1st-trade fee discovery -> manual reconcile -> `MaxMicros=40`) | Run Stages 1 -> 2 -> 3 on Eval (and Stage 1 + fee verification on Funded) | Owner + Agent review | **Waits for** P4 & R3 (or R4 for Funded) | No |
| **P6** | Eval + Funded | Procedure | Daily pre/post-slot checks (`15:35 CT`), early-close holidays (Dec 24), rollover, 30-day inactivity | Follow written daily/holiday/rollover/inactivity checklist every session | Owner by hand | Checklist **now**; daily from Session 1 | No |
| **P7** | Eval -> Funded | Procedure | Safe switch-off (verify flat in Control Center/Tradovate), `PASSED`/`REPLACE` handling, funded upgrade KYC | Disable row, confirm flat externally, verify dashboard pass, start `FastFunded50K` on new account | Owner by hand | At eval end / transition | No |
| **P8** | Funded | Procedure | Payout checklist (dashboard checks, disable before request, adjust `<stem>.txt` after deduction) & LucidLive stop | Document in `FastFunded50K/RECOVERY.md`; execute at each payout; stop & review before LucidLive | Doc + Owner by hand | Doc **now**; executed at Payout 1+ | No |
| **M1** | Eval + Funded | Monitoring | No live watcher/alerting (`ats-watch` & `cal_watch` do not watch live bots; Eval trades overnight 17:00–08:30 CT) | Build masked read-only live watcher alerting on stale heartbeat, HOLD, disconnect, FPX, late exposure | Tool change | **Now** in parallel (before unattended live) | No |
| **M2** | Eval + Funded | Emergency | `manual_on.ps1` / `manual_release.ps1` hardcode `DEMO\d+` & `FastEval50K` | Parameterize host-side handoff/release scripts (masked) or stage tested `RECOVERY.md` §2/§6 commands | Tool change / Owner | **Now** in parallel | No |
| **M3** | Eval + Funded | Emergency | Independent cancel/close route not tested on Lucid (`pos_close_close.py` dialog unverified; DEMO-only) | Owner verifies Control Center Cancel/Close + out-of-band Tradovate web/mobile Flatten before trade 1 | Owner by hand | **Waits for** P4 (before Stage 2) | No |
| **R1** | Eval + Funded | Review Gate | Tonight's DEMO calibration (`B0`–`B7`) + `B8` hand reconciliation against SQLite | Complete `PLAN_1216_today.md` through `B8` (`ALL CHECKS PASSED`) | Run + Owner + Review | In flight 16–17 Dec | No |
| **R2** | Funded | Review Gate | `R142` (`FastFunded50K v3` + `install_ff`) + Thursday 16:00 installed Analyzer parity check | Complete `R142` today and `RUNBOOK_ff.md` Thursday 16:00 CT (`3,173` trades, 0 diffs) | Review + Install | `R142` **now**; install Thu 16:00 (after `B6`) | No |
| **R3** | Eval (+ base) | Review Gate | Finalized `FastEval50K v42` NT 8.1.9.1 compile, full-approval live review (`R143`), install, eval regressions | Compile `v42` on box -> `R143` full live approval -> install & `3,853`-trade regressions | Review + Install | **Waits for** Sec 2 edits + `B8` | Yes (`v42`) |
| **R4** | Funded | Review Gate | `FastFunded50K v4` (from `v42`) compile, full-approval live review, installed Analyzer check | Fork `v4` -> compile -> 1 live review -> install & `3,173`-trade parity check | Code + Review + Install | **Waits for** `v42` lock (parallel w/ Eval) | Yes (`v4`) |
| **R5** | Eval + Funded | Review Gate | Ordinary multi-micro DEMO qualification + owner's `"All drills"` decision (disconnect/restart drills) | Run `v42` (and `v4`) DEMO flat + ordinary multi-micro qualification; confirm drill scope with owner | Owner + DEMO run | **Waits for** `v42` install (R3) / `v4` (R4) | No |
| **R6** | Eval + Funded | Review Gate | Delta review of live tool changes (M1/M2/I3) + owner's explicit final purchase/go-live authorization | Delta-review any modified live tools; present final packet to owner for purchase decision | Review + Owner | Tool review **now/parallel**; buy waits for all | No |

DONE
