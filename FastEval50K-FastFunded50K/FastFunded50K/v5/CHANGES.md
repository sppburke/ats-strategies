# FastFunded50K v5 · C4

[Strategy](FastFunded50K.cs) · [Four-hunk diff](v4_to_v5.diff) · [Offline results](TEST_RESULTS.txt) · [Kit patches](tools/DELTA_ff5.md)

| Source | SHA-256 |
| --- | --- |
| Approved [v4](FastFunded50K_v4.cs) | `1ffa8c4fccdccfaa95380b8a6bdb6905e99aabd4b258ca1b78c6921a77e64849` |
| Candidate [v5](FastFunded50K.cs) | `ed483d359a75a59a11f04d6cb7d8c56312ea13aa1145c0e6284d43cc6d474376` |

## Strategy

The only behavioral edit removes `&& DrillOnly && string.IsNullOrEmpty(DrillTimes)` from the startup deferral predicate in `OnConnectionStatusUpdateCore`. The other edits are the three-line C4 header and the build prefixes in `DataLoaded` and `StartLive` (v5 lines 1891 and 4598).

I inspected the connection block from `SavedLoss` through `ConnectionLost`. All 170 lines match byte for byte between [v4 lines 6814–6983](FastFunded50K_v4.cs#L6814) and [v43 lines 6695–6864](ref/FastEval50K_v43.cs#L6695). After the change, all 169 lines match [v44 lines 6693–6861](ref/FastEval50K_v44.cs#L6693) at [v5 lines 6804–6972](FastFunded50K.cs#L6804). This preserves the v44 first-check and loss handling.

* Only the bound connection's exact `Connecting/Connecting` report can defer while both services read `Connected`, with the original binding intact, no prior loss and the first timer check still pending.
* Repeated eligible reports share the open deferral. A healthy callback cannot settle it. Entries stay gated until the first timer sample succeeds. The timer clears the deferral once, with no replay of skipped signals.
* A failed sample, any other adverse update, a pair during the sample or after clearance, and a loss of either service still latch HOLD. Reconnection cannot rearm the instance.

**Scheduled drills remain disabled in FastFunded.** Preset 11 fixes `Funded` to true. [DrillSettingsValid](FastFunded50K.cs#L2635) requires false for a nonempty schedule, so normal startup refuses it before creating a timer. The harness checks this on both sides. It separately sets a schedule on a validated observation fixture before the first callback to exercise the C4 predicate and timer with those inputs. Neither source nor the validation checks are modified for that test.

## Baseline and tools

The [supplied funding diff](ref/v43_to_ff4.diff) predates four historical FPX edits in approved v4. They add `BoundFpx`, record conflicts on bar updates, reject unbound FPX settlement and mark the bound return. The archived harness also predates the shared partial-cash correction. These differences are outside C4. All four FPX edits and the cash correction are preserved. The tests build both supplied FastFunded sources directly and compare fresh outputs.

The [seven kit files](tools/DELTA_ff5.md) overlay `tools_now/`. The v5 staging arm requires matching reviewed and implementation files. **`V5=` is empty** for the session to fill after review. The v2–v4 staging paths are unchanged. The ordinary kit requires the exact v5 prefix, expected module ID and `Calculate=OnBarClose`. Its existing C4 grammar is unchanged. All checks used local fixtures and stubs. Nothing was deployed.
