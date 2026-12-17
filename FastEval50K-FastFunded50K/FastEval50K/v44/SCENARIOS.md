# FastEval50K v44 offline scenarios

**All 80 new C4 cases passed with 854 assertions. All 72 inherited startup cases passed with 566 assertions.** The five evaluation exports and six funded v10 files matched fresh runs of the approved v43 source and the archived v43 results byte for byte.

[Changes and text audit](CHANGES.md) · [Strategy](FastEval50K.cs) · [Harness](v44_harness.zip)

## First timer check

`Startup44.cs` starts a simulated DEMO instance, disables the background timer and drives the strategy's own callbacks and `WatchTick` explicitly. The four configurations are ordinary evaluation, ordinary funded v10, a scheduled drill, and an empty-schedule drill. Each receives the initial callback five simulated seconds after startup. The stub includes `ConnectionLost` so both services can report it independently.

| Cases per configuration | Total | Scenario | Required result |
| ---: | ---: | --- | --- |
| 6 | 24 | Both directions with a single pair, the [A4 sequence](evidence_a4_state_read_masked.txt), or two eligible reports before the check | The first successful timer check clears once. No HOLD. A second tick cannot clear again. |
| 1 | 4 | Both live services read `Connecting` at the first check | HOLD with the saved pair. No clearance. |
| 1 | 4 | A further pair arrives while the first timer sample is in progress | Immediate HOLD even with healthy service properties. |
| 1 | 4 | The pair arrives again after successful clearance | Immediate HOLD. The earlier clearance remains the only one. |
| 1 | 4 | The watchdog sees a disconnected price service during deferral | Immediate HOLD for unavailable services. |
| 4 | 16 | Either order or price callback reports `Disconnected` or `ConnectionLost` while deferred | Immediate HOLD even if both live properties still read `Connected`. |
| 6 | 24 | Only one callback leg says `Connecting`, or a pair arrives with either live service connecting or disconnected | Immediate HOLD without deferral. |

**Submission timing.** The clear cases probe an ordinary type 2 signal or an 18:30 drill bar, direct `SubmitLive`, a watchdog audit and `LiveReady` while deferred. The state record stays byte-identical, no reservation appears and the managed-call counter stays zero. The harness records the check phase and clearance count at each managed call. Only a fresh ordinary signal or the next 18:31 drill bar produces the sequence stop, target, entry, each with phase `Complete` and one logged clearance. The skipped drill bar never replays. Empty schedules stay idle, including on an ordinary signal.

**Loss handling.** The adverse cases verify the immediate latch, exact reason, HOLD in Output and the account log, and the held heartbeat. A healthy callback and additional ticks leave trading blocked. A new signal or due drill cannot reserve or submit. The suite distinguishes a stale event while live services stay healthy from a live pair still connecting when checked.

**Baseline control.** Applying the same 80 tests to corrected v43 produced 38 passes. The other 42 stopped precisely at the first required deferral, 14 each for ordinary evaluation, ordinary funded and scheduled drills. All 20 empty-schedule controls and all 18 immediate refusals in the other configurations passed unchanged. See `receipts/c4-43.log` and `receipts/c4-44.log`.

## Inherited coverage

Every v43 case was retained. Three startup expectations depend on the version. The two R122 trade-enabled pair cases now defer and clear. In `connection failed first tick both`, a scheduled start defers, then records one loss at the failed check. V43 recorded two losses beginning with the callback. The other 69 cases retain their expectations. The archived v43 startup result and the fresh v43 run agree.

The supplied grammar accepted 86 diagnostics and nine clearances from the inherited v44 cases, plus 176 diagnostics and 28 clearances from C4. All eight A4 reproductions match the three installed message bodies in order. The script also checks the exact sequence in both Output and the account log.

| Other v44 exercises | Groups | Assertions | Result |
| --- | ---: | ---: | --- |
| Corrected direct callbacks | 10,741 | 93,277 | Exact v43 log, 360 permutations |
| Corrected instrumented callbacks | 10,779 | 93,444 | Exact v43 log, 360 permutations |
| Round43 | 520 | 2,872 | Matches fresh and archived v43 |
| Multi42 | 520 | 2,356 | Exact v43 log |
| Boundary42 | 136 | 584 | Exact v43 log |
| Wednesday calibration | 195 | 2,921 | Matches fresh and archived v43 |
| R122, R124, R126, R128, R130, R131, R133, R135, R137 | 7,277 | 60,712 | Per build, direct and instrumented logs match v43 |
| Supplements R102–R111 | 159 | 1,554 | Pass, including both build messages |
| Historical delivery | 4 | 16 | Per build, known duplicate behavior reproduced |
| Funded and intermediate cash observations | 22 | 160 | Zero unexpected results |

The harness checks all 168 v43 manifest entries, nine seeded exports, the unchanged `fixtures42.py` corrections and the two archived pre-correction failure logs accepted in [R143 §2](R143_thirty-ninth_review.md#L108). The historical Round43 comparison against v42 reproduced its 282 expected differences. These controls are separate from the v44 pass counts.

## Historical replay

Each evaluation configuration processed 2,670,437 primary bars on 1,965 dates. Each produced 2,368 simulated accounts, 958 passes and ten session-end cancellations.

| Configuration | File | Trades | Changed fields vs. v43 |
| --- | --- | ---: | ---: |
| Baseline | `eval.csv` | 3,853 | 0 / 53,942 |
| Documented extreme | `extreme.csv` | 3,853 | 0 / 53,942 |
| Archived queue | `equeue.csv` | 3,853 | 0 / 53,942 |
| Maximum cash-only | `ecash.csv` | 3,853 | 0 / 53,942 |
| Installation queue | `einstall.csv` | 3,853 | 0 / 53,942 |

Common SHA-256 is `43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937`. Both prior installation comparisons also returned zero changed fields after line-ending normalization.

| Funded v10 mode | Trades | Simulated payouts | Unchanged result |
| --- | ---: | ---: | --- |
| Strict through 2020-09-09 | 431 | 0 | Complete |
| Strict full range | 432 | 0 | Stops on the missing 2020-09-10 session end. Final settlement withheld. |
| Diagnostic full range | 3,163 | 45 | Complete with the four existing exception records |

The 37,956 shared trade fields and 180 shared payout fields match the v10 references. The diagnostic run retains the missing session ends on 2020-09-10, 2020-09-11, 2020-10-23 and 2025-08-29. The harness also replayed funded presets 0, 1 and 5.

## Reproduction and scope

Extract `v44_harness.zip` into a fresh subdirectory here. The archive's `README.md` describes the local inputs. From the extracted `offline-v44` directory, use `sha256sum -c --quiet SHA256SUMS` and `python3 -B check44.py` to verify the delivered files and receipts. Run `bash verify.sh` in a disposable extraction for the full rebuild.

Roslyn compiled the strategy alone as C# 7.3 with warnings treated as errors against the offline service substitutes. These runs exercise synthetic callbacks and recorded minutes. They do not establish the installed NinjaTrader module identity, provider timing or Windows behavior. No v44 installation was performed.
