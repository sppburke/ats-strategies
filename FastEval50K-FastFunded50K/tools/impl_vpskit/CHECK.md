# Consistency Check — `bot/impl_vpskit` (Post-Resolution Audit)

**Refresh date** 18 December 2026 CT
**Scope** The base package uses FINAL `v45/FastEval50K_v45.cs` and the unchanged funded v5 source. The v45 review chain and final fixes are documented in `v45/README_FINAL.md`. The earlier audit and host checks remain in `BUILD.txt`.
**Offline method** Compare source bytes, verify the nine files, parse PowerShell, test local dispatch with a synthetic DLL and apply the exact C10 selection block to fresh copies. Recheck each manifest and run the matrix, watcher and handoff suites. No VPS access or live qualification.

---

## 1. Summary Verdict

- **Bundle & reviewed-script integrity:** **PASS**
  - All **5** reviewed `.ps1` scripts (`verify_live_install.ps1`, `live_state_read.ps1`, `ssh_dispatch.ps1`, `manual_on_live.ps1`, `manual_release_live.ps1`) and both pinned strategy files (`FastEval50K.cs` = v45, `later_funded/FastFunded50K.cs` = v5) are **100% byte-identical** to their reviewed upstream sources.
  - All four historical snapshots in `docs/orig/` are unchanged from the previous mirror.
  - `vps_bundle/SHA256SUMS` verifies **`9/9 OK`** with zero unlisted files.
- **C5 and C10** Follow the corrected runtime guidance in [OPEN_FOR_SESSION.md](OPEN_FOR_SESSION.md) and apply [one C10 case](contingency_c10/APPLY.md) before transfer. This table records the base hashes. The chosen case changes only the indicated scripts and manifest in the bundle.
- The owner’s operating decisions remain in force. Installation, Stage 2 and full size each retain their approval gates.
- [SATURDAY_RUN.md](SATURDAY_RUN.md) preserves STOP 1–5, the ordered Steps 1–37 and the hard Saturday stop at Step 22.
- **Genuine host-side / external unknowns:** **Explicitly preserved** as steps to verify on the VPS or at checkout in Section 4 (never guessed).

---

## 2. Resolution Ledger for C1–C12

| ID | Original Contradiction | Resolution in `bot/impl_vpskit/` | Status |
|---|---|---|---|
| **C1** | Stale `v43`/`v4` versions, older hashes, and `sha256: pinned after review` in `docs/` & `verify_live_install.ps1` comments | Updated `docs/SETUP_HOST.md`, `docs/INSTALL_LIVE.md`, `docs/RECOVERY.md`, `vps_bundle/HANDOFF_LIVE.md`, `vps_bundle/README.txt`, and `SATURDAY_RUN.md` to current builds **`FastEval50K v45`** (`6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a`) and **`FastFunded50K v5`** (`ed483d359a75a59a11f04d6cb7d8c56312ea13aa1145c0e6284d43cc6d474376`), explicitly marking `v43`/`v4` superseded and removing all `pinned after review` placeholders. `vps_bundle/verify_live_install.ps1` stayed untouched (comment-only examples note `v43`/`v4`; executable code verified with `v45`/`v5`). | **RESOLVED** |
| **C2** | Saturday dispatcher expected output conflict (`RUNBOOK_live_watch.md` expected `PASS` & used `<BUILD>`/`<PIN_SHA256>` exit-`125` placeholders vs. `SATURDAY_1219.md` forbidding Saturday bot install) | Reconciled in `docs/SETUP_HOST.md` Step 10 and `SATURDAY_RUN.md` Steps 18, 20, 27, 30: Saturday `sshd_config` populates `-VerifyBot "FastEval50K" -VerifyBuild "v45" -VerifySha256 "6f9e36e2..."` (config only, no bot installed); Saturday Step 20 expects sanitized `RESULT: FAIL` (`source_missing`, exit `1`) for `verify` and `error=state_dir_missing` (exit `1`) for `state FastEval50K` / `state FastFunded50K`; post-install `PASS` and `LIVE`-masked state move to Steps 27 & 30. *(Upstream `RUNBOOK_live_watch.md` outside our folder stays untouched per rule.)* | **RESOLVED** |
| **C3** | Purchase date sequence (`docs/SETUP_HOST.md` said purchase waits for drills vs. 16 Dec ~15:37 Saturday purchase decision; earlier Sunday multi-micro schedule vs. 16 Dec ~19:55 schedule) | Updated `docs/SETUP_HOST.md` Precondition 2, `docs/INSTALL_LIVE.md` §§1, 5B, 6C, `docs/RECOVERY.md`, and `SATURDAY_RUN.md` (summary + Steps 22, 24, 32, 33) with verbatim 16 Dec ~15:37 **`"let's do the VPS on saturday, we can also buy an account then as well"`** (VPS + eval purchase Sat 19 Dec, zero bot install Saturday) AND verbatim 16 Dec ~19:55 **`"Drills Mon, live Tue 22 (Recommended)"`** (drills Mon 21 Dec evening; earliest live 1-micro trade Tue 22 only with owner's explicit go; multi-micro DEMO Tue 22–Wed 23 before Stage 3 full size `MaxMicros=40`). | **RESOLVED** |
| **C4** | Restricted SSH scope conflict (`docs/INSTALL_LIVE.md` said `verify`-only & watcher "Not yet built" vs. patched `SETUP_HOST.md` / `ssh_dispatch.ps1`) | Updated `docs/INSTALL_LIVE.md` §4A (line 70) and §8 table to match 16 Dec ~18:20 **`"Slot + morning checks (Recommended)"`**: restricted read-only SSH (`ssh_dispatch.ps1`) accepts **exactly** `verify`, `state FastEval50K [offset]`, and `state FastFunded50K [offset]`; watcher is built, reviewed (`R156`), and bundled (host-side VPS verification required Step 20). | **RESOLVED** |
| **C5** | Windows PowerShell and PowerShell 7 | The session’s Windows test corrected the original strict-mode diagnosis. Use PowerShell 7 for the owner helpers and Windows PowerShell 5.1 for the verifier and dispatcher. Check both on the VPS. | **HOST CHECK** |
| **C6** | `HANDOFF_LIVE.md` referenced as co-located on VPS but omitted from `vps_bundle/` | Snapshotted upstream `HANDOFF_LIVE.md` to `docs/orig/HANDOFF_LIVE.md`, added reconciled `vps_bundle/HANDOFF_LIVE.md` directly into `vps_bundle/` and `vps_bundle/SHA256SUMS`, and updated `vps_bundle/README.txt`, `docs/INSTALL_LIVE.md` §7, `docs/RECOVERY.md`, and `SATURDAY_RUN.md` Steps 15–16 so `vps_bundle/` is self-contained. | **RESOLVED** |
| **C7** | Installed strategy filenames | Copy `FastEval50K.cs` (FINAL v45) and later `FastFunded50K.cs` (unchanged v5) without renaming. Keep both out of NinjaTrader on Saturday. | **RESOLVED** |
| **C8** | Varying/unspecified VPS folder paths & Linux home placeholders | Standardized across all docs in `bot/impl_vpskit/`: **`C:\ats-live\`** (read-only SSH agent scripts, `livewatch_ro` Read & Execute only), **`C:\ats-owner-tools\`** (owner-only manual handoff scripts + `HANDOFF_LIVE.md`, NO access for `livewatch_ro`), **`<trading_user>`**, **`livewatch_ro`**, and **`/home/<linux_user>/...`** (explicitly forbidding `~` in `live.env` and systemd units). | **RESOLVED** |
| **C9** | Review and evidence | The earlier R156 records cover the PowerShell tools. The 18 Dec offline runs cover the refreshed watcher and prefix tests. Actual Windows, NTFS and NinjaTrader acknowledgment checks remain with the owner. | **HOST CHECK** |
| **C10** | Prefix selection | Confirm only yes/no privately. Apply `case1` for no or `case2` for yes per Step 15. Compare the selected final manifest hash on both machines. Stop for digits-only, simulation, playback or uncertainty. | **OWNER INPUT** |
| **C11** | Test versus VPS evidence | Use only verified live identity, cash and fees. The VPS compiles its own DLL. Keep both fees unknown through the owner-authorized one-micro trade. | **RESOLVED** |
| **C12** | Open owner decisions (Q5, Q6) & unresolved host-side unknowns | Replaced **every** remaining open-decision mark across `SATURDAY_RUN.md` (summary + Steps 13 & 21) and `docs/SETUP_HOST.md` (Steps 8 & 11) with the settled 16 Dec ~19:55 owner decisions verbatim: Q5 **`"Keep ON (Recommended)"`** and Q6 **`"Snapshots + local copy (Recommended)"`** (plus `"Drills Mon, live Tue 22 (Recommended)"`, `"Slot + morning checks (Recommended)"`, `"Live helpers (Recommended)"`, `"Cap at 4 attempts (Recommended)"`, `"Off for shortened days (Recommended)"`, and `"let's do the VPS on saturday, we can also buy an account then as well"`). All genuine external/host-side unknowns remain explicitly marked as steps to verify on the VPS or at checkout (Section 4 below). | **RESOLVED** |

---

## 3. Verified Artifacts, Hashes & Offline Test Evidence

### 3A. `vps_bundle/` Inventory (`sha256sum -c SHA256SUMS` -> `9/9 OK`)

| Bundle File | Byte-Identical Reviewed Source | Verified SHA-256 | Offline Check |
|---|---|---|---|
| `vps_bundle/FastEval50K.cs` | `v45/FastEval50K_v45.cs` | `6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a` | **MATCH** (direct copy passes `verify` `RESULT: PASS`) |
| `vps_bundle/later_funded/FastFunded50K.cs` | `bot/install_ff/FastFunded50K_v5_1216.cs` | `ed483d359a75a59a11f04d6cb7d8c56312ea13aa1145c0e6284d43cc6d474376` | **MATCH** |
| `vps_bundle/verify_live_install.ps1` | `bot/impl_livehost/verify_live_install.ps1` | `0c0ac085b60a5ac0036c5dd26f1bfef5660ca305d790ee61c795d024acea4a1e` | **MATCH** (AST OK; PS 5.1 tested on `a7-max`) |
| `vps_bundle/live_state_read.ps1` | `bot/impl_livewatch/live_watch/live_state_read.ps1` | `d97457839be8fb1e734326167271aca6c80e08ad52099bead0c4fdb3266b922f` | **MATCH** (AST OK; post-R156) |
| `vps_bundle/ssh_dispatch.ps1` | `bot/impl_livewatch/live_watch/ssh_dispatch.ps1` | `fcba1e6d3c33b982e4ca4ef1adc4b93a209aac04db09d24454ee0a773c275e5f` | **MATCH** (AST OK; smoke tests PASS) |
| `vps_bundle/manual_on_live.ps1` | `bot/impl_livehandoff/manual_on_live.ps1` | `4882e21b0affe5df4a9eb317b4ef727ad4349bceea4ef4187d967f3e96e50c12` | **MATCH** (AST OK; post-R156; requires `pwsh` 7) |
| `vps_bundle/manual_release_live.ps1` | `bot/impl_livehandoff/manual_release_live.ps1` | `786e25861a2d0bfd9109d4614f4d713ff50b1e26bed6775c445bbd1153fdf331` | **MATCH** (AST OK; requires `pwsh` 7) |
| `vps_bundle/HANDOFF_LIVE.md` | Reconciled in `bot/impl_vpskit/` (`docs/orig/HANDOFF_LIVE.md` untouched) | `46100b0c726919d63a79650802797cbec4ea6e96ef3746701f281d5978128672` | **OK** (in `SHA256SUMS`) |
| `vps_bundle/README.txt` | Updated in `bot/impl_vpskit/` | `7abbf8eaa8e1f61dfd008594c3f98f57d736df83eb1a5a99b3c1e202548bf8c3` | **OK** (in `SHA256SUMS`) |
| `vps_bundle/SHA256SUMS` | Manifest (`9/9 OK`, zero unlisted files) | `05f6ef75eb63ae510d8f158d766ccdefec6fd3304afc36889f45bedb57a889ff` | **OK** |

### 3B. Reconciled Documents & Untouched Originals (`docs/orig/`)

| File | SHA-256 | Notes |
|---|---|---|
| `docs/orig/SETUP_HOST.md` | `c4ba720f40ca399b49b64218e2f0182713b99963095c793d668810b15c898f5c` | Untouched copy of `bot/impl_livehost/SETUP_HOST.md` |
| `docs/orig/INSTALL_LIVE.md` | `4e1ca74a05b3c8b6f8da87aaa3f880f8554c2f16e02990f3009deff4399245c9` | Untouched copy of `bot/impl_livehost/INSTALL_LIVE.md` |
| `docs/orig/RECOVERY.md` | `ea4c18d18a512fb3b165fd1b629c144703a3e7349cd242870bba21a1a310e9b4` | Untouched copy of `bot/review_live41/RECOVERY.md` |
| `docs/orig/HANDOFF_LIVE.md` | `76e120e183dacde04e84e25b9bdebd04c009933fe59289b27f71aafbd46b8cac` | Historical copy of `bot/impl_livehandoff/HANDOFF_LIVE.md` |
| `docs/SETUP_HOST.md` | `1590fa2d0104b4f44c3cde1d0a65700f3af012d14aa6a034b0f4d888248f53eb` | Reconciled for C1–C12 |
| `docs/INSTALL_LIVE.md` | `581cded01062cbc37372addbb949fb41ef39b9bce6565ee365d26153263206d6` | Reconciled for C1–C12 |
| `docs/RECOVERY.md` | `31199934f4d53361a30baa034da31385f54e684f15c5dfb3bed7c1e792dcf7a2` | Reconciled for C1–C12 (zero broken links) |
| `SATURDAY_RUN.md` | `1aac874b9f5ae5c537870f60dffc2296568ae2f55ab008b3109001d995b722c5` | STOP 1–5 verbatim & first; steps 1–37; all decisions settled |
| `OPEN_FOR_SESSION.md` | `4009f1e5ce5b26ccb968f303b76ef4d04ac0e10d9f93a6f06c44732324ac91c9` | C5 correction and C10 instructions |

### 3C. Local smoke tests and C10 matrix

1. **PowerShell AST parse:** `5/5` bundled `.ps1` scripts parsed with `0` syntax errors under `~/.local/pwsh/pwsh` 7.4.6.
2. **Saturday pre-install `ssh_dispatch.ps1` smoke test** (empty `NinjaTrader 8` dir, `-VerifyBuild v45 -VerifySha256 6f9e36e2...`):
   - `verify` -> exit `1`, sanitized `RESULT: FAIL` (`failed_check: source_missing`, `unexpected_matching_source_count`, `dll_missing`), zero path leakage.
   - `state FastEval50K` -> exit `1`, `protocol=live_state_read.v1`, `bot=FastEval50K`, `error=state_dir_missing`.
   - `state FastFunded50K` -> exit `1`, `protocol=live_state_read.v1`, `bot=FastFunded50K`, `error=state_dir_missing`.
   - `verify` with literal `<BUILD>` / `<PIN_SHA256>` -> exit `125`, `REFUSED: dispatcher misconfigured`.
   - Unset command, `""`, `whoami`, `state FastEval50K -1`, `state FastEval50K 0; whoami` -> exit `126`, `REFUSED: disallowed request`.
3. **Post-install `ssh_dispatch.ps1` direct-copy test:** Copying `vps_bundle/FastEval50K.cs` directly (without renaming) into synthetic `bin/Custom/Strategies/FastEval50K.cs` alongside a synthetic DLL with v45 UTF-16LE build text + UTF-8 namespace -> `verify` exited `0`, `RESULT: PASS`, `source_sha256_match: yes`, `matching_bot_source_count: 1`. The previous build text in the synthetic DLL failed as expected.
4. **C10 matrix** 26 masked rows cover both reviewed selections. On separate throwaway copies the literal `APPLY.md` block verified each final nine-file manifest. The matrix, live-watch and handoff suites ran on each applied copy.

---

## 4. Genuine Host-Side & External `unknown` Items (Verify on VPS / Checkout — Never Guessed)

Every item below cannot be established offline and remains an explicit verification step in `SATURDAY_RUN.md`:

| Category | Genuinely Unknown Fact | Exact Step Where Verified |
|---|---|---|
| **Lucid Agreements & Terms (`U7`, `U8`)** | Authenticated Dec 2026 checkout agreement & LucidPro Funded Agreement text; VPS/remote-host clause; DLL OFF recognition against funded Exhibit A; intraday vs. EOD breach wording; funded minimum-days rule (`0` vs. `3` vs. `5 days x $100`); actual 19 Dec price & `VAULT` promo validity; Saturday TDV/NT activation time | `SATURDAY_RUN.md` Steps 1–5 (STOP 1–5) and Step 37 (re-verified at funded upgrade) |
| **Issued Lucid Account Name (C10)** | Exact Tradovate account-name format issued by Lucid (must confirm non-numeric AND privately check yes/no whether it starts with `DEMO` or `Sim` case-insensitively) | `SATURDAY_RUN.md` Steps 5 & 10 (and Step 37 for funded); see [OPEN_FOR_SESSION.md](OPEN_FOR_SESSION.md) §2 |
| **Windows VPS OS & Hardware (`U4`)** | Chosen Windows edition/build, NinjaTrader `8.1.9.1` minimum OS requirement & live single-bot RAM footprint, OS-specific Windows Update / RDP session-persistence / Windows Firewall / OpenSSH `ForceCommand` quoting syntax, and owner's private file-transfer channel | `SATURDAY_RUN.md` Steps 6, 15, 18 |
| **NinjaTrader `8.1.9.1` & Tradovate/CQG (`U5`)** | NT `8.1.9.1` installer URL/SHA-256 & license tier; whether Lucid/Tradovate Prop accepts NT `8.1.9.1`; Multi-Provider Mode need on single-connection VPS; exact Tradovate web URL/CME prompts/CQG entitlement; exact provider dropdown & `liveConnection.Options.Name`; exact NT `8.1.9.1` `Tools > Settings` label for `Order Confirmation` | `SATURDAY_RUN.md` Steps 8, 9, 10, 13 |
| **Market Data & Holiday Hours** | Whether CQG serves `>= 300` calendar days of `MNQ 03-27` 1-min history yielding `>= 120` complete unblocked cash sessions & `>= 20` cash ranges; live Sunday `17:00 CT` reopen quotes; exact CME/Lucid holiday close hours for Thu 24 Dec, Fri 25 Dec, Thu 31 Dec–Fri 1 Jan | `SATURDAY_RUN.md` Steps 11, 12, 19, 23, 29 |
| **Windows PowerShell 5.1 / 7 & NTFS Runtime (C5)** | Live Windows PowerShell 5.1 execution of `ssh_dispatch.ps1` + `live_state_read.ps1`; NTFS ACL interaction of `live_state_read.ps1` `Assert-UnlinkedPath` ancestor traversal under `livewatch_ro`; Windows PowerShell 7 execution of `manual_on_live.ps1` / `manual_release_live.ps1`; real Windows NTFS `File.Replace` / `FileShare.Delete` sharing, junctions/hard links, and NinjaTrader `MANUAL ON` acknowledgment | `SATURDAY_RUN.md` Steps 6, 16, 18, 20, 30, 36; see [OPEN_FOR_SESSION.md](OPEN_FOR_SESSION.md) §1 |
| **Live Provider Execution Semantics (`U1`, `U2`, `U3`, `U6`)** | Actual all-in Lucid TDV/NT per-MNQ RT fee (`U1`); whether `Execution.Commission` is populated or cash-only (`U2` -> `CashOnlyEntryPerMicro`); whether startup `Connecting / Connecting` fires on Lucid (`U3`); Tradovate/CQG order/exec IDs, `e.Order != null` on restart, and `17:00 CT` rollover history retention (`U6`) | `SATURDAY_RUN.md` Steps 29 (Stage 1), 32 (Stage 2), 33 (Stage 3) |
