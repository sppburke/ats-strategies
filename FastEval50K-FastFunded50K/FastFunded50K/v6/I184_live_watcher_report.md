# R165 live watcher findings

**All four defects reproduced for both FastEval50K v45 and FastFunded50K v6.** The pinned watcher remains unchanged for Saturday C10. Its file `bot/impl_livewatch/live_watch/live_eval.py` has SHA-256 `275626f550e6e7c52e5a60a923faf79cc33a13cc1745bf21c246286d9088dc19` in both trees.

I passed synthetic `LiveFixture.render_state_read()` text to the existing evaluator on stdin, using slot `open`, 21 December 2026 at 11:20 CT, the fixture's build, fee and maximum size, and the kit's shortened calendar. I also counted the mappings from `submission_aliases()`. The 21 cases per identity are recorded in [TEST_RESULTS.txt](TEST_RESULTS.txt). The inputs exercise the checker offline. They establish no host identity or provider fee. No connection, wake, installation or cache update was made.

Paths below are relative to `bot/impl_livewatch/live_watch/`. The proposed changes and tests are for a later round.

## 2. Bracket migration — present

**Where** — `live_eval.py:441–450,475–521,544–577`. The watcher builds its inventory from terminal callbacks at `live_eval.py:459–462,658–662`. It treats Submitted as sufficient initial temporary evidence, allows unlimited decimal length and blank OCO, and excludes only a few first states. A retained provider state before the first callback can also escape validation.

**Replay** — Follow `tests/test_live_watch.py:1565–1614` with the staggered stop replay. Change only the cancelled target in each trial. Replace its first temporary Initialized with Submitted, replace every target provider ID with 32 sevens, clear the first provider OCO, or set the first provider state to Initialized, Unknown, CancelPending or CancelSubmitted. Separately insert a retained CancelPending provider snapshot immediately before its Submitted callback. Every mutation returned `LIVE OK` and two aliases. The legitimate Submitted, Accepted and Working controls also passed.

**Later fix and tests** — Require a retained, unfilled Initialized start, compatible intervening observations and a first unfilled Submitted, Accepted or Working callback with a 1–31 digit decimal ID and a nonempty OCO matching the terminal leg and parent execution. Keep the parent, action, terms, quantity, scope, ambiguity and reversal checks. A snapshot alone cannot bind the ID. Add independent mutations to the bracket tests and require ATTENTION and no alias for the affected leg. Keep the three eligible states, matching snapshots followed by a callback, and the existing staggered and split-OCO controls.

## 3. Dispatch during incomplete split entry — present

**Where** — `live_eval.py:1402–1425,1694–1705,1832–1846` and `live_eval.py:775–830`. Cash events retain ticks and row numbers. The FPX return records only the name and ID, and the trade parser does not track completed requests to cancel the remaining entry. The cash check never checks either action against the debit at dispatch.

**Replay** — Use `tests/test_live_watch.py:1477–1562` with verified synthetic fees, one fill and MaxMicros 40. Post the four entry components at 0, 1, 4 and 5 ms. Move the FPX check to +2 ms and its return to +3 ms. In a separate trade request two, fill one, log the cancellation request at +3 ms and retain the terminal Cancelled entry with one fill. Both returned `LIVE OK` with only 0.54 of the 0.94 synthetic debit posted. A return at +6 ms after a check at +2 ms and a cancellation at +6 ms passed too.

**Later fix and tests** — Record the two completed action types with log time, row and filled quantity. Compare them with distinct debits using the posting times and reservation scope. Once two distinct debits have occurred, flag an incomplete amount for the quantity already filled. Use independently verified entry-fee authority. The current banner omits the entry debit and the verified component path assumes equal sides (`RUNBOOK_live_watch.md:77,124–125`). Keep unknown-fee measurement separate. Require ATTENTION for each early action and OK after completion, including an early check without dispatch. Test delayed cash logging, duplicate readings, partial quantities, and the inclusive 5 ms boundary.

## 4. Combined exit after split entry — present under a different rule

**Where** — `live_eval.py:775–830,1777–1778,1832–1846`. For nonzero gross, lines 806–809 require the last movement to equal gross alone. Lines 820–829 also require matching component counts and equal side totals on the verified path. Removing just the first check would still reject the combined exit.

**Replay** — In the verified R149-shaped FPX fixture keep the four entry components and the boundary at sequence 4. Remove the four exit fee rows, change the last posting and observed sequence from 9 to 5, and leave the correct net unchanged. From 50000.00 the entry ends at 49999.06 and the final balance is 49977.62. The last movement is −21.44 including the remaining 0.94 fee, with −20.50 gross. The complete two-burst control passed. The combined exit returned `cash settlement mismatch, unexplained cash change`.

**Later fix and tests** — Add a verified-only case for a complete entry debit followed by exactly one post-execution exit posting equal to opening cash plus gross less the full verified fee. Keep fill windows, sequence, callback order, final cache, booking and record checks. Once any exit component appears, retain the full fee proof before gross. Preserve the unverified/held measurement path at `live_eval.py:1910–1933` and update the verified rule in `RUNBOOK_live_watch.md:124` with the code. Test stop, target, timed and slot exits, incomplete entry, short intermediate exit fee, incorrect net, early settlement and unknown fees.

## 5. Exit waiting for unresolved account evidence — present

**Where** — `live_eval.py:414–415,438–450,471–473,487–516`. The parser recognizes the plain waiting line. In the exit form a known temporary token falls through to the reuse check. An unknown token with no retained note can escape the check entirely.

**Replay** — After the retained Initialized stop and before the provider callback, copy its waiting line and replace only `waiting:` with `exit (end of the slot) waiting for`. The matching line lost the stop alias and yielded `temporary bracket ID reused, unpaired order`. Substituting a fresh temporary ID returned `LIVE OK`. Conflicting and late observations produced ATTENTION.

**Later fix and tests** — Parse both exact prefixes with the same full suffix. Require an earlier retained observation for the same reservation, leg, temporary ID, state and fill count. A wait cannot establish a binding. Require OK and both aliases for matching diagnostics, ATTENTION for missing or conflicting evidence, and ATTENTION on any return to a temporary ID after binding. Keep reason strings in the allowlist at `live_eval.py:196–290,836–840` and verify masked output and no cache update on every rejection.
