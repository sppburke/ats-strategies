**The notes are ready after the small fixes below.** The property tables are accurate. The material issues are the SSH restriction, two verifier privacy gaps, funded startup instructions, and the distinction between DEMO approval and real-money authorization.

I worked alone, offline and read-only. No files were changed. Windows PowerShell was unavailable here, so the PowerShell assessment is static. I could not execute the verifier against an installed DLL or test the VPS configuration.

## Required fixes

### 1. `verify_live_install.ps1` — prevent private output

**Lines 101–108, 342, 393.** `Get-SafeExtension` returns arbitrary alphanumeric extensions up to eight characters. An unexpected filename can therefore disclose a number or private identifier despite masking its stem.

Replace line 393 with:

```powershell
$maskedEntries.Add("<OTHER_FILE_$otherIdx>")
```

The unused extension helper can remain.

**Lines 46, 110, 141–151.** `ValidateSet` can echo a rejected argument before the script's own error handling runs. Uncaught path-construction errors can disclose the trading user's path.

Delete line 46 and insert after line 57:

```powershell
trap {
    Write-Output 'error: verification_failed'
    Write-Output 'RESULT: FAIL'
    exit 1
}

if ($Bot -notin @('FastEval50K', 'FastFunded50K')) {
    Write-Output 'error: invalid_bot'
    Write-Output 'RESULT: FAIL'
    exit 2
}
```

**Line 171.** Hidden source copies escape the duplicate/legacy inventory. Replace `-Recurse -File` with `-Recurse -Force -File`.

### 2. `SETUP_HOST.md` — enforce the SSH restriction

**Step 10, lines 192–205.** The current description establishes the intended restriction but leaves important enforcement details unspecified. A forced command alone does not establish that forwarding is unavailable. Read-only access to the entire state directory also grants unnecessary access to private file contents.

Replace control 2, line 193, with:

> 2. Use a dedicated non-administrator Windows user with an owner-controlled forced command. Accept only the exact request `verify`. Run the owner-installed verifier by absolute path with `-NoProfile -NonInteractive -File` and owner-fixed bot, build, pin and local trading-directory arguments. Reject all other requests, arguments and interactive sessions. Never evaluate client-supplied command text. Disable PTY, forwarding and file-transfer access. Protect the wrapper, verifier, key configuration and parent directories against modification by this user. Grant read access to the required source and DLL, directory listing for the source and state inventories, and no state/log content access, credential access, desktop access or NinjaTrader write permissions.

Replace line 205 with:

> Confirm the exact `verify` request returns only sanitized output. Confirm all other requests, interactive sessions, file transfers and forwarding are denied. Check effective NTFS permissions locally as owner without attempting writes to live directories. Keep agent access disabled until these restrictions are confirmed.

In `INSTALL_LIVE.md:70`, replace the sentence beginning `When invoked over restricted` with:

> Over restricted SSH, request only `verify`. The owner-controlled wrapper supplies all arguments, including `-NinjaTraderDir`.

This preserves Q2 and removes the existing instruction to attempt a dummy-file write.

### 3. `INSTALL_LIVE.md` — prevent premature live installation

**Section 1, lines 13–16 and 22.** R144 has finished. Its corrected source is approved for supervised DEMO observations only. The test-box pin matches the supplied corrected source exactly.

Replace line 13 with:

> As of 16 Dec 2026, no build is authorized for real-money use, including a one-micro trade. R144 approves corrected v43 for supervised DEMO use only. The existing V43 test-box pin confers no live authorization. R145 remains pending. Live installation and activation require the applicable full live qualification, approved live pin and the owner's explicit full approval.

In lines 14, 16 and 22, replace the obsolete R144-pending wording with `R144 complete — DEMO only`. Retain `sha256: pinned after review` for the **live** pin.

The corrected v43 SHA-256 is:

```text
f46772fdca325e93d6ee8f8d72426de4a0f1bffe366b3060cf0edd76379ea37b
```

There is no v4 entry in the supplied funded pins file.

### 4. `INSTALL_LIVE.md` — correct funded startup

**Lines 177 and 205.** Both procedures prescribe the evaluation target when followed for funded.

Replace each instruction to set `ProfitTarget=3025` with:

> `ProfitTarget=3025` for evaluation or `ProfitTarget=3000` for funded (unused).

**Section 6B, immediately before line 183**, insert:

> For funded, substitute `FastFunded50K` for `FastEval50K` throughout these checks, including the state directory and both build lines. Check 8 must report `mode funded 11`. Check 11 must contain `mode=funded` and `FundedVersion=11`. All other fresh-account checks still apply.

The funded source establishes these values at lines 4605–4635, 4812–4818 and 7190–7191.

### 5. `INSTALL_LIVE.md` — prevent unintended entry and unsafe intervention

**Section 6C, immediately before line 204**, insert:

> Before each Stage 2 or Stage 3 enable, reopen the saved disabled row and verify the exact intended account and bot, `BacktestChain=False`, `DrillOnly=False`, empty `DrillTimes` and `DrillAccount`, the stage's `MaxMicros` and both fee settings. Enabling authorizes ordinary entries without another order confirmation. Do not enable unless the owner intends trading to begin.

**Immediately before line 209**, insert:

> The owner must supervise trade 1 continuously with both independent emergency controls available. With `VerifiedRoundTurn=-1`, an entry-side cash movement can prevent a strategy-requested exit before the reconciliation HOLD. Do not assume the strategy will close the trade. Verify flatness and zero working orders independently.

This follows evaluation source lines 679–693, 754–796 and 6463–6472, with the equivalent funded checks at 753–795 and 6580.

**Section 7A, immediately before line 224**, insert:

> Proceed to normal disable only when independently confirmed flat with zero working orders. If exposure exists, use the emergency handoff above. A manual HOLD suppresses authored exits. If the platform or heartbeat is unavailable, do not delay independent emergency action while waiting for acknowledgment.

**Section 6C, line 211**, append:

> Complete reconciliation with NinjaTrader stopped. Verify `recoveryRequired=0`, cleared pending fields, reconciled cash, model and daily balances, correct dates and floor, and no terminal status before restarting.

### 6. `SETUP_HOST.md` — close the provisioning and desktop-session gaps

**Step 1, line 38**, replace with:

> Confirm both agreement checks are complete before provisioning. If either agreement is unavailable, the VPS condition remains unresolved. Recheck the funded agreement upon upgrade.

**Step 1, line 45**, append:

> Lock and disconnect the trading desktop when leaving it unattended. Confirm the disconnected session continues running NinjaTrader without a session-expiry logoff. Sign out unused administrative sessions. Never sign out the trading user while NinjaTrader must remain running.

## Verification findings

### PowerShell

| Check | Finding |
|---|---|
| Read-only operations | Pass. File streams open with `FileAccess.Read`. `FileShare.ReadWrite` describes sharing permission. The memory stream is in-process. No file, registry, service, database or NinjaTrader modifications. |
| Windows PowerShell 5.1 | Compatible by inspection, including the UTF-8 BOM, `::new()` constructors and reflection-only load. Actual parser execution remains unverified. |
| Source SHA-256 | Correct byte hashing and comparison against the supplied pin. |
| DLL | Correct freshness comparison, both UTF-16LE alignments, expected namespace and legacy namespace scans. |
| Runtime build | Correct division between disk verification and the owner's separate Output/log check. The DLL contains the literal prefix. The GUID and Calculate value are assembled at runtime. |
| State inventory | Recognized stems are masked correctly. Numeric and DEMO stems fail independently. Apply the unexpected-extension fix above. |

A verifier PASS does not establish the identity of the in-memory assembly. Section 4B correctly retains the separate loaded-module check.

### Properties and startup

I compared all exposed property declarations, display names, types and defaults against both current sources.

- **Evaluation:** 29 editable properties. No table mismatches.
- **Funded:** 27 editable properties. No table mismatches. `Funded` and `FundedVersion` are correctly identified as private fixed values.
- **Platform settings:** The specified settings agree with the sources and supplied DEMO configuration.
- **Sizing:** `MaxMicros` is an integer with range 1–40, default 40, under `Size`. Sections 5B and 6C correctly specify 1 for observations and trade one, followed by 40 only after reconciliation. The log, row and execution checks are identified correctly.
- **Account refusal:** Both sources use exactly `\A[0-9]+\z` before binding or file creation. The full first-fault diagnostic is `HOLD: plain numeric account refused (no new entries until restart)`. No `AllowedAccount` property exists. An accepted alphanumeric name still requires owner verification.
- **Observation:** `DrillOnly=True` with empty `DrillTimes` suppresses ordinary entries and schedules no drills. The 17-key state record, nine-key heartbeat, connection-deferral restriction and first-filled-trade commission HOLD agree with the sources, subject to the funded substitutions above.

### VPS and open questions

Central time, platform version, historical loading target, session template, rollover, isolation and stopped-platform backup guidance are consistent with the supplied references. Physical UPS and directly attached backup-drive assumptions were appropriately adapted.

All four decisions are recorded verbatim and dated. The agreement check is owner item 1. Q3, Q4, Q5, Q6, Q7, Q9 and Q11 remain open, with recommendations first.

## Notes only

- `OPEN_QUESTIONS.md:8,75,82,113` and `CHANGES_I131.md` retain the earlier R144-pending chronology.
- `OPEN_QUESTIONS.md:114` groups U3 and U6 together. U3 belongs to Stage 1. U6 includes the subsequent restart and observed 17:00 rollover.
- Q3's proposed heartbeat/log watcher cannot independently establish account flatness from those two files alone.
- Section 7B's evaluation thresholds are operationally correct. The exact pass comparison includes a `1e-6` tolerance. The room thresholds apply at new-day reconciliation.
- The history description slightly overstates the exclusion of shortened sessions. The code can retain a qualifying session ending exactly at 15:00. The 300-day loading target and startup checks remain appropriate.
- No actual account identifiers, e-mail addresses or credentials were found in the deliverables. No VPS provider, hosting product or hosting price is named. A literal prohibition on **all** provider and product names is not satisfied because the documents identify the trading firm, connection and required software. I interpreted provider neutrality in the VPS sense specified by I131.

These findings concern the notes only. Real-money approval remains withheld. No second review of the notes is requested.

RESULT: LIVE HOST NOTES READY AFTER FIXES