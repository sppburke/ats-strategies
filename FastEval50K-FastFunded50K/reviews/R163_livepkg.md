# I182 scoped review

**The v45 bundle is correct. The live watcher is not ready for reliance during Stage 2.** I reproduced an unknown-fee trade that returns `LIVE OK` and advances the clean cache, several cases that publish a measurement despite contradictory evidence, and a Tuesday evening timing problem that prevents measurement of an otherwise valid trade.

The Saturday purchase and host-preparation work can remain separate from live qualification.

## Required fixes

### 1. Prevent unknown-fee trades from advancing the watcher

**`bot/impl_livewatch/live_watch/live_eval.py:1735–1759,1818–1820,1927–1945`**

An unknown-fee trade with zero execution fees, a numeric expected balance, matching cash bursts, confirmation and retirement can pass every check. I reproduced `OK`, a published measurement and a nonempty `next_state`.

The new test explicitly expects that outcome at `tests/test_live_watch.py:1301–1329`. It contradicts v45's actual behavior at `v45/FastEval50K_v45.cs:5219–5222,5245,5364`.

**Fix:** Reject confirmation or retirement of any filled unknown-fee trade. Remove measurement from the retired-trade branch. Allow discovery only through the retained, unconfirmed reservation with `cash expected NaN`. Preserve the existing no-fill cancellation behavior.

**Failing test:** Change the current `unknown` numeric-confirmation fixture to require ATTENTION, no measurement and no cache advancement. Repeat with an existing clean cache and verify both cache files remain unchanged.

### 2. Require complete, consistent evidence before publishing a measurement

**`live_eval.py:1061–1068,1362–1368,1603–1607,1633,1849–1875,1925–1928`**

The final issue whitelist accepts arbitrary HOLDs and safety faults. It also conflates the expected open reservation with malformed or duplicate reservations.

I reproduced publication of `measuredFeePerSideUSD` with each of the following independently:

- A different pending signal in the durable record.
- A missing or incorrect `closed` line.
- A missing final `cash observed` line.
- A duplicate reservation or submission.
- An unrelated HOLD or an execution-commission-change safety fault.
- Missing HOLD and recovery evidence altogether.

**Fix:** Require exactly one reservation and submission, matching pending signal/date and RECOVERY record, both held/recovery heartbeat samples, the exact commission-unverified HOLD, valid close arithmetic and final observed settlement. Reject contradictory faults and additional trade activity. Keep the three required alerts independent of measurement eligibility. Remove the Stage 2 HOLD-acknowledgment exception from this path.

**Failing tests:** Add each mutation above to `cash_fixture("held", "r149")`. Require ATTENTION, no measurement and no cache advancement. Keep the complete clean held fixture positive for measurement.

### 3. Bind the cash timestamps to the reservation and preceding trades

**`live_eval.py:766–787,1392–1404,1511–1521,1808–1809`**

`previous_tick` resets inside every `cash_components` call. The embedded execution and posting timestamps are checked relative to each other, without binding them to the current reservation's actual time interval.

I reproduced a verified `OK` after moving both fills and all postings to the preceding date while retaining the current reservation and log timestamps. Two successive verified trades could also reuse the first trade's embedded time interval.

**Fix:** Check execution times against the submission and callback chronology using the existing execution-time tolerance. Require globally nondecreasing cash timestamps and prevent a later reservation from consuming an earlier reservation's time interval. Preserve equal component ticks.

**Failing tests:** Shift a complete burst and both fills to an earlier date, then replay two distinct reservations with overlapping or reversed embedded execution intervals. Both must fail. Two correctly ordered trades must pass.

### 4. Handle unchanged pre-trade cash observations in discovery mode

**`live_eval.py:1795–1809,1861–1873`**

The verified path uses the observed pre-trade sequence. The held path starts at `cursor` and subsequently requires `pre_seq == cursor`.

I reproduced a false `cash outside fill window` by inserting one unchanged baseline cash event before entry and correctly advancing the reported sequence numbers.

**Fix:** Use the validated observed pre-trade sequence for discovery. Require every intervening idle posting to equal the opening balance, then evaluate the two bursts from that sequence.

**Failing test:** An unchanged pre-entry posting must preserve measurement and the three alerts. Change that posting by one cent and require unexplained cash change with no measurement.

### 5. Enforce unknown fees in the first-trade configuration

**`live.env.example:18–31`, `live_eval.py:1273–1283`, `tests/test_live_watch.py:1280–1289`**

Leaving the fee expectation unset permits *any* numeric fee in the startup line. With the other template pins populated, I reproduced a clean startup verdict with both zero and a positive configured fee.

**Fix:** Use the already supported `LIVE_EXPECTED_VERIFIED_FEE=-1` expectation through Stage 2. Update the example, watcher runbook and `SATURDAY_RUN.md:257,366,392` consistently. Continue to require independent readback of `CashOnlyEntryPerMicro`, which the strategy's settings line does not expose.

**Failing test:** The actual first-trade template must accept unknown fees and reject both zero and positive numeric startup fees. Preserve the separately verified Stage 3 configuration.

### 6. Pin the C10 payload manifests themselves

**`bot/impl_vpskit/contingency_c10/APPLY.md:24–34,47–51`**

The selected payload manifest is self-checked without an independent digest. I reduced case 1's manifest to its verifier entry in memory. Both its payload check and the expected final nine-entry manifest hash still passed. Reordering either payload manifest also passed.

Pin these exact `SHA256SUMS` digests before checking their contents:

| Case | SHA-256 |
|---|---|
| case1 | `94cbfce8ebf1d5d5fa28fccaec890cea8910efecf2688479f4541090ceaf6dca` |
| case2 | `53ad77866e7971d501f49d6593d0da68c922a1245265a42995ab98aaf9e1b623` |

Also reject unlisted bundle files before transfer. `sha256sum --strict -c` alone does not establish an exact inventory.

**Failing tests:** Remove an unchanged case-1 manifest entry, reorder either manifest, and insert an unlisted bundle file. Require failure before deployment copies or patches.

### 7. Reject duplicate and malformed V45 declarations on the same line

**`bot/install_ff/install_ff.sh:28–47`, `tests/test_install_ff.py:50–69`**

The declaration counter counts matching lines. Bash can process multiple assignments on one line. A placeholder followed by a valid assignment on that same line passed my replay, including the `export` form. A malformed exported assignment followed by a valid legacy line can also escape detection.

**Fix:** Validate the pin file as one complete assignment per declaration before accepting its values. Permit an optional `export`, require exactly one valid V45 assignment when present, and preserve genuinely absent-V45 legacy support.

**Failing tests:** Same-line duplicate assignments, semicolon-separated duplicates, exported duplicates, trailing malformed assignment text, and a valid singly exported V45.

### 8. Resolve contradictory Saturday checks and the Friday fallback

- **`SATURDAY_RUN.md:219,276,329`** permits pre-creating the evaluation state directory, then requires it to be absent. An empty directory returns `no_live_stem` at `vps_bundle/live_state_read.ps1:264–269`. Remove the pre-creation option and explicitly check permissions once NinjaTrader creates the folder.
- **`docs/SETUP_HOST.md:209`** requires `dll_missing` on Saturday. An existing NinjaTrader DLL without the strategy instead produces the build/namespace failures at `vps_bundle/verify_live_install.ps1:297–300`. Document both valid pre-install outcomes while requiring the missing source.
- **`notes/SATURDAY_1219.md:83–86`** assumes Friday's installation succeeded. Add decision 31's alternative explicitly. If Friday fails, leave the prior build off, install Monday and defer dependent qualification until its prerequisites actually pass.

**Failing tests:** Exercise absent versus empty state directories, an existing unrelated DLL versus an absent DLL, and both Friday schedule branches in the runbook consistency checks.

## Owner-first items

### A. Tuesday evening monitoring and fee capture

**`live_eval.py:1129–1138,1225–1236,1927`, `SATURDAY_RUN.md:376–380,389–409`, `RUNBOOK_live_watch.md:113–124`**

This affects the intended normal path. I replayed Tuesday 22 Dec after 17:00 CT. All five existing slots raise `slot boundary`. An otherwise complete Tuesday evening held trade retains its alerts but produces no measurement. The first scheduled check is Wednesday 08:31 CT, and a stopped run cannot subsequently produce the measurement.

Step 34 also asks for a successful running-row check while Step 32 requires completing Step 34 before enabling.

**Owner choice:** Authorize a separate on-demand read-only startup and first-trade evidence check, retaining the existing scheduled boundaries, or explicitly accept that evening fee discovery will rely on the owner's private log and statement reconciliation alone.

I recommend the on-demand check. Never delay the owner's switch-off to obtain watcher evidence.

### B. Verified cash component attribution

**`live_eval.py:802–814`, `RUNBOOK_live_watch.md:124`, `docs/RECOVERY.md:323–327`**

Verified mode requires matching component counts and aggregate side totals. It accepts different component amounts on the two sides, including substituted debits that restore the same total. Discovery also accepts two identical duplicated two-component sequences presented as four components.

Cash observations alone cannot establish the economic identity of an unrelated posting that produces indistinguishable evidence. The runbook overstates what the watcher can prove.

Before relying on full-size cash-only monitoring, the owner should choose whether to require the independently reconciled live component structure or retain aggregate verification with explicit attribution limitations. Multiple fills, asymmetric fees and alternative posting order currently require manual investigation. Do not assume DEMO component prices.

## Backlog

- **Floating-point serialization** — `live_eval.py:772–773,788–813,1814–1817`. Ordinary cent-denominated balances and quarter-point fills passed. A synthetic one-ULP discrepancy in the raw round-trip cash serialization caused a false mismatch. Preserve strict monetary checks and consider narrowly normalizing demonstrated serialization noise.
- **Execution-reported first-trade fees** — `live_eval.py:1857–1875`. A correctly reported nonzero commission on a held unknown-fee trade produces an additional `model inconsistent` alert. Keep the HOLD and recovery alerts, distinguish this from a malformed model, and never publish a cash-only measurement for it.
- **Installer resume** — `install_ff.sh:19–20,87–110,179–189`. A restart after step 4 skips the fresh installed-predecessor comparison. Bind any resumed installation to its saved predecessor hash and current newest pin.
- **C10 source coverage** — `APPLY.md:34–37`. The three synchronized source counterparts are compared. The untouched upstream verifier and dispatcher counterparts are outside that comparison. Include them if the block is intended to certify all five source copies.

## Checks that passed

| Area | Finding |
|---|---|
| Bundle | Exactly nine payload files plus the manifest. All nine checks pass. FINAL v45, funded v5 and all five PowerShell source comparisons are byte-identical. `vps_bundle/SHA256SUMS:1–9` |
| Current documentation | No current v44 reference or old evaluation hash in the requested guides. Current source and inventory hashes agree. Historical snapshots and earlier build sections are preserved. `CHECK.md:47–70`, `BUILD.txt:153–180` |
| C10 regeneration | Independently reproduced both final manifests and both patched test hashes. All eight script diffs reconstruct their intended payloads. The regenerated watcher test diff changes only prefix-related expectations. `APPLY.md:25–26,39–60` |
| Cash timing and arithmetic | The mirrored R149 nine-event trace passes the helper in both modes. Fraction lengths zero through seven, identical component ticks and correctly ordered successive verified trades passed. Quantities 1, 3, 7 and 40 passed with positive, negative and zero gross settlement. Gross-first settlement correctly fails the specified route. |
| Variable reuse | No new destructive reuse found. The run identity remains intact through cache generation. `live_eval.py:1658–1661,1937` |
| Funded installer | Normal V45, exported V45, placeholder, empty, malformed, separate-line duplicates and absent-V45 legacy cases behaved as intended. The PowerShell comparison is correctly quoted. A pinned V45 with the old installed source fails step 4. Step 12 is unchanged. `install_ff.sh:92–103,313–317` |
| Session scripts | Both copy lists contain the same 19 kits. The runner retains its existing suites and adds the funded installer for 25 total. Bash syntax passes. `notes/mk_ws.sh:11–17`, `notes/run_all_suites.sh:10–17,41–51` |
| Operating decisions | Saturday's hard stop, separate VPS, restricted SSH, Order Confirmation ON, backups, Tuesday installation window, one-micro authorization, independent stopped reconciliation and Wednesday switch-off are preserved. No current instruction imports DEMO fees into live settings. |

**Verification limits:** I compared the complete before/after inventories, verified all 31 reported changes, ran the manifest checks, reproduced the patch outputs in memory and replayed all 51 new cash scenarios against the evaluator. `/tmp` is mounted read-only, so I did not rerun the filesystem-backed PowerShell and wrapper suites. Their reported results remain supplied evidence. No files were modified, no network was used, and no other agents participated.

After the required watcher test changes, regenerate the case-2 test input, patch and output pins together. Refresh affected documentation digests and run the failing controls plus both applied-case suites under the owner's existing one-review rule.

**RESULT: LIVE PACKAGE NOT READY**