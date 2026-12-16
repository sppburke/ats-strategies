# FastFunded50K v4 Analyzer check

**The complete diagnostic replay reproduced the preset 11 references exactly.** The offline strategy produced **3,173 trades** on one simulated account and **45 payouts** totaling **$110,612.00** with zero differences across all 38,076 shared trade values and 180 shared payout values. Four declared historical data exceptions were used; the strict full-range test stopped at the first missing session close (`2020-09-10`). All 12 replay CSVs (v11 and v10) and all 20 v11 R124 FPX CSVs matched `ff3/harness_ff3.zip` byte for byte. Installed NinjaTrader 8.1.9.1 compilation and Analyzer execution remain unverified.

[Strategy](FastFunded50K.cs) · [Single diagnostic job](queue_fastfunded50k_v4.json) · [Offline harness](harness_ff4.zip) · [Adverse cases](SCENARIOS.md) · [Review scope](CHANGES.md)

## Replay

The offline replay driver (`Driver.cs`) ran from recorded `rawV_MNQ.npz` bars (`3fa12a2670587837d44a6d2d1d1414acd78ec033f0fc83f9fdfc981c2494eb33`). The regenerated binary bar stream (`bars.bin`, 128,204,556 bytes) matched the v1–v3 receipt (`7ab0bdde2b6f977cdbde7d9ef191f84ce22035d1e6afb3da8bffa0651117c4f2`). No reference trade or payout rows enter the simulation.

Both builds used Historical state, `BacktestChain=true`, `Calculate=OnBarClose`, one-minute MNQ, `ChainStart=2019-11-25`, `MaxMicros=40`, `CostPerMicro=2`, `TrailingDrawdown=2000` and `FloorLock=100`. Only the `base_v43/FastEval50K.cs` preset 10 control sets `Funded=true` and `FundedVersion=10`. The full diagnostic runs processed 2,670,437 primary bars across 1,965 trading dates from May 6, 2019 through December 8, 2026, with ten session-end cancellations per build.

| Test | Primary bars | v4 trades / payouts | v43 preset 10 trades / payouts | Outcome |
| --- | ---: | ---: | ---: | --- |
| Strict through 2020-09-09 | 465,835 | 441 / 0 | 431 / 0 | COMPLETE, exact prefixes |
| Strict through 2026-12-08 | 466,963 | 442 / 0 | 432 / 0 | FAILED on 2020-09-10, both payout files header only |
| Diagnostic through 2026-12-08 | 2,670,437 | 3,173 / 45 | 3,163 / 45 | COMPLETE, all four markers |

The four historical data exception markers in `d11_payouts.csv` are unchanged:

| Missing Chicago session end | Flat rollover to |
| --- | --- |
| 2020-09-10 | 2020-09-11 |
| 2020-09-11 | 2020-09-14 |
| 2020-10-23 | 2020-10-26 |
| 2025-08-29 | 2025-09-01 |

## Comparison

`compare.py` validates diagnostic markers, preserves untouched CSVs, passes comment-stripped payout rows to [compare_funded.py](ref/compare_funded.py) (redirecting only its hard-coded reference directory in memory), and additionally checks exact decimal equality, unique keys, identical row order and complete tails against [funded_chain_v11.csv](ref/funded_chain_v11.csv), [funded_payouts_v11.csv](ref/funded_payouts_v11.csv), [funded_chain_v10.csv](ref/funded_chain_v10.csv) and [funded_payouts_v10.csv](ref/funded_payouts_v10.csv).

### Verbatim comparison log

```text
FastFunded50K v4 10 FPX cases verified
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
FastEval50K v43 10 FPX cases verified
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
PASS all 12 replay CSVs and 20 v11 FPX CSVs byte-identical to ff3/harness_ff3.zip
PASS 42 RFF1b histories, 66 explicit export checks and 15 startup simulations
PASS 34 inherited R133+R135 target disputes withheld and 4 clean controls settled (0 known gaps)
PASS 66 RFF2 section 3, R137 section 3.3 and R142 histories (54 adverse refusals, 2 nonreference floor blocks and 10 clean controls)
PASS 1,020 carried-over v42/v43 funded ordinary live cases (Multi42=520, Boundary42=136, Round43=364; 4,966 assertions, 0 failures)
PASS C8 identity, 27-property reflection, chart prefix and lockstep install_ff tool suite
```

## Repeat offline

Run from the implementation directory in a fresh extraction with the same relative layout:

```bash
unzip -q harness_ff4.zip -d scratch_ff4
cd scratch_ff4/offline-ff4
sha256sum -c SHA256SUMS
python3 -B source.py
python3 -B results.py receipts
bash verify.sh
cmp comparison.log receipts/comparison.log
```

A fresh extraction passed all 388 SHA-256 checks, verified the source delta, 3-way equivalence and Roslyn C# 7.3 literal audit (`receipts/literals.log`), compiled `FastFunded50K.cs` alone and jointly with `base_v43/FastEval50K.cs` under C# 7.3 with warnings treated as errors (`receipts/compile.log`), verified all 27 property attributes and `ShowStatus()` chart text (`receipts/c8chart.log`), ran all 1,020 carried-over v42/v43 funded live cases and tool tests, and regenerated all 344 CSVs byte for byte.

## Installed check

1. Compile the delivered `FastFunded50K.cs` against NinjaTrader 8.1.9.1. Record the source and installed assembly hashes and loaded module ID. Require `FastFunded50K v4, module <GUID>, Calculate=OnBarClose` from `DataLoaded` with the installed module ID. Capture fresh NinjaScript Output separately if running [queue_fastfunded50k_v4.json](queue_fastfunded50k_v4.json) directly (the `install_ff` runner adds `capture_output: true` and reads Output 1 independently). Preserve the Control Center log and job metadata.
2. Run [queue_fastfunded50k_v4.json](queue_fastfunded50k_v4.json) (`run_id`: `fastfunded50k_v4`; identical to v3's queue except `run_id`) on `MNQ 12-26`, one-minute Last, instrument settings, May 5, 2019 through December 8, 2026, Standard fills, zero slippage, limit-on-touch off and Tick Replay off. Confirm a single iteration, no missing parameters, reference defaults and the v4 module.
3. Verify `BacktestChain=True`, `FundedEndDate=2026-12-08` and `FundedDataExceptions=2020-09-10,2020-09-11,2020-10-23,2025-08-29`. Collect the fresh `chain_<time>.csv` and `chain_<time>_payouts.csv` pair from `Documents\NinjaTrader 8\FastFunded50K\` (or the explicit `TradeLogPath` CSV pair used by `install_ff`).
4. Require matching requested, primary and secondary end dates, full secondary session closure (`secondaryClose == sessionEnd`), and the v4 C8 completion line (`FastFunded50K:` prefix):

```text
FastFunded50K: funded range COMPLETE, requested 2026-12-08, primary 2026-12-08, secondary 2026-12-08, historical data exceptions=True
```

   In `tools/install_ff/`, `install_ff.sh` passes `--build "$BUILD"` to `check_funded.py`, and `outclear/output_read.py` / `output_clear.py` match both `FastEval50K:` (v2/v3) and `FastFunded50K:` (v4+). Reconcile any difference in installed session-close availability. Reject any callback exception, missing completion, `FAILED`, `Unbound funded FPX`, `Reused funded FPX`, `Ambiguous historical partial fill`, conflicting evidence or unconfirmed submission.
5. Compare the untouched installed CSVs from the extracted harness directory and require 3,173 trades, 45 payouts, $110,612.00 total, one account and zero differences:

```bash
python3 -B compare.py v11 /path/to/chain.csv /path/to/chain_payouts.csv
```
