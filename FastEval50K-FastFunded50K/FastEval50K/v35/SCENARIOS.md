# FastEval50K v35 offline scenarios

**The ordinary and instrumented builds each passed 702 R126 groups and 5,743 assertions.** The same tests exposed 493 differences on unmodified v34. Both v35 builds reproduced the complete v34 callback, R122 and R124 result logs byte for byte. Each passed all 32 overnight cases.

[Strategy](FastEval50K.cs) · [R126](R126_thirty-first_review.md) · [Changes](CHANGES.md) · [Analyzer](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness and receipts](v35_harness.zip)

## R126 results

`R126.cs` implements the written sequences using the inherited offline services, simulated getter callbacks, strategy callbacks and scratch files. The second build also uses the existing hooks on a temporary strategy copy. `matrix126.py` checks every title in order, the specific first failed assertion on v34, the shared controls, the v35 totals and the two v35 logs against each other. The 493 differences below are deliberate negative controls. They include additional variants of the review cases.

| Case | v34 adverse | v34 passed | v35 passed per build | v35 assertions per build |
| --- | ---: | ---: | ---: | ---: |
| §2.1 Idle and reservation cash | 51 | 18 | 69 | 350 |
| §2.2 Final entry | 80 | 16 | 96 | 480 |
| §2.3 Cancellation | 64 | 16 | 80 | 560 |
| §2.4 Timed FPX and retry | 128 | 32 | 160 | 1,600 |
| §2.5 Earlier terminal entry | 16 | 16 | 32 | 192 |
| §2.6 Earlier shared FPX | 16 | 16 | 32 | 560 |
| §2.7 Protective callback | 32 | 16 | 48 | 432 |
| §2.8 Detached historical order | 16 | 16 | 32 | 320 |
| §2.9 A Zero-fill retirement | 48 | 32 | 80 | 464 |
| §2.9 B Verified settlement | 32 | 24 | 56 | 672 |
| §3.3 Funded v10 | 10 | 6 | 16 | 110 |
| Rename and separate folders | 0 | 1 | 1 | 3 |
| **Total** | **493** | **209** | **702** | **5,743** |

See `receipts/r126.log`, `v34-r126.log`, `v35-r126.log`, `hooked-r126.log` and both `*-idle.log` files in the archive. The review's in-memory implementation was unavailable. These are the maintained harness results.

### Test setup

The scheduled cases use the December 16, 2026 18:30 Chicago bar for trading date December 17. Each reserves at most one micro with a 40-tick stop, 80-tick target and ten-minute hold. Starting cash is $50,565.08. The usual history contains nine terminal orders and five executions. The final fee controls also use an empty history.

Sets of 16 cover both directions, synchronous or later entry reporting when submitted, two fee configurations, and a second variant such as stop versus target, missing versus changed ID or entry visibility. Verified-only sets have eight combinations. Calibration sets both fee properties to −1. The verified cash-only fixture uses $0.94 at entry, $1.88 round turn and zero execution commissions. These are test inputs. Independent fee reconciliation remains necessary.

### Observed decisions and clean controls

1. **Idle and pre-entry cash.** With empty DrillTimes, a cached $0.94 debit, a debit event with unchanged cache and an invalid USD CashValue event each produced one HOLD and held heartbeats. Unchanged cash and a matching event stayed unheld. A $50,564.14 event with $50,565.08 cached before the scheduled bar prevented all 16 entries before reservation. A debit or invalid event during the pre-reservation Simulation check prevented all 32 submissions after marker installation. Matching events allowed entry and clean zero-fill retirement.
2. **Entry authorization.** After the ninth active cash read the last service inspection moved bar age from 119.99 to 120.01 seconds, reduced cached cash, made position nonflat, added an unexpected execution or changed the Simulation option name. Each variant withheld 16 entries. The exact 120-second boundary allowed one entry per control.
3. **Cancellation.** At the 30-second threshold the third service inspection in RequestEntryCancellation exposed Filled 1 on the managed handle, a cached entry debit, an account execution or an execution during an intervening position callback. All 64 withheld cancellation and retained the marker on the next audit. Clean Working entries received one cancellation and retired on Cancelled 0.
4. **FPX.** After quote seven, cached closing cash, flat positions, a separate Filled protective row, an account execution or a protective fill captured during a position callback prevented all 80 initial requests. The captured row returned to Working before the decision. Cash, row and execution variants after a clean refusal prevented another 48 retries. No disputed request consumed an attempt. Controls retained seven quotes and dispatched one initial exit or one retry, then followed the expected calibration or verified settlement path.
5. **Acknowledged entry.** The current same-ID handle acknowledged Cancelled 0 while a separate row remained Working. After removing that row, a position update observed the older detached terminal handle with a missing or changed ID. Restoring it as both report and account evidence left 16 markers. A separate matching terminal row released each. Intact handles and the inherited synchronous alias controls passed.
6. **FPX account snapshot.** After the first capture and before the later account snapshot, the older shared refusal lost or changed its ID. The restored reference could not release a retry after 30 seconds. An independent Cancelled 0 row released exactly one retry in each case. Intact shared refusals also allowed one retry.
7. **Protective callback.** A Working callback supplied quantity two or a one-tick price change while the shared object remained correct. Both legs then cancelled at original terms. All 32 shortage exits remained blocked through removal of the disputed object. Each separate matching terminal row released one exit. Clean cancellations also allowed one exit.
8. **Detached history.** The prior manual Cancelled 0 order left the collection. During a position update its quantity changed to two. Restoration and reinsertion left the amendment unresolved and withheld the timed exit. Identical removal and return without amendment allowed dispatch.
9. **Zero-fill commitment.** At the last service inspection, a cached entry debit, nonflat position or new execution prevented retirement in 16 cases each. The durable marker remained byte-identical. Loss of price service also blocked commitment. All 16 healthy zero-fill controls retired.
10. **Verified commitment.** Cached balance changes, current commission amendments and a transient retained historical execution price change during position capture each blocked eight retirements. Eight additional current-fee amendments with no history also blocked retirement. Service failures kept the marker. Clean controls retired with −$1.88 confirmed profit. Both versions read the selected current fee six times during installation with history and four times without history.
11. **Funded v10.** The long and short controls used a $2,000 reserve, $4,370 prior profit and $230 final trade. A distinct retry with a nonzero terminal average or contradictory Filled 1 alias withheld payment. So did isolated alias quantity, state and average conflicts. A clean Cancelled 0 retry followed by a protective target paid $500. A silent retry withheld payment. The synchronous execution still failed with `Unbound funded FPX`. See [Analyzer](ANALYZER.md).
12. **Separate folders.** With an old record, log, lock, heartbeat and manual switch in the other folder, FastEval50K initialized its own clean baseline. A blank TradeLogPath created the chain CSV in FastEval50K. All five old files remained unchanged.

### Separate R126 §3.1 delivery controls

In four further groups and 16 assertions per build, single delivery produced one one-micro trade. A repeated historical entry execution doubled the ledger and suppressed the trade row. This inherited evaluation limitation reproduced for both sides on v34 and both v35 builds. See `delivery.log` and [Analyzer](ANALYZER.md).

## Retained v34 cases

| Exercise | Groups passed | Assertions | Permutations | Unexpected failures |
| --- | ---: | ---: | ---: | ---: |
| Ordinary callbacks | 10,741 | 93,277 | 360 | 0 |
| Instrumented callbacks | 10,779 | 93,444 | 360 | 0 |
| R122 ordinary | 472 | 4,648 | — | 0 |
| R122 instrumented | 472 | 4,648 | — | 0 |
| R124 ordinary | 762 | 7,164 | — | 0 |
| R124 instrumented | 762 | 7,164 | — | 0 |
| Startup | 72 | 566 | — | 0 |
| Seven supplemental suites | 159 | 1,554 | — | 0 |

R122 retained 288 adverse sequences and 184 controls. R124 retained 442 adverse results, 48 missing seventh samples on v33 and 272 shared passes. All ten Wednesday R124 session exercises ran through rollover, handoff, restart and scheduled dispatch. Each filled calibration retained the marker with `commission unverified`. Verified fixtures reconciled. The seven supplemental suites covered R102, R103, R104, R105, R106, R108 and R111. See `verify.log`, `control.log`, `review.log` and `supplement.log`.

### Startup and log compatibility

The [17:25](evidence_1215/1215_sr_abort_172848.txt) and [20:36](evidence_1215/1215_sr_diag_stop_204059.txt) December 15 starts reported connected services and later Connecting / Connecting. The original live object values at callback time remain unknown. The fixture supplied connected object values. Both v31 controls reproduced HOLD. The original 24 v32 cases also passed. V35 ran those 24 cases with the inherited v33 expectations and all 48 additional R122 startup groups.

Only an empty drill-only start could defer the exact pair before sampling. Scheduled starts remained ineligible. Tests covered stale and nested dispatch, shutdown, failed samples, getter exceptions, service and binding changes, marker retention, manual handoff and a missed scheduled bar. A successful first timer check remained necessary before authorization.

The unmodified [evening grammar](evidence_1215/log_grammar.py) accepted 86 v35 updates and seven clearances, including four getter-failure diagnostics. The bodies matched v34 in order. No malformed lines, trading forms, event candidates, forbidden normalized text or second timestamps occurred. The v35 identifier and the recorded idle and final-fee fault messages also passed, allowing the existing HOLD wrapper. R104 verified one DataLoaded Print and one live identifier immediately before startup for empty and scheduled runs. See `startup.log`, `connection-notes.log`, `v32-connection-notes.log` and `supplement.log`.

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
- The original v33 callback drivers reproduced both v33 logs. With only the name adapted for v35, their old quote counts produced the same 14 expected differences per build across R91–R94. See `prior.log` and `original-*.log`.
- The v13–v32 negative controls reproduced their archives. The v13 comparison retained six known delayed-completion differences per build. Title checks covered v14–v34. The v25 fixture replay checks the original 16 ordinary and 28 instrumented differences and 6,832 and 6,870 passes with corrected inputs. See `legacy.log`, `prefixes.log` and `fixtures.log`.
- All six inherited funded probes ran with the updated reuse expectation. The 16 intermediate-cash probes still include four premature retirements with an incorrectly verified zero. The nine synthetic CSVs and five evaluation files matched v34. See `limits.log` and [Analyzer](ANALYZER.md).

These tests establish decisions under the offline service model. Sampling remains non-atomic. The two-request limit cannot prevent a competing fill or reversal. Installed callback ordering, Windows locking, provider replay, contention, partial fills and multiple-pair qualification remain separate work under R126 §2.10. Installed compilation, module verification, flat qualification and a clean scheduled start are still required before exposed calibration. Verified observations also require completed calibration and independent fee reconciliation.
