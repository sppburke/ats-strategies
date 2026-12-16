# FastFunded50K v1 funded comparison

**The full diagnostic runs matched both references on every shared value.** The offline v1 run produced 3,173 trades on one account and 45 simulated payouts totaling $110,612.00. The v33 preset 10 control produced 3,163 trades on one account and 45 payouts totaling $110,617.00. Each required four historical data exceptions. The strict full runs both stopped at the first missing session close.

[Strategy](FastFunded50K.cs) · [Box queue](queue_fastfunded50k_v1.json) · [Harness and CSVs](harness_ff1.zip) · [FPX scenarios](SCENARIOS.md) · [Changes and live restriction](CHANGES.md)

## What ran

The extended v33 driver compiled [FastFunded50K.cs](FastFunded50K.cs) and the unchanged [FastPass50K.cs](FastPass50K.cs) separately against the same simulated services. Only the control sets `Funded=true` and `FundedVersion=10`. The candidate has no public selectors. Both used `State.Historical`, `BacktestChain=true`, `OnBarClose`, MNQ one-minute bars, `ChainStart=2019-11-25`, `MaxMicros=40`, `CostPerMicro=2` and `FloorLock=100`. Both requested an explicit final Chicago trading date.

The inherited converter preserved observed minutes from the local `rawV_MNQ.npz` file. The full driver processed 2,670,437 primary bars across 1,965 trading dates from May 6, 2019 through December 8, 2026. It built 59-minute bars from 17:00 Chicago and modeled next-open fills, gaps, intrabar ordering, one-tick-through limits and session liquidation or cancellation. Each full diagnostic run recorded 10 session-end cancellations.

| Run | Through | v1 trades / payouts | v33 trades / payouts | Result |
| --- | --- | ---: | ---: | --- |
| Strict prefix `p11`, `p10` | 2020-09-09 | 441 / 0 | 431 / 0 | COMPLETE after 465,835 bars. Exact prefixes. |
| Strict full `s11`, `s10` | 2026-12-08 | 442 / 0 | 432 / 0 | FAILED after 466,963 bars. Partial trades only. Both payout files have only the header. |
| Diagnostic full `d11`, `d10` | 2026-12-08 | 3,173 / 45 | 3,163 / 45 | COMPLETE with all four exceptions. |

The strict full failure was `Incomplete funded session on 2020-09-10`. The driver encountered it at the next trading date. In the diagnostic runs, the existing flat-rollover check recorded these exceptions in each raw payout file.

| Missing session end | Next trading date |
| --- | --- |
| 2020-09-10 | 2020-09-11 |
| 2020-09-11 | 2020-09-14 |
| 2020-10-23 | 2020-10-26 |
| 2025-08-29 | 2025-09-01 |

## Comparison method

The comparison used the [v11 trades](ref/funded_chain_v11.csv), [v11 payouts](ref/funded_payouts_v11.csv), [v10 trades](ref/funded_chain_v10.csv) and [v10 payouts](ref/funded_payouts_v10.csv). The driver generated its CSVs from bars independently of these files.

`compare.py` validates the four exception lines, preserves the raw files and passes a temporary copy of the payment rows to [compare_funded.py](ref/compare_funded.py). It redirects only that script's hard-coded reference directory in memory. The supplied comparison joins trades by entry time and payments by date. It accepts price differences strictly below 0.000001 and balance and payout differences strictly below one cent.

A second check enforces unique keys, identical row order, complete coverage on both sides and exact decimal equality. This includes exit reason, stop ticks and floor in the 12 shared trade columns. Payment date, account, amount and balance after supply four more columns. Strategy-only target ticks and yardstick and the reference-only payout day index have no counterpart. No unmatched tail is discarded.

## Verbatim counts

This is `receipts/comparison.log`. The supplied script labels the offline C# exports `NinjaTrader`. These counts come from the offline driver. The installed check is pending.

```text
FastFunded50K v1 10 FPX cases verified
v11 prefix: 441 trades, 1 account, 0 payouts, $0.00, 0 exceptions
5,292 trade values + 0 payout values, 0 differences
s11 incomplete 2020-09-10, 442 trades, final settlement withheld
NinjaTrader 3173 trades, reference 3173 trades, up to 2026-12-08 09:48:00
entry times: both 3173 | only NinjaTrader 0 | only reference 0
  side       equal 100.00%
  micros     equal 100.00%
  entry      equal 100.00%
  exit time  equal 100.00%
  exit       equal 100.00%
  strategy   equal 100.00%
  account    equal 100.00%
  balance    equal 100.00%
first differences:
Empty DataFrame
Columns: [entry_time, _merge, side_nt, side_rf, n_nt, n_rf, entry_nt, entry_rf, exit_nt, exit_rf, account, acc, x_after_nt, x_after_rf]
Index: []
payouts: NinjaTrader 45 reference 45 | same date 45 | amounts equal 45
v11 full: 3173 trades, 1 account, 45 payouts, $110,612.00, 4 exceptions
38,076 trade values + 180 payout values, 0 differences
FastPass50K v33 10 FPX cases verified
v10 prefix: 431 trades, 1 account, 0 payouts, $0.00, 0 exceptions
5,172 trade values + 0 payout values, 0 differences
s10 incomplete 2020-09-10, 432 trades, final settlement withheld
NinjaTrader 3163 trades, reference 3163 trades, up to 2026-12-08 09:48:00
entry times: both 3163 | only NinjaTrader 0 | only reference 0
  side       equal 100.00%
  micros     equal 100.00%
  entry      equal 100.00%
  exit time  equal 100.00%
  exit       equal 100.00%
  strategy   equal 100.00%
  account    equal 100.00%
  balance    equal 100.00%
first differences:
Empty DataFrame
Columns: [entry_time, _merge, side_nt, side_rf, n_nt, n_rf, entry_nt, entry_rf, exit_nt, exit_rf, account, acc, x_after_nt, x_after_rf]
Index: []
payouts: NinjaTrader 45 reference 45 | same date 45 | amounts equal 45
v10 full: 3163 trades, 1 account, 45 payouts, $110,617.00, 4 exceptions
37,956 trade values + 180 payout values, 0 differences
PASS all six v10 exports byte-identical to harness.zip
```

## Reproduce offline

From the strategy folder, extract into a fresh directory. The archive README lists the local SDK, Python and history requirements. The first three checks use the supplied receipts and source files. `verify.sh` compiles the strategies and repeats the simulations.

```bash
unzip -q harness_ff1.zip -d scratch_ff1
cd scratch_ff1/offline-ff1
sha256sum -c SHA256SUMS
python3 -B source.py
python3 -B results.py receipts
bash verify.sh
cmp comparison.log receipts/comparison.log
```

Roslyn compiled the candidate alone and both classes together with C# 7.3 and warnings as errors. See `receipts/compile.log`. A fresh extraction reproduced all 12 replay CSVs and 40 scenario CSVs byte for byte. All six v10 replay files also matched the original [v33 harness](harness.zip). The actual driver settings, module IDs, stops and range summaries appear in `receipts/replay11.log` and `receipts/replay10.log`. Offline module IDs belong to those builds only.

## Installed check

1. Compile the strategy on NinjaTrader 8.1.9.1. Record the source and DLL hashes and the installed module ID. In the fresh Analyzer Output require `FastFunded50K v1, module <GUID>, Calculate=OnBarClose` with the installed ID.
2. Run the [single diagnostic job](queue_fastfunded50k_v1.json) on MNQ 12-26, one-minute Last, instrument trading hours, May 5, 2019 through December 8, 2026. Use Standard fills, zero slippage, limit-on-touch off and Tick Replay off. Confirm the strategy, effective settings, successful status, empty missing-parameter list and fresh export timestamps. Preserve Output, Control Center logs, job metadata and both original strategy CSVs.
3. Verify `BacktestChain=True`, `FundedEndDate=2026-12-08` and `FundedDataExceptions=2020-09-10,2020-09-11,2020-10-23,2025-08-29`. The queue supplies the dates explicitly because the inherited defaults are empty. It omits both removed selectors. With no explicit `TradeLogPath`, the exports are `chain_<time>.csv` and `chain_<time>_payouts.csv` in `Documents\NinjaTrader 8\FastFunded50K\`.
4. Require a COMPLETE range with matching requested, primary and secondary dates. With the same missing closes as the offline archive the exact line is below. If installed history supplies additional closes, reconcile which markers were actually used. The exception flag reflects use. Reject missing completion, any callback error, `Unbound funded FPX`, `Reused funded FPX` or `FAILED, final settlement withheld`. See [R124 §3.3 behavior](CHANGES.md#r124-33-remaining-medium-issue).
5. From the extracted harness directory run the comparison below on the original CSV pair. Require the full v11 trade and payout counts and zero differences. A diagnostic match does not establish strict completion or live readiness.

```text
FastPass50K: funded range COMPLETE, requested 2026-12-08, primary 2026-12-08, secondary 2026-12-08, historical data exceptions=True
```

```bash
python3 -B compare.py v11 /path/to/chain.csv /path/to/chain_payouts.csv
```
