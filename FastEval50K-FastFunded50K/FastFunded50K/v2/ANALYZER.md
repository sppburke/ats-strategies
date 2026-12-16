# FastFunded50K v2 Analyzer check

**The complete diagnostic replay matched the preset 11 references exactly.** The offline strategy produced 3,173 trades on one simulated account and 45 payouts totaling $110,612.00. Four declared gaps were used. The strict full-range test stopped at the first missing session close. Installed NinjaTrader 8.1.9.1 compilation and Analyzer execution remain unverified.

[Strategy](FastFunded50K.cs) · [Single diagnostic job](queue_fastfunded50k_v2.json) · [Offline harness](harness_ff2.zip) · [Adverse cases](SCENARIOS.md) · [Review scope](CHANGES.md)

## Replay

The v1 offline driver ran from the recorded `rawV_MNQ.npz` bars with simulated NinjaTrader services. The input SHA-256 was `3fa12a2670587837d44a6d2d1d1414acd78ec033f0fc83f9fdfc981c2494eb33`. The regenerated binary bar stream matched the v1 receipt. The driver preserves observed minutes, builds the 59-minute secondary series from 17:00 Chicago and simulates next-open orders, gaps, intrabar ordering, one-tick-through limit fills and session liquidation or cancellation. No reference trade or payout rows enter the simulation.

Both builds used Historical state, `BacktestChain=true`, OnBarClose, one-minute MNQ, `ChainStart=2019-11-25`, `MaxMicros=40`, `CostPerMicro=2`, `TrailingDrawdown=2000` and `FloorLock=100`. Only the original v33 control sets `Funded=true` and `FundedVersion=10`. The full diagnostic runs processed 2,670,437 primary bars on 1,965 trading dates from May 6, 2019 through December 8, 2026, with ten session-end cancellations per build.

| Test | Primary bars | v2 trades / payouts | v33 preset 10 trades / payouts | Outcome |
| --- | ---: | ---: | ---: | --- |
| Strict through 2020-09-09 | 465,835 | 441 / 0 | 431 / 0 | COMPLETE, exact prefixes |
| Strict through 2026-12-08 | 466,963 | 442 / 0 | 432 / 0 | FAILED on 2020-09-10, both payout files header only |
| Diagnostic through 2026-12-08 | 2,670,437 | 3,173 / 45 | 3,163 / 45 | COMPLETE, all four markers |

Of the 3,173 v2 trades, 1,559 were VORB and 1,614 were VBreak2. There were 413 below the lock and 2,760 at lock. The first locked entry was 2020-08-25 10:01 Chicago.

The strict failure was `Incomplete funded session on 2020-09-10` at the next rollover. Diagnostic settlement still requires flat and settled evidence and a valid following date. The original payout files contain the four comment lines documenting actual use.

| Missing Chicago session end | Flat rollover to |
| --- | --- |
| 2020-09-10 | 2020-09-11 |
| 2020-09-11 | 2020-09-14 |
| 2020-10-23 | 2020-10-26 |
| 2025-08-29 | 2025-09-01 |

## Comparison

The harness validates the exception text and preserves the original CSVs. It supplies a temporary copy of payment rows without comments to [compare_funded.py](ref/compare_funded.py), redirecting only that script's hard-coded reference directory in memory. The supplied comparator joins trades by entry time and payouts by date, with price differences below 0.000001 and balance and payment differences below one cent.

The additional comparison requires exact decimal equality, unique keys, the same row order and every row on both sides, including any tail beyond the earlier last entry. It checks all 12 shared trade fields including exit reason, stop ticks and floor, and all four shared payment fields including account and post-payment balance. Target ticks and yardstick occur only in the C# output. The payment day index occurs only in the reference. The [v11 trade](ref/funded_chain_v11.csv) and [payment](ref/funded_payouts_v11.csv) references and the [v10 trade](ref/funded_chain_v10.csv) and [payment](ref/funded_payouts_v10.csv) references are unchanged.

### Verbatim comparison log

`NinjaTrader` is the supplied comparator's label for the C# files. The final line refers to separate synthetic scenarios, outside the replay.

```text
FastFunded50K v2 10 FPX cases verified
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
PASS all 12 replay and 40 FPX exports byte-identical to harness_ff1.zip
PASS 42 RFF1b histories, 66 explicit export checks and 15 startup simulations
PASS 20 inherited target disputes withheld and 4 clean controls settled
KNOWN GAP R135 section 3.3 reproduced 14 disputed payments in separate synthetic histories
```

## Repeat offline

Run from the implementation directory in a fresh extraction with the same relative layout. The first three checks use archived receipts. Full replay requires the local SDK and recorded bars described in the archive README. The optional experiment is independent of the production compile.

```bash
unzip -q harness_ff2.zip -d scratch_ff2
cd scratch_ff2/offline-ff2
sha256sum -c SHA256SUMS
python3 -B source.py
python3 -B results.py receipts
bash verify.sh
cmp comparison.log receipts/comparison.log
bash experiment.sh
```

A fresh extraction passed all 243 SHA-256 checks and regenerated all 212 CSVs byte for byte, including the 160 synthetic review exports. The standalone and joint builds with v39 used Roslyn C# 7.3, warnings as errors and a separately compiled substitute library. `receipts/compile.log` identifies the sources. Offline module IDs identify those specific builds only. The supplied [installed compiler receipt](base_v39/compile_receipt.txt) covers the v39 base.

## Installed check

1. Compile the delivered `FastFunded50K.cs` against NinjaTrader 8.1.9.1. Record the source and installed assembly hashes and the loaded module ID. Require `FastFunded50K v2, module <GUID>, Calculate=OnBarClose` from DataLoaded with the correct installed ID. Capture fresh NinjaScript Output separately because the v1-compatible queue omits `capture_output`. Preserve the Control Center log and job metadata too.
2. Run [the single job](queue_fastfunded50k_v2.json) for MNQ 12-26, one-minute Last, instrument settings, May 5, 2019 through December 8, 2026. Use Standard fills, zero slippage, limit-on-touch off and Tick Replay off. Confirm a single successful iteration, no missing parameters, reference defaults and the correct module. Do not use an evaluation-specific wrapper that expects the removed selectors or an evaluation build line.
3. Verify `BacktestChain=True`, `FundedEndDate=2026-12-08` and `FundedDataExceptions=2020-09-10,2020-09-11,2020-10-23,2025-08-29`. The queue omits the private selectors and leaves `TradeLogPath` empty. Collect the fresh `chain_<time>.csv` and `chain_<time>_payouts.csv` pair from `Documents\NinjaTrader 8\FastFunded50K\`. Keep both originals.
4. Require matching requested, primary and secondary end dates. The inherited ordinary Output prefix is FastEval50K. For the supplied history the expected line follows. If the installation supplies additional closes, reconcile the actual markers with that history and the exception flag. Reject any callback exception, missing completion, FAILED, `Unbound funded FPX`, `Reused funded FPX`, conflicting evidence or unconfirmed submission. COMPLETE by itself cannot establish source identity or equal rows.

```text
FastEval50K: funded range COMPLETE, requested 2026-12-08, primary 2026-12-08, secondary 2026-12-08, historical data exceptions=True
```

5. From the extracted harness directory, compare the untouched files with the command below. Require all 3,173 entry times, all 45 dates and amounts, $110,612.00 total, one account and zero differences. A diagnostic match leaves the [known failures](SCENARIOS.md#historical-target-evidence) and live qualification open.

```bash
python3 -B compare.py v11 /path/to/chain.csv /path/to/chain_payouts.csv
```
