# R176: delta-only review of SPD-021, SPD-022/023 and SPD-014/016

**NO-GO, for one mechanical reason.** The logic in all three deltas is sound. However, SPD-021 changed all four strategy files and nothing that pins their SHA-256 was updated. The promotion tool now refuses the new v9 build.

I rebuilt the R175 strategy files and matched them to R175's recorded hashes, so the deltas below are exact. All my work ran in `/tmp/r176`, and the 48 source files I hashed are unchanged.

## Blocking

**B1. Source pins still name the pre-SPD-021 builds.**

| Pin | Effect |
|---|---|
| `impl_promote/promote_eval_to_funded_v8.ps1:37`, checked at `:283` | Refuses: "the staged source is missing or is not FastFunded50K v9" |
| `impl_promote/fleet_promote_cutover.py:24`, used at `:57` and `:188` | Writes the old hash into the new funded alias |
| `impl_fleet/linux/fleet_eval.py:35-38`, checked at `:342` | `BINARY` fault on any host with an inactive SPD-021 build installed |

- **Evidence:** the promotion suite passed 31/31 in R175's own log. It now has 16 failures across 13 of its 31 tests. Updating only the hashes in a scratch copy restores 31/31.
- **Impact:** an account that passes evaluation cannot be promoted. Following the pins as written would install the build without the SPD-021 fix. Everything fails closed, so there is no direct trading risk.
- **To close:**
  - Re-pin to `ded1f951…` (v48), `73b31987…` (v9), `9b3a0e8f…` (MFFU eval) and `1d3555ee…` (MFFU funded).
  - Update the same hashes in `impl_fleet/{alias.env.example,profiles.json.example,README.md}` and each strategy's `CHANGES.md` and `SHA256SUMS`, and regenerate `impl_v47/tests/results.txt`.
  - Rerun the promotion suite. No logic change is needed. If re-pinning was already your planned freeze step, that step closes B1.

## Non-blocking

**N1. A routine exit line is still stored as RECOVERY** (`impl_telemetry/schema.py:443`).
- **Trigger:** the strategies print "waiting for ownership or platform recovery" during a normal scheduled exit (`impl_v47/FastEval50K.cs:7620`). It happened live on 22 December at 11:15:00.223.
- **Effect:** the new counter at `report.py:241` reports it as unresolved. `drift_audit.py:751` then blames any later missed trade that day on RECOVERY instead of calling it unexplained.
- **Origin:** the classification predates this delta, but the new counter exposes it.
- **After deployment:** your real database will show "unresolved recoveries 2": this line, plus the 22 December HOLD that was stored under the old rule.

**N2. The watcher flags a split trade that settles in one combined net** (`impl_fleet/windows/fleet_replay.py:868`). The strategies commit that trade, but the watcher reports `CASH, INCOMPLETE`. This fails closed, and R175's version raised `ValueError` on the same input. It is worth a line in the README.

## SPD-021: cache-only evidence
- **a. Index safety: yes.** `OnTrail` returns false before indexing (`impl_v47/FastEval50K.cs:1098`), so an overflowing trail leads to HOLD.
- **b. Slipping past on a combined net: closed for recorded balances, except in-cap ones in execution-fee mode.** These are the commits out of 12 probe trades per case on v48 and v9:

| Case | R175 | Now |
|---|---|---|
| Cash-only, inside the entry cap | 8 | 0 |
| Cash-only, over the cap | 8 | 0 |
| Execution-fee, over the cap | 8 | 0 |
| Execution-fee, inside the cap | 8 | 8 |

  - The last row is by design: that mode treats any in-cap balance as an entry fee.
  - On Lucid, `ObserveCachedCash` (`:1055`) also still discards most cached balances that first appear after the trade's first cash event, so they never reach this check. MFFU holds on those.
  - Both gaps are unchanged from R175, and cash must still match the expected net to the cent.
- **c. False HOLD: none found.**
  - Every randomized legitimate trade that reached settlement committed: 221 on v48, 222 on v9 and 135 on each MFFU build.
  - The rest of the 400 per build had their exit withheld by my early cache reads, on both versions.
- **d. Signal, sizing and backtest logic: untouched.** The delta is 7 added lines per Lucid file and 3 per MFFU file. Backtest-chain comparisons pass 480/480 for both v48 and v9.

## SPD-022/023: fleet replay
- **a. Checks before grouping: yes.** Each execution is checked for time order, oversized exits and reversals before grouping (`fleet_replay.py:1571-1594`).
- **b. Fail-closed: yes.**
  - 2,186 random clean trades settled, and their exposure matched my independent calculation. Another 14 were refused correctly for breaching the drawdown floor.
  - All 1,251 missing, duplicated, late or extra postings were refused.
  - In a separate run, all 129 accepted reorderings, merges and shifts were valid under an independent brute-force check.
  - Running out of search budget refuses the trade, after at most 0.38 s.
- **c. Regressions: none.** All 163 non-split inputs give results identical to R175.
- **d. Compatibility: standard library only,** within the documented Python 3.11+ requirement.

## SPD-014/016: telemetry
- **a. Parsing: accurate and strict.** 20,000 generated entry-timing lines parsed exactly. NaN, exponents, negative durations, duplicates, truncated values and trailing text are refused.
- **b. Migration: additive, repeatable and reversible.** On a copy of your real database, existing tables were identical after three upgrades and `events.jsonl` was only appended to. The deployed code still ran on the upgraded file.
- **c. HOLD and attribution: correct, apart from N1.** All 137 `HOLD:` messages in the strategies classify as HOLD (130 when deployed), and no safety event is lost. Side-aware blocking works. The 22 December trade audits as UNSETTLED.
- **d. Privacy: no leaks found** in the code, docs, fixture or report output.

## Test runs

| Suite | Result |
|---|---|
| v48 / v9 | 189 / 194 groups, 0 failures |
| MFFU eval / funded | 155 / 187 groups, 0 failures |
| Fleet | 52 passed |
| Telemetry | 126 run, 1 skipped, 0 failures |
| Promotion | **16 failures (B1)** |

## Not verified
- **NinjaTrader cash events:** the new checks need every cached balance to also arrive as an identical cash event. R175's `CashProven` already relies on this. The live logs agree, but they contain only one logged cached read.
- **Windows:** I did not run on a Windows host, run `test_windows.ps1`, or compile against .NET Framework 4.8.

VERDICT: NO-GO
