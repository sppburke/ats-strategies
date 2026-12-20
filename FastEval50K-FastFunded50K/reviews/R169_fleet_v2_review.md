# VERDICT: BLOCKED

**Six blocking findings.** The firm, feed, bot and quantity matrix agrees across Windows and Linux, but binary verification, replay compatibility, evidence freshness and owner isolation have release-critical defects.

All Fleet paths below are relative to `impl_fleet/`.

## Blocking findings

1. **Both funded strategies fail DLL verification.**  
   `windows/verify_live_install_fleet.ps1:22–30` rejects any occurrence of `FastPass` in the compiled DLL. Both funded strategies legitimately include the string `FastPass50K` in their directory exclusion lists at `../impl_ff7/FastFunded50K.cs:2214` and `../impl_mffu_funded_v1/FastFunded50K_MFFU.cs:2220`.

   I reproduced the rejection by compiling the relevant literals in memory. Any host installing either funded strategy fails verification.

   **Fix:** Detect the legacy strategy namespace, type and build banner specifically. Preserve legitimate directory-name literals. Add compiled funded fixtures for both strategies.

2. **Stale accounts can receive a fleet-wide `CLEAR`.**  
   `linux/fleet_eval.py:381–390, 677–692, 706–730` checks freshness when each individual request completes. Earlier results are never revalidated when the consolidated verdict is calculated.

   I reproduced `FLEET OK open 10/10 CLEAR` with ten accounts, two concurrent reads and nine-second request waves. The earliest final audit was already **37 seconds old** against a 30-second limit. All ten cursors advanced. This contradicts `FLEET_V2.md:418,688`.

   **Fix:** Recheck freshness against a common decision timestamp before aggregation and persistence. Mark expired evidence `UNKNOWN` and withhold affected cursor updates. Refresh earlier samples when necessary.

3. **An unrelated sibling failure disables emergency owner handoff.**  
   `windows/fleet_common.ps1:268–275,295–305` resolves an owner target through complete host inventory validation. Both `owner/manual_on_fleet.ps1:6–12` and `owner/manual_release_fleet.ps1:33–44` depend on that operation.

   A missing sibling heartbeat or malformed sibling record prevents the owner from requesting HOLD on an otherwise healthy target account.

   **Fix:** Retain registry-wide identity and collision validation, then perform target-specific file and record validation for owner operations. Preserve the selected account’s exclusive gate, lock, acknowledgment, stop proof and stillness checks.

4. **A legitimate delayed cash startup permanently fails replay.**  
   `windows/fleet_replay.py:1126–1158` requires a trading session before watchdog startup and rejects the alternative startup status.

   All four bots support waiting for initial cash and reconciling later. See `../impl_v46/FastEval50K.cs:4802–4810,5553–5559,6848–6849,7316`, with equivalent behavior in the other three sources.

   I reproduced `INCOMPLETE` across all eight firm/phase combinations after a five-second cash delay followed by successful reconciliation.

   **Fix:** Recognize the exact waiting-for-cash startup sequence. Require successful, timely reconciliation before accepting subsequent evidence, with no intervening trading or safety fault.

5. **Recovered position discrepancies permanently invalidate healthy trades.**  
   `windows/fleet_replay.py:1301–1309,1914–1916` permanently records an issue for every transient exposure disagreement.

   The strategies explicitly permit isolated `PositionAccount` reductions to clear after two clean timer audits. See `../impl_v46/FastEval50K.cs:782–801,6930–6938` and `FLEET_V2.md:560`.

   I reproduced `INCOMPLETE` and a missing fee measurement after a transient discrepancy followed by restored agreement and a reconciled, retired trade.

   **Fix:** Track eligible provisional discrepancies through reconciliation. Require sufficient subsequent evidence of recovery and successful retirement. Continue rejecting unresolved, foreign or contradictory exposure.

6. **Quarterly contract rollover breaks retained account logs.**  
   `windows/fleet_grammar.py:350–362` requires every historical startup to match the currently configured contract. The strategies append to an account-specific log without an expiry component, as shown in `../impl_v46/FastEval50K.cs:4654–4658,4751,7301`.

   I reproduced rejection of a cleanly stopped March run followed by a healthy June run, even with offset zero. Both runs independently replay successfully.

   **Fix:** Validate historical runs against their own authorized contract history while requiring the active run to match the current enrollment. Alternatively, define an explicit, evidence-preserving owner rollover procedure with corresponding continuity handling.

## Non-Blocking / Informational

- **Matrix and startup compatibility:** All four namespaces, builds, format-9 records, FundedVersion values and quantity ceilings matched. Source-derived tests accepted the MFFU extended trading-hours line, Tier-1 news banner, entry skips, funded modes and payout reminders.
- **Incorrect MFFU test fixtures:** `tests/test_fleet.py:64,125–132` assigns v46/v7 to MFFU fixtures and omits the extended evaluation settings. Correct these to v1 and use source-faithful fixtures.
- **MFFU reserve discrepancy:** `linux/fleet_eval.py:466–478` uses a $2,000 strategic reserve universally. MFFU funded uses $1,500 at `../impl_mffu_funded_v1/FastFunded50K_MFFU.cs:2844`. Replay correctly uses $3,600 including the buffer. Document the deliberately conservative Linux policy or align it.
- **Calibration timing:** The bots emit an additional safety fault after 60 seconds of unconfirmed settlement. Replay then suppresses the measured commission. Document the supervised evidence-capture window.
- **SSH and privacy:** The existing dispatch grammar and synthetic privacy projection tests passed. I did not perform offensive bypass testing or live SSH qualification.
- **Owner release:** The selected-account gate, exclusive lock, matching acknowledgment, single-use stopped-run proof and 20-second stillness checks are present.

## Verification

| Check | Result |
|---|---|
| Frozen directory hashes | **4/4 matched** |
| Bundle checksums | **9/9 passed** |
| Original strategy source pins | **2/2 matched** |
| Frozen runtime imports | None found |
| Read-only Python tests | **14/14 passed** |
| PowerShell syntax | **7/7 passed** |
| Bash syntax and timer calendars | Passed |

No files were modified. Git metadata was unavailable, so frozen-file verification used the recorded tree hashes and bundle manifest. The writable integration suites and live Windows/NinjaTrader execution were outside this read-only review.

**Release recommendation:** Keep Fleet v2 offline until all six blockers are corrected and regression-tested. Preserve the frozen Monday pipeline unchanged.