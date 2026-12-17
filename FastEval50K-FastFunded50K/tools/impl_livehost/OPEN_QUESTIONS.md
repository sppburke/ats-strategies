# DRAFT — Open Questions & Owner Decisions for the Live Host

> **Status:** DRAFT — review once before use (`NOTES/FASTEVAL50K_STATE.md:153-160`; `NOTES/GOLIVE_1216.md` R6).  
> **Scope:** Open decisions and owner-provided items needed to provision and start the separate live Windows host (`NOTES/FASTEVAL50K_STATE.md:139-144,194-196`; `NOTES/GOLIVE_1216.md` I1–I5, M1–M3, G1–G3, P2–P7, R5–R6).  
> **Decisions already settled (NOT reopened here, per `NOTES/FASTEVAL50K_STATE.md:22-38,120-145,195` and 16 Dec ~11:03 / ~11:14 owner answers):**
> - Separate Chicago-area Windows VPS for real Lucid accounts (`a7-max` stays the build and test box; owner types all credentials; VPS agreement check comes first — Q1 below) (`NOTES/FASTEVAL50K_STATE.md:141-143`).
> - Restricted read-only OpenSSH for agents on the VPS, numeric account refusal only (no `AllowedAccount`), and `MaxMicros = 1` for the first live trade before full size (Q2, Q8, Q10 below).
> - Today's DEMO install on `a7-max` (16 Dec ~11:14): `"v43 if approved, else v41"` (`FastEval50K v43` in `bot/impl_v43/`, review `R144` pending; `FastFunded50K v4` in `bot/impl_ff4/`, review `R145` pending).
> - Proceed on Lucid's 14 Dec chat consent replies (`"Existing reply is enough"`, `NOTES/FASTEVAL50K_STATE.md:144`).
> - `ProfitTarget = 3025` cushion on evaluation (`NOTES/FASTEVAL50K_STATE.md:24`).
> - `FastFunded50K` uses preset 11 (`"Two-level variant"`, `NOTES/FASTEVAL50K_STATE.md:27`).
> - No automated OFF/Close on the calibration evening (`NOTES/FASTEVAL50K_STATE.md:124-125`; `bot/cal_fe/RUNBOOK_cal_fe.md:33-38`).
> - Purchase waits until drills/qualification pass; owner decides again (`NOTES/FASTEVAL50K_STATE.md:28,195`).
>
> Where project files do not establish a fact, it is marked **`unknown`**.

---

## 1. Decisions for the Owner (Each With Options)

### Q1. [DECIDED — 16 Dec 2026 ~11:03] Live host type: dedicated local Windows PC vs. Windows VPS
- **Decision (16 Dec 2026 ~11:03, verbatim):** `"Windows VPS (Chicago area)"`. Before provisioning, the owner first checks Lucid's checkout and funded-account agreements for any clause about VPS or remote hosts.
- **Source:** `NOTES/FASTEVAL50K_STATE.md:141-142` (`"separate Windows machine or VPS that the owner provides"`); `NOTES/GOLIVE_1216.md` I1, U4; `firm-rules/lucid-report.md:11,205`.
- **Facts / unknowns:** Exact Windows version required by NT `8.1.9.1` and live single-bot RAM footprint are **`unknown`** in local files (`SETUP_HOST.md`, Step 1). Whether Lucid's authenticated checkout/funded agreement restricts unattended VPS hosting is **`unknown`** in public docs (`firm-rules/lucid-report.md:11,205` — public agreements ban circumvention of geo/technical restrictions and do not state an explicit VPS ban), so the owner checks both agreements first (Section 2, Item 1). `FastEval50K` runs overnight (`17:00–08:30 CT`, `bot/impl_v41/FastEval50K.cs:24,37-38`), so uptime across Sunday 17:00–Friday 16:00 CT matters.
- **Options (resolved):**
  1. **Dedicated local Windows PC** *(not chosen)*.
  2. **Commercial Windows VPS (US Central / Chicago-area) *(Chosen — subject to pre-provisioning VPS agreement check)*:** Better datacenter power/network uptime for overnight Strategy 6 (`17:00–08:30 CT`), once checkout/funded agreements are checked for any VPS clause.

### Q2. [DECIDED — 16 Dec 2026 ~11:03] Remote read-only access for agents: yes (restricted OpenSSH) vs. no (owner-only host)
- **Decision (16 Dec 2026 ~11:03, verbatim):** `"Restricted read-only SSH (Recommended)"` — an owner-installed key on the VPS, with a read-only allowlist of commands for the agent.
- **Source:** `NOTES/GOLIVE_1216.md` I4, M1; `NOTES/FASTEVAL50K_STATE.md:188-191`; `SETUP_HOST.md`, Step 10.
- **Facts:** Agents must never see credentials, unmasked account names/numbers, balances, or raw NinjaTrader log lines (`NOTES/FASTEVAL50K_STATE.md:188-191`). Read-only access cannot place/compile code, toggle strategy rows, create `.manual` switches, or cancel/close orders (`SETUP_HOST.md`, Step 10).
- **Options (resolved):**
  1. **No remote agent access — owner-only live host** *(not chosen)*.
  2. **Restricted read-only OpenSSH (owner-installed key + unprivileged read-only account / `ForceCommand` allowlist) *(Chosen)*:** Allows an agent to run `verify_live_install.ps1` and (once built and delta-reviewed under R6) a masked read-only live watcher without any write or UI authority.

### Q3. [DECIDED — 16 Dec 2026 ~18:20: Slot + morning checks] Live monitoring & alerting for unattended sessions (especially overnight Strategy 6 `17:00–08:30 CT`)
- **Source:** `NOTES/GOLIVE_1216.md` M1, I5, R6; `bot/impl_v41/FastEval50K.cs:24,37-38`; `bot/impl_v41/RECOVERY.md:155-199`.
- **Facts:** Neither `ats-watch.service` nor `cal_fe/cal_watch.sh` monitors `FastEval50K` / `FastFunded50K` live sessions (`NOTES/GOLIVE_1216.md` M1, I5). Without a live watcher, an overnight disconnect, HOLD, `FPX exhausted`, or missed flat (`08:30`, `11:15`, `14:30`, `15:30 CT`) could go unnoticed. Alert channel on the live host (e.g., PushNotification / email / SMS) is **`unknown`**.
- **Options:**
  1. **Lightweight masked read-only live watcher running locally on the live host (or via Q2 read-only SSH), delta-reviewed before live use (Recommended):** Polls `<stem>.txt.heartbeat` and strategy log flags only, alerting the owner immediately on stale heartbeat (`> 30 s`), HOLD, disconnect, `FPX exhausted`, terminal status (`PASSED`/`FAILED`/`REPLACE`/`STUCK`), or post-slot non-flat exposure (`NOTES/GOLIVE_1216.md` M1).
  2. **Owner manual monitoring only:** No automated live alerts; owner checks manually before/after each slot (`08:35`, `11:20`, `14:35`, `15:35 CT`, `NOTES/GOLIVE_1216.md` P6). Higher risk during overnight Strategy 6 (`17:00–08:30 CT`).

### Q4. [DECIDED — 16 Dec 2026 ~18:20: Live helpers] Emergency manual handoff helper (`manual_on` / `manual_release`) on the live host
- **Source:** `NOTES/GOLIVE_1216.md` M2, R6; `bot/rehearsal_fe/manual_on.ps1:5-6`; `bot/rehearsal_fe/manual_release.ps1:8-16`; `bot/impl_v41/RECOVERY.md:84-106,301`.
- **Facts:** Existing `manual_on.ps1` and `manual_release.ps1` hardcode `DEMO\d+` and `FastEval50K` (`NOTES/GOLIVE_1216.md` M2). Creating `.manual` without holding `.manual.gate` exclusively can race an active order (`bot/impl_v41/RECOVERY.md:82,110`).
- **Options:**
  1. **Prepare parameterized, masked host-side `manual_on_live.ps1` and `manual_release_live.ps1` (delta-reviewed under R6) for the owner to run locally (Recommended):** Accepts `-Bot FastEval50K|FastFunded50K`, derives the single non-DEMO account stem without printing it, and enforces the exact `RECOVERY.md` §2/§6 gate and 20-second lock-still protocol (`NOTES/GOLIVE_1216.md` M2).
  2. **Keep pre-saved `RECOVERY.md` §2 and §6 PowerShell snippets on the live host:** Owner runs them interactively and types the full `.manual` path by hand in an emergency.

### Q5. [DECIDED — 16 Dec 2026 ~19:55: Keep ON] NinjaTrader `Order Confirmation` setting on the live host
- **Source:** `2026-12-13-results/demo_trial/STATE.md:23-24`; `bot/rehearsal_fe/conf_ok.py:8`; `2026-12-14-fast-pass/HANDOVER_1215_evening.md:86-88,132`; `SETUP_HOST.md`, Step 8.
- **Facts:** Strategy orders always submit without confirmation (`conf_ok.py:8`). Leaving Order Confirmation ON pops up a modal `"Order Confirmation"` notice at every strategy enable that **prevents the strategy from starting until `OK` is clicked** (`HANDOVER_1215_evening.md:87`), while protecting manual Control Center clicks from accidental orders. Exact NT `8.1.9.1` menu label to toggle it is **`unknown`** in local files.
- **Options:**
  1. **Keep Order Confirmation ON (and leave "Don't show again" unchecked) (Recommended):** Preserves accidental-click guard on manual orders; owner clicks `OK` once whenever enabling the strategy row (`demo_trial/STATE.md:24`).
  2. **Turn Order Confirmation OFF:** Eliminates the modal popup when enabling the strategy row, with no confirmation guard on manual Control Center order clicks.

### Q6. [DECIDED — 16 Dec 2026 ~19:55: Snapshots + local copy] Private backup destination and cadence
- **Source:** `SETUP_HOST.md`, Step 11; `NOTES/FASTEVAL50K_STATE.md:186-191`; `/mnt/data/orderflox-research/scratch-009b0163-backup/a7/.backup_nt.ps1:1-7`; `bot/impl_v41/RECOVERY.md:265,275`.
- **Facts:** Backup destination and retention schedule are **`unknown`** in project files. Backups contain private account IDs / `NinjaTrader.sqlite` and must stay outside git/shared folders (`NOTES/FASTEVAL50K_STATE.md:186-189`). Full `Documents\NinjaTrader 8` snapshots must only run while NinjaTrader is stopped (`.backup_nt.ps1:3`).
- **Options:**
  1. **VPS disk snapshots (weekend stopped-NT) + encrypted local copy of `FastEval50K\`/`FastFunded50K\` records and Lucid agreements (Recommended).**
  2. **Stopped-NT `robocopy` archive copied off-VPS to an owner local/external encrypted drive + immediate archive after every eval end / payout** *(direct host-attached external drive is not applicable on a VPS)*.

### Q7. [DECIDED — 16 Dec 2026 ~18:20: Cap at 4 attempts] Evaluation fee budget cap and route exclusivity confirmation
- **Source:** `NOTES/GOLIVE_1216.md` P2; `2026-12-14-fast-pass/README.md:39-40`; `firm-rules/lucid-report.md:183`; `prop-firm-plan-2026-12-02.md:214`.
- **Facts:** Backtest average to pass is `2.4` accounts (`~$380` at `$156.10` with VAULT; `4` accounts `~$624` at 84–87% 7-day pass; `6` accounts `~$937` at 93–95%; `2026-12-14-fast-pass/README.md:39-40`; actual current checkout price is **`unknown`**, `NOTES/GOLIVE_1216.md` U7). Lucid prohibits cross-account and cross-firm hedging on correlated instruments (MNQ/NQ/MES/ES, `firm-rules/lucid-report.md:183`).
- **Options:**
  1. **Set a hard fee cap (e.g., 4 attempts `~$625` or 6 attempts `~$940`, adjusted for actual checkout price) AND confirm single active MNQ/NQ/MES/ES prop account at a time (Recommended).**
  2. **Custom fee cap set by the owner before purchasing Eval 1** (still requiring strict single-account anti-hedging exclusivity).

### Q8. [DECIDED — 16 Dec 2026 ~11:03] Optional `AllowedAccount` property in the final real-money code round (`v43` / `FastFunded50K v4`)
- **Decision (16 Dec 2026 ~11:03, verbatim):** `"Numeric refusal only (Recommended)"` — the bot refuses any account whose name is only digits (`FastEval50K v43`, go-live item C3; inherited by `FastFunded50K v4`), no `AllowedAccount` property.
- **Source:** `NOTES/GOLIVE_1216.md` C3, Section 2 item 2; `NOTES/BACKLOG_before_real_money.md:12`; `bot/impl_v43/FastEval50K.cs:4448-4452`; `bot/impl_ff4/FastFunded50K.cs:4562-4566`.
- **Facts:** Hard refusal of plain-numeric account names (`\A[0-9]+\z` -> `HOLD: plain numeric account refused`) in `StartLive()` is implemented in `FastEval50K v43` (review `R144` pending) and `FastFunded50K v4` (review `R145` pending) with zero new properties.
- **Options (resolved):**
  1. **Plain-numeric hard refusal only — zero new properties *(Chosen)*:** Enforces `"Never use the account whose name is a plain number"` in code without adding property-grid surface area.
  2. **Plain-numeric hard refusal PLUS explicit `AllowedAccount` property** *(not chosen)*.

### Q9. Scope of `"All drills"` DEMO qualification on the finalized multi-micro build (`v43`) before purchase
- **Source:** `NOTES/GOLIVE_1216.md` R5, U10; `NOTES/FASTEVAL50K_STATE.md:24`; `NOTES/BACKLOG_before_real_money.md:12`; `bot/impl_v42/CHANGES.md:50,72`; `bot/impl_v43/CHANGES.md`.
- **Facts:** On 16 Dec ~11:14 the owner chose `"v43 if approved, else v41"` for today's DEMO install on `a7-max` (`FastEval50K v43` review `R144` pending); tonight's DEMO calibration tests only a 1-micro `pType == 4` drill. The owner's earlier rule `"All drills"` (`NOTES/FASTEVAL50K_STATE.md:24`) covered live box disconnect and NinjaTrader restart drills on DEMO, while the `v42`/`v43` offline harness adds 656 multi-micro scenario groups / 2,940 checks (`bot/impl_v42/CHANGES.md:50`). Whether live box disconnect/restart drills on `v43` DEMO remain required before purchasing LucidPro is **`unknown`** (`NOTES/GOLIVE_1216.md` U10).
- **Options:**
  1. **Flat tests (`A2`–`A13`) + ordinary multi-micro DEMO session on finalized `v43`, relying on the offline harness for disconnect/restart fault injection (Recommended — faster path after `B8` and `R3`).**
  2. **Flat tests + ordinary multi-micro DEMO session PLUS live box disconnect and NT-restart drills on `a7-max` DEMO before purchase (strict literal `"All drills"`).**

### Q10. [DECIDED — 16 Dec 2026 ~11:03] Sizing for Stage 2 (first live trade fee discovery on Lucid): `MaxMicros = 1` vs. `MaxMicros = 40`
- **Decision (16 Dec 2026 ~11:03, verbatim):** `"1 micro first, then full size (Recommended)"` — `MaxMicros = 1` for the first live trade; full size (`MaxMicros = 40`) only after that trade's fee reconciliation.
- **Source:** `NOTES/GOLIVE_1216.md` G1, P5 Stage 2, C2, U1, U2; `bot/impl_v41/RECOVERY.md:289-293`.
- **Facts:** Because actual all-in MNQ fees on Lucid Tradovate/CQG (`U1`) and `Execution.Commission` vs. cash-only posting (`U2`) are **`unknown`**, Stage 2 must run with `VerifiedRoundTurn = -1` and intentionally HOLDS after trade 1 for manual fee reconciliation (`NOTES/GOLIVE_1216.md` P5).
- **Options (resolved):**
  1. **`MaxMicros = 1` on trade 1, then switch to `MaxMicros = 40` in Stage 3 after fee reconciliation *(Chosen)*:** Minimizes dollar risk while verifying Lucid's Tradovate/CQG order/execution/cash/fee behavior for the first time (`NOTES/GOLIVE_1216.md` G1, P5).
  2. **`MaxMicros = 40` from trade 1** *(not chosen)*.

### Q11. [DECIDED — 16 Dec 2026 ~18:20: Off for shortened days] Shortened holiday session policy (starting with Dec 24, 2026)
- **Source:** `NOTES/GOLIVE_1216.md` C7.4, P6; `prop-firm-plan-2026-12-02.md:251`; `firm-rules/lucid-report.md:96`.
- **Facts:** Lucid requires all positions closed before market close on altered-hours holidays (`firm-rules/lucid-report.md:96`). VORB suppresses entries when `shortened` (`sessionEnd <= 15:00 CT`), **but Strategy 6 and VBreak2 do NOT check `shortened`** and depend solely on NinjaTrader's `CME US Index Futures ETH` template (`NOTES/GOLIVE_1216.md` C7.4).
- **Options:**
  1. **Disable the strategy for every shortened holiday session (Recommended):** Zero risk of an early-close breach if a template date is missing or off.
  2. **Keep enabled only with active owner supervision from 15 minutes before exchange early close** after verifying `CME US Index Futures ETH` reflects that day's early close (`NOTES/GOLIVE_1216.md` P6; `prop-firm-plan-2026-12-02.md:251`).

---

## 2. Items Only the Owner Must Provide or Verify Directly (Agents Never Handle)

| # | Item | When Needed | Source | Current Status |
|---:|---|---|---|---|
| 1 | **Check Lucid's checkout and funded-account agreements for any clause about VPS or remote hosts** | Before provisioning the Chicago-area Windows VPS (`SETUP_HOST.md`, Precondition 1 & Step 1) | Owner Q1 decision (16 Dec 2026 ~11:03); `firm-rules/lucid-report.md:11,205` | **`unknown`** (owner check required first) |
| 2 | **Chicago-area Windows VPS** + OS install/credentials + transfer channel for pinned `.cs` & `verify_live_install.ps1` | After Item 1 agreement check; before `SETUP_HOST.md` Step 1 | Owner Q1 decision (16 Dec 2026 ~11:03); `NOTES/FASTEVAL50K_STATE.md:141-142`; `NOTES/GOLIVE_1216.md` I1 | Pending Item 1 check (Q1 decided: Chicago-area Windows VPS) |
| 3 | **NinjaTrader `8.1.9.1` Desktop install & first login** (owner types credentials; confirm Lucid/Tradovate Prop accepts `8.1.9.1`) | `SETUP_HOST.md` Steps 3 & 5 | `NOTES/FASTEVAL50K_STATE.md:142,191`; `NOTES/GOLIVE_1216.md` I2, U5 | **`unknown`** (`U5`) |
| 4 | **Explicit go-live purchase authorization & LucidPro $50K checkout** (**DLL OFF**, **TDV/NT**), verifying actual price/VAULT promo and saving checkout agreement (and later funded agreement, checking intraday vs. EOD breach wording and funded minimum-days rule) | After pre-purchase gates `R1`, `R3`, `R5`, `R6` | `NOTES/FASTEVAL50K_STATE.md:28,190`; `NOTES/GOLIVE_1216.md` P3, U7, U8 | **`unknown`** (`U7`, `U8`) |
| 5 | **Tradovate first web login, CME market data subscriber agreements, NinjaTrader connection credentials, and out-of-band Tradovate web/mobile kill-switch check** | `SETUP_HOST.md` Steps 4–5 | `NOTES/FASTEVAL50K_STATE.md:142,191`; `NOTES/GOLIVE_1216.md` P4, M3 | Pending purchase |
| 6 | **Final reviewed real-money build pins** (`FastEval50K v43` in `bot/impl_v43/`, review `R144` pending; `FastFunded50K v4` in `bot/impl_ff4/`, review `R145` pending; today's DEMO choice `"v43 if approved, else v41"`, 16 Dec ~11:14) | Before `INSTALL_LIVE.md` Step 1 | `NOTES/GOLIVE_1216.md` C1–C5, R3–R4; `NOTES/BACKLOG_before_real_money.md:12` | `sha256: pinned after review` (`R144` / `R145` pending) |
| 7 | **Verified Lucid MNQ fee figures after Stage 2 trade 1 (`MaxMicros = 1`, Q10)** (`VerifiedRoundTurn` exact USD/micro RT, and `CashOnlyEntryPerMicro` if `Execution.Commission == 0`) + confirmation of `Connecting / Connecting` (`U3`) and `17:00 CT` rollover history (`U6`) | Between Stage 2 and Stage 3 (`INSTALL_LIVE.md` §6C) | Owner Q10 decision (16 Dec 2026 ~11:03); `NOTES/GOLIVE_1216.md` C2, C4, C9, P5, U1–U3, U6 | **`unknown`** (`U1`–`U3`, `U6`) |
| 8 | **Restricted read-only OpenSSH setup on the VPS:** SSH endpoint/firewall/security-group restriction, dedicated unprivileged read-only Windows user with read-only command allowlist (`ForceCommand`), and installing the agent's public key on the VPS | `SETUP_HOST.md` Step 10 | Owner Q2 decision (16 Dec 2026 ~11:03); `SETUP_HOST.md` Step 10; `NOTES/GOLIVE_1216.md` I4, M1 | Pending VPS provisioning (Q2 decided: restricted read-only SSH) |
