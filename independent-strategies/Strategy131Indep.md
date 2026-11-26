# Strategy131Indep

> **Status (2026-11-26): exact clone at the recorded settings, verified in NinjaTrader 8.1.9.1.** The four recorded runs match byte for byte on Minute 5 (2019–2026 and 2025–2026) and Order Flow Volumetric (2025–2026 and August–November 2026). Sixteen additional keyed probes also match, including five zero-trade runs with no CSV on either side. The six probes with `RequireOppositeDelta = false` contain all 32,535 keyed trades, equal in every field but the trade number, and 506 extra trades. Parity covers the recorded settings and the matching probes listed below. Other values, disabling `RequireOppositeDelta`, and real-time order handling are outside that claim. [Native comparison ledger](../../ats-strategies-backtests/2026-11-24-replication/_provenance/round4/native_r4v131.json)

The independent class reproduces the historical trades of ATS Strategy 131 Enhanced at the recorded settings. The July release lists an overnight NQ deployment on five-minute Order Flow Volumetric bars. The class uses NinjaTrader's EMA, MACD and ADX and applies the same entry rule to both verified bar types. [July release and deployment table](../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L56) · [Round 4 class](Strategy131Indep.cs)

## Analyzer setup

Copy `Strategy131Indep.cs` into `Documents\NinjaTrader 8\bin\Custom\Strategies\` and compile in the NinjaScript Editor. In Strategy Analyzer, select Backtest, NQ 12-26, Last, trading hours `<Use instrument settings>`, a US Central platform clock, strategy order quantity and commissions off. Leave Tick Replay off and `IsStableSession` on, as in every recorded run. The exports label the contract `NQ DEC26`. Select Minute 5 for the Minute runs. For the Volumetric runs, select Order Flow Volumetric with a Minute 5 base, BidAsk delta and one tick per level. Order Flow Volumetric requires NinjaTrader's Order Flow+. The dates and setting changes are in the native table. [Round 4 class](Strategy131Indep.cs) · [Run inventory](../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/RESULT.json)

The class sets `OnBarClose`, 40 bars required to trade, 256-bar maximum lookback, Standard fill resolution, fill limit on touch off, zero slippage, one entry per direction, `AllEntries`, GTC, `PerEntryExecution` stop handling and exit on session close enabled with a 30-second setting. [Strategy defaults](Strategy131Indep.cs#L40)

### Parameter panel

| Setting | Default |
|---|---|
| `EnableTimeFilter`, `FlattenAtWindowEnd` | `true`, `true` |
| `StartTime`, `EndTime` | `213000`, `13000` (21:30–01:30 Central) |
| `Quantity`, `Direction` | `1`, `Both` (`Long` and `Short` are the other choices) |
| `InitialStopTicks`, `TrailTriggerTicks`, `TrailDistanceTicks` | `200`, `200`, `200` |
| `ForcePeriod` | `14` |
| `MacdFast`, `MacdSlow`, `MacdSignal` | `12`, `26`, `9` |
| `AdxPeriod`, `AdxThreshold` | `14`, `30` |
| `RequireOppositeDelta` | `true` |

[Class panel defaults](Strategy131Indep.cs#L63) · [Research panel transcription](replica/Strategy131/analysis/finalize.py#L27)

## The rule

At each bar close, update `Force = EMA(Volume × (Close − previous Close), ForcePeriod)`. The first raw Force value is zero. At the submission close `[0]`, use the preceding bar `[1]` for the setup, with slopes and close change measured from `[2]` to `[1]`. Start evaluating orders at `CurrentBar >= max(BarsRequiredToTrade, 2)`. [Entry code](Strategy131Indep.cs#L92)

- When flat and inside the window, require `ADX[1] >= AdxThreshold` and an allowed direction. For a long, Force and the MACD line must both be positive and rising, and `Close[1] > Close[2]`. For a short, both must be negative and falling, and `Close[1] < Close[2]`. The ADX floor is the same for both sides. [Entry code](Strategy131Indep.cs#L122)
- With `RequireOppositeDelta` on, subtract the older close from the newer close of the two most recent **earlier** bars whose timestamps are inside the window. Require a strictly negative result for a long and a strictly positive result for a short. Save that change before the current close updates the history, then use the saved change in the entry test. Each in-window close updates the history, including during warm-up and while holding a position. The history persists across sessions and outside the window. This test uses closing prices on both bar types. [Round 4 filtered-close finding](replica/Strategy131/FINDINGS_R4.md#the-delta-is-a-change-between-time-filtered-closes)
- The window includes its start and excludes its end, and it wraps through midnight when the start is later than the end. Disabling the time filter or setting equal endpoints admits every bar. An eligible signal submits `FMA_Long` or `FMA_Short` as a market order, with a managed stop the specified number of ticks from the fill. Standard historical processing fills the entry at the next open and stamps it with that bar's close time. [Entry and clock code](Strategy131Indep.cs#L125) · [Historical timing](replica/Strategy131/FINDINGS_R4.md#entry-reversal-and-risk-with-the-delta-switch-disabled)
- While holding, submit `FMA_RevExitLong` when either lagged slope is negative, or `FMA_RevExitShort` when either is positive. With flattening enabled, the first outside close immediately after an inside close submits `FMA_WinClose`. Window flattening takes priority over a reversal on the same close. Both market exits fill at the next open in the historical runs. NinjaTrader manages the session-close exit. [Position management code](Strategy131Indep.cs#L153) · [Exit evidence](replica/Strategy131/FINDINGS_R4.md#entry-reversal-and-risk-with-the-delta-switch-disabled)
- On held closes that reach stop management, track the highest high since a long fill or the lowest low since a short fill, initialized to the fill price. A close at least `TrailTriggerTicks` in favor of the fill arms the trail for the rest of the trade. Set the stop `TrailDistanceTicks` behind the best favorable extreme, rounded to tick size, when that tightens the existing stop. [Stop code](Strategy131Indep.cs#L170) · [Risk readings](replica/Strategy131/analysis_r4/READINGS.md)

## Sources

| Element | Evidence |
|---|---|
| NQ overnight deployment | The July table lists the five-minute Volumetric deployment and the post describes its four-hour window. [July release](../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L56) |
| Window, indicator periods and risk magnitudes | The panel supplied the defaults. [Panel transcription](replica/Strategy131/analysis/finalize.py#L27) |
| Lagged setup, filtered close change, reversal and stop behaviour | Round 4 compared fixed readings on native bar dumps and keyed trades. [Findings](replica/Strategy131/FINDINGS_R4.md) · [Reading definitions](replica/Strategy131/analysis_r4/READINGS.md) |
| Historical export parity | The native ledger records hashes, counts and shared trades. [Native results](../../ats-strategies-backtests/2026-11-24-replication/_provenance/round4/native_r4v131.json) |

## Behaviour notes

- With prior in-window history, the first close inside a window tests the change between the last two accepted closes of the preceding window. The second tests the change across the gap between windows. Once the two immediately preceding bars are inside the window, their change is required to agree with the setup direction, which rules out the opposite-delta test. The default five-minute window can therefore submit at 21:30 or 21:35 on a contiguous feed. The class evaluates every inside close. [Filtered-close findings](replica/Strategy131/FINDINGS_R4.md#the-delta-is-a-change-between-time-filtered-closes)
- The 17:05–17:00 probe and the filter-off probes with the delta test enabled admit every bar on the compared feeds and produce zero trades. A moved end time also changes the closes carried into the next window, so it can change entries before either cutoff. [Probe findings](replica/Strategy131/FINDINGS_R4.md#the-delta-is-a-change-between-time-filtered-closes)
- Turning the delta test off allows a qualifying setup anywhere inside the time gate. The remaining surplus entries in the six native probes leave the keyed build's extra entry suppression unresolved. [Round 4 findings](replica/Strategy131/FINDINGS_R4.md#entry-reversal-and-risk-with-the-delta-switch-disabled) · [Native results](../../ats-strategies-backtests/2026-11-24-replication/_provenance/round4/native_r4v131.json)

## Test cases

| Test | Setup | Expected outcome |
|---|---|---|
| Saved delta and carry | Minute 5, 2023-02-28. The prior 01:20 and 01:25 closes were both 15,521.00, and the 21:30 close was 15,520.75. | The 21:30 test sees zero. The 21:35 test sees −0.25 and sends the long, filled at 15,511.75 and stamped 21:40. [Round 4 example](replica/Strategy131/FINDINGS_R4.md#the-delta-is-a-change-between-time-filtered-closes) · [Keyed export](../../ats-strategies-backtests/2026-11-24-replication/_data/oracles_vol/ofctl_K131_M5_1926/trades.csv) |
| ADX and direction | A flat strategy sees ADX exactly at the floor with an otherwise qualifying short. | `Both` and `Short` allow a short of `Quantity` contracts. `Long` blocks it. [Entry code](Strategy131Indep.cs#L122) |
| MACD-only reversal | A long reaches a close with lagged Force slope zero and lagged MACD slope negative. | Submit `FMA_RevExitLong` unless window flattening takes priority. Two zero slopes leave the reversal condition false. [Exit code](Strategy131Indep.cs#L153) |
| Window exit | A position survives midnight to the 01:30 close after a 01:25 inside bar, with flattening enabled. | Submit `FMA_WinClose` at 01:30, even if a reversal is due, and fill at the open of the bar stamped 01:35. [Window-exit evidence](replica/Strategy131/FINDINGS_R4.md#entry-reversal-and-risk-with-the-delta-switch-disabled) |
| Initial stop and trail | Example long fill at 20,000.00 in NQ. While held, the best high is 20,060.00 and the first close at the trigger is 20,050.00. | The initial stop is 19,950.00. The trigger close arms the trail and moves the stop to 20,010.00. A subsequent proposed stop must be higher to move it again. [Stop code](Strategy131Indep.cs#L170) |

## Replication history

1. **Round 1.** The first pass reconstructed the lagged setup and a Force reversal on Minute data. Forced-entry replay matched all 40 covered keyed exits. The free-running class took extra entries. [FINDINGS.md](replica/Strategy131/FINDINGS.md)
2. **Round 2.** Native Minute tests produced 144 versus 76 trades and 28 versus 14. The full native-bar study traced the six displaced fills and scored 194 further fixed entry readings without resolving the excess. [FINDINGS_R2.md](replica/Strategy131/FINDINGS_R2.md)
3. **Round 3.** Order Flow+ enabled two Volumetric comparisons. The revision tested running delta at the submission bar on minute-based Volumetric bars and retained the Minute bypass. None of the four native exports matched byte for byte. [FINDINGS_R3.md](replica/Strategy131/FINDINGS_R3.md)
4. **Round 4.** Probes of the keyed build identified the time-filtered price change, the MACD reversal branch and the stop and window-exit rules. The native comparisons below supersede the offline handoff's pending verification. Two failed direction attempts with stale exports were replaced by successful `Long` and `Short` probes. [FINDINGS_R4.md](replica/Strategy131/FINDINGS_R4.md) · [Round 4 replay handoff](../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/RESULT.json)

## Native verification (NinjaTrader 8.1.9.1, 2026-11-26)

Each run used the corresponding keyed export's bar series, date window and parameters. Twenty of 26 runs match in the ledger. Fifteen have byte-identical `trades.csv` files, and the five zero-trade matches have no CSV or hash. Each of the other six contains every keyed trade, equal in every field but the trade number, plus the surplus shown: 506 trades in all natively, where the round-4 local replay counted 618. Volumetric bars are built from NinjaTrader's tick history, which on this machine starts at about 15:00 CT on 2025-11-21, so the Volumetric runs requested from 11/01/2025 begin there; the Window column gives the requested Analyzer dates. Setting changes are relative to the panel above. [Native comparison ledger](../../ats-strategies-backtests/2026-11-24-replication/_provenance/round4/native_r4v131.json)

| Run | Keyed export | Bars | Window | Settings changed | Trades (class / keyed) | Result |
|---|---|---|---|---|---:|---|
| `r4v_ofctl_K131_M5_1926` | `ofctl_K131_M5_1926` | Minute 5 | 01/01/2019–11/13/2026 | Recorded defaults | 76 / 76 | `ef6fd3bfdeb7…` identical |
| `r4v_ofctl_K131_M5_2526` | `ofctl_K131_M5_2526` | Minute 5 | 11/01/2025–11/13/2026 | Recorded defaults | 14 / 14 | `06caf26c5902…` identical |
| `r4v_vol_K131_2526` | `vol_K131_2526` | Volumetric (Minute 5 base) | 11/01/2025–11/13/2026 | Recorded defaults | 12 / 12 | `7d7062eb6bec…` identical |
| `r4v_vol_K131_2608` | `vol_K131_2608` | Volumetric (Minute 5 base) | 08/13/2026–11/13/2026 | Recorded defaults | 3 / 3 | `b23e92489842…` identical |
| `r4v_pr819_131_M5_1926_adx0` | `pr819_131_M5_1926_adx0` | Minute 5 | 01/01/2019–11/13/2026 | `AdxThreshold = 0` | 373 / 373 | `972fe34f45c8…` identical |
| `r4v_pr819_131_M5_1926_base` | `pr819_131_M5_1926_base` | Minute 5 | 01/01/2019–11/13/2026 | Default control | 76 / 76 | `ef6fd3bfdeb7…` identical |
| `r4v_pr819_131_M5_1926_nodelta` | `pr819_131_M5_1926_nodelta` | Minute 5 | 01/01/2019–11/13/2026 | `RequireOppositeDelta = false` | 3,582 / 3,573 | All keyed trades + 9 extra |
| `r4v_pr819_131_M5_1926_noflat` | `pr819_131_M5_1926_noflat` | Minute 5 | 01/01/2019–11/13/2026 | `FlattenAtWindowEnd = false` | 76 / 76 | `ef6fd3bfdeb7…` identical |
| `r4v_pr819_131_M5_1926_notime` | `pr819_131_M5_1926_notime` | Minute 5 | 01/01/2019–11/13/2026 | `EnableTimeFilter = false` | 0 / 0 | Zero trades, no CSV |
| `r4v_pr819_131_M5_1926_notime_nodelta` | `pr819_131_M5_1926_notime_nodelta` | Minute 5 | 01/01/2019–11/13/2026 | `EnableTimeFilter = false`, `RequireOppositeDelta = false` | 22,457 / 22,207 | All keyed trades + 250 extra |
| `r4v_pr819_131_M5_1926_start2135` | `pr819_131_M5_1926_start2135` | Minute 5 | 01/01/2019–11/13/2026 | `StartTime = 213500` | 65 / 65 | `1e49055f84b7…` identical |
| `r4v_pr819_131_M5_2526_base` | `pr819_131_M5_2526_base` | Minute 5 | 11/01/2025–11/13/2026 | Default control | 14 / 14 | `06caf26c5902…` identical |
| `r4v_pr819_131_M5_2526_nodelta` | `pr819_131_M5_2526_nodelta` | Minute 5 | 11/01/2025–11/13/2026 | `RequireOppositeDelta = false` | 554 / 552 | All keyed trades + 2 extra |
| `r4v_pr819_131_M5_2526_notime` | `pr819_131_M5_2526_notime` | Minute 5 | 11/01/2025–11/13/2026 | `EnableTimeFilter = false` | 0 / 0 | Zero trades, no CSV |
| `r4v_pr819_131_M5_2526_notime_nodelta` | `pr819_131_M5_2526_notime_nodelta` | Minute 5 | 11/01/2025–11/13/2026 | `EnableTimeFilter = false`, `RequireOppositeDelta = false` | 3,075 / 2,946 | All keyed trades + 129 extra |
| `r4v_pr819_131_OFV5_2526_base` | `pr819_131_OFV5_2526_base` | Volumetric (Minute 5 base) | 11/01/2025–11/13/2026 | Default control | 12 / 12 | `7d7062eb6bec…` identical |
| `r4v_pr819_131_OFV5_2526_nodelta` | `pr819_131_OFV5_2526_nodelta` | Volumetric (Minute 5 base) | 11/01/2025–11/13/2026 | `RequireOppositeDelta = false` | 515 / 513 | All keyed trades + 2 extra |
| `r4v_pr819_131_OFV5_2526_notime` | `pr819_131_OFV5_2526_notime` | Volumetric (Minute 5 base) | 11/01/2025–11/13/2026 | `EnableTimeFilter = false` | 0 / 0 | Zero trades, no CSV |
| `r4v_pr819_131_OFV5_2526_notime_nodelta` | `pr819_131_OFV5_2526_notime_nodelta` | Volumetric (Minute 5 base) | 11/01/2025–11/13/2026 | `EnableTimeFilter = false`, `RequireOppositeDelta = false` | 2,858 / 2,744 | All keyed trades + 114 extra |
| `r4v_pr819f_131_M5_1926_end2200` | `pr819f_131_M5_1926_end2200` | Minute 5 | 01/01/2019–11/13/2026 | `EndTime = 220000` | 64 / 64 | `4ac42bab83ab…` identical |
| `r4v_pr819f_131_M5_1926_long` | `pr819f_131_M5_1926_long` | Minute 5 | 01/01/2019–11/13/2026 | `Direction = Long` | 36 / 36 | `0458b7217b35…` identical |
| `r4v_pr819f_131_M5_1926_short` | `pr819f_131_M5_1926_short` | Minute 5 | 01/01/2019–11/13/2026 | `Direction = Short` | 40 / 40 | `3be31b3df072…` identical |
| `r4v_pr819f_131_M5_1926_start2125` | `pr819f_131_M5_1926_start2125` | Minute 5 | 01/01/2019–11/13/2026 | `StartTime = 212500` | 57 / 57 | `752b7a4aea41…` identical |
| `r4v_pr819f_131_M5_1926_start2200` | `pr819f_131_M5_1926_start2200` | Minute 5 | 01/01/2019–11/13/2026 | `StartTime = 220000` | 60 / 60 | `bed26ea4d638…` identical |
| `r4v_pr819f_131_M5_1926_wide` | `pr819f_131_M5_1926_wide` | Minute 5 | 01/01/2019–11/13/2026 | `StartTime = 170500`, `EndTime = 170000` | 0 / 0 | Zero trades, no CSV |
| `r4v_pr819f_131_OFV5_2526_wide` | `pr819f_131_OFV5_2526_wide` | Volumetric (Minute 5 base) | 11/01/2025–11/13/2026 | `StartTime = 170500`, `EndTime = 170000` | 0 / 0 | Zero trades, no CSV |
