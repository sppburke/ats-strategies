# Execution-cost model repairs

Deploy `capacity.py`, `finals.py`, `capsum.py` and `book.py` together from `lib_fixed`. The latter three carry unknown exit costs through to published results. Existing calls keep their signatures. The directory contains all 24 Python files from the source library. The other 20 are byte-identical. The model reads the original parameters. Minute matrices and lagged profiles have the same contents and retain their v2 cache names. Calendar classifications and settlement marks are derived in memory. Verified with `python3 -B evidence/verify.py`. [Verification output](evidence/verification.log)

Of the five repairs, target ordering and residual liquidation move numeric results past the requested thresholds. The calendar repair also changes whether a published result is knowable. Family headroom and daily-impact coverage reproduce on synthetic data and have no standalone effect on the requested metrics of these four runs. Combined, 17 numeric differences are material and 38 formerly finite cells become NaN. The originals, fixes in isolation, combined values and differences come from `python3 -B compare.py`. [Comparison](COMPARISON.md) · [Full-precision data](evidence/deltas.csv)

## The five defects

| Fix | Original behaviour and repair | Regression coverage |
|---|---|---|
| 1. Calendar and clock exits | The final observed open determined the morning's cash and fast flags. Cash now follows the US equity calendar in Chicago time, including holidays, shortened sessions and the January 2025 mourning closure. A clock exit requires the minute ending at the recorded deadline. A missing bar leaves the exit unmatched at that deadline. The legacy feature key `next_open` returns NaN at the earlier fill. Subsequent opens enter pricing when liquidation actually reaches them. | `CalendarRegressionTests`, `test_cash_and_fast_windows_from_calendar` |
| 2. Family participation | With zero micro volume credit the mini skipped the micro's fast flag. The model now checks both books, including when the micro contributes zero volume. Forecast and realized headroom are available for both immediate and worked allowances. The realized cap uses the smaller of forecast and realized volume **in each book** before conversion and pooling. A passive fill consumes the lesser of queue capture and realized worked headroom. | `FamilyHeadroomTests` checks both cap types and opposing volume changes in the two books. |
| 3. Impact coverage | A finite zero daily denominator could admit an undefined parent floor. Coverage now requires a finite positive daily family volume and a finite computed J1. A valid zero minute forecast has zero headroom. A positive-size unpriceable impact is NaN, including in the anchored model. Zero lots incur zero impact. | `test_undefined_daily_impact_and_zero_minute_volume` includes zero and negative denominators, zero volatility and zero minute volume. |
| 4. Later exclusions and target ordering | An unsupported booked exit used to remove an earlier entry. Only a located entry lacking its own forecast is excluded at admission. An entered position remains in trade counts, gross and entry costs when a required exit or fallback lacks coverage. Its unknown debit propagates to net results. A canceled passive entry owes no exit. On coincident entry and target minutes, OHLCV proves no post-entry quantity, so every scenario assigns zero passive lots. | `OrderingTests` covers markets, stops, targets, missing companion-book forecasts and zero executed entry quantity. The adapted curve and finalist tests check the published counts. |
| 5. Residual liquidation and daily settlement | The original charged the entire balance at one subsequent open, even above headroom, and could backdate the debit. A target remainder now visits successive observed opens, executes integer children within available headroom, and pays each open's signed drift, spread, size-dependent impact and fee. Daily net is trading cash flow plus the change in marked signed inventory. Each side's cost lands on its execution session. Post-window liquidation affects lifetime trade cost. The reporting window ends with its own inventory mark. | `ResidualSettlementTests` covers several opens and dates, carried market entries, missing realized volume, a missing session, parent impact, and a truncated report. The independent ledger check exercises both directions and querying a smaller size after exhausting the tape. |

### Evidence before and after

The original suite passed first. Each defect above then failed a focused synthetic check against the original module. The same focused suite passed against the integrated library. The original-failure command intentionally returns a failing test status. Commands below run in this directory.

```sh
export TMPDIR="$PWD/.cache/tmp" CAPACITY_CACHE_DIR="$PWD/.cache" PYTHONDONTWRITEBYTECODE=1
PYTHONPATH=../lib python3 -B -c 'import os,unittest,test_capacity as t; t.capacity.CACHE_DIR=os.environ["CAPACITY_CACHE_DIR"]; unittest.main(module=t,verbosity=2)'
python3 -B evidence/check_reproductions.py original
python3 -B evidence/check_reproductions.py fixed
python3 -B test_capacity_fixed.py
```

The supplied suite passed 26/26. The integrated suite passed 46/46. The focused original run has 19 failed assertions across 12 test methods, including scenario subtests. [Original suite](evidence/original-tests.log) · [Original failures](evidence/original-reproductions.log) · [Fixed probes](evidence/fixed-reproductions.log) · [Complete integrated test output](evidence/tests.log)

- **Calendar.** On November 9, 2026, removing the NQ 15:59 bar moved the original 08:30 spread from 2.5 to 6 ticks and the worked cap from 140 to 160 contracts. The repaired values stayed at 2.5 and 140. The calendar also agreed with the pre-existing worked schedule on all 2,043 recorded dates across the four books, January 2, 2019 through November 25, 2026. Commands were `PYTHONPATH=../lib python3 -B evidence/check_outage.py`, `PYTHONPATH=lib_fixed python3 -B evidence/check_outage.py`, and `PYTHONPATH=lib_fixed python3 -B evidence/check_schedule.py` with the environment above. [Original outage](evidence/outage-original.log) · [Fixed outage](evidence/outage-fixed.log) · [Schedule check](evidence/schedule.log)
- **Headroom and coverage.** In the conservative fast-micro fixture, original immediate/worked allowances of 7/30 become 3/15 mini contracts. In the two passive MNQ fixtures, original allowances of 200 and 330 become 180 and 306. In the daily-coverage fixture the original erroneously accepted three zero/negative-denominator cases. These results come from the focused tests above. [Original failures](evidence/original-reproductions.log)
- **Ordering.** Four par1 targets and six vend1h targets coincide with entry. Each previously received a one-lot fill in sel, stress_base and base. The fixed passive quantity is zero. The stress_cons passive quantity was already zero. No run had a missing booked exit *forecast* after a supported entry. The five missing Strategy115 deadline *bars* are separately counted as unmatched. Command: `python3 -B evidence/diagnose_runs.py`. [Original diagnostics](evidence/original_diagnostics.csv) · [Fixed diagnostics](evidence/fixed_diagnostics.csv)
- **Liquidation.** In a three-lot fixture with one lot of headroom per open, the original exit debit was 11.577703 ticks per requested lot. Three actual slices give 24.833333. In a separate long/short fixture the four-day per-lot tick series was 3.40807612, 3.625, −2.25, −4.125 in either direction. Truncating after day two preserved its first two values and the 5.75-tick lifetime exit debit. Commands were the focused tests above and `PYTHONPATH=lib_fixed python3 -B evidence/settlement_audit.py`. [Original failures](evidence/original-reproductions.log) · [Independent calculations](evidence/settlement.log)

## Accounting and data decisions

- Each booked immediate order is an independent parent. Concurrent trades, other strategies, and same-side orders in the other book do not share a simulated queue or aggregate market impact here. The worked replay owns joint pricing. Children liquidating **one** missed target share that decision's same-direction parent quantity within a trade date. The daily floor resets at the next trade date. Anchored scenarios subtract the standalone one-lot impact baseline.
- Strict market entries and ordinary market/stop exits retain the forecast breach test and the published extrapolated diagnostic price. Their size is known at the decision. Passive fills and forced target clips use realized own-minute throttles as execution outcomes. A requested target remainder that exceeds the first available open's headroom flags an exit breach even if it flattens later. A supported zero-headroom minute can be skipped. Missing required history or realized headroom makes the affected size unsupported. Exhausting the tape leaves the remaining inventory unresolved.
- The trade cohort is selected by recorded exit date, as in the published callers. For these selected trades the model carries inventory into, across and out of the requested calendar. The last observed close is a settlement proxy. A missing mark on live inventory is unknown. With no observed required execution, known earlier marks survive. A positive target balance whose subsequent path becomes unknowable invalidates later settlement from that point. Application-supplied gross ticks can include a benchmark adjustment, recognized on the booked exit day.
- OHLCV cannot establish same-minute post-entry target volume in any scenario. No alternate bracket, native protection band, queue position or undocumented stop is inferred. Fallback uses the recorded book and the next openings for which integer execution is supported. The specification's impact coefficients and unchanged bar proxies determine prices. Actual fill prices, exchange settlement prices and protection/stop precedence would require the execution, quote and order records.
- The historical holiday rules cover the supplied sample. A new exceptional exchange closure requires a calendar update. The original clock-minute profiles still pool normal and shortened sessions and use the supplied stitched histories. The multi-minute locator reconstructs possible fill times from the recorded trade list and OHLC. For an ordinary market price absent from its reporting bar, the legacy first-available-minute approximation is counted. The true within-bar sequence and active expiry are unverified.
- `supported(n)` describes coverage. It can be false for an already entered trade whose exit lacks history. A consumer computing portfolio P&L must use the retained entries and propagate their unknown costs. All `e_ok`/`x_ok` flags still describe the raw in-window location attempts. For portfolio statistics `book.book` supplies zero only for missing calendar labels after inception. An observed session with unknown P&L stays NaN. `capsum.summary` propagates unknown search values and preserves established threshold failures. `levels` also checks unresolved obligations when daily marks are available.
- `capsum` reports an unrestricted diagnostic profit optimum and separately reports participation capacity. Its search ceiling and early stopping rule remain the published defaults. It does not establish a global maximum beyond its searched range. `sel.avg_range` uses the first session's own range for the normalized-Sharpe diagnostic. That convention is outside execution pricing and the Sharpe metrics requested here.

## Sample and reconciliation

All four accepted runs are NQ. The following counts apply at one lot across all four requested scenarios. An unmatched or approximated leg is distinct from a missing forecast. Commands were `python3 -B compare.py` and `python3 -B evidence/diagnose_runs.py`. [Measured cells](evidence/fixed.csv) · [Cohort checks](evidence/fixed_diagnostics.csv)

| Run | Raw trades | Excluded at entry | Entered | Unsupported fills | Unmatched fills | Approx. fills | Unresolved trades |
|---|---:|---:|---:|---:|---:|---:|---:|
| par1_Trend_opt | 1,200 | 0 | 1,200 | 0 | 0 | 0 | 0 |
| par2_Strategy115Optimized_NQ | 2,259 | 23 | 2,236 | 46 | 5 | 0 | 5 |
| par2_Strategy134Optimized_NQ | 368 | 6 | 362 | 12 | 0 | 1 | 0 |
| vend1h_Trend_NQ | 2,528 | 28 | 2,500 | 56 | 0 | 0 | 0 |

Strategy115 needs the NQ minute ending at 16:00 CT on September 10 and 11, 2020, December 10, 2020, June 10, 2021 and March 27, 2024, or independently verified execution data at those deadlines. Without those inputs the full-window one-lot cost, USD/day, Sharpe and drawdown are unknown. The retained entries and their known gross remain visible. [Deadline diagnostic output](evidence/deadlines.log)

The real-data ledger audit independently visited the next opens and repriced each one-lot remainder. Under stress_cons, 1 of 265 par1 remainders and 9 of 413 vend1h remainders waited past the first observed open. One vend1h position carried overnight. All these one-lot residuals eventually closed. Across all 16 run/scenario pairs the daily `book.daily` and `finals.evaluate` values, calendars and unknowns matched exactly. On fully priced sessions, daily P&L reconciled to gross less leg costs within USD 0.000001 in every case. Command: `python3 -B evidence/audit_ledger.py > evidence/ledger.csv`. [Audit by run and scenario](evidence/ledger.csv)

## Changes to the supplied tests

All 26 original test cases are retained. Six previously asserted behaviours changed.

| Original test | Revised expectation |
|---|---|
| `test_cash_and_fast_windows_from_last_bar` | Uses dated ordinary, half-day and holiday sessions. The schedule determines the expected window. |
| `test_fallback_cost_cap_gap_and_overnight_settlement` | Supplies tradable headroom for the three-lot price check. The truncated calendar ends with its mark and the next-day debit belongs to the next day. |
| `test_fallback_carries_infinite_impact_and_terminal_is_unresolved` | A positive forecast with a floored zero allowance also defers the order. An earlier mark stays finite when the tape later ends with open inventory. |
| `test_missing_fallback_history_depends_on_size` | The larger size retains both entries and counts the unpriceable required exit as unresolved. |
| `test_fallback_exclusions_use_size_specific_benchmark` | Keeps all admitted entries in intended gross and propagates the larger size's unknown cost. |
| `test_unsupported_fallback_excluded_from_final_counts_and_means` | Counts the entered trade and its booked gross. The unknown exit propagates into published net metrics. |

The profile warm-up fixture now supplies its companion book. Price fixtures stay installed through size-dependent liquidation. The finalist mock supplies the booked gross separately from an unknown net return. The original test file in `lib_fixed` remains an exact source copy. Use the top-level `test_capacity_fixed.py` for the revised suite.

## Caller check and runtime

The unchanged worked caller executed against the integrated module. Its suite passed 23 of the 24 original tests. The single failure explicitly expects overnight immediate P&L of $0, $25, $0. Both ledgers now give $22.50, $2.50, $0. Changing that one expected array in memory resulted in 24/24 passing. Commands were `python3 -B evidence/check_callers.py lib_fixed` and `python3 -B evidence/check_callers.py lib_fixed --settled-reference`. The harness redirects its synthetic fixtures and compilation caches into this project. [Unmodified worked test output](evidence/worked.log) · [Corrected expectation](evidence/worked-settled.log)

Median wall time for the default, three-scenario `finals.evaluate("vend1h_Trend_NQ")` was **0.814 s original and 0.828 s fixed, or 1.02×**. Each process warmed once before seven timed calls using the actual callers, without the comparison's daily-bar memoization. Commands were `python3 -B compare.py --benchmark original --repetitions 7` and `python3 -B compare.py --benchmark fixed --repetitions 7`. [Original timing samples](evidence/timing-original.json) · [Fixed timing samples](evidence/timing-fixed.json)


## Addendum, 2026-11-29 00:45 CT: a clock exit whose deadline minute has no bar

The fix round left such an exit unmatched, and one unmatched exit makes a whole run's net result unknown (NaN). In
`par2_Strategy115Optimized_NQ` that happened for five exits on the session close (2020-09-10, 2020-09-11, 2020-12-10,
2021-06-10, 2024-03-27): on those days the stored one-minute bars of the contract end at 15:51 to 15:58 Central (thin
last minutes of an expiring contract; checked with `capacity.matrices("NQ")`), while the platform's own bars had the
exit at 16:00.

Decision: the exit happened, at the recorded time and price. Its cost inputs (spread class, forecasts, limits) are
taken from the latest EARLIER minute of the same session that has a bar, never before the entry and never from a
later minute, and the fill is counted in `approx_fills`. With no such minute it stays unmatched as before.
`capacity.locate`, the `closes[i]` branch; tests `test_clock_exit_without_its_minute_uses_latest_earlier_bar` and
`test_clock_exit_never_uses_a_later_or_pre_entry_bar` in `opt/lib/test_capacity.py` (47 tests pass).

Measured effect (`python3 -B opt/fix2b/cmp3.py <lib> par2_Strategy115Optimized_NQ vend1h_Trend_NQ`, costs "sel", one contract):

| Run | Library | Trades | Cost/trade | USD/day | Sharpe | Approximated fills |
|---|---|---:|---:|---:|---:|---:|
| par2_Strategy115Optimized_NQ | before the fix round | 2,236 | 4.74 | 9.51 | 0.091 | 0 |
| par2_Strategy115Optimized_NQ | fix round | 2,236 | unknown | unknown | unknown | 0 |
| par2_Strategy115Optimized_NQ | fix round + this fallback (installed) | 2,236 | 4.74 | 9.54 | 0.092 | 5 |
| vend1h_Trend_NQ | before the fix round | 2,500 | 4.12 | 50.08 | 0.716 | 0 |
| vend1h_Trend_NQ | fix round | 2,500 | 4.23 | 49.41 | 0.707 | 0 |
| vend1h_Trend_NQ | fix round + this fallback (installed) | 2,500 | 4.23 | 49.41 | 0.707 | 0 |

**Status.** This version was in `opt/lib` from 00:45 to 00:50 CT on 2026-11-29 and was taken out again: on a micro run
(`vend1h_Trend_MNQ`) three trades with missing inputs made 1,728 of 1,948 days unknown. The robustness round
(`CHANGES_2026-11-29_robustness_round.md`) starts from this version and was installed at 01:07 CT. `opt/worked/test_worked.py`
has the one changed expectation of the immediate ledger for an overnight trade, (0, 25, 0) to (22.5, 2.5, 0), as the
fix round's report says (the original is kept as `test_worked.py.originallib`).
