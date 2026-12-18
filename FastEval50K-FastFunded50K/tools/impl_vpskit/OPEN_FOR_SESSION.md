# Session checks for PowerShell and C10

Updated 18 December 2026 CT. The original C5 analysis below is historical. Follow the session correction and the PowerShell 7 helper procedure.
**Scope:** Exact failures, smallest fixes, reproducer tests, and interim owner working instructions for contradictions **C5** (PowerShell runtime) and **C10** (stem exclusions).  
**Rule respected:** All five reviewed PowerShell scripts in `vps_bundle/` (`verify_live_install.ps1`, `live_state_read.ps1`, `ssh_dispatch.ps1`, `manual_on_live.ps1`, `manual_release_live.ps1`) and both pinned strategy source files (`FastEval50K.cs`, `later_funded/FastFunded50K.cs`) remain **byte-identical** to their reviewed sources and have **not** been patched here.

---

## 1. C5 — PowerShell Runtime (`powershell.exe` 5.1 vs. `pwsh` PowerShell 7)

> **Session correction, 16 Dec ~20:35 CT (tested on the real machine, not inferred):** the claim in 1A below is wrong. On the test machine's Windows PowerShell 5.1 (Desktop 5.1.26100), `Set-StrictMode -Version 3` and `-Version 3.0` both run without error. All four VPS scripts run under `powershell.exe` 5.1 and refuse cleanly with one masked line: `manual_on_live.ps1` and `manual_release_live.ps1 -CheckStop` print `LIVE request/release REFUSED - single account record required` (exit 1, empty state folder), `live_state_read.ps1` prints `error=no_live_stem` (exit 1), and `ssh_dispatch.ps1` refuses `whoami`, `verify; whoami` and `state OtherBot` (exit 126) and passes `state FastEval50K` to the reader. The helpers' full success path (switch creation, 20-second check) was tested only under PowerShell 7, so `SATURDAY_RUN.md` keeps installing PowerShell 7 and running the helpers with `pwsh`; `verify_live_install.ps1` stays on `powershell.exe` 5.1 (its DLL module id read needs .NET Framework).


### 1A. Exact Failure: `manual_on_live.ps1` and `manual_release_live.ps1` Crash Immediately on Default Windows PowerShell 5.1 (`powershell.exe`)

- **Affected scripts:**
  - `vps_bundle/manual_on_live.ps1` (line `4`; SHA-256 `4882e21b0affe5df4a9eb317b4ef727ad4349bceea4ef4187d967f3e96e50c12`)
  - `vps_bundle/manual_release_live.ps1` (line `4`; SHA-256 `786e25861a2d0bfd9109d4614f4d713ff50b1e26bed6775c445bbd1153fdf331`)
- **What fails:** Line `4` of both scripts executes:
  ```powershell
  Set-StrictMode -Version 3
  ```
  **outside** the `try { ... } catch { ... }` block.
  - Windows Server / Windows Desktop ships **only Windows PowerShell 5.1 (`powershell.exe`)** by default; PowerShell 7 (`pwsh`) is not pre-installed.
  - Windows PowerShell 5.1 supports only `-Version 1.0`, `2.0`, `Latest`, or `Off` (`-Version 3` / `3.0` was added in PowerShell 7.0).
  - Running any required emergency handoff command (`.\manual_on_live.ps1 -Bot FastEval50K`, `.\manual_release_live.ps1 -Bot FastEval50K -CheckStop`, or `.\manual_release_live.ps1 -Bot FastEval50K`) inside Windows PowerShell 5.1 immediately terminates at line `4` with `ParameterBindingValidationException` (`The version 3.0 is not valid for this command. Specify a version of 1.0 or 2.0, or specify "Latest".`), emits raw PowerShell error text (instead of a single masked `LIVE` line), and never creates `.manual`, captures the stop, or removes the switch.
- **Secondary runtime split (verification item, not a confirmed defect):**
  - `vps_bundle/verify_live_install.ps1` line `264` calls `[System.Reflection.Assembly]::ReflectionOnlyLoad($dllBytes)`. On Windows PowerShell 5.1 (.NET Framework 4.x), this returns the real on-disk `dll_file_mvid` (confirmed on `a7-max` in `bot/impl_livehost/verify_a7max_1216_masked.txt:12`). Under PowerShell 7 (.NET 8), `ReflectionOnlyLoad` throws `PlatformNotSupportedException` (caught on line `267`), returning `dll_file_mvid: unknown` while still returning `RESULT: PASS` (exit `0`).
  - `vps_bundle/ssh_dispatch.ps1` and `vps_bundle/live_state_read.ps1` both use `Set-StrictMode -Version Latest` and Windows PowerShell 5.1-compatible syntax/APIs (`$PSVersionTable.PSEdition`, `Get-TimeZone`, `::new()`), and `sshd_config` runs them under `powershell.exe` (5.1). However, neither script has been executed yet on Windows PowerShell 5.1 or against Windows NTFS ACLs (only Linux PowerShell 7.4.6); specifically, `live_state_read.ps1:57-67` (`Assert-UnlinkedPath`) calls `Get-Item -LiteralPath $path -Force -ErrorAction Stop` on every ancestor directory up to `C:\` as `livewatch_ro`, which must be verified on Saturday Step 20.

### 1B. Smallest Fix (If Later Desired in a Reviewed Delta)

- **Option A (fail-closed PowerShell 7 guard — smallest behavioral change, preserves StrictMode 3.0 semantics):**
  Move a runtime version guard inside the `try` block (or right before `Set-StrictMode -Version 3`) in `manual_on_live.ps1` and `manual_release_live.ps1`:
  ```powershell
  if ($PSVersionTable.PSVersion.Major -lt 7) {
      Write-Output 'LIVE request REFUSED - PowerShell 7 (pwsh) required'  # or 'LIVE release REFUSED - ...'
      exit 1
  }
  ```
  So accidental invocation under `powershell.exe` emits one clean masked refusal line and exit `1` instead of an unhandled stack trace.
- **Option B (allow both Windows PowerShell 5.1 and PowerShell 7):**
  Replace `Set-StrictMode -Version 3` with `Set-StrictMode -Version Latest` on line `4` of both `manual_on_live.ps1` and `manual_release_live.ps1` (in PowerShell 7, `Latest` enforces >= 3.0; in Windows PowerShell 5.1, `Latest` enforces 2.0), and run the full 85-call `test_handoff.ps1` suite on both Windows PowerShell 5.1 and PowerShell 7 (verifying `$file.LinkType` on Windows hard links, symlinks, and junctions under both runtimes).

### 1C. Test That Shows the Failure

- **On Windows PowerShell 5.1 (`powershell.exe`, e.g., on the VPS on Saturday without touching any live state dir):**
  ```powershell
  powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File C:\ats-owner-tools\manual_on_live.ps1 -Bot FastEval50K
  $LASTEXITCODE
  ```
  - **Observed failure on PS 5.1:** Terminating error on line `4` (`Set-StrictMode : The version 3.0 is not valid for this command. Specify a version of 1.0 or 2.0, or specify "Latest".`); no masked `LIVE request REFUSED - ...` output is produced.
  - **Passing control on PowerShell 7 (`pwsh`):**
    ```powershell
    pwsh -NoProfile -NonInteractive -File C:\ats-owner-tools\manual_on_live.ps1 -Bot FastEval50K
    $LASTEXITCODE
    ```
    On Saturday (before any bot/state folder exists), prints exactly one masked refusal line (`LIVE request REFUSED - cannot verify local strategy files`) with `$LASTEXITCODE` = `1` — proving `pwsh` parses and executes past line `4` cleanly.
- **Offline check on Linux (reproducing the `verify_live_install.ps1` MVID contrast under `pwsh` 7.4.6):**
  Running `vps_bundle/verify_live_install.ps1` against a synthetic `FastEval50K.cs` + `NinjaTrader.Custom.dll` under `~/.local/pwsh/pwsh` 7.4.6 outputs `dll_file_mvid: unknown` with `RESULT: PASS` (exit `0`), confirming why `verify_live_install.ps1` should stay on `powershell.exe` (5.1) when real on-disk MVID is wanted.

### 1D. Working Instruction for the Owner Meanwhile

1. **Install official PowerShell 7 (`pwsh`) on the Chicago-area Windows VPS on Saturday 19 Dec** (Steps 6 and 16 of `SATURDAY_RUN.md`; `docs/SETUP_HOST.md` Step 1) and verify `pwsh --version` prints `7.x`.
2. **Always run `manual_on_live.ps1` and `manual_release_live.ps1` in a clean PowerShell 7 console (`pwsh -NoProfile`)** from `C:\ats-owner-tools\` — **never** in Windows PowerShell 5.1 (`powershell.exe`).
3. **Keep `powershell.exe` (Windows PowerShell 5.1)** for `verify_live_install.ps1` and for `sshd_config`'s `ForceCommand` (`ssh_dispatch.ps1`), and test both `"verify"` and `"state FastEval50K"` on Saturday Step 20. If `state FastEval50K` ever returns `error=unexpected_failure` under Windows PowerShell 5.1 (or due to NTFS ancestor permissions for `livewatch_ro`), stop before relying on `live_watch` and report the sanitized error to the session (noting `ssh_dispatch.ps1` already accepts `-PowerShellExe "C:\Program Files\PowerShell\7\pwsh.exe"` if `pwsh` is ever needed for `state`, though `verify` would then emit `dll_file_mvid: unknown`).

---

## 2. C10 — Stem Exclusions (`verify_live_install.ps1` vs. `live_state_read.ps1` & `manual_*_live.ps1`)

### 2A. Exact Failures

The following table describes the unmodified base before C10 selection. Apply the applicable reviewed case before transfer.

| Component | Exact Refusal Pattern | Refuses `LUCIDPRO50K-12345`? | Refuses `SIMPRO50K12345`? | Refuses `Sim101`? | Refuses `DEMOPRO50K12345`? | Refuses `DEMO12345`? | Refuses `012345678`? |
|---|---|---|---|---|---|---|---|
| `FastEval50K.cs` (v45:4673) & `FastFunded50K.cs` (v5:4555) | `\A[0-9]+\z` (Q8 numeric refusal only) | No (accepts) | No (accepts) | No (accepts) | No (accepts) | No (accepts) | **YES** (`HOLD`) |
| `vps_bundle/verify_live_install.ps1` (lines `344–345, 351–352`) | `^[0-9]+$` and `^DEMO[0-9]+$` (case-insensitive) | No (`PASS`) | No (**`PASS`**) | No (**`PASS`**) | No (**`PASS`**) | **YES** (`FAIL`) | **YES** (`FAIL`) |
| `vps_bundle/live_state_read.ps1` (lines `136–138`) | `^DEMO` (ci), `^Sim` (ci), `^[0-9]+$` (on stem AND `account=`) | No (`OK`) | **YES** (`FAIL`) | **YES** (`FAIL`) | **YES** (`FAIL`) | **YES** (`FAIL`) | **YES** (`FAIL`) |
| `vps_bundle/manual_on_live.ps1` (line `56`) & `manual_release_live.ps1` (line `35`) | `\A(?:DEMO\|Sim\|\d+\z)` (ci) | No (`OK`) | **YES** (`FAIL`) | **YES** (`FAIL`) | **YES** (`FAIL`) | **YES** (`FAIL`) | **YES** (`FAIL`) |

Two concrete failures result:

1. **Valid Lucid live account failure risk (critical if Lucid issues a `DEMO*` or `Sim*` Tradovate account name):**
   - Lucid's issued Tradovate (`TDV/NT`) account-name format for a LucidPro $50K Evaluation or Simulated Funded account is **`unknown`** in project files until Saturday 19 Dec activation (Steps 5 & 10).
   - Because Lucid evaluations and sim-funded accounts run on Tradovate's simulated/prop infrastructure, if the issued account name begins with **`DEMO`** or **`Sim`** (case-insensitive — e.g., `SIMPRO50K...`, `SIM...`, `DEMOPRO...`, or `DEMO12345`):
     - `FastEval50K v45` / `FastFunded50K v5` **accepts** it and creates `<stem>.*` (per Q8, strategies only refuse digits-only `\A[0-9]+\z`).
     - **`live_state_read.ps1` refuses it** with exit `1`, `error=forbidden_stem`, `forbidden.demo=True` or `forbidden.sim=True` — causing **every** `live_watch` scheduled check (`morning`/`night`/`open`/`midday`/`close`) to fail with `LIVE ATTENTION ...: state read refused`.
     - **`manual_on_live.ps1` and `manual_release_live.ps1` refuse it** with exit `1`, `LIVE request REFUSED - invalid or excluded account file` / `LIVE release REFUSED - invalid or excluded account file` — **breaking the owner's emergency manual handoff helpers**.
     - If the name matches `^DEMO[0-9]+$` (case-insensitive), **`verify_live_install.ps1` also fails** with exit `1`, `failed_check: demo_stem_present`, `RESULT: FAIL` as soon as Stage 1 creates the state folder.
2. **Verifier inconsistency on accidental local `Sim*` / non-numeric `DEMO*` files:**
   - If NinjaTrader's built-in `Sim101` (or a non-numeric `DEMO*` test stem like `DEMOPRO50K12345`) ever created state files in `FastEval50K\`, `verify_live_install.ps1` reports `state_demo_stem_present: no` and **`RESULT: PASS`** (exit `0`), while `live_state_read.ps1`, `manual_on_live.ps1`, and `manual_release_live.ps1` all fail with exit `1`.

### 2B. Select one reviewed case

Use [contingency_c10/APPLY.md](contingency_c10/APPLY.md) from the unmodified v45 kit. Case 1 aligns the verifier with the reader and helpers on the DEMO and Sim prefixes. Case 2 permits those prefixes except for the exact local simulation and playback names. Both cases refuse digits-only names. Independently exclude actual test and playback accounts in every case.

### 2C. Offline Test That Shows Both Failures (Reproduced Locally on 2026-12-16)

The following historical results describe the pre-contingency behavior. The current offline matrix uses pinned FastEval50K v45 and synthetic DLL text and namespace. It checks both C10 selections against masked fixture IDs.

| Synthetic Account (`stem`) | `verify_live_install.ps1` | `live_state_read.ps1` | `manual_on_live.ps1` |
|---|---|---|---|
| `LUCIDPRO50K-12345` (`LUCIDPRO50K_12345`) | `rc=0`, `RESULT: PASS` | `rc=0`, `rec.account=LIVE` | `rc=0`, `LIVE request created UTC ...` |
| `SIMPRO50K12345` (`SIMPRO50K12345`) | **`rc=0`, `RESULT: PASS`** | **`rc=1`, `error=forbidden_stem`, `forbidden.sim=True`** | **`rc=1`, `LIVE request REFUSED - invalid or excluded account file`** |
| `Sim101` (`Sim101`) | **`rc=0`, `RESULT: PASS`** | `rc=1`, `error=forbidden_stem`, `forbidden.sim=True` | `rc=1`, `LIVE request REFUSED - invalid or excluded account file` |
| `DEMOPRO50K12345` (`DEMOPRO50K12345`) | **`rc=0`, `RESULT: PASS`** | **`rc=1`, `error=forbidden_stem`, `forbidden.demo=True`** | **`rc=1`, `LIVE request REFUSED - invalid or excluded account file`** |
| `DEMO12345` (`DEMO12345`) | **`rc=1`, `failed_check: demo_stem_present`, `RESULT: FAIL`** | **`rc=1`, `error=forbidden_stem`, `forbidden.demo=True`** | **`rc=1`, `LIVE request REFUSED - invalid or excluded account file`** |
| `012345678` (`012345678`) | `rc=1`, `failed_check: plain_numeric_stem_present`, `RESULT: FAIL` | `rc=1`, `error=forbidden_stem`, `forbidden.numeric=True` | `rc=1`, `LIVE request REFUSED - invalid or excluded account file` |

This single matrix proves both:
- `SIMPRO50K12345`, `DEMOPRO50K12345`, and `DEMO12345` cause valid-account refusals in `live_state_read.ps1` and `manual_on_live.ps1`/`manual_release_live.ps1` (and `DEMO12345` also fails `verify_live_install.ps1`); and
- `Sim101` and `DEMOPRO50K12345` produce a split verdict where `verify_live_install.ps1` passes while `live_state_read.ps1` and `manual_*_live.ps1` refuse.

### 2D. Owner and session procedure

The owner checks the actual account and provider privately at Saturday Steps 5 and 10. Stop for a digits-only name, simulation, playback or uncertainty. Tell the session only whether the name begins with DEMO or Sim, ignoring case. At Step 15 the session applies case 1 for no or case 2 for yes on the build machine. Require the exact final manifest hash and passing suites. The owner verifies the transferred files again. Hold on any mismatch and never layer cases.
