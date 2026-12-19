# FastEval50K v46 Changes (19 Dec 2026)

- **Source:** `FastEval50K.cs` (`SHA-256: 5b1eeadf99b771da44828f0d9e945f31c9588bd2c77bdc9becd233f556282a6c`)
- **Base:** `FastEval50K v45` (`SHA-256: 6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a`)
- **Bundle:** `bot/impl_vpskit/vps_bundle_v46/` (pre-C10 `SHA256SUMS`: `eab50a3e38d1c69bb6c62a549825cc73289cec11fdd3917dbed403f4926edccf`)

## Summary of Changes
1. **Stage-2 Bounded Unverified Entry-Fee Exit Fix (`ObserveUnverifiedEntryDebit`, `UnverifiedEntryCashAllowed`, `ObserveOrdinaryCash`, `OrdinaryCashSafe`):**
   - Fixes the `v45` defect where any Stage-2 (`VerifiedRoundTurn = -1`) entry-side commission cash debit blocked `TrySubmitExit` / `CancelRemainingEntry`.
   - Allows small monotonic downward entry debits (`<= boundQty * max(CostPerMicro, 2.50)`) within a bounded `2000 ms` entry burst window (`UnverifiedEntryBurstMilliseconds`), quarantining pre-fill split debits until `filledQty > 0` and ignoring stale `Account.Get` cache samples lagging behind `eventCash` without poisoning `closeHint`.
   - Preserves repeated observations of the established entry balance for later slot exits while latching `closeHint` immediately on late exit commissions (`> 2000 ms`), credits, upward bounces, returns to `preCash`, or losses exceeding the fee cap.
   - Preserves post-close `HOLD: commission unverified, reconcile calibration trade and cash manually` and leaves verified-fee (`VerifiedRoundTurn >= 0`) and drill (`authorizedOnly`) paths bit-identical to `v45`.
2. **Overnight Strategy 6 Disabled by Default (`EnableNight = false`):**
   - Adds `[NinjaScriptProperty] public bool EnableNight { get; set; }` (default `false`), gating Strategy 6 entry submission in `OnStrategy6Bar()` while keeping secondary 59-min bar collection, `Validate()`, `LogSettings()`, VORB 120-session history, and VBreak2 untouched.
   - Eliminates overnight exposure and Q4 2026 Strategy 6 drag (`-$1,419` in 2026 / `-$1,150` in Oct–Dec 2026 on 1 micro), cutting historical eval cost/pass by 13–16%.
3. **`AbandonBelowRoom = 300` Default (was `1000`):**
   - Stops discarding viable evaluations with `$300–$999` remaining room while preventing immortal zombie stalls on high-volatility 400–600pt MNQ regimes where `< $250` room cannot afford 1 micro (`46.4%` full-sample / `47.0%` 2024–2026 pass rate in C# replay vs `40.5%` on `v45`). Aligned with `live_watch/live_eval.py` for `v46`.
4. **`SafetyFlat = 1325` (`15:05 CT`, was `1350` / `15:30 CT`):**
   - 40-minute safety buffer before Lucid's `15:45 CT` cutoff and natively compatible with `15:10 CT` prop firms.
5. **`VBreak2Bar` Shortened-Session Guard:**
   - Adds `(shortened && date == vDate)` suppression in `VBreak2Bar()`, matching `VorbBar()`.

## Verification
- Roslyn C# 7.3 `-warnaserror+` standalone compile: PASS (0 errors, 0 warnings).
- Scoped `multicodex` Astra 6.3 Ultra adversarial review: all 4 Blocking findings fixed and verified.
- Offline C# suites on final `v46`: `V46[v46]` 17/17 groups (112 checks), `V46[v46-clock]` 18/18 groups (119 checks, incl. 2000ms exit-commission veto, pre-fill split debit quarantine, stale cache recovery), `R161` 50/50 (673 checks), `R162` 13/13 (128 checks), `Round43` (520 cases), `Boundary42`, `Multi42`, `Startup44` C4 (80/80, 854 checks).
