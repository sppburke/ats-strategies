# FastPass50K v34 offline scenarios

**Both v34 builds passed all 762 R124 groups and 7,164 assertions.** All v33 callback, startup, R122 and supplemental cases passed with their maintained expectations. The complete ordinary and instrumented callback result logs each match their v33 archive. Both builds passed the overnight 3 + 4 + 2 sequence.

[Strategy](FastPass50K.cs) · [R124](R124_thirtieth_review.md) · [Changes](CHANGES.md) · [Analyzer](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness and receipts](v34_harness.zip)

## R124 comparison

The harness reconstructs the review's scenarios from the written sequences. It uses the real strategy callbacks, controlled offline NinjaTrader services, scratch files, the strategy timer entry point and getter callbacks. The instrumented run adds the inherited hooks to a scratch copy. These counts describe the maintained harness. The reviewer's in-memory test code was unavailable.

The new scheduled cases use the December 16, 2026 18:30 Chicago bar for trading date December 17. The normal baseline has $50,565.08, nine terminal orders, five historical executions and no position. Each new drill reserves one micro with a 40-tick stop, 80-tick target and ten-minute hold. Sets of 16 combine long and short, synchronous and later entry reports, calibration and verified fees, and two leg, ID or visibility variants. Verified-only sets have eight combinations. The verified fixture uses $0.94 entry debit and $1.88 round turn with zero execution commissions. Calibration uses −1 for both settings. The test inputs do not verify actual fees.

| R124 section | v33 adverse | Seventh sample absent on v33 | v33 passed | v34 passed per build | v34 checks per build |
| --- | ---: | ---: | ---: | ---: | ---: |
| §2.1 Services | 64 | 16 | 32 | 112 | 832 |
| §2.2 Exit authorization | 48 | 32 | 48 | 128 | 1,360 |
| §2.3 Entry cancellation | 40 | 0 | 16 | 56 | 392 |
| §2.4 Earlier entry | 32 | 0 | 32 | 64 | 400 |
| §2.5 Earlier shared FPX | 48 | 0 | 16 | 64 | 1,168 |
| §2.6 Protective disputes | 64 | 0 | 32 | 96 | 1,024 |
| §2.7 A Other instrument | 16 | 0 | 16 | 32 | 160 |
| §2.7 B Attachment-only identity | 32 | 0 | 16 | 48 | 256 |
| §2.7 C and §2.8 A Retained execution | 72 | 0 | 32 | 104 | 808 |
| §2.8 C Entry balance | 8 | 0 | 8 | 16 | 72 |
| §2.8 D Verified commitment | 16 | 0 | 8 | 24 | 272 |
| §3.3 Funded v10 | 2 | 0 | 6 | 8 | 46 |
| §4 Reopen, handoff and scheduled session | 0 | 0 | 10 | 10 | 374 |
| **Total** | **442** | **48** | **272** | **762** | **7,164** |

The v33 negative control reached the expected first difference in 490 cases. Of these, 48 depend on a seventh quote that v33 never requests. The other 442 reproduced a disputed action or missing loss latch. The 272 shared passes include clean releases and existing conservative behavior. `matrix124.py` verifies each title, first difference and total. The two v34 result logs match byte for byte. See `receipts/review.log`, `v33-r124.log`, `v34-r124.log` and `hooked-r124.log`.

### Decisions and clean controls

1. **Service loss.** Unavailable prices during exit, a throwing price getter during exit and unavailable prices during zero-fill commitment each caused 16 disputed later actions on v33. V34 retained all three losses through subsequent healthy audits and preserved active markers. A throwing flat audit also latched loss. Sixteen further failures after quote seven stopped dispatch. Healthy exits and clean zero-fill retirements still completed.
2. **Cash and protection.** Cached cash moved from $50,564.14 to the $50,543.20 completed-stop balance during quote six, on first dispatch and after a clean refusal. All 32 requests were withheld. During the historical commission read following quote six, eight stop or target touches and eight independent Filled rows prevented dispatch. Cash movement or an independent fill during quote seven also blocked all 32 attempts. The §2.8 B inspection refreshed evidence without another historical fee query. Inside-bracket controls submitted once, including retries. A temporary target touch cleared after the market moved back inside without further contrary evidence.
3. **Entry cancellation.** A debit event or invalid USD CashValue event during the last service getter and a cached debit during the later historical fee check blocked cancellation of a Working zero-fill entry. The marker stayed in place. Unchanged evidence allowed one cancellation and then terminal cleanup.
4. **Earlier entry.** A same-ID callback replaced the handle. The earlier object showed Cancelled 0 with a missing or changed ID off the account list, or Working with a blank ID while shared. After restoration the object could not corroborate its own terminal report. Each independent Cancelled 0 row released the reservation. Intact identity and confirmed aliases still retired.
5. **Earlier FPX.** The first FPX remained the account row after a second managed reference bound. ID loss or replacement before or after terminal acknowledgment, or disappearance of the disputed row, blocked a retry beyond 30 seconds. Each matching independent terminal row released exactly one retry. Clean shared rows remained usable.
6. **Protective evidence.** An earlier shared leg lost OCO, a Working shared leg temporarily changed quantity or price before both legs cancelled, or an earlier settled leg changed quantity while absent and returned as account evidence. Restoration and absence could not release the block. Independent corroboration allowed one timed or shortage exit. Clean protection and clean terminal shortage controls passed.
7. **Exposure and historical identity.** A foreign position seen only during position capture kept the zero-fill marker after it disappeared. A flat foreign row allowed retirement. With the historical entry absent from Orders but attached to three executions, reuse of its ID blocked retirement and reuse of its OCO blocked exit. Fresh identity passed.
8. **Retained execution and fees.** While a prior execution was absent, changing its price, quantity, ID or attachment during a position callback blocked the later FPX despite restoration. The unchanged original passed. An amended original commission outside the collection or an amended replacement in the collection blocked verified retirement. Equal replacement fees passed. The inherited fee cases include unreadable, nonfinite and calibration controls.
9. **Final entry and commitment.** All eight cache changes during the final historical entry fee inspection prevented entry with the marker installed. At verified commitment, eight current-commission changes and eight balance changes during the second historical fee inspection prevented marker replacement. The harness checks the existing final-fee reason and two historical reads during installation. Unchanged entries and settlements passed.
10. **Funded retry.** In both directions the reused silent retry and distinct silent retry withheld payout. An actually filled distinct retry paid $500, leaving $4,100. V33 paid the disputed $500 with the reused ID. A synchronous historical execution before return still failed with `Unbound funded FPX`. See the [funded controls](ANALYZER.md).
11. **Wednesday session.** Ten date-adjusted runs verified format-9 rollover, two advancing audits, manual handoff, shutdown, lock release, fresh empty restart and a scheduled long micro. Stop, improved target, timed exit, refused first request with retry and missing-pair emergency were exercised with each fee setting. Filled calibrations held with `commission unverified` and retained the marker. Verified outcomes reconciled with the fixture cash.

## Retained v33 suites

| Exercise | Groups passed | Assertions | Permutations | Unexpected failures |
| --- | ---: | ---: | ---: | ---: |
| Ordinary callbacks | 10,741 | 93,277 | 360 | 0 |
| Instrumented callbacks | 10,779 | 93,444 | 360 | 0 |
| R122 ordinary | 472 | 4,648 | — | 0 |
| R122 instrumented | 472 | 4,648 | — | 0 |
| Startup | 72 | 566 | — | 0 |
| Seven supplemental suites | 159 | 1,554 | — | 0 |

The maintained callback builds preserve all v33 titles, actions, mutations and assertion counts. Five successful quote-count expectations in R91–R94 advanced from six to seven, as did the successful R122 count. Earlier vetoes still require the original read counts. The original v33 drivers reproduced both v33 receipts. Running those drivers unchanged on v34 yielded exactly 14 expected quote-count mismatches per build, split 2, 6, 2 and 4 across R91–R94. See `verify.log`, `cases.log`, `injected.log`, `prior.log` and `original-*.log`.

R122 retained 288 adverse sequences including 32 delayed executions and 184 clean cases. Its v32 control reproduced all 288 expected differences. Both v34 result logs matched the v33 receipt. The supplemental group/check counts were R102 9/93, R103 6/89, R104 18/154, R105 32/372, R106 14/160, R108 34/322 and R111 46/364. These include identity, shutdown, restart, historical evidence and final decision timing. See `control.log`, `*-r122.log` and `supplement.log`.

### Startup and log compatibility

The [17:25](evidence_1215/1215_sr_abort_172848.txt) and [20:36](evidence_1215/1215_sr_diag_stop_204059.txt) December 15 starts reported connected services and later Connecting / Connecting. The original live object values at callback time remain unknown. The fixture supplied connected object values. Both v31 controls reproduced HOLD. The original 24 v32 cases also passed. V34 ran those 24 cases with the inherited v33 expectations and all 48 additional R122 startup groups.

Only an empty drill-only start could defer the exact pair before sampling. Scheduled starts remained ineligible. Tests covered stale and nested dispatch, shutdown, failed samples, getter exceptions, service and binding changes, marker retention, manual handoff and a missed scheduled bar. A successful first timer check remained necessary before authorization.

The unmodified [evening grammar](evidence_1215/log_grammar.py) accepted 86 v34 updates and seven clearances, including four getter-failure diagnostics. The bodies matched v33 in order. No malformed lines, trading forms, event candidates, forbidden normalized text or second timestamps occurred. The v34 identifier passed the same checks. R104 verified one DataLoaded Print and one live identifier immediately before startup for empty and scheduled runs. See `startup.log`, `connection-notes.log`, `v32-connection-notes.log` and `supplement.log`.

### Overnight 3 + 4 + 2

Both builds passed **32 groups and 312 assertions each**. At 01:00 Chicago, three entry executions raised cumulative fills to three, seven and nine micros. Both directions, synchronous and later delivery and equal and staggered prices were exercised.

| Exercise | Per build | Observed result |
| --- | ---: | --- |
| R92 complete | 8/8 | Three OCO pairs, 9/9 coverage and one correctly sided nine-micro FPX |
| R92 temporary gap | 8/8 | Second stop lacked OCO for one audit. Exit stayed blocked and the marker remained after restoration. |
| R97 cleanup and restart | 16/16 | One nine-micro close, six protective cancellations, cash confirmation, retirement and clean restart |

Gross was $90 with equal prices and $86 when staggered. Eight restart cases used zero fees and eight used $0.94 per micro per side, totaling $16.92. Modeled cost was $18. Confirmed and modeled profit and daily P&L survived restart.

## Additional controls and limits

- The four FPX modes each ran 16 variants. Request counts at dispatch and three later intervals were 1,1,1,1 for contradictory, outstanding and null requests and 1,2,2,2 after clean refusals. The exhaustion notice is unchanged. See `ceiling.log`.
- The v13–v32 negative controls reproduced their archives. The v13 comparison retained six known delayed-completion differences per build. Title checks covered v14–v33. The v25 fixture replay checks the original 16 ordinary and 28 instrumented differences and 6,832 and 6,870 passes with corrected inputs. See `legacy.log`, `prefixes.log` and `fixtures.log`.
- All six inherited funded probes ran with the updated reuse expectation. The 16 intermediate-cash probes still include four premature retirements with an incorrectly verified zero. The nine synthetic CSVs and five evaluation files matched v33. See `limits.log` and [Analyzer](ANALYZER.md).

These tests establish decisions under the offline service model. Sampling remains non-atomic. The two-request limit cannot prevent a competing fill or reversal. Installed callback ordering, Windows locking, provider replay, contention, partial fills and multiple-pair qualification remain separate work under R124 §2.9. Installed compilation, module verification, flat qualification and a clean scheduled start are still required before exposed calibration. Verified observations also require completed calibration and independent fee reconciliation.
