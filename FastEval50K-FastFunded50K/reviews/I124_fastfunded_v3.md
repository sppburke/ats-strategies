root agent idle; waiting for 1 background task(s) to finish
I have generated [FastFunded50K.cs](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_ff3/FastFunded50K.cs) (v3) from [FastEval50K.cs](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_ff3/base_v41/FastEval50K.cs) (v41), verified C# 7.3 standalone/joint compilation and the Roslyn string-literal audit, written [queue_fastfunded50k_v3.json](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_ff3/queue_fastfunded50k_v3.json), and started the full offline verification and historical replay suite. Waiting for the replay run to finish.
Built and offline-verified **FastFunded50K v3** based on [base_v41/FastEval50K.cs](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_ff3/base_v41/FastEval50K.cs) (carrying all v40/R135 and v41/R137 changes, the funded preset-11 transformation, RFF1b corrections, and RFF2 §§3.1–3.5). Worked alone, offline, and wrote only inside this folder.

### Summary of changes & verification

- **Strategy ([FastFunded50K.cs](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_ff3/FastFunded50K.cs), SHA-256 `489aca7ff0cb6edda389ee06708b5d6d34591dbbbd02f769608d1d49d1e9f45c`):**
  - Preserves `NinjaTrader.NinjaScript.Strategies.FastFunded.FastFunded50K`, `Name = "FastFunded50K"`, state/default-export root `FastFunded50K`, fixed private `Funded => true` and `FundedVersion => 11` (27 public `[NinjaScriptProperty]` properties), and build identifier `FastFunded50K v3, module <id>, Calculate=OnBarClose` at DataLoaded and live startup.
  - Carries every v40/v41 change plus RFF1b (§4.2, §§5.2–5.5, §5.7) and applies RFF2 §§3.1–3.5 with all v40/v41 overlaps preserving both intents:
    - **§3.1:** Inherited directly from v40/v41 (R135 §3.3); all 14 previously open disputed payments are now withheld (zero known gaps).
    - **§3.2:** Calls `RememberFundedConflicts()` immediately after managed entry and FPX binding and retains nonterminal alias fill evidence (`o.SawFill` and zero-fill contradictions) alongside v41's `FundedFillView`.
    - **§3.3:** Adds `Claimed` and `Actual` dictionaries on `FundedOrder` to verify intermediate cumulative averages against execution totals on settlement alongside v41's full-quantity `FundedFillView`.
    - **§3.4:** Rejects blank/whitespace `o.Id`, strengthens executed target limit check to `!(o.Limit > 0)`, requires `OrderType.Limit` / `StopMarket` / `Market` for `"Profit target"` / `"Stop loss"` / `"FP*"` in both `RememberFundedConflicts()` and `TrySettleFundedDay()`, and retains `item.Planned = epx + pSide * pTg * TickSize` for single complete entry executions (`fundedEntryFills == 1 && filledQty == pN && pTg > 0`) without falsely constraining multi-fill distinct entry prices.
    - **§3.5:** Retains v41's `price % TickSize != 0` (`item.EvidenceConflict = true`) and v39's `time < entryTime` checks, adds `secondaryClose = ToChicago(Times[1][0])` / `secondaryClose != sessionEnd` termination refusal, and requires `x - amt > floorRel` in `FundedDayEnd()`.
  - **RFF2 §3.6 left unchanged:** `RFF1b §5.6` (`Ambiguous historical partial fill`) and inherited synchronous FPX ordering (`Unbound funded FPX`) remain conservative failures.
  - **RFF2 §§4–5 out of scope:** No live order handling was changed beyond items 1–2; live funded use remains withheld.
- **Compilation & literal audit:**
  - Compiled standalone (`FastFunded50K.cs`) and jointly with [base_v41/FastEval50K.cs](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_ff3/base_v41/FastEval50K.cs) under Roslyn C# 7.3 with `-warnaserror+` (exit 0, zero diagnostics).
  - Exact Roslyn C# 7.3 string literal audit against v41: 763 -> 770 tokens (**749** unchanged in order, **8** replaced, **13** added, **6** removed), documented line-by-line in [CHANGES.md](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_ff3/CHANGES.md).
- **Offline replay & adverse suite ([harness_ff3.zip](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_ff3/harness_ff3.zip)):**
  - Fresh extraction verified all 367 `SHA256SUMS`, `source.py`, `results.py receipts`, full `verify.sh`, `cmp comparison.log receipts/comparison.log`, and byte-identical regeneration of all 336 CSVs.
  - Preset 11 full diagnostic replay matched [ref/funded_chain_v11.csv](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_ff3/ref/funded_chain_v11.csv) (**3,173 trades**, 1 account) and [ref/funded_payouts_v11.csv](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_ff3/ref/funded_payouts_v11.csv) (**45 payouts, $110,612.00**) with **0 differences** across 38,076 trade + 180 payout values (and all 12 replay + 40 R124 FPX CSVs byte-identical to `harness_ff1.zip`).
  - Passed all 42 RFF1b histories, 66 export checks, 15 startup simulations, 38 R133+R135 target-evidence histories (0 known gaps), and 62 new RFF2 §§3.2–3.5 and R137 §3.3 histories (52 adverse refusals, 2 nonreference floor blocks, 8 clean controls).

### Deliverables

- [FastFunded50K.cs](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_ff3/FastFunded50K.cs)
- [CHANGES.md](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_ff3/CHANGES.md)
- [SCENARIOS.md](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_ff3/SCENARIOS.md)
- [ANALYZER.md](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_ff3/ANALYZER.md)
- [RECOVERY.md](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_ff3/RECOVERY.md) (updated for v3 build identity and inherited v40/v41 `DrillOnly` flat-observation reconciliation/idle-history checks)
- [harness_ff3.zip](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_ff3/harness_ff3.zip)
- [queue_fastfunded50k_v3.json](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_ff3/queue_fastfunded50k_v3.json) (differs from v2 only in `run_id`: `fastfunded50k_v3`)

IMPLEMENTED
