# Strategy120a_LIC — replica findings (2026-11-23, branch `ats-120a`)

Carries on the handoff's "Next steps" for the Strategy120a_LIC behavioural replica.
Oracle: `runs/doc_Strategy120a_LIC/trades.csv` (a7-max, NT8, NQ 12-26 merged back-adjusted,
60-min bars, 2019-01-01 → 2026-11-13, Standard fills, slippage 2 ticks,
BarsRequiredToTrade 0, CME US Index Futures ETH hours). Local price evidence:
`replica/NQ_1min.csv` (a7-max 1-min dump, 2022-12-11 → 2026-11-13, 1,387,156 bars,
about 23 trading hours, 1,380 one-minute bars, per full session day).

## Update 2026-11-24: solved; the keyed build is reproduced byte for byte

The entry decision this document calls "not recoverable" is not an indicator signal. It is a
time gate with a once-per-calendar-day state, which is what the author's post says ("One Trade
Per Day"; enter at the 9:30 ET open, 8:30 on a Central platform) and what the keyed build's own
parameter panel shows (EntryHour 8, EntryMinute 30, AtrPeriod 14, StopAtrMult 4,
TargetAtrMult 1.5, FallbackStopTicks 640, FallbackTargetTicks 240, MaxBarsInTrade 5, long only,
regime filter off). The independent class [`../Strategy120aIndep.cs`](../Strategy120aIndep.cs)
(documented in [`../Strategy120aIndep.md`](../Strategy120aIndep.md)) produces a `trades.csv`
**SHA-256-identical** to the keyed `Strategy120a_LIC`: 2,443 trades, 2019-01-01 → 2026-11-13,
on a7-max. Evidence and tests: [`entry_statemachine.py`](entry_statemachine.py).

- **The rule.** At each 60-minute bar close: if flat, `ToTime(Time[0]) >= 08:30` and
  `Time[0].Date` differs from the date of the last entry, then enter long, with stop and target
  set from the **signal bar's close**. The plain `>=` also passes on the 18:00–23:00 evening bars.
  So a date with no entry yet enters on the first evening bar: every Sunday, and every day spent
  holding the previous evening's trade. That produces the "globex" first entries (26.5 %). A
  previous-evening trade that exits during the day allows a second entry that session.
- **Entry test, conditional on the keyed build's own position history** (local window,
  1,218 consecutive pairs): this rule predicts **1,218/1,218** next entries exactly, including all
  272 evening entries and all 67 later-in-the-day re-entries. Without the last-bar date use it
  predicts 1,217 (the miss is 2025-01-09, the 08:30 early close). A date used whenever the time
  test passes, even in a position: 1,086. One entry per session: 268. No daily limit: 333.
- **Clock: correction to Step 2.** The run machine was **not** on Eastern time. NinjaTrader on
  a7-max runs on Central, and it stamps a historical market-order fill at the close of the bar
  it fills in, the bar after the signal bar. That is the whole "+1 h" on entries, and it is why
  exits and session closes carry plain Central stamps (16:00; 12:15 on early closes). The
  signal bar is still the file bar closing at (entry stamp − 1 h), so Step 3's bar arithmetic
  stands; Step 1's ATR bar and Step 3's bracket base are corrected below and in those steps.
- **Exits: correction to Step 3.**
  - Stop and target are set from the signal bar's **close**, not the fill. All 659 local
    targets are exact to the tick on that base; on the fill-price base 43 are. Stops: 168/170.
  - The entry fill is the next bar's open + 2 ticks (1,189/1,203; the rest differ from the
    modeled fill by 1–2 ticks, a difference not traced to its cause).
  - Session-close exits are the last close **− 2 ticks** (377/380): the session-close order
    is a market order and takes the slippage.
  - With these, a free-running simulation on the local file reproduces 1,181 of the 1,203
    local trades (98.2 %) on entry and exit time, price and exit type; the same simulation with
    the Step 3 exit layer (fill-price base, no session-close slippage) makes 5.16 % of the shared trades
    fully identical (62 of 1,201). The same rule run inside NinjaTrader reproduces every trade, so the
    residual lies in the local simulation (its bar inputs, fill model or other differences from NinjaTrader), not in the rule; the local comparison does not attribute it further.
- **Counts: correction to the census.** The oracle dump has **no header row**. Every script
  here except `entry_statemachine.py` calls `next(r)` and drops trade #0 (2019-01-01 19:00). The
  run has **2,443** trades = 2,028 session first-entries + **415** re-entries, matching its
  `meta.json`.
- **MaxBarsInTrade = 5 never binds.** 534 of 1,219 local-window trades are held longer than 5
  bars, up to 21; the only exit names in all 2,443 trades are stop, target and session close.
- **Scope.** `Strategy120a_LIC` is the **June** `S120abc.zip` build. The July
  `Strategy120a_Enhanced_LIC` (licensed add-on) has the same parameter panel but 2,028 trades on
  the same settings; it is not covered here.

## Step 1 — the ATR is pinned (the handoff's "1.8×" was a construction bug)

The earlier scripts built the 60-min series from **one 1-min bar per hour** (the `:00`
label only). With true 60-min bars the implied-ATR test (handoff step 1) comes out 1:1:

| check | result (local window, n = 838 implied-ATR trades) |
|---|---|
| implied ATR (target exits: (xp−ep)/1.5; stop exits: (ep−xp)/4.0) vs local **Wilder ATR(14) on true 60-min bars** | median ratio **0.9954**, p10 0.982, p90 1.007; **98.0% within 5%**, 99.3% within 10% |
| same, with ATR on the bar *before* the entry bar | median 1.004 → slightly worse on this measure, which takes the fill price as the base. **Superseded (2026-11-24):** this bar, the signal bar, is the one the bracket uses, with its close as the base; the native class reproduces every trade that way |
| SMA14 / Wilder7 / Wilder28 / H-L-only TR | all worse (median ratio 1.03–1.16, ≤47% within 5%) |
| per year (2023–2026) | 0.993 / 0.995 / 0.996 / 0.997 |

So the build's ATR = **Wilder ATR(14) over 60-min bars, TR = max(H−L, |H−prevClose|,
|L−prevClose|) (cross-session gap included), value on the entry bar** (superseded 2026-11-24: in this step "entry bar" is the bar closing at the entry stamp, which is the fill bar; the bracket uses the bar before it, the signal bar, as the update at the top says). Residual spread
(±1–2%) is entry slippage (2 ticks) + vendor data differences, not a scale difference.

## Step 2 — the exact series the audit used (clocks and conventions)

> **Superseded in part (2026-11-24):** the 1-hour entry offset is NinjaTrader's fill-bar
> stamping on a Central platform, not an Eastern run clock. See the update at the top.

The local series **is** the audit's series, modulo a 1-hour clock shift that the
handoff's comparison missed:

- **All `trades.csv` entry stamps are 1 hour ahead of the local file clock, year-round**
  (the run machine ran on US-Eastern wall time; the file/a7-max data is US-Central.
  Both zones shift on the same DST dates, so the offset is exactly 1h all year —
  verified: the single strongest entry-price match in the lag scan is +60 min:
  319/1218 exact, 613 within 1 pt; every other lag is 10× weaker).
- An entry stamped at run time **E** executes at the close of the 60-min bar
  **(E−1h)→E in file time**; entry price = that bar's close
  (median |ep − close| = 0.75 pt, 76.4% within 1 pt, 98.4% within 5 pt; the residual
  is the 2-tick entry slippage). Decisive test: Black Friday 2023-11-24 entry
  10:00 → ep 18969.00 = exactly the file bar closing 09:00; a same-clock read gives
  18943.25 (off by 26 pt).
- **Exit stamps are on the file (CT) clock**: 379/380 session-close exits equal the
  file close at the stamp (16:00 normal days; **12:15 on Black Friday 2023-11-24**,
  matching the file's 12:15 session end — the run's session template is 17:00→16:00 on
  the file clock, early closes included).
- ATR/indicators and all bar references are therefore: entry bar = the 60-min file bar
  closing at (entry stamp − 1h); every later bar closes on the file clock, and the exit
  bar is the one closing at the exit stamp.

The handoff's "local data does not match the audit's prices (1/1219)" and "ATR off by
1.8×" were both the same two omissions: no ET/CT shift, and 1-bar-per-hour 60-min
construction.

## Step 3 — exit mechanics: pinned, replayed, and validated

Model (long-only; EnableShort=False):
- entry price = entry-bar close (with 2-tick slippage); *(superseded 2026-11-24: the entry fills at the next
  bar's open + 2 ticks, 1,189 of 1,203)*
- stop = entry − 4.0·ATR(entry bar); target = entry + 1.5·ATR(entry bar); *(superseded 2026-11-24: the base is
  the signal bar's close, not the entry price; "entry bar" here is Step 2's, the signal bar)*
- exits evaluated on subsequent 60-min bars, Standard fill resolution (fill at the
  level when the bar's extreme crosses; at the open when it opens beyond);
- if neither is touched, exit at the close of the session's final bar
  ("Exit on session close"); the build re-enters the same session day once a position
  has closed (at most 2 entries per day, verified on the full run).

Replay of all 1,218 local-window oracle trades (`replay120a_v4.py`, per-trade ledger
`replay120a_v4_ledger.csv`):

| check | match |
|---|---|
| exit **type** (target / stop / session-close) | **99.2%** (1,208/1,218) |
| exit on the **same 60-min bar** as the oracle | **97.5%** |
| exit price within 1.25 pt | 81.4% (97.7% within 5 pt) |
| type + bar + price | 80.9% |

By year the type match is 98.5–100%. The ~1.8 pt median exit-price gap is the same
slippage/vendor residue as entries. The 10 type mismatches are single-bar boundary
cases (extreme crosses the level by <2 ticks in the bar after the oracle's, or the
opposite). **The exit side of 120a is a faithful replica.**

## Entry side — structure pinned, decision rule not recoverable

> **Superseded (2026-11-24):** the rule is recovered (a once-per-calendar-day time gate, no
> indicator) and verified byte for byte; see the update at the top. This census also drops
> trade #0: the full run is 2,443 = 2,028 + 415.

Full-run census (run-clock ET session days): **2,442 trades = 2,028 first entries +
414 re-entries; every CME trading day in the window has an entry** (the handoff's
"one entry per session day, only 2022-11-07 excepted" counted *calendar* dates on the
run clock; a globex entry stamped 19:00 on day D-1 and an RTH entry stamped 10:00 on
day D are the same session, so the correct session-day census shows 414 double-entry
days) (258 days in each of
2019–2022, matching the exchange calendar exactly; 257/259/256 for 2023/24/25; 224 for
the partial 2026 window). The first entry of the day lands on exactly one of two bars
(99.8% of days):

| first entry (run clock) | share of days |
|---|---|
| globex bar (17:00–18:00 ET session bar, stamp 19:00) | 27.0% (273/1010) |
| first RTH bar (08:00–09:00 CT = 09:00–10:00 ET, stamp 10:00) | 72.8% (735/1010) |
| other (00:00, 08:00 ET stamps) | 0.2% |

So the build checks its (long-only) signal on every 60-min bar from the session start
and enters on the first bar that qualifies; the signal is true on 100% of days by the
end of the first RTH hour at the latest. The panel's EntryHour/EntryMinute = 8:30
(= 9:30 ET open, the author's Central-time instruction) is the *primary* entry moment,
but the 27% of 19:00-ET entries show the signal is also evaluated on the globex bar.

Candidate decision rules tested against the per-bar entry labels (`diag_entry2.py`,
`diag_daily.py`, `battery_entry2.py`, `entry_final.py`): PFE(14,10) rising, PFE>50,
close>EMA50, MACD>signal, close>prev, ATR rising, daily-close>prev-day-close,
daily PFE rising, globex gap/range conditions, and mode-conditional globex-vs-RTH
splits. **None identifies the rule**: best per-bar F1 ≈ 22% (ATR rising) against a 5.3%
base rate; best globex-vs-RTH split ≈ 67% (globex-bar range > prior session's final-bar
range) against 27%/73% priors. The direction/permission decision of the June 120a is
the one remaining undocumented element, exactly as the task anticipated ("the base
direction decision … unspecified").

## Status and what a faithful independent 120a needs

> **Superseded (2026-11-24):** nothing is missing any more. `../Strategy120aIndep.cs` is a
> trade-for-trade (SHA-256-identical) independent 120a. The 2026-11-23 status follows for the record.

- **Replicable today (key-free):** the entire exit engine + ATR semantics + bar/clock
  conventions + entry placement model, per `replay120a_v4.py` (given any entry list).
  On the local window it reproduces the keyed build's exits to 99.2% type / 97.5% bar /
  97.7% price(±5pt).
- **Still missing:** the entry signal that decides (a) globex vs first-RTH-bar entry
  and (b) the re-entry timing on the 414 two-entry days. Until it is identified, any
  independent 120a is an *approximation* whose trade list depends on that unknown —
  not a trade-for-trade replica (in the replay vocabulary of `replay/RESULTS.md`).
- **Superseded scripts:** `sim120a.py`, `validate120a.py`, `diag_atr.py`,
  `diag_atr2.py` (and the `:00`-only 60-min builder) contain the construction bug
  that produced the "1/1219 price match" and "1.8× ATR" findings; use
  `diag_atr3.py`/`diag_atr4.py`/`replay120a_v4.py` (true 60-min bars + ET/CT shift).

## Files

| file | role |
|---|---|
| `entry_statemachine.py` | **2026-11-24:** the entry rule (tests A–E) and a free-running simulation; reads the oracle without dropping trade #0 |
| `../Strategy120aIndep.cs` / `.md` | **2026-11-24:** the independent strategy; its `trades.csv` is SHA-256-identical to the keyed build's |
| `replay120a_v4.py` | the pinned replay (ATR, exits, census); writes results + per-trade ledger |
| `replay120a_v4_results.txt` / `_ledger.csv` | replay summary / per-trade verification |
| `diag_atr3.py` / `diag_atr4.py` (+ `_results.txt`) | ATR pinning (true 60-min bars; its entry-bar ATR reading is superseded by the signal bar's, 2026-11-24) |
| `diag_clock.py` / `diag_scan.py` / `diag_shift.py` / `diag_entry.py` | clock/lag identification |
| `diag_entry2.py` / `diag_daily.py` / `battery_entry2.py` / `entry_final.py` / `census_final.py` | entry-signal batteries and the session-day census |
| `NQ_1min.csv` | local a7-max 1-min NQ series; git-ignored and regenerable: `unzip -p /mnt/data/ats-strategies-backtests/2026-11-17/data/voldump_1min.zip NQ_20221211.csv > NQ_1min.csv` (74,549,076 bytes) |
