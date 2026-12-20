You are performing ONE scoped, independent, read-only adversarial code review of two newly created firm-specific NinjaTrader 8 strategies in `/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/`:
1. `impl_mffu_eval_v1/FastEval50K_MFFU.cs` (derived from `impl_v46/FastEval50K.cs`)
2. `impl_mffu_funded_v1/FastFunded50K_MFFU.cs` (derived from `impl_ff7/FastFunded50K.cs`)

## Review Scope & Calibration Rules
- Focus STRICTLY on the delta vs `impl_v46/FastEval50K.cs` and `impl_ff7/FastFunded50K.cs` (run `diff -u` on each pair to see every changed line!).
- Classify findings strictly into **Blocking** (concrete, realistic failure on real live/NinjaTrader paths, rule violation on MFFU Rapid EOD $50K, namespace/symbol/state-folder collision with `FastEval50K`/`FastFunded50K`, order/exit/bracket/restart/news-blackout bug, or format-9 record incompatibility) vs **Non-Blocking / Informational**.
- Do NOT re-open inherited `v46`/`v7` unchanged design choices unless a new MFFU change broke an invariant!

## Specific Risk Areas to Audit Thoroughly
1. **Zero-Collision & Anti-Mixup Isolation:**
   - Do `FastEval50K_MFFU` (`FastEvalMffu`) and `FastFunded50K_MFFU` (`FastFundedMffu`) have zero class/type/namespace/state-folder/log-banner collisions with `FastEval50K` (`FastEval`) and `FastFunded50K` (`FastFunded`) when compiled into NinjaTrader's single shared `NinjaTrader.Custom.dll`?
   - Does `FastEval50K_MFFU` hard-refuse `Funded=true` and `MaxMicros > 30`? Does `FastFunded50K_MFFU` hard-refuse `MaxMicros > 30`, `EnforceTier1NewsBlackout=false`, `NewsBlackoutPadMinutes < 3`, malformed `ExtraNewsBlackouts`, and expired `NewsScheduleValidThrough`?
2. **MFFU Rapid EOD Eval 30% Consistency Logic (`FastEval50K_MFFU.cs`):**
   - Check `TryEnter` sizing (`EvalRiskFrac=0.25`, `DailyTargetCap=875`, `DailyEntryStop=650`, `MaxEntriesPerSlot=1`, anti-crumb-chase `< 150`, `maxNCap`), `dayPnl` tracking across live trades & restarts, `daySlotEntriesOpen`/`daySlotEntriesMid` reconstruction on mid-day restart, and `ProfitTarget=3035` vs `FirmPassProfit=3000`.
   - Any edge case where `DailyTargetCap` sets an invalid `tg <= 0` or negative target, or fails to count a partial fill / cancelled order / restart properly?
3. **MFFU Rapid EOD Funded Tier-1 News Blackout & 0% Consistency (`FastFunded50K_MFFU.cs`):**
   - Audit EVERY built-in 2026–2027 FOMC Statement, FOMC Minutes, CPI, and NFP date/time (`13:00 CT` / `07:30 CT`) and DST/timezone handling (`ChicagoNow()` vs `ToChicago(Time[0])`)!
   - Audit pre-news early flatten (`liveExitDeadline` clamping on both fresh entry AND restart/recovery!), working-order cancellation (pending entry / stop / target brackets) before `[event - pad]`, entry blocking inside `[event - pad - 1min, event + pad]`, and fail-closed calendar expiry both at startup and across 17:00 CT rollover!
   - Check Preset 21 (`fDayCap = 0`, `fRiskFrac = 0.075`, `fRiskFrac2 = 0.10`, `fReserve = 1500`, `fMin1 = true` with 20%-room-risk cap) and format-9 state record (`FundedVersion=21`) compatibility!
4. **Verify Frozen Files Untouched:** Confirm `impl_v46/FastEval50K.cs` and `impl_ff7/FastFunded50K.cs` have exact original hashes (`5b1eeadf...` and `86acbce5...`).

Return a crisp verdict (`VERDICT: GO` or `VERDICT: BLOCKED`), an explicit numbered list of any verified realistic **Blocking** findings with exact file:line citations and concrete fix specs, and any brief Non-Blocking notes.
