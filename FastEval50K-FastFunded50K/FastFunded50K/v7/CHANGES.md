# FastFunded50K v7 Changes (19 Dec 2026)

- **Source:** `FastFunded50K.cs` (`SHA-256: 86acbce5f91cd02e378b7a3e63e9a51ae24f9e2ebe20a55caaa89fec76f1f4ff`)
- **Base:** `FastFunded50K v6` (`SHA-256: 2100caea771f34bd64d1e712c2483ebb8315b1cbce1534363f80f140c0da5eb3`)

## Summary of Changes
1. **Stage-2 Bounded Unverified Entry-Fee Exit Fix:** Identical `ObserveUnverifiedEntryDebit`, `UnverifiedEntryCashAllowed`, `2000 ms` burst window, pre-fill quarantine, and stale-cache protection as `FastEval50K v46`.
2. **`SafetyFlat = 1325` (`15:05 CT`, was `15:30 CT`):** 40-minute safety buffer before Lucid's `15:45 CT` cutoff.
3. **`VBreak2Bar` Shortened-Session Guard:** Suppresses `VBreak2` entries on CME early-close sessions (`shortened && date == vDate`), matching `VorbBar()`.
4. **20%-Room-Risk Cap on Forced 1-Micro Sizing (`FundedSize`):** Caps `fMin1` (`if (fMin1 && nn < 1 && stPts * pv <= 0.20 * room) nn = 1;`) so volatile days or shrunken rooms never force a single micro whose stop exceeds 20% of remaining room.

## Verification
- Roslyn C# 7.3 `-warnaserror+` standalone compile: PASS (0 errors, 0 warnings).
- Offline C# suites on final `v7`: `V7` 2/2 groups (8 checks, incl. 20% room-risk cap + Stage 2 burst exit + adversarial veto), `R161` 52/52 (1,315 checks), `R162` 13/13 (166 checks).
