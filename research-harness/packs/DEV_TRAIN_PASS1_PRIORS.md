# Pass 1 research priors through 2021-12-31

Use 2019 for warm-up and score 2020–2021 on both MNQ feeds. The earlier full-size NQ history uses 2010 for warm-up and 2011–2018 for comparison. Use the mounted paper index only. Record the mechanism, its counterparty, the evidence that could disprove it and the incumbent trades it might displace before testing.

## Additional context

Use `context.load_minute_context(grid, name, columns)` for `vix_1m.price` at the stamped minute and `daily_breadth_vol_context` fields such as `ret_spy`, `spread_qqq_spy`, `eod_vxtlt` and `diff_vxtlt`. The daily values become available on the next regular session at minute 931, never overnight. Preserve gaps. VXTLT is separate from VIXTLT. TYVIX ends in May 2020. COR1M has no finite observations here. Use only verified finite inputs for this pass and test truncation for every sleeve and side. Deployment evidence stays hidden.

## Permanently closed families

Exclude these families from both the mechanism and every component. A changed premise cannot reopen them.

- `vorb_vbreak2_inner_micro_tweaks`
- `account_setting_grids`
- `r173_rejected_mnq_rules`
- `v1_q2_stuck_relaxation`
- `spd011_passive_breakout_limits`
- `phase1_cross_instrument_es_rty`

## Incumbent trades

These simulated results come from the stock trade analysis of full-size NQ and MNQ through 2021-12-31. Each entry is the annual return of one micro in multiples of the trade's own stop, with a tick per market leg and a dollar per round trip. The earlier series uses a 195-point reference range to scale costs.

| Stock leg at its usual decision time | Earlier NQ | Unadjusted MNQ | Back-adjusted MNQ |
|---|---:|---:|---:|
| VORB long and short | +9.3 | +16.6 | +17.7 |
| VBreak2 long | +7.2 | +19.5 | +18.0 |
| VBreak2 short | −6.0 | +3.5 | +5.1 |
| All legs | +10.5 | +39.6 | +40.7 |

The long signals often capture the same continuation after a move exceeding 0.45 of the previous eligible session range. Check occupancy at the start of a window. Assuming a window stays empty uses future information. An earlier position can displace a later incumbent entry. Price both legs when comparing strategies.

## Shared signals and screening

Reuse `harness.pass1_components`. Record the chosen parameters and conventions in the pack before running. The first regular bar opens at 08:30 Chicago time in `O[d, 931]`. Exclude column 930 from regular-session calculations.

- `noise_band_events` updates each slot after its decision. Specify the stop minimum rule, target rounding, separate short target, clock, delay and shortened-session policy. `crabel_stretch_events` uses prior completed regular sessions only. For earlier NQ use `ignore_shortened_for_decisions=True` with both generators.
- `rth_vwap_chop_masks` uses prior outside bars and cumulative regular-session volume-weighted typical price through the current closed bar. Verify prefix invariance. `cap_reference_events` counts zero-cost reference entries, allows a retry after a loss and requires trade-through for targets. Keep the actual account fill limit separate.
- Declare all arms up front. Use `research_lab.scout_pass1` on the full grid under the assigned claim. Check the returned ledger genesis before preregistration (113,231 prior trials for incumbent descendants, zero only for verified independent families). Keep rejected arms in the selection history. A 200-resample promotion only requests full verification.
- Review `reports/NEAR_MISS_AUTOPSY.json` when a fully verified arm has zero base ruin, at least $750 annual base gain per feed and 1–12 excess-ruin cells out of 84. Check the exact failures and separate delays. Missing diagnostics stay unknown. A near miss grants no admission.

## Checks before freezing

- Use `research_lab.one_micro_report` with `start_date="2011-01-01"` and `rescaled_yard_pts=195.0` for earlier NQ. Keep the LucidPro account rules fixed on MNQ.
- Shift the decision clock and delay entry one bar. A favorable single minute can misrepresent the surrounding window. Treat the 15:15–15:30 Chicago trading halt through 2021-06-25 separately.
- Respect missing bars and publication lags. Require finite observations in the active slice for each claimed input. Never fill from future rows.
- Close failures as well as successes. Require positive chronological cash and improvement on both feeds and zero opposing minutes. Submit the exact strategy, grid, selected arms, modes, settings and kill rule for host verification. Bind any `EVAL_RISK_SCALE_BPS` override in `settings.eval_risk_scale_bps`. It changes challenger evaluation sizing only.
