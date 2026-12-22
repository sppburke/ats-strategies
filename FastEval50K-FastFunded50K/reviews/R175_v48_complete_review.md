# R175 review: `v48` / `v9` / `MFFU v2`

I found 0 Blocking issues. All suites pass in a scratch copy, and the 274 reviewed files are byte-identical before and after my review. The main limit is that everything ran on the offline NinjaTrader stub, so real timing on NinjaTrader 8.1.9.3 is unmeasured.

## Checklist results

**1. Multi-fill cash settlement: pass**
- **Live Trade #2:** v48 commits the exact sequence at 50,634.00 under all 512 placements of the watchdog audit. v47 gives the live HOLD in all 512. The shipped version of this test passes on all four builds.
- **Proof logic** (`CashProven`, `impl_v47/FastEval50K.cs:1139`): it agreed with my own exhaustive checker on 3.52M small trades, including losing, coalesced and partial closes. There were 0 wrong accepts and 0 wrong rejects. This corrects the 3.7M I quoted mid-review.
- **No weakening:** I added a credit/debit pair netting to zero to 1,040 full trades, and none committed. The old MFFU builds accepted 4 of the same trades.
- **No new false HOLDs:** across 1,990 ordinary trades, everything the old builds committed still commits.
- **Runtime:** the slowest search took 0.22 ms when repeated 400 times. Earlier readings up to 2.8 ms came from JIT warm-up and machine load.
- **MFFU nuance:** a trade with one closing fill still accepts slow entry-fee components, as in v1. This is documented.

**2. Clean-state fast path: pass**
- I ran 9,050 reconciliations with 3,283 outside edits to the state file. No stale record survived.
- All 382 orders had their recovery marker on disk at the order call.
- By code (`SaveState`, `:5585`), markers, settlements, startup and any changed field always take the full write.

**3. Latency changes: pass**
- **Vetoes:** I injected nine fault kinds at every platform read before an entry, and eight before a scheduled exit. No build is weaker than its predecessor, including for `.manual` and commission changes.
- **Logs:** apart from the timing lines and fixed HOLDs, 633 trade logs match the old builds line for line. All 943 timing lines are numeric only.
- **Readers:** `live_eval.py` and `fleet_replay.py` accept the timing lines, and the telemetry parser rejected none.
- **`PrepareMethod`:** it is reached only from `StartLive`, and every call is wrapped. All four sources and the joint build compile against the real .NET Framework 4.8 reference assemblies.

**4. Consistency and frozen files: pass**
- All four builds have the same fixes, apart from deliberate MFFU adaptations.
- Every `SHA256SUMS`, Fleet and Promote pin matches the files on disk.
- The 41 frozen files match digests that this release did not touch.

**5. Test suites: pass, none skipped**

| Suite | Result |
| --- | --- |
| v48 | 189 groups, 4,158 assertions |
| v9 | 194 groups, 4,157 assertions |
| MFFU Eval v2 | 155 groups, 3,770 checks |
| MFFU Funded v2 | 187 groups, 4,355 checks |
| Fleet / Promote | 34 / 31 tests |

The shipped Analyzer check does not cover MFFU, so I ran 841,800 synthetic bars per family. State, orders and CSV files were bit-identical to the old builds in all four.

## Non-Blocking observations

1. **Fleet will raise false alarms on multi-fill trades.** `impl_fleet/windows/fleet_replay.py:753-761` still expects one fill per side, so a trade like Trade #2 now commits but should still show `ATTENTION` with `CASH`. That could hide a real cash alert, so I would fix it next. It is documented, existed before this release, and does not block promotion.
2. **Large trades can still HOLD if a broker interleaves two closing fills' postings.** The search budget (`impl_v47/FastEval50K.cs:1198`) then runs out on valid trades: 0% at 5 micros, about 1% at 10, 5% at 20 and 10% at 40. Posted in the order your live account used, the rate was 0% up to 20 micros and about 0.05% at 40. It fails safe.
3. **Fee and gross combined in one update per fill still HOLDs** when there are several closing fills, as before.
4. **A crash inside the order call loses the two deferred log lines.** The recovery marker is already on disk by then, and the MFFU slot-count restore does not use those lines.

## Not verified
- `PrepareMethod` behavior and actual latency on Windows. The first live `live path prepared` and `dispatch timing` lines will show both.

My probes are in `/tmp/r175`. The only outside request was downloading Microsoft's public .NET 4.8 reference package.

**VERDICT: GO** (0 Blocking findings)
