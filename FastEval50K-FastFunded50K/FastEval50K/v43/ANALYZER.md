# FastEval50K v43 historical replay

All five evaluation exports matched v42 on **3,853 trades and 53,942 fields per run**. The diagnostic funded v10 run matched **3,163 trades and 45 simulated payouts**, with the four documented flat rollovers. Strict settlement for the full date range remains unavailable.

[Strategy](FastEval50K.cs) · [Harness and receipts](v43_harness.zip) · [Scenario matrix](SCENARIOS.md) · [Changes](CHANGES.md)

## Evaluation

The offline harness rebuilt [v42](FastEval50K_v42_original.cs) and [v43](FastEval50K.cs) and replayed the recorded MNQ data with `BacktestChain=true`, `Funded=false`, `State.Historical` and `Calculate=OnBarClose`. The settings included `ChainStart=2019-11-25`, `ProfitTarget=3000`, `MaxMicros=40` and `CostPerMicro=2`. Each full run processed 2,670,437 primary bars across 1,965 trading dates from May 6, 2019 through December 8, 2026. Each produced 2,368 simulated accounts, 958 passes and 10 session-end cancellations.

| Run | Receipt | VerifiedRoundTurn | CashOnlyEntryPerMicro | Trades | Changed rows / fields |
| --- | --- | ---: | ---: | ---: | ---: |
| Baseline | `eval.csv` | −1 | −1 | 3,853 | 0 / 0 |
| Documented extreme | `extreme.csv` | double.MaxValue | −1 | 3,853 | 0 / 0 |
| Archived queue | `equeue.csv` | 1,000,000 | −1 | 3,853 | 0 / 0 |
| Maximum cash-only | `ecash.csv` | double.MaxValue | double.MaxValue | 3,853 | 0 / 0 |
| Installation queue | `einstall.csv` | 1,000,000 | 1,000,000 | 3,853 | 0 / 0 |

The baseline uses drill defaults and funded preset 10. The four stress runs enable DrillOnly, set DEMO1, side −1, all three drill integers to int.MaxValue and funded preset 2. Extreme and maximum cash-only set the schedule, end date and exceptions to `bad`. The two queue runs use `99:99,abc`, `not-a-date` and `x,y` respectively. The driver checked the effective settings, OnBarClose, historical state and DataLoaded module message.

All five trade exports were byte-identical to the v43 baseline, their fresh v42 counterparts and their archived v42 counterparts. The header, row order and final newline were included. The LF-normalized installed v3 export and December 15 v31 base and extreme exports also matched. The common LF SHA-256 is `43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937`.

The offline replay identified v42 module `c8d35549-e4df-4b3c-a472-c79820aa9749` and v43 module `17a49aca-e19b-4095-94d2-3b0aecb0c445`. The comparator verified both build messages before comparing summaries. See `receipts/replay.log`, `identity.log`, `v42-identity.log`, `full.log`, `v42-full.log`, `ecash.log`, `einstall.log` and `installed_v31.log`.

## Funded v10 simulation

With `BacktestChain=true`, `State.Historical`, `Funded=true` and `FundedVersion=10`, all six output files matched both fresh and archived v42 receipts byte for byte. Each stem has a trade file `.csv` and a `_payouts.csv` file. Files with a `v42-` prefix are from the fresh baseline.

| Mode | Requested end | Bars | Trades | Payout rows | Result |
| --- | --- | ---: | ---: | ---: | --- |
| Strict prefix `p10` | 2020-09-09 | 465,835 | 431 | 0 | COMPLETE, exact reference prefix |
| Strict full `s10` | 2026-12-08 | 466,963 | 432 | 0 | FAILED on the incomplete 2020-09-10 session, final settlement withheld |
| Diagnostic full `d10` | 2026-12-08 | 2,670,437 | 3,163 | 45 | COMPLETE with four exception records |

Only the diagnostic run allowed the following missing session-end bars. Each exception record identifies the corresponding flat rollover. The comparator checked their exact text and sequence separately from the 45 payout rows.

| Missing session end | Flat rollover |
| --- | --- |
| 2020-09-10 | 2020-09-11 |
| 2020-09-11 | 2020-09-14 |
| 2020-10-23 | 2020-10-26 |
| 2025-08-29 | 2025-09-01 |

The comparison with [funded_chain_v10.csv](funded_chain_v10.csv) checked all 37,956 shared fields. Entry and exit timestamps matched exactly. Side, quantity, prices, type, account, balance after, reason, stop ticks and floor matched numerically. The comparison with [funded_payouts_v10.csv](funded_payouts_v10.csv) checked all 180 shared date, account, amount and balance values. Target ticks and yardstick exist only in the strategy output. The payout day index exists only in the reference.

## Method and limits

`bars.py` read the local `rawV_MNQ.npz` archive. The inherited driver aggregates 59-minute bars from 17:00 Chicago and handles next-open fills, gaps, intrabar ordering, one-tick-through limits and session-end exits or cancellations. It recognizes the recorded 16:00, 08:15, 08:30, 12:00 and 12:15 endpoints. Gaps can remain. The additional preset 0 and 1 diagnostic runs each matched 3,109 trades and 31 payouts. Preset 5 matched 1,972 trades and 38 payouts. All nine synthetic seed-42 files matched fresh v42.

[TradingAllowed](FastEval50K.cs#L2014) selects the historical branch before live entry checks. [BacktestExecution](FastEval50K.cs#L4115) preserves the prior accounting. The duplicate historical evaluation delivery case can still suppress a row, and a synchronous historical funded exit can still be refused before the managed return is confirmed. The reserved target-distance limitations in [R140](R140_thirty-eighth_review.md) remain outside this round.

These results come from the offline driver and API substitutes. Installed NinjaTrader compilation, loaded module identity and installed Analyzer runs for v43 remain separate checks.
