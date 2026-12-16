# FastFunded50K v3 offline scenarios

[Source changes and scope](CHANGES.md) · [Historical replay](ANALYZER.md) · [Harness](harness_ff3.zip) · [Recovery](RECOVERY.md)

The offline driver executes the delivered C# strategy against simulated NinjaTrader services under Roslyn C# 7.3 with warnings treated as errors. Every expected refusal counts as a pass only if final status, failure latch, internal balance and payout CSV rows agree. **Zero known historical gaps remain** (all 14 R135 §3.3 / RFF2 §3.1 disputed payments that were open in v2 are now withheld, and all 62 additional RFF2 §§3.2–3.5 and inherited R137 §3.3 histories pass). Each scenario uses a fresh strategy instance. See `receipts/cases11.log`, `receipts/cases10.log`, `receipts/startup.log`, `receipts/cases/` and `receipts/review/` in [harness_ff3.zip](harness_ff3.zip).

## Historical fixture

`R124.cs` submits one-micro open trades through `TryEnter`. With a 200-point yardstick, the 232-tick stop and 464-tick target produce $230 net per target at $2/point and $2/micro cost. Nineteen completed synthetic days reach $4,370, floor +$100, best day $230, zero payouts. Another $230 on December 8, 2026 reaches $4,600. Subtracting the $2,100 buffer and $2,000 reserve makes $500 payable (`2026-12-08,1,500.00,4100.00`). A withheld settlement leaves only the payout header (`date,account,amount,balance_after`).

### R124 §3.3 (all v1/v2 cases preserved)

The control remains unchanged FastPass50K v33 preset 10 so the original defect stays observable. Each row ran long and short on both builds. All 40 CSVs match `harness_ff1.zip` byte for byte.

| Final event | FastPass50K v33 control | FastFunded50K v3 |
| --- | --- | --- |
| Cancel FPX 100 at zero, new retry object reuses ID 100, then protective target fills | Erroneous COMPLETE, $500 | `Reused funded FPX`, FAILED, $0 |
| Cancel 100, return 101 without acknowledgment, then target fills | FAILED, $0 | FAILED, $0 |
| Distinct retry fills after return | COMPLETE, $500 | COMPLETE, $500 |
| Distinct retry reports Working during submission, fills afterward | COMPLETE, $500 | COMPLETE, $500 |
| Synchronous execution arrives before managed FPX returns | `Unbound funded FPX`, FAILED, $0 | Same retained §3.6 conservative MEDIUM refusal |

### RFF1b §§5.2–5.6 (all 42 v2 histories preserved)

`RFF1b.cs` runs all 21 histories in both directions (42 total), verifying exact internal balances before CSV rounding and immediate failure latching:

| Case (`long-` / `short-` in `receipts/review/`) | Observation and result in both directions |
| --- | --- |
| `split-payout` | 3 micros at 20,000; exit 2 at +39.25 pts and 1 at +39.50 pts. Exact $230 net, $4,600, COMPLETE, $500. |
| `split-cap` | 13 micros at 20,000; exit 12 at +12.50 pts and 1 at +13.00 pts. Exact $300 net; 2nd entry blocked at day cap; $4,670, COMPLETE, $570. |
| `different-cancel`, `different-fill` | Different ID on same signal reports Cancelled 0 or executes -> `Conflicting funded entry`, FAILED, $0. |
| `sync-conflict`, `sync-match` | Synchronous independent-ID cancellation fails; matching same-ID alias settles for COMPLETE, $500. |
| `null-entry`, `bad-name`, `bad-instrument`, `bad-action`, `bad-quantity` | `Unconfirmed funded entry`, FAILED, $0 even after later clean cancellation. |
| `throw-entry` | Failure latches before original submission exception propagates; FAILED, $0. |
| `cancel-average`, `part-zero`, `cancel-all`, `part-all`, `reject-all` | `Conflicting funded fill count`, FAILED, $0 even after later clean reports. |
| `return-filled`, `clean-alias` | Cancelled 0 callback with returned Filled 1 object fails (`FAILED, $0`); matching same-ID cancellation settles (`COMPLETE, $500`). |
| `throw-fpx` | Throwing exit latches failure before propagating; later protective fill still yields FAILED, $0. |
| `partial-entry` | 1 of 3 fills then Cancelled 1 leaves `pen` set -> `Ambiguous historical partial fill`, FAILED, $0 (**RFF2 §3.6 retained unchanged**). |

### Historical target evidence — R133 + R135 / RFF2 §3.1 (38 histories, 0 known gaps)

`Limits.cs` runs all 19 v2 cases in both directions (38 total). All 20 inherited R133 disputes AND all 14 R135 §3.3 / RFF2 §3.1 disputes now withhold settlement (`FAILED, final settlement withheld`, $0); all 4 clean controls (`clean` and `late-match`, both sides) settle for $500:

| Group (`limit-long-` / `limit-short-`) | Cases | V2 | V3 |
| --- | --- | --- | --- |
| Clean controls (4) | `clean`, `late-match` | COMPLETE, $500 | COMPLETE, $500 |
| Inherited R133 disputes (20) | `exec-cancel`, `overfilled`, `partial-zero`, `terminal-average`, `alias-limit`, `callback-limit`, `nonfinite`, `market`, `through`, `position` | FAILED, $0 | FAILED, $0 |
| R135 §3.3 / RFF2 §3.1 disputes (14) | `late-strict`, `temp-qty`, `temp-id`, `temp-signal`, `temp-action`, `final-limit`, `final-type` | **KNOWN GAP ($500)** | **PASS — FAILED, $0** |

### RFF2 §§3.2–3.5 and inherited v41 R137 §3.3 (62 new histories)

`RFF2.cs` exercises 31 scenarios in both directions (62 histories total: 52 adverse settlement refusals, 2 nonreference floor blocks and 8 clean payout controls):

| Section | Case (`rff2-long-` / `rff2-short-`) | Constructed condition | V3 result (both sides) |
| --- | --- | --- | --- |
| RFF2 §3.2 | `disappear-entry` | Synchronous Cancelled 0 callback, returned entry shows Filled 1 with nonzero avg, then reverts to Cancelled 0 before next callback | FAILED, $0 |
| RFF2 §3.2 | `disappear-fpx` | Same disappearing contradictory managed return on FPX followed by clean target fill | FAILED, $0 |
| RFF2 §3.2 | `working-fpx-fill`, `working-fpx-avg` | Working FPX alias temporarily shows `Filled=1` or nonzero average during `OnPositionUpdate`, then reverts before Cancelled 0 | FAILED, $0 |
| RFF2 §3.3 | `split-bad-mid` | 3-micro split-payout: `PartFilled 2` reports intermediate average 10 points off; final `Filled 3` average corrected | FAILED, $0 |
| RFF2 §3.3 | `split-flip-mid` | 3-micro split-payout: `PartFilled 2` reports wrong average then corrects it on a second `PartFilled 2` callback | FAILED, $0 |
| RFF2 §3.3 | `split-nonfinite-mid` | 3-micro split-payout: `PartFilled 2` reports `double.NaN` average; final `Filled 3` corrected | FAILED, $0 |
| RFF2 §3.4 | `target-market-nolimit` | Profit target reported as `OrderType.Market` with `LimitPrice=0` throughout settlement | FAILED, $0 |
| RFF2 §3.4 | `target-nolimit` | Profit target reported as `OrderType.Limit` with `LimitPrice=0` throughout settlement | FAILED, $0 |
| RFF2 §3.4 | `target-weaker-limit` | Single complete entry fill; profit target reports limit 1 tick weaker than `epx + pSide * pTg * TickSize` | FAILED, $0 |
| RFF2 §3.4 | `stop-clean` (control) | Day 20 earns $250 then takes a -$10 stop (`StopMarket`), reaching $4,610 (payable $510) | COMPLETE, $510 |
| RFF2 §3.4 | `stop-as-limit`, `stop-temp-limit` | Exact `stop-clean` fixture with Stop reporting `OrderType.Limit` (persistently or transiently while Working) | FAILED, $0 |
| RFF2 §3.4 | `entry-as-limit`, `entry-temp-limit` | Managed market entry returned as `OrderType.Limit` (persistently or reverted to `Market` immediately after return) | FAILED, $0 |
| RFF2 §3.4 | `entry-blank-id`, `entry-space-id` | Entry carries `""` or `"   "` order ID throughout lifetime with same reference retained | FAILED, $0 |
| RFF2 §3.4 | `multi-entry-clean` (control) | 2-micro entry filled as 1 @ 20,000 + 1 @ 20,001 with two per-execution targets (`+60` pts each -> $4,606, payable $506) | COMPLETE, $506 |
| RFF2 §3.5 | `off-grid-exit`, `off-grid-entry` | Exit or entry execution one-half tick (`0.125`) off the MNQ quarter-point grid | FAILED, $0 |
| RFF2 §3.5 | `exit-before-entry` | Same-day exit timestamp 1 minute before `entryTime` (verifies retained v39 check) | FAILED, $0 |
| RFF2 §3.5 | `early-secondary` | Final date receives only an early secondary bar (10:00 CT) instead of `sessionEnd` (16:00 CT) | FAILED, $0 |
| RFF2 §3.5 | `nonref-floor-block` | `TrailingDrawdown=400`, `FloorLock=5000`; $4,600 balance ratchets floor to $4,200; $500 payout blocked (`4100 <= 4200`) | COMPLETE, $0 (`x=4600`, `floor=4200`) |
| RFF2 §3.5 | `nonref-floor-allow` (control) | `TrailingDrawdown=400`, `FloorLock=4000`; floor locks at $4,000; $500 payout leaves $4,100 > $4,000 | COMPLETE, $500 (`x=4100`, `floor=4000`) |
| R137 §3.3 | `r137-full-clean` (control) | Nonterminal Working alias and callback report full quantity 1 with matching average `px` | COMPLETE, $500 |
| R137 §3.3 | `r137-alias-avg`, `r137-arg-avg`, `r137-nonfinite-avg` | Preterminal Working alias/callback reports wrong (`px + 0.25`) or `NaN` average at full quantity 1, then corrects | FAILED, $0 |
| R137 §3.3 | `r137-oco-temp`, `r137-oco-changed` | Alias temporarily supplies nonempty OCO `"temporary"` while stored OCO is empty, then reverts or switches to `"final"` | FAILED, $0 |
| R137 §3.3 | `r137-early-market` | Target alias temporarily reports `OrderType.Market` before first positive limit arrives | FAILED, $0 |

## Sizing, selection, export protection and simulated startup

All v2 checks in `Checks.cs` and `Startup.cs` are preserved unchanged and pass on v3:

- **Sizing (`Checks.cs`):** Both sides at `FloorLock` 100 and 250 (below lock 6 micros vs v33 control 8; at/above lock 8; $300 day cap refusal; $127 vs $126 room; 40-micro ceiling; night disabled; open and midday stop/target bounds).
- **Properties & isolation (`Checks.cs`):** Reflection verifies 27 `[NinjaScriptProperty]` properties and private read-only `Funded` / `FundedVersion` getters; `DEMO-1` isolation preserves six sentinel files per sibling directory (`FastEval50K`, `FastPass50K`), writes `FastFunded50K/DEMO_1.*`, logs `FastFunded50K v3, module <id>, Calculate=OnBarClose` in DataLoaded and immediately before `startup`, verifies empty-`DrillOnly` deferral/clearance, manual switch gate latch and scheduled drill refusal (`Funded=false`).
- **Export protection (`Startup.cs`):** All 64 invalid explicit `TradeLogPath` attempts (9 non-CSV suffixes absent/existing across all 3 roots + 5 CSV path forms under each evaluation root) fail before either writer opens; both mixed-case `.CsV` controls succeed.
- **Startup simulations (`Startup.cs`):** All 15 startup fixtures pass (five RFF1b §5.7 first-start refusals, clean fresh start, same-day $300 cap, next-day rollover & ratchet, $350 STUCK vs $400 allowed, evaluation-mode and preset-10 record rejection, post-startup status/price getter failure latches, and cash-only calibration refusal).

These offline checks cover the v3 funded historical delta and inherited startup/isolation fixtures. Ordinary live funded multi-micro operation (RFF2 §§4–5), installed NinjaTrader callback ordering and Windows file-sharing semantics remain unverified.
