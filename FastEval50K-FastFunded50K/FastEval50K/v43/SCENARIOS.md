# FastEval50K v43 offline scenarios

**All 520 new cases passed with 2,872 assertions.** Both complete corrected callback runs matched their v42 receipts byte for byte. The 195 reconstructed Wednesday cases produced identical v42 and v43 logs.

[Harness](v43_harness.zip) · [Source changes and literal audit](CHANGES.md) · [Historical replay](ANALYZER.md) · [Recovery](RECOVERY.md)

## New cases

`Round43.cs` uses the offline strategy driver, real strategy callbacks, mutable API substitutes and local state files. The last column counts cases where untouched v42 did not meet the new assertion. Some exercise the same condition in different configurations. See `receipts/round43.log` for the passing cases and `receipts/comparison.log` for the comparison by name.

| Section | Cases | Checks | Evidence and expected behavior verified in v43 | Different on v42 |
| --- | ---: | ---: | --- | ---: |
| R143 §3.1 | 24 | 128 | Two separate same-price entries. A target or stop filled while its sibling worked. A delayed or cancelled second pair withheld the competing exit even after the shortage interval. Cancelling the first sibling with the other pair intact released exactly one unit. | 16 |
| §3.2 | 32 | 152 | Callback-only CancelPending, CancelSubmitted and Unknown evidence survived later Working reports. Touching the executable stop quote before the target arrived kept the veto after price recovery. A Working control and a quote one tick inside allowed the timed exit. | 24 |
| §3.3 | 20 | 84 | An earlier visible entry or stop vanished before its zero-fill cancellation. The next reservation was refused. Continuously visible rows and a never-listed callback-only cancellation allowed re-entry. | 8 |
| §3.4 | 40 | 200 | One plus two filled. Delayed one-to-three position reports, distinct prices and lagging arguments preserved a zero close count and a three-unit exit. A true reduction, flat report, non-prefix size, wrong side or excess blocked dispatch. | 16 |
| §3.5 | 32 | 260 | Three to two to one, an early reduction and an object ahead of its callback allowed the exact residual retry after 30 seconds. A lone reduction awaited execution evidence. Growth, terminal resizing and ambiguous distinct prices blocked release. A third request stayed blocked. | 16 |
| §3.6 | 44 | 224 | First unchanged Working or Accepted objects gained IDs and groups on the stop, target or both. Timed exit and clean target retirement succeeded. Another object, conflicting group, changed price, absent ID or later withdrawal withheld dispatch. | 20 |
| §3.7 | 84 | 524 | A credited target, improved target, stop or fee-backed posting released a two-unit exit when the sibling settled. A one-of-three round trip with cash before sibling cancellation released exactly one cancellation of the residual two and retired cleanly. Early, cache-only, event-only, split, reversed, wrong or unverified amounts, excess or amended fees, extra executions and outstanding siblings kept the veto. | 24 |
| GOLIVE §2 C2 | 204 | 1,176 | Verified entry debits of zero, 0.94 and the full 1.88 per micro with zero reported commission reconciled. Timed exits and protective fills were exercised. The default −1 required matching reported charges. Unverified charges, tiny and larger nonzero commissions in cash-only mode, overlapping losses, inconsistent debits, early or missing events and invalid settings were rejected or retained recovery. | 132 |
| C3 | 12 | 30 | Single zero, leading zero and long all-digit names latched the exact refusal before any file or managed call. DEMO1, an alphabetic suffix and full-width digits exercised the strict ASCII boundary. | 6 |
| C5 | 28 | 94 | Fresh and previously saved starts with zero or NaN cash waited without trading or saving. Valid cash at 59 seconds released reconciliation. Expiry at 61 seconds through the timer and directly through reconciliation latched refusal. Finite discrepancies before or after a wait failed. Immediately valid cash was the control. | 20 |
| **Total** | **520** | **2,872** | **520 passed on v43. 238 passed on v42.** | **282** |

The R143 rows cover ordinary types 2 and 3 in both directions. C2 covers types 1, 2 and 3 in both directions and both evaluation and funded configurations. C3 and C5 use both configurations. The wait tests advance the elapsed time of the existing stopwatches. All cash values are synthetic inputs. No fee setting was inferred for the installation.

## Inherited cases

All 163 entries in the supplied v42 manifest verified before extension. [R143 §2](R143_thirty-ninth_review.md) accepts all twenty historical expectation changes. The unmodified `fixtures42.py` applies those corrections only to working copies. The two original negative receipts are archived as `receipts/original-cases.log` and `receipts/original-injected.log`. The audit checks their exact bytes against the supplied archive, the 14 direct differences, the six additional instrumented differences and every other PASS line. The [v42 scenario notes](v42_SCENARIOS.md) describe the original inputs. No new expectation changes were made.

| Exercise | Groups | Assertions | Verification |
| --- | ---: | ---: | --- |
| Corrected callbacks | 10,741 | 93,277 | PASS, 360 permutations |
| Corrected instrumented callbacks | 10,779 | 93,444 | PASS, 360 permutations |
| Multi42 | 520 | 2,356 | PASS |
| Boundary42 | 136 | 584 | PASS |
| Startup | 72 | 566 | PASS, 86 diagnostics and 7 clearances passed grammar |
| R122 | 472 | 4,648 | PASS in each build |
| R124 | 762 | 7,164 | PASS in each build |
| R126 | 702 | 5,743 | PASS in each build |
| R128 | 922 | 7,773 | PASS in each build |
| R130 | 1,143 | 7,670 | PASS in each build |
| R131 | 886 | 6,494 | PASS in each build |
| R133 | 782 | 6,600 | PASS in each build |
| R135 | 908 | 8,542 | PASS in each build |
| R137 | 700 | 6,078 | PASS in each build |
| Supplemental R102–R111 | 159 | 1,554 | PASS |
| Historical delivery | 4 | 16 | PASS in each build, known duplicate behavior preserved |
| Reconstructed Wednesday | 195 | 2,921 | PASS on v42 and v43 |

`reviews.log` lists the direct and instrumented reviews. The six funded and sixteen intermediate cash observations in `limits.log` reproduced with zero unexpected outcomes. A false verified zero can still accept intermediate gross cash before a later fee. The duplicate delivery and historical synchronous exit limitations remain described in [ANALYZER.md](ANALYZER.md).

### Calibration and boundaries

The supplied `Evening42.cs` reconstruction runs unchanged on both sources. Three handoffs check rollover to December 17, the 17-key record, the manual gate, restart and three exit paths. The remaining 192 combinations cover direction, synchronous or later delivery, sibling order, debit timing, history representation and stop, improved target or timed exit. The starting fixture has nine orders, five executions and 50,565.08 cash. It leaves the completed unverified drill marked for reconciliation. This is the reconstructed matrix from v42. The independent R140 executable was unavailable.

The R94 invalid drill settings and R130 unavailable drill cash checks remain intact. The changes to existing driver selectors identify v43 and the fresh v42 baseline. The harness generates instrumented source only in scratch space. The test doubles cannot establish installed-provider delivery, Windows sharing behavior or the installed NinjaTrader module identity.
