# Saturday 19 Dec 2026 — Single Ordered Runbook (LucidPro $50K Purchase, Chicago Windows VPS, Live Tools & Deferred Go-Live)

**Date & time zone:** Saturday 19 Dec 2026. All operational times are **US Central (CT / `America/Chicago`)**; quoted Lucid rules keep Eastern times where published.  
**Standing privacy & governance rules:**
- **Owner types all credentials directly** (Windows/RDP, NinjaTrader, Lucid, Tradovate). Agents never see, ask for, or store credentials, and never log in anywhere.
- **Never** connect or use an account whose name is a plain number (digits only).
- **Never** put account names/numbers, credentials, personal names, e-mail addresses, balances, strategy/alpha details, or raw NinjaTrader logs into any shared file, git repo, or agent chat.
- **No desktop notifications** (`notify-send` or popups) anywhere. Live watcher alerts go only to the session via `wake.sh live`.
- **Agents pay for nothing, write nothing on the VPS, touch no UI, and submit/cancel no orders.**
- Facts not established in project files are marked **`unknown`**. See [CHECK.md](CHECK.md) for the offline consistency audit and host-side VPS verification steps, and [OPEN_FOR_SESSION.md](OPEN_FOR_SESSION.md) for the C5 runtime correction and C10 case selection.

---

### Stop conditions for the applicable action
- [ ] **STOP 1 — VPS.** Do not provision or use the VPS if either agreement cannot be checked, the proposed remote-host arrangement is prohibited, or geographic compatibility remains unresolved. (`S:16-18,38`, `R146:111-113`, `T:18`)
- [ ] **STOP 2 — Product configuration.** Do not pay if LucidPro $50K Evaluation, DLL OFF for **both evaluation and funded**, or TDV/NT (CQG) is unavailable. The public customization article permits DLL OFF, while the captured funded Exhibit A states that a DLL applies. Verify that the actual applicable terms recognize the purchased OFF configuration in both phases. Resolve contradictory binding wording before paying. (`16226068:14-22,35-43`, `A:488-505`, `T:14`, `G:88,289-290`, `S:25-27`)
- [ ] **STOP 3 — Plan compatibility.** Before paying, compare the actual checkout and applicable agreement against the assumptions in Section A, including automation, minimum days, consistency, payout eligibility, buffer, caps, drawdown, contract size and news trading. Bring material differences back to the owner for reassessment. The listed thresholds describe the current plan assumptions. (`G:87-98,267-270,287-290`)
- [ ] **STOP 4 — Budget and exclusivity.** Before paying, the owner must set a cumulative evaluation-fee cap and confirm one active MNQ/NQ/MES/ES prop route at a time. **Owner decision 16 Dec ~18:20: "Cap at 4 attempts (Recommended)"** (about $625 at $156.10 an attempt; confirm the checkout price; after 4 failed attempts stop and re-examine) and one active MNQ/NQ/MES/ES prop account at a time. Do not proceed if the purchase would exceed that cap or violate this operating decision. Lucid prohibits opposing positions across accounts and firms, including correlated instruments. The single-route restriction is the owner's conservative compliance procedure. (`G:277-283`, `Q:65-70`, `11404734:13-17,30-37`, `L:183`)
- [ ] **STOP 5 — Confirm the purchase deliberately.** Except where required by law, purchases are non-refundable once applied or traded. Lucid may consider a refund for an account never traded at its discretion. Individual technical problems carry no entitlement to compensation. Contact Lucid before initiating a payment dispute. (`firm-rules/pages/lucid/pages/refund-render.txt:14,20,24,28-30`, `T:111`)

---

### Owner Decisions in Force (Newest First — Do Not Reopen; All Decisions Settled)

- **16 Dec ~19:55 — Live schedule & drills (`"Drills Mon, live Tue 22 (Recommended)"`):** After v45 flats and reconciled ordinary one-micro DEMO, drills are planned for **Monday 21 Dec evening** on `a7-max` (followed by Monday night readiness review); the **first live 1-micro trade** (Stage 2, `MaxMicros = 1`) requires explicit owner go and continuous supervision after the earliest authorized VPS install on **Tuesday 22 Dec, 16:00–16:50 CT** and a clean Stage 1; the **multi-micro DEMO session runs Tuesday 22 (`17:02 CT`) – Wednesday 23 Dec** on `a7-max` and is **required before full size** (Stage 3, `MaxMicros = 40`).
- **16 Dec ~19:55 — Order Confirmation (Q5: `"Keep ON (Recommended)"`):** NinjaTrader `Order Confirmation` stays **ON** (`"Don't show again"` unchecked); the owner clicks `OK` once whenever enabling the strategy row.
- **16 Dec ~19:55 — Private backups (Q6: `"Snapshots + local copy (Recommended)"`):** Weekend VPS disk snapshots with NinjaTrader stopped, plus an encrypted local off-VPS copy of the `FastEval50K`/`FastFunded50K` state folders and the Lucid agreements (and 14 Dec chat replies).
- **16 Dec ~18:20 — Live monitoring (Q3: `"Slot + morning checks (Recommended)"`):** Dedicated non-administrator read-only Windows OpenSSH user (`livewatch_ro`) with `ssh_dispatch.ps1` forced command accepting **exactly** `verify`, `state FastEval50K [offset]`, and `state FastFunded50K [offset]`, running scheduled `live_watch` checks (`08:31`, `08:35`, `11:20`, `14:35`, `15:35 CT` plus `Sun 17:05 CT` for eval; zero desktop notifications).
- **16 Dec ~18:20 — Emergency handoff helpers (Q4: `"Live helpers (Recommended)"`):** Owner-run local VPS scripts `manual_on_live.ps1` and `manual_release_live.ps1` (co-located with `HANDOFF_LIVE.md` in `C:\ats-owner-tools\`), run locally in **PowerShell 7 (`pwsh -NoProfile`)** (see [OPEN_FOR_SESSION.md](OPEN_FOR_SESSION.md) C5).
- **16 Dec ~18:20 — Fee cap & exclusivity (Q7: `"Cap at 4 attempts (Recommended)"`):** Cap at **4 evaluation attempts** (about `$625` at captured `$156.10` with 30% code `VAULT`; verify actual 19 Dec checkout price; after 4 failed attempts stop and re-examine) AND **one active MNQ/NQ/MES/ES prop account at a time** (anti-hedging compliance).
- **16 Dec ~18:20 — Shortened holiday days (Q11: `"Off for shortened days (Recommended)"`):** Switch the live strategy row off before every shortened CME holiday session (`docs/INSTALL_LIVE.md` §7A) and leave it off for that session; starting with **Thu 24 Dec 2026 (switch off before `17:00 CT` Wed 23 Dec)**.
- **16 Dec ~15:37 — Live host & purchase date (`"let's do the VPS on saturday, we can also buy an account then as well"`):** Commercial **Chicago-area Windows VPS** (Q1 `"Windows VPS (Chicago area)"`) provisioned and LucidPro $50K evaluation purchased on **Saturday 19 Dec 2026** (after STOP 1–5 pass), while **NO strategy `.cs` file is installed, compiled, enabled, or traded on Saturday**.
- **Earlier settled decisions (Q2, Q8, Q10, target, consent):** `"Restricted read-only SSH (Recommended)"`; `"Numeric refusal only (Recommended)"` (plain-numeric refusal only, no `AllowedAccount` property); evaluation `ProfitTarget = 3025` (funded preset 11, `ProfitTarget = 3000` unused); `"1 micro first, then full size (Recommended)"` (`MaxMicros = 1` for Stage 2 trade 1, `MaxMicros = 40` for Stage 3 only after fee reconciliation AND Tue 22–Wed 23 multi-micro DEMO); `"Existing reply is enough"` on Lucid's 14 Dec automation chat replies (preserved offline).
- **Decision status:** All owner decisions (Q1–Q11) are settled and applied below.

### Final Reconciled Artifacts Used by This Procedure

- Reconciled live-kit guides: [docs/SETUP_HOST.md](docs/SETUP_HOST.md), [docs/INSTALL_LIVE.md](docs/INSTALL_LIVE.md), [docs/RECOVERY.md](docs/RECOVERY.md) *(untouched upstream copies preserved in `docs/orig/`)*
- Session items & consistency audit: [OPEN_FOR_SESSION.md](OPEN_FOR_SESSION.md), [CHECK.md](CHECK.md)
- Local Linux watcher kit: `bot/impl_livewatch/live_watch/{live_check.sh,live_eval.py,log_grammar.py,live.env.example,shortened.txt,systemd/*}`
- Self-contained VPS transfer bundle (`vps_bundle/` — `sha256sum --strict -c SHA256SUMS` -> `9/9 OK`): The hashes below identify the base package. After the C10 selection use the resulting nine-entry manifest and final hash in [APPLY.md](contingency_c10/APPLY.md).
  - `FastEval50K.cs` *(current evaluation build: **`FastEval50K v45`** FINAL)* — SHA-256 `6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a` *(already named as NinjaTrader requires; do **not** install into `Strategies\` on Saturday)*
  - `later_funded/FastFunded50K.cs` *(current funded build: **`FastFunded50K v5`**; `v4` superseded)* — SHA-256 `ed483d359a75a59a11f04d6cb7d8c56312ea13aa1145c0e6284d43cc6d474376` *(already named as NinjaTrader requires; do **not** install on Saturday or during evaluation)*
  - `verify_live_install.ps1` *(byte-identical to reviewed source)* — SHA-256 `0c0ac085b60a5ac0036c5dd26f1bfef5660ca305d790ee61c795d024acea4a1e`
  - `live_state_read.ps1` *(byte-identical to reviewed source)* — SHA-256 `d97457839be8fb1e734326167271aca6c80e08ad52099bead0c4fdb3266b922f`
  - `ssh_dispatch.ps1` *(byte-identical to reviewed source)* — SHA-256 `fcba1e6d3c33b982e4ca4ef1adc4b93a209aac04db09d24454ee0a773c275e5f`
  - `manual_on_live.ps1` *(byte-identical to reviewed source; requires PowerShell 7 `pwsh`)* — SHA-256 `4882e21b0affe5df4a9eb317b4ef727ad4349bceea4ef4187d967f3e96e50c12`
  - `manual_release_live.ps1` *(byte-identical to reviewed source; requires PowerShell 7 `pwsh`)* — SHA-256 `786e25861a2d0bfd9109d4614f4d713ff50b1e26bed6775c445bbd1153fdf331`
  - `HANDOFF_LIVE.md` *(co-located with `manual_*_live.ps1` in `C:\ats-owner-tools\`)* — SHA-256 `46100b0c726919d63a79650802797cbec4ea6e96ef3746701f281d5978128672`
  - `README.txt` — SHA-256 `7abbf8eaa8e1f61dfd008594c3f98f57d736df83eb1a5a99b3c1e202548bf8c3`
  - `SHA256SUMS`

---

## Single Ordered Procedure (Steps 1–37)

1. **[Phase 1 — Pre-Purchase Agreement & Eligibility Checks, Sat 19 Dec] Read BOTH the live checkout terms/agreement AND the LucidPro Funded Account Agreement** (`SATURDAY_1219.md` A1; `docs/SETUP_HOST.md` Precondition 1)
   - **Who:** OWNER (browser)
   - **What to run or click:** Sign into the owner's single Lucid dashboard by hand, open the live LucidPro $50K checkout terms/evaluation agreement, AND open the applicable LucidPro Funded Account Agreement (remembering the product trading agreement controls conflicting Terms of Use, which control conflicting Help Center articles). Also review the incorporated privacy, risk, refund, and chargeback policies.
   - **Expected result:** Both agreements are actually readable and saved locally for review. If either agreement is unavailable, **STOP 1 applies** — do not provision the VPS or pay.

2. **[Phase 1 — Pre-Purchase] Confirm private eligibility, geographic compatibility, account/household limits, and payment ownership** (`SATURDAY_1219.md` A2–A5)
   - **Who:** OWNER (browser / private check)
   - **What to run or click:** Privately verify: (a) age 18+, legal capacity, unrestricted citizenship/residence, current Restricted Countries list, and clean background/chargeback representations; (b) if not a US person, resolve whether Terms requiring all account activities outside the US conflict with a Chicago VPS (never circumvent geographical or technical restrictions); (c) one user profile, household limit of <=10 combined eval/funded accounts and <=5 funded accounts, no household member trading LucidLive simultaneously with simulated trading, and no return-to-evaluation cooldown; (d) own payment method with accurate info, no unwanted recurring add-ons, and promo code eligibility.
   - **Expected result:** All eligibility, geographic, household, and payment checks pass cleanly. If Chicago VPS geographic compatibility is unresolved, **STOP 1 applies**.

3. **[Phase 1 — Pre-Purchase] Verify every core LucidPro $50K plan assumption against the live checkout & funded agreements** (`SATURDAY_1219.md` §A table; `docs/SETUP_HOST.md` Preconditions 1–3)
   - **Who:** OWNER (browser)
   - **What to run or click:** Check each clause in the live agreements against the plan:
     - **VPS / remote host:** confirm no clause prohibits running on a Chicago Windows VPS (public docs ban geo/technical circumvention and external/slow feeds; authenticated wording is `unknown` until checked).
     - **Automation (§1(c) & Terms):** confirm no prohibition or incompatible new testing mandate; confirm self-built automation complies and keep offline copies of Lucid's 14 Dec chat replies (never disclose strategy details).
     - **Prohibited conduct:** note microscalping review trigger (>50% of profits from trades held <=5 seconds) and no spoofing/HFT/external feeds/coordinated risk pooling.
     - **DLL OFF in BOTH phases:** confirm DLL OFF is recognized in both evaluation and funded (resolving captured funded Exhibit A wording that mentions a DLL).
     - **Minimum days:** confirm eval is still 1-day pass (unlimited duration, 30-day inactivity rule); record actual funded minimum-days wording (`0` vs `3` vs `5 days x $100`; **STOP 3** if eval adds multi-day minimum or funded uses legacy 10-day / `$200`-day terms).
     - **Consistency:** confirm none on eval and <=40% best-day share on funded (**STOP 3** if any eval cap or funded cap <40%).
     - **Drawdown, size, news & payouts:** confirm `$3,000` eval target, `$2,000` EOD trailing MLL locking at `$50,100` above `$52,100` (record actual intraday vs EOD breach wording, `U8`), 40 micros immediately with no scaling plan, news allowed on Pro, no monthly rebilling or funded activation fee, `$52,100` protected buffer (note later funded operating rule preserves `$52,100` + `$2,000` bot reserve), `$500` min payout / `$2,000` first max / `$2,500` subsequent max, 90/10 split, and LucidLive review/transition at/before Payout 5.
     - **Budget & exclusivity:** confirm this purchase is Attempt 1 of <=4 (Q7 cap) and there is **at most one** active MNQ/NQ/MES/ES prop account across all firms.
   - **Expected result:** All five STOP conditions (**STOP 1 through STOP 5**) are explicitly cleared with no material adverse rule conflict. If any clause conflicts, STOP and reassess before spending money.

4. **[Phase 2 — LucidPro $50K Evaluation Purchase, Sat 19 Dec] Select required checkout options and complete payment by hand** (`SATURDAY_1219.md` B1–B7; `docs/SETUP_HOST.md` Precondition 3)
   - **Who:** OWNER (browser)
   - **What to run or click:** On Lucid's checkout page, select and double-check **every** option before submitting payment:
     - Product: **LucidPro Evaluation Account**
     - Account Size: **$50,000 (`$50K`)**
     - Quantity: **1 account**
     - Daily Loss Limit (DLL): **`OFF` (MANDATORY — cannot be changed after purchase; DLL ON breaks both bots)**
     - Platform / Data Feed: **`TDV/NT` (CQG — Tradovate / NinjaTrader)** (**NEVER** choose Rithmic)
     - Billing & Promo: verify **one-time fee**, no monthly rebilling, `$0` funded activation fee, actual 19 Dec checkout total (`U7`; captured 30 Nov reference was `$223.00` list / `$156.10` with 30% code `VAULT`), and no unintended add-ons.
     Then confirm **STOP 5** (non-refundable once applied/traded) and submit payment by hand.
   - **Expected result:** Payment succeeds with confirmed options (`LucidPro $50K`, `DLL OFF`, `TDV/NT`) inside the 4-attempt budget cap.

5. **[Phase 2 — Purchase Recordkeeping, Sat 19 Dec] Allow account activation and record private receipts/wording offline** (`SATURDAY_1219.md` B7 & "What to Record Privately Afterwards")
   - **Who:** OWNER (browser / private owner-only local storage)
   - **What to run or click:** Wait 5–15 minutes for activation (allow 15–30 minutes in busy periods before opening a support ticket; Saturday TDV/NT timing is `unknown`). Save privately — **never** in any git repo, shared folder, or agent chat:
     - Offline copies of the accepted checkout agreement, the reviewed LucidPro Funded Account Agreement, and Lucid's 14 Dec automation chat replies.
     - Order ID, purchase timestamp (CT), confirmed options (`LucidPro $50K`, `DLL OFF`, `TDV/NT`), promo code applied, and exact USD paid.
     - Observed rule wording (`U7`, `U8`): VPS clause (or absence), intraday vs EOD breach wording, funded minimum-days rule, consistency %, payout caps/fees, and holiday-hours notice.
     - Privately verify the issued Lucid/Tradovate evaluation account identifier is **not** wholly numeric (digits-only names are refused by the bot with `HOLD: plain numeric account refused`), AND check privately whether it starts with `DEMO` or `Sim` (case-insensitive) — report **only yes/no** to the session (never the account name!). Stop for any digits-only, local simulation or playback account. Confirm the prefix answer in Step 10.
   - **Expected result:** Evaluation account is active, onboarding credentials are received privately by the owner alone, account name is verified non-numeric (and `DEMO`/`Sim` prefix yes/no noted privately for C10), and all receipts/agreements are archived in private owner-only storage.

6. **[Phase 3 — VPS Provisioning, Base Windows Setup & PowerShell 7, Sat 19 Dec] Provision Chicago-area Windows VPS, record OS build, harden uptime/RDP persistence, and install PowerShell 7 (`pwsh`)** (`docs/SETUP_HOST.md` Step 1; `SATURDAY_1219.md` §C; `OPEN_FOR_SESSION.md` C5)
   - **Who:** OWNER (browser + VPS)
   - **What to run or click:** Only after **STOP 1** passed, provision a provider-neutral **Chicago-area Windows VPS** meeting NinjaTrader `8.1.9.1`'s published Windows system requirements (exact required Windows edition and live single-bot RAM are `unknown` in local files — verify on NinjaTrader's requirements page). Log into the VPS via RDP by hand as `<trading_user>`. Configure Windows Update / active hours so the VPS does not auto-reboot during **Sun 17:00 CT – Fri 16:00 CT** (Strategy 6 trades overnight `17:00–08:30 CT`), disable guest-OS sleep/idle timeout if exposed (physical UPS/hardware sleep checks are N/A on a VPS), confirm disconnecting RDP preserves the logged-in interactive trading desktop session without session-expiry logoff (exact OS menu paths are `unknown` until edition chosen), sign out unused administrative sessions, and **never sign out `<trading_user>`** when NinjaTrader must keep running. **Install official PowerShell 7 (`pwsh`) on the VPS now** — this is required for `manual_on_live.ps1` and `manual_release_live.ps1` (`"Live helpers (Recommended)"`). Use the tested helper runtime per the C5 correction in [OPEN_FOR_SESSION.md](OPEN_FOR_SESSION.md). Run:
     ```powershell
     winver
     [System.Environment]::OSVersion.VersionString
     pwsh --version
     ```
     Record the Windows edition/build and PowerShell 7 version in **private** local notes.
   - **Expected result:** Chicago Windows VPS is provisioned, Windows edition/build is privately logged, `pwsh --version` prints `7.x`, Windows Update will not auto-reboot during trading hours, guest sleep is disabled, and RDP disconnect preserves the running desktop session.

7. **[Phase 3 — VPS Setup, Sat 19 Dec] Set Windows time zone to Central and verify NTP sync BEFORE installing NinjaTrader** (`docs/SETUP_HOST.md` Step 2)
   - **Who:** OWNER (VPS)
   - **What to run or click:** Before installing NinjaTrader or downloading any market data, set Windows time zone to **`Central Standard Time`** (`(UTC-06:00) Central Time (US & Canada)`, IANA `America/Chicago`) and enable Windows Time (NTP) sync. In PowerShell run:
     ```powershell
     (Get-TimeZone).Id
     Get-Date
     w32tm /query /status
     ```
   - **Expected result:** `(Get-TimeZone).Id` prints `Central Standard Time`; `Get-Date` matches current US Central time within `<= 1` second (code enforces `2`-second UTC clock tolerance); `w32tm /query /status` confirms active NTP sync.

8. **[Phase 3 — VPS Setup, Sat 19 Dec] Install NinjaTrader Desktop `8.1.9.1`, sign in by hand, and configure platform settings BEFORE loading bars** (`docs/SETUP_HOST.md` Step 3)
   - **Who:** OWNER (VPS)
   - **What to run or click:** Install **NinjaTrader Desktop `8.1.9.1`** (download URL, installer SHA-256, license tier, and Lucid/Tradovate Prop acceptance `U5` are `unknown` until tested in Step 10; if Lucid forces a newer `8.1.x` build, **STOP**, record its exact version, and verify compilation and behavior before any live use). Complete the Welcome login **by hand**. **Before loading any bars**, open `Tools > Settings` and configure:
     - `General -> Time zone`: **US Central (`Central Time (US & Canada)`, `America/Chicago`)** *(if any bars were loaded under another time zone, close NinjaTrader and move `Documents\NinjaTrader 8\db\{minute,tick,day,cache}` aside before reloading — changing time zone does not convert cached bars)*
     - `Market data -> Merge policy`: **`MergeBackAdjusted`**
     - `Strategies -> On connection loss`: **`Recalculate`**
     - *(Multi-Provider Mode need on a single-connection host is `unknown` — verify in Step 10.)*
     Save settings and **restart NinjaTrader**. Check `Help > About`, Control Center clock, `Tools > Settings`, and confirm `Documents\NinjaTrader 8\bin\Custom\Strategies\` exists.
   - **Expected result:** `Help > About` displays `8.1.9.1`, Control Center clock matches US Central, saved settings persist after restart (`Central`, `MergeBackAdjusted`, `Recalculate`), and `Documents\NinjaTrader 8\bin\Custom\Strategies\` exists.

9. **[Phase 3 — Tradovate Web & Kill Switch, Sat 19 Dec] Complete Tradovate first web login, CME subscriber agreements, and out-of-band kill-switch verification** (`docs/SETUP_HOST.md` Step 4; `SATURDAY_1219.md` §C)
   - **Who:** OWNER (browser / phone)
   - **What to run or click:** Using Lucid-issued credentials, sign into **Tradovate web first** (required by Lucid before NinjaTrader connection; exact web URL/button labels are `unknown`). Complete the **CME market data subscriber agreements** according to the owner's genuine classification (verify actual CQG entitlement and any monthly fee before accepting paid services). Confirm account state, then locate the out-of-band **`Cancel All`** / **`Flatten`** emergency controls on Tradovate web/mobile (browser or phone). **Do NOT place any test order.**
   - **Expected result:** CME agreements show signed/active, the LucidPro $50K Evaluation account displays `$50,000.00` balance, flat position, and `0` orders/executions, and out-of-band `Cancel All` / `Flatten` controls are verified accessible with zero orders submitted.

10. **[Phase 3 — NinjaTrader Connection, Sat 19 Dec] Add and connect ONLY the Lucid/Tradovate connection in NinjaTrader Desktop and locate Control Center emergency controls** (`docs/SETUP_HOST.md` Step 5; `SATURDAY_1219.md` §C)
    - **Who:** OWNER (VPS)
    - **What to run or click:** In NinjaTrader Control Center, open `Connections > configure`, add the Lucid/Tradovate connection (exact provider dropdown/gateway labels and `liveConnection.Options.Name` are `unknown` until connecting), enter Lucid-issued credentials **directly by hand**, and connect. **Never** add or connect any personal or plain-numeric account. Inspect `Connections`, `Accounts`, `Positions`, `Orders`, and `Executions` tabs, and locate Control Center `Orders` / `Positions` manual `Cancel` and `Close` controls as the second independent emergency route. **Do NOT place any test order.** *(Live `MNQ 03-27` quote tick check is deferred to Step 23 after Sunday `17:00 CT` market reopen.)*
    - **Expected result:** Control Center `Connections` indicator turns **green / Connected** (confirms `U5`: NT `8.1.9.1` accepted); `Accounts` shows **only** the non-numeric LucidPro $50K Evaluation account at `$50,000.00` USD (confirm privately whether its name starts with `DEMO` or `Sim` case-insensitively — report only yes/no per [OPEN_FOR_SESSION.md](OPEN_FOR_SESSION.md) C10); `Positions`, `Orders`, and `Executions` each have `0` rows; both emergency routes (Control Center and Tradovate web/mobile) are located with zero orders sent.

11. **[Phase 3 — Historical Data Check, Sat 19 Dec] Load `300+` calendar days of `MNQ 03-27` 1-minute history and close the temporary chart** (`docs/SETUP_HOST.md` Step 6)
    - **Who:** OWNER (VPS)
    - **What to run or click:** Open a temporary chart with: Instrument = **`MNQ 03-27`**, Bars Type = `Minute`, Value = `1`, Market Data = `Last`, Trading hours = **`<Use instrument settings>`**, Break at EOD = **`True`**, Load data based on = **`Days`**, Days to load = **`300`**. Wait for historical download to complete (whether CQG serves `>= 300` calendar days yielding `>= 120` complete unblocked cash sessions is `unknown` until tested). Inspect the earliest bar date, session boundaries (`17:01–16:00 CT`), and roll continuity (`MergeBackAdjusted`), then **close the temporary chart** so no stray chart remains open.
    - **Expected result:** Bars extend ~300 calendar days with Central boundaries (`17:01–16:00 CT`) and smooth `MergeBackAdjusted` rolls, and the temporary chart is closed. *(Definitive `cash sessions 120, ranges >= 20` check happens later at Stage 1, Step 29.)*

12. **[Phase 3 — Template & Rollover Verification, Sat 19 Dec] Verify `CME US Index Futures ETH` session template (including holidays) and `MNQ` instrument settings** (`docs/SETUP_HOST.md` Step 7; `SATURDAY_1219.md` §C & §E)
    - **Who:** OWNER (VPS)
    - **What to run or click:**
      1. Open `Tools > Trading Hours` -> **`CME US Index Futures ETH`**: confirm normal sessions run `17:00–16:00 CT` (daily break `16:00–17:00 CT`) and inspect upcoming holiday entries for **Thu 24 Dec 2026** (Christmas Eve early close), **Fri 25 Dec 2026** (Christmas Day), and **Thu 31 Dec 2026 – Fri 1 Jan 2027** (New Year period), comparing against CME's published holiday schedule and Lucid notices.
      2. Open `Tools > Instruments` -> **`MNQ`**: confirm default Trading Hours = **`CME US Index Futures ETH`**, Tick size = **`0.25`**, Point value = **`2`**, and active rollover contract = **`MNQ 03-27`** (rolled `2026-12-14`).
    - **Expected result:** `MNQ` shows `CME US Index Futures ETH`, `0.25` tick, `2` point value, and active contract `03-27`; upcoming early-close / holiday dates are verified (or marked pending until CME/Lucid holiday notices are confirmed before Wed 23 Dec).

13. **[Phase 3 — Order Confirmation Setting, Sat 19 Dec] Keep NinjaTrader `Order Confirmation` ON (Q5 decision 16 Dec ~19:55: `"Keep ON (Recommended)"`)** (`docs/SETUP_HOST.md` Step 8)
    - **Who:** OWNER (VPS)
    - **What to run or click:** Open `Tools > Settings` and inspect the Order Confirmation setting (exact menu label in NT `8.1.9.1` is `unknown` in local files until verified on the VPS). Confirm Order Confirmation is **ON** and leave `"Don't show again"` unchecked per Q5 **`"Keep ON (Recommended)"`** — this preserves accidental-click protection on manual Control Center orders, while remembering that later when enabling (or disabling) a strategy row, the modal `"Order Confirmation"` popup blocks starting until `OK` is clicked (strategy-generated orders submit without confirmation). **Do NOT enable any strategy row on Saturday to test this popup.**
    - **Expected result:** Order Confirmation is confirmed **ON** (`"Don't show again"` unchecked) in `Tools > Settings`; `Strategies` tab remains at `0` rows.

14. **[Phase 3 — Strict Host Isolation, Sat 19 Dec] Verify strict host isolation before installing any scripts** (`docs/SETUP_HOST.md` Step 9)
    - **Who:** OWNER (VPS)
    - **What to run or click:** Inspect Control Center `Connections`, `Accounts`, and `Strategies` tabs, plus `Documents\NinjaTrader 8\bin\Custom\Strategies\` and the filesystem. Confirm: only the single Lucid/Tradovate connection; only the single non-numeric LucidPro $50K Evaluation account (no plain-numeric account, no `DEMO`, never select NinjaTrader's built-in `Sim101`, no Playback); `0` strategy rows; no legacy `FastPass50K.cs`, `OpenVORB.cs`, ATS strategies, forward-capture charts, paper-test indicators, or vendor keys (`C:\ats\secret\...`).
    - **Expected result:** Single Lucid connection, single Lucid evaluation account (`Sim101` never used), `0` strategy rows, and zero legacy/competing files on the VPS.

15. **[Phase 4 — Transfer & Verify `vps_bundle/`, Sat 19 Dec] Verify bundle checksums locally, copy `vps_bundle/` to the VPS, and re-verify hashes on the VPS** (`vps_bundle/README.txt`; `docs/INSTALL_LIVE.md` §2)
    - **Who:** Session on the local build machine for C10, then OWNER for transfer and verification.
    - **What to run or click:**
      - Before transfer, use the owner’s private prefix answer from Steps 5 and 10. From the untouched reviewed base apply [contingency_c10/APPLY.md](contingency_c10/APPLY.md) exactly once. Select `case1` for no or `case2` for yes. Stop on an unknown answer or any mismatch. Never send an account identifier. Require the selected final manifest hash, the matrix, live-watch and handoff suites to pass before relying on the scripts.
      - Compare the SHA-256 of `SHA256SUMS` itself with that case’s `final` hash locally and again on the VPS. This also binds the updated PowerShell script hashes.
      1. On the Linux machine inside `bot/impl_vpskit/vps_bundle/`, verify the exact inventory and hashes immediately before transfer. Stop on any failure or extra entry.
         ```bash
         set -eo pipefail
         find . -mindepth 1 -printf '%y %P\0' | LC_ALL=C sort -z | cmp - <(
           { printf 'd later_funded\0f SHA256SUMS\0'
             while read -r digest name; do printf 'f %s\0' "$name"; done < SHA256SUMS
           } | LC_ALL=C sort -z
         )
         sha256sum --strict -c SHA256SUMS
         ```
      2. Copy the self-contained `vps_bundle/` folder (which already includes `HANDOFF_LIVE.md` and the properly named `FastEval50K.cs` and `later_funded/FastFunded50K.cs`) to a private owner staging folder on the VPS over the owner's chosen private transfer channel (transfer method is `unknown` until chosen by owner).
      3. On the VPS in PowerShell inside the copied staging folder, verify each file's SHA-256 against `SHA256SUMS`:
         ```powershell
         Get-ChildItem -File -Recurse | Where-Object Name -ne 'SHA256SUMS' | ForEach-Object { Get-FileHash $_.FullName -Algorithm SHA256 }
         ```
    - **Expected result:** All **9** entries in `SHA256SUMS` pass `OK` on Linux and match character-for-character (case-insensitive) on the VPS, including `FastEval50K.cs` (`6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a`), `later_funded/FastFunded50K.cs` (`ed483d359a75a59a11f04d6cb7d8c56312ea13aa1145c0e6284d43cc6d474376`), `HANDOFF_LIVE.md`, `README.txt`, and all 5 `.ps1` scripts.

16. **[Phase 4 — Place VPS Scripts & Hold Strategy Sources Out of NinjaTrader, Sat 19 Dec] Place read-only SSH scripts in `C:\ats-live\` and owner handoff files in `C:\ats-owner-tools\`; keep `.cs` files staged OUTSIDE NinjaTrader** (`docs/INSTALL_LIVE.md` §§2, 7; `vps_bundle/README.txt`; `vps_bundle/HANDOFF_LIVE.md`; `OPEN_FOR_SESSION.md` C5)
    - **Who:** OWNER (VPS)
    - **What to run or click:**
      1. Create **`C:\ats-live\`** (administrator-writable folder outside `Documents\NinjaTrader 8\`) and copy **only** the three read-only agent scripts there:
         - `C:\ats-live\verify_live_install.ps1`
         - `C:\ats-live\live_state_read.ps1`
         - `C:\ats-live\ssh_dispatch.ps1`
      2. Create **`C:\ats-owner-tools\`** (separate private owner-only local tools folder outside `Documents\NinjaTrader 8\` AND outside `C:\ats-live\`; NO access for `livewatch_ro`) and copy **only** the three owner emergency handoff files from `vps_bundle/` there:
         - `C:\ats-owner-tools\manual_on_live.ps1`
         - `C:\ats-owner-tools\manual_release_live.ps1`
         - `C:\ats-owner-tools\HANDOFF_LIVE.md`
         Run an offline Saturday sanity check in **PowerShell 7 (`pwsh -NoProfile`)** as `<trading_user>` from `C:\ats-owner-tools\` (no state dir exists yet; touches nothing):
         ```powershell
         pwsh -NoProfile -NonInteractive -File C:\ats-owner-tools\manual_on_live.ps1 -Bot FastEval50K
         $LASTEXITCODE
         ```
         *(Check both masked refusals in the tested PowerShell 7 runtime. See the C5 correction in [OPEN_FOR_SESSION.md](OPEN_FOR_SESSION.md).)*
      3. Keep `FastEval50K.cs` and `later_funded\FastFunded50K.cs` in private owner staging storage **outside** `Documents\NinjaTrader 8\`. **DO NOT copy either `.cs` file into `Documents\NinjaTrader 8\bin\Custom\Strategies\` or compile on Saturday 19 Dec.**
    - **Expected result:** Three read-only scripts are in `C:\ats-live\`; two owner handoff scripts + `HANDOFF_LIVE.md` are in `C:\ats-owner-tools\` (inaccessible to `livewatch_ro`); the `pwsh` Saturday check prints exactly one masked line `LIVE request REFUSED - cannot verify local strategy files` with `$LASTEXITCODE` = `1`; and `Documents\NinjaTrader 8\bin\Custom\Strategies\` contains **no** bot `.cs` file.

17. **[Phase 4 — Read-Only SSH Keypair, Sat 19 Dec] Generate a dedicated read-only SSH keypair on the Linux machine** (`RUNBOOK_live_watch.md` §2B.1)
    - **Who:** OWNER (Linux machine)
    - **What to run or click:** Create the private local `live_watch` config/state directories (strictly outside any git repository) and generate a dedicated Ed25519 keypair used **only** for read-only VPS checks:
      ```bash
      mkdir -p -m 700 ~/.config/live_watch ~/.local/state/live_watch
      ssh-keygen -t ed25519 -N "" -C "live_watch_ro" -f ~/.ssh/live_watch_ro_ed25519
      chmod 600 ~/.ssh/live_watch_ro_ed25519
      ```
    - **Expected result:** `~/.config/live_watch` and `~/.local/state/live_watch` exist with mode `0700`; `~/.ssh/live_watch_ro_ed25519` (`0600`) and `~/.ssh/live_watch_ro_ed25519.pub` exist.

18. **[Phase 4 — Restricted Read-Only OpenSSH Server Setup, Sat 19 Dec] Configure Windows OpenSSH Server, dedicated `livewatch_ro` user, NTFS ACLs, `ForceCommand`, and firewall rules** (`docs/SETUP_HOST.md` Step 10; `RUNBOOK_live_watch.md` §2A.2–2A.5)
    - **Who:** OWNER (VPS — administrator session)
    - **What to run or click:** (Verify exact `sshd_config`, quoting, and Windows Firewall syntax against Microsoft's Windows OpenSSH documentation for the chosen Windows edition — exact syntax is `unknown` in project files.)
      1. Install Windows OpenSSH Server (`sshd`).
      2. Create a **dedicated non-administrator Windows user** (example in `RUNBOOK_live_watch.md`: `livewatch_ro`) with **no** RDP / interactive desktop logon rights.
      3. Lock NTFS ACLs on `C:\ats-live\` and its three scripts (plus parent directory protection against modification) so `livewatch_ro` has **Read & Execute only** (no Write/Modify/Delete) and **NO access** to `C:\ats-owner-tools\`, `db\NinjaTrader.sqlite`, `Documents\NinjaTrader 8\log\`, credentials, desktop, or backups.
      4. Grant `livewatch_ro` **Read-Only** NTFS permissions strictly to:
         - `C:\Users\<trading_user>\Documents\NinjaTrader 8\bin\Custom\Strategies\` (list + read `.cs`)
         - `C:\Users\<trading_user>\Documents\NinjaTrader 8\bin\Custom\NinjaTrader.Custom.dll` (read)
         - `C:\Users\<trading_user>\Documents\NinjaTrader 8\FastEval50K\` (leave absent until NinjaTrader creates it at Step 29, then grant list and read only)
         - `C:\Users\<trading_user>\Documents\NinjaTrader 8\FastFunded50K\` (list + read — later for funded)
         Grant **NO write/modify/create/delete permission anywhere**.
      5. Install `~/.ssh/live_watch_ro_ed25519.pub` into the authorized keys file for `livewatch_ro` (protected against modification by `livewatch_ro`).
      6. Configure `sshd_config`: set `PasswordAuthentication no`, `PubkeyAuthentication yes`, and add the `Match User livewatch_ro` block substituting the actual `<trading_user>` and the pinned v45 build/hash (note: `ssh_dispatch.ps1` rejects placeholder text with exit `125`, so supply `-VerifyBuild "v45"` and `-VerifySha256 "6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a"` — this configures the verifier target only and does **not** install v45 on Saturday):
         ```text
         Match User livewatch_ro
             AllowTcpForwarding no
             AllowAgentForwarding no
             X11Forwarding no
             PermitTTY no
             PermitTunnel no
             ForceCommand powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "C:\ats-live\ssh_dispatch.ps1" -NinjaTraderDir "C:\Users\<trading_user>\Documents\NinjaTrader 8" -VerifyScript "C:\ats-live\verify_live_install.ps1" -StateScript "C:\ats-live\live_state_read.ps1" -VerifyBot "FastEval50K" -VerifyBuild "v45" -VerifySha256 "6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a"
         ```
      7. Restrict SSH port access (default port `22`, or owner-chosen port) in **both** the VPS provider's security group/firewall AND Windows Firewall to the owner's management host (or VPN) IP only.
      8. Restart `sshd`, verify `(Get-Service sshd).Status -eq 'Running'`, check effective NTFS permissions locally as owner **without attempting writes to live directories**, and record the VPS SSH host key fingerprint directly on the VPS:
         ```powershell
         (Get-Service sshd).Status
         ssh-keygen -lf C:\ProgramData\ssh\ssh_host_ed25519_key.pub
         ```
    - **Expected result:** `sshd` status is `Running`, password auth is disabled, firewall restricts SSH to the owner's management host only, effective NTFS ACLs confirm strictly read-only access for `livewatch_ro`, and the VPS Ed25519 host key SHA-256 fingerprint is recorded for out-of-band verification. Keep agent access disabled until Step 19–20 confirms every restriction.

19. **[Phase 4 — Local `live_watch` Config & Host Key Pinning, Sat 19 Dec] Pin the VPS SSH host key, configure private `live.env`, and check `shortened.txt`** (`RUNBOOK_live_watch.md` §2B.2, §2B.3, §2B.5)
    - **Who:** OWNER (Linux machine)
    - **What to run or click:**
      1. Capture the VPS SSH host key into `~/.config/live_watch/known_hosts`, verify `ssh-keygen -lf ~/.config/live_watch/known_hosts` matches the fingerprint recorded in Step 18 **exact character-for-character**, and run `chmod 600 ~/.config/live_watch/known_hosts`.
      2. Copy the template outside any git repository and restrict permissions:
         ```bash
         cp /mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_livewatch/live_watch/live.env.example ~/.config/live_watch/live.env
         chmod 600 ~/.config/live_watch/live.env
         ```
      3. Edit `~/.config/live_watch/live.env` privately with actual values (replacing `OWNER` with the actual absolute Linux home path — never `~` — and confirming `LIVE_RUN_DIR` is strictly outside any `.git` repo):
         - `LIVE_SSH_HOST=<vps_ip_or_host>`
         - `LIVE_SSH_USER=livewatch_ro` *(must match Step 18 `Match User`)*
         - `LIVE_SSH_PORT=22` *(or owner-chosen SSH port)*
         - `LIVE_SSH_KEY=/home/<linux_user>/.ssh/live_watch_ro_ed25519`
         - `LIVE_KNOWN_HOSTS=/home/<linux_user>/.config/live_watch/known_hosts`
         - `LIVE_RUN_DIR=/home/<linux_user>/.local/state/live_watch`
         *(Keep the template’s v45 source and build pins and one-micro limit. Fill the VPS’s own DLL hash and loaded MVID after verification. Keep `LIVE_EXPECTED_VERIFIED_FEE=-1` through Stage 2.)*
      4. Inspect `bot/impl_livewatch/live_watch/shortened.txt` against CME's published Equity Index Futures ETH holiday calendar: confirm `2026-12-24` is listed and add any other upcoming shortened CME sessions (`YYYY-MM-DD`).
    - **Expected result:** `known_hosts` (`0600`) matches the VPS host key fingerprint exactly; `live.env` (`0600`) contains valid fail-closed SSH settings outside any git repo; `shortened.txt` matches CME's holiday calendar. **Do NOT install or enable systemd timers yet on Saturday.**

20. **[Phase 4 — Verify Restricted Read-Only SSH Controls, Sat 19 Dec] Run positive and negative dispatcher verification over the restricted read-only SSH key** (`docs/SETUP_HOST.md` Step 10; `RUNBOOK_live_watch.md` §2B.4; `SATURDAY_1219.md` §C)
    - **Who:** AGENT (Linux machine over restricted read-only SSH — **only after** OWNER completes Steps 17–19 and explicitly authorizes the test; OWNER may run these commands directly first)
    - **What to run or click:** Using the pinned `known_hosts`, `BatchMode=yes`, `StrictHostKeyChecking=yes`, and `~/.ssh/live_watch_ro_ed25519` from `live.env` (replace `<port>`, `<ro_user>`, `<host>` from `live.env`):
      1. Positive allowed request — `verify`:
         ```bash
         ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -o UserKnownHostsFile=~/.config/live_watch/known_hosts -o GlobalKnownHostsFile=/dev/null -o IdentitiesOnly=yes -o PasswordAuthentication=no -o RequestTTY=no -i ~/.ssh/live_watch_ro_ed25519 -p <port> -- <ro_user>@<host> "verify"
         ```
      2. Positive allowed request — `state FastEval50K` (and `state FastFunded50K`):
         ```bash
         ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -o UserKnownHostsFile=~/.config/live_watch/known_hosts -o GlobalKnownHostsFile=/dev/null -o IdentitiesOnly=yes -o PasswordAuthentication=no -o RequestTTY=no -i ~/.ssh/live_watch_ro_ed25519 -p <port> -- <ro_user>@<host> "state FastEval50K"
         ```
      3. Negative refusal tests — run each of: interactive SSH (no command), `"whoami"`, `"state FastEval50K -1"`, `"state FastEval50K 0; whoami"`, `sftp`, and local port forwarding (`-L 127.0.0.1:18080:127.0.0.1:22`).
    - **Expected result:**
      - On Saturday 19 Dec (before any bot is installed or run):
        - `"verify"` runs `verify_live_install.ps1` and returns **sanitized `RESULT: FAIL`** (exit `1`) with `bot: FastEval50K`, `expected_build: v45`, `source_exists: no`, `failed_check: source_missing`, zero user paths, and zero account/secret strings. **This sanitized FAIL is expected on Saturday — do NOT install a bot just to get `PASS`.** *(If exit `125` `REFUSED: dispatcher misconfigured` occurs, fix the `sshd_config` paths/arguments in Step 18.)*
        - `"state FastEval50K"` and `"state FastFunded50K"` each run `live_state_read.ps1` and return **sanitized `protocol=live_state_read.v1`, `bot=<FastEval50K|FastFunded50K>`, `error=state_dir_missing`** (exit `1`), confirming `powershell.exe` executes `live_state_read.ps1` cleanly on Windows without syntax/strict-mode errors and leaks zero paths/usernames. An empty folder returns `error=no_live_stem`. Stop and investigate if either folder already exists. *(If `error=unexpected_failure` occurs — e.g., due to Windows PowerShell 5.1 or `livewatch_ro` NTFS ancestor permissions for `Assert-UnlinkedPath` — inspect before relying on `live_watch`; see [OPEN_FOR_SESSION.md](OPEN_FOR_SESSION.md) C5.)*
      - Every negative test (interactive SSH, `whoami`, `-1`, `; whoami`, `sftp`, port forwarding) is **denied** (`REFUSED: disallowed request`, exit `126`, or SSH forwarding/subsystem refusal). If ANY restriction fails, disable agent access immediately until fixed.

21. **[Phase 5 — Baseline Private Backup, Sat 19 Dec] Close NinjaTrader and execute Q6 `"Snapshots + local copy (Recommended)"` (16 Dec ~19:55)** (`docs/SETUP_HOST.md` Step 11)
    - **Who:** OWNER (VPS + private owner-only local storage)
    - **What to run or click:**
      1. Close NinjaTrader cleanly and verify in PowerShell that no NinjaTrader process is running (**never** copy live NinjaTrader DB/state files while running):
         ```powershell
         Get-Process NinjaTrader -ErrorAction SilentlyContinue
         ```
      2. Execute Q6 **`"Snapshots + local copy (Recommended)"`**:
         - **VPS disk snapshot (weekend stopped-NT cadence):** Take the baseline stopped-NT VPS disk snapshot now (and repeat on a weekend stopped-NT schedule).
         - **Encrypted local off-VPS copy:** Store an encrypted local copy on private owner storage off the VPS (outside any git repository) of the Lucid checkout/funded agreements, 14 Dec automation chat replies, and (once created, and after every eval end / payout) the `Documents\NinjaTrader 8\FastEval50K\` and `FastFunded50K\` state folders. For any copied archive (e.g., `robocopy <src> <dst> /E /COPY:DAT`), verify matching file count and total bytes between source and destination.
      3. Verify all backups sit outside any git repository and are inaccessible to `livewatch_ro`.
    - **Expected result:** `Get-Process NinjaTrader` returned empty before backup; baseline stopped-NT VPS disk snapshot and encrypted off-VPS local copy of agreements/records are stored privately outside git and inaccessible to `livewatch_ro`.

22. **[Phase 5 — HARD STOP FOR SATURDAY 19 DEC] Confirm Saturday end-of-day checklist and stop before any bot install** (`SATURDAY_1219.md` §C)
    - **Who:** OWNER (VPS + Linux machine)
    - **What to run or click:** Verify ALL Saturday stop-gates:
      - `Control Center > Strategies` = **`0` rows**.
      - `Documents\NinjaTrader 8\bin\Custom\Strategies\` has **no** `FastEval50K.cs`, `FastFunded50K.cs`, or `FastPass50K.cs`.
      - **Zero** test orders submitted on NinjaTrader or Tradovate.
      - **Zero** `live-watch-*` systemd timers enabled yet on the Linux machine.
      - Unused admin sessions signed out; trading desktop locked/disconnected cleanly.
    - **Expected result:** Saturday 19 Dec setup is complete. **STOP HERE ON SATURDAY.** Next steps wait for Sunday `17:00 CT` market reopen (Step 23), and live bot installation (Steps 24+) waits until **Monday 21 Dec evening D1/D2 drills on `a7-max`**, Monday night readiness review, and explicit owner go-live approval per **`"Drills Mon, live Tue 22 (Recommended)"`** (16 Dec ~19:55). No strategy install, compile, row creation or activation, flat tests or orders on Saturday. The earliest separately authorized install is Tuesday 22 Dec 16:00–16:50 CT.

23. **[Phase 6 — Deferred Market-Open Check, Sun 20 Dec after `17:00 CT` Reopen] Verify live `MNQ 03-27` quotes on the VPS with zero strategy rows** (`SATURDAY_1219.md` §C; `docs/SETUP_HOST.md` Step 5)
    - **Who:** OWNER (VPS)
    - **What to run or click:** After CME's expected Sunday 20 Dec `17:00 CT` reopen, reopen NinjaTrader Desktop on the VPS, connect **only** the LucidPro $50K Evaluation account, and open a market watch / quote view for `MNQ 03-27` (keep `Strategies` tab at `0` rows).
    - **Expected result:** `Connections` is green, `MNQ 03-27` live bid, ask, and last quotes tick normally, `Accounts` shows `$50,000.00` flat with `0` orders/executions, and `Strategies` remains at `0` rows.

24. **[Phase 7 — Deferred Live Bot Installation (ONLY AFTER Monday 21 Dec Drills, Readiness Review & Explicit Owner Go)] Place pinned `FastEval50K.cs` no earlier than Tuesday 22 Dec during the `16:00–16:50 CT` break** (`docs/INSTALL_LIVE.md` §§1–2; `vps_bundle/README.txt`)
    - **Who:** OWNER (VPS)
    - **What to run or click:** During the weekday `16:00–16:50 CT` break (Tuesday 22 Dec at the earliest), confirm: (a) **Monday 21 Dec evening D1/D2 drills on `a7-max` and Monday night readiness review passed** (`"Drills Mon, live Tue 22 (Recommended)"`) and owner explicitly authorized live installation; (b) `0` enabled strategy rows, flat positions, `0` working orders; (c) staged `FastEval50K.cs` (v45, already named as NinjaTrader requires) SHA-256 equals `6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a`:
      ```powershell
      (Get-FileHash <staging>\FastEval50K.cs -Algorithm SHA256).Hash.ToLowerInvariant()
      ```
      Copy `FastEval50K.cs` directly to `Documents\NinjaTrader 8\bin\Custom\Strategies\FastEval50K.cs`. Confirm **no** second `FastEval50K*.cs` and **no** `FastPass50K.cs` exists in `Strategies\`.
    - **Expected result:** Exactly one `FastEval50K.cs` file exists in `Documents\NinjaTrader 8\bin\Custom\Strategies\` with SHA-256 `6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a`.

25. **[Phase 7 — Compile Strategy, Deferred] Compile in NinjaScript Editor and wait 60 seconds for DLL settle** (`docs/INSTALL_LIVE.md` §3)
    - **Who:** OWNER (VPS)
    - **What to run or click:** In NinjaTrader Control Center, open `New > NinjaScript Editor`, press **`F5`** (Compile), verify the compile status bar, then wait a full **60 seconds** after compilation finishes so NinjaTrader finishes any second write to `NinjaTrader.Custom.dll`.
    - **Expected result:** Compilation finishes with **0 errors** and **0 warnings** in `FastEval50K.cs`, and 60 seconds have elapsed before reading the DLL. If any error occurs, **STOP** and do not enable any strategy.

26. **[Phase 7 — Local On-Disk Install Verification, Deferred] Run `verify_live_install.ps1` locally in Windows PowerShell 5.1 (`powershell.exe`) and record DLL metadata** (`docs/INSTALL_LIVE.md` §4A; `OPEN_FOR_SESSION.md` C5)
    - **Who:** OWNER (VPS)
    - **What to run or click:** Run in **Windows PowerShell 5.1 (`powershell.exe`)** (so `ReflectionOnlyLoad` reports the real on-disk `dll_file_mvid`):
      ```powershell
      powershell.exe -NoProfile -ExecutionPolicy Bypass -File C:\ats-live\verify_live_install.ps1 `
        -Bot FastEval50K -Build v45 -ExpectedSha256 6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a
      ```
      Record `dll_sha256` and `dll_file_mvid` in private install notes. Also open `Control Center > Strategies > right-click > New Strategy` and confirm `FastEval50K` appears in the picker (without enabling).
    - **Expected result:** Exit code `0`, `RESULT: PASS`, with `source_exists: yes`, `source_sha256_match: yes`, `legacy_fastpass_source_present: no`, `matching_bot_source_count: 1`, `dll_exists: yes`, `dll_newer_than_source: yes`, `dll_has_build_text: yes` (`FastEval50K v45, module `), `dll_matching_bot_build_texts_count: 1`, `dll_has_namespace: yes` (`NinjaTrader.NinjaScript.Strategies.FastEval`), `dll_has_legacy_fastpass_namespace: no`, `state_folder_exists: no` (expected before first enable), `state_plain_numeric_stem_present: no`, case 1 `state_demo_stem_present: no` and `state_sim_stem_present: no`, or case 2 `state_local_stem_present: no`. Record this VPS’s own verified DLL hash and disk MVID privately. Never copy the test machine’s module identities.

27. **[Phase 7 — Remote Read-Only Install Verification, Deferred] Confirm installation via restricted read-only SSH `verify`** (`docs/INSTALL_LIVE.md` §§4A, 8; `docs/SETUP_HOST.md` Step 10)
    - **Who:** AGENT (Linux machine over restricted read-only SSH)
    - **What to run or click:** Run the pinned `ssh` command from Step 20 with the sole literal request `"verify"`.
    - **Expected result:** Exit code `0`, `RESULT: PASS`, with `bot: FastEval50K`, `expected_build: v45`, `source_sha256_match: yes`, `dll_has_build_text: yes`, `dll_has_namespace: yes`, `dll_sha256` matching Step 26, and zero unmasked account/user path strings.

28. **[Phase 8 — Configure Strategy Row (Disabled), Deferred] Configure the single `FastEval50K` strategy row with Stage 1 settings and read back every field** (`docs/INSTALL_LIVE.md` §5)
    - **Who:** OWNER (VPS)
    - **What to run or click:** In `Control Center > Strategies > right-click > New Strategy`, select `FastEval50K` and set **with `Enabled` UNCHECKED**:
      - **Data Series & Platform (`§5A`):** Instrument = `MNQ 03-27`, Bars = `Minute` / `1` / `Last`, Trading Hours = `<Use instrument settings>`, Break at EOD = `True`, Load Data Based On = `Days`, Days to load = **`300`**, Account = **exact LucidPro $50K Evaluation account** (never DEMO, never plain-numeric), Calculate = `On bar close`, Start behavior = `Wait until flat`, Realtime error handling = `StopCancelClose`, Time in force = `GTC`, Exit on session close = `True` / `30` s, Stop & target submission = `Per entry execution`, Order quantity = `Strategy`, Entries per direction = `1`, Entry handling = `Unique entries`, Bars required to trade = `20`, Max lookback = `TwoHundredFiftySix`, Fill limit on touch = `False`, Include commission = `False`, Slippage = `0`.
      - **All 29 Strategy Properties (`§5B` — Stage 1):** `BacktestChain=False`, `ChainStart=2019-11-25`, `TradeLogPath=""`, **`AccountStartBalance=50000`**, `FloorOverride=0`, **`ProfitTarget=3025`** *(MUST override default `3000`)*, `TrailingDrawdown=2000`, `FloorLock=100`, `AbandonBelowRoom=1000`, `DeadRoom=60`, `NewAccountDelayMinutes=30`, `Funded=False`, `FundedVersion=10`, **`MaxMicros=1`** (`Size -> MaxMicros`), `CostPerMicro=2.0`, `ShareNight=0.20`, `ShareOpen=0.30`, `ShareMidday=0.20`, `DrillTimes=""`, `DrillSide=0`, `DrillStopTicks=40`, `DrillTargetTicks=80`, `DrillHoldMinutes=10`, **`DrillAccount=""`**, **`DrillOnly=True`**, **`VerifiedRoundTurn=-1`**, `FundedEndDate=""`, `FundedDataExceptions=""`, **`CashOnlyEntryPerMicro=-1`**.
      Click `OK` with `Enabled` still **UNCHECKED**, reopen `Properties`, and read back every field.
    - **Expected result:** Exactly `1` disabled `FastEval50K` row appears in `Strategies` with every Stage 1 setting verified (zero order authority).

29. **[Phase 8 — Stage 1 Empty-Schedule Observation, Deferred] Enable Stage 1 (`DrillOnly=True`, `DrillTimes=""`) during active market hours and verify all 13 checks locally** (`docs/INSTALL_LIVE.md` §§4B, 6A–6B)
    - **Who:** OWNER (VPS)
    - **What to run or click:** During an active market window (NOT during `16:00–17:00 CT`), confirm green connection, `$50,000.00` cash, and `0` positions/orders/executions. Open `New > NinjaScript Output` and clear it. Check **`Enabled`** on the Stage 1 row and click **`OK`** immediately on the `"Order Confirmation"` dialog (Q5 `"Keep ON (Recommended)"`). Wait **15–20 seconds** for the first 5-second `WatchTick` check and two heartbeat writes `>= 7` s apart. Inspect NinjaScript Output and `Documents\NinjaTrader 8\FastEval50K\{<stem>.log,<stem>.txt,<stem>.txt.heartbeat}` locally (never paste raw logs or account IDs into chat).
    - Once NinjaTrader creates the evaluation state folder, verify effective NTFS permissions before Step 30. Confirm `livewatch_ro` has read-only access (list and read) and NinjaTrader can still write its state.
    - **Expected result:** All 13 checks in `docs/INSTALL_LIVE.md` §6B pass:
      1. Exactly one Output DataLoaded line: `FastEval50K v45, module <loaded_guid>, Calculate=OnBarClose` (record `<loaded_guid>` privately).
      2. Zero `Simulation drills enabled on ...` lines.
      3. Settings line 1: `session close enabled=True, seconds=30, tick=0.25, point value=2, fees per micro=unknown, first fill requires reconciliation`.
      4. Settings line 2: `trading hours CME US Index Futures ETH / CME US Index Futures ETH, cash sessions 120, ranges <N >= 20>, MaxMicros 1, quantity Strategy, brackets PerEntryExecution` with **no** VORB/sizing warnings.
      5. Log build line immediately before `startup` matches the **same** `<loaded_guid>`.
      6. `startup <account> MNQ 03-27, run=<32-hex>, stateOk=True, orders and prices connected=True, flat=True, recovery required=False`.
      7. `session <YYYY-MM-DD>, confirmed cash 50000.00, model 0.00, floor -2000.00, room 2000.00, daily 0.00, status trading`.
      8. `live on MNQ 03-27, start 50000.00, yardstick <positive>, active contract True, mode evaluation, status trading`.
      9. `watchdog started, heartbeat <path>\<stem>.txt.heartbeat, run=<same 32-hex>`.
      10. **v45 C4 Connection check:** both services `Connected`, or only qualifying startup `Status=Connecting, PriceStatus=Connecting` before the first timer check with `live Status=Connected, live PriceStatus=Connected, deferred=True` (repeated qualifying reports may share one deferral) followed at the first check by **exactly one** `connection confirmed, deferred update cleared`. **STOP** for any other non-Connected status, missing clearance, renewed deferral, or disconnect.
      11. `<stem>.txt` has exact 17 format-9 keys (`format=9`, `mode=evaluation`, `FundedVersion=10`, `start=50000`, `floor=-2000`, `status=`, `confirmedProfit=0`, `modelProfit=0`, `dayPnl=0`, `recoveryRequired=0`, empty `pendingSignal`/`pendingDate`, all 4 dates = current CT trading date).
      12. `<stem>.txt.heartbeat` two reads `>= 7` s apart: all 9 keys, advancing UTC times (`d1 <= c1 < d2 <= c2`), same `run`, `completed=True`, `held=False`, `manualHold=False`, `stateOk=True`, `validated=True`, `recoveryRequired=False`.
      13. Zero `HOLD:`, zero `additional safety fault:`, `0` orders/executions/positions, `0` relevant errors in `Documents\NinjaTrader 8\log\log.<YYYYMMDD>*.txt`.

30. **[Phase 8 — Stage 1 Remote State Check & Pin Update, Deferred] Verify `LIVE`-masked read-only state via SSH and populate Stage 1 consistency pins in `live.env`** (`RUNBOOK_live_watch.md` §2B.3–2B.4; `docs/SETUP_HOST.md` Step 10)
    - **Who:** AGENT (Linux machine over restricted read-only SSH) + OWNER (Linux machine)
    - **What to run or click:**
      1. **AGENT:** Run the pinned `ssh` command from Step 20 with request `"state FastEval50K"` while Stage 1 is running.
      2. **OWNER:** After verifying masked output, pin the VPS’s own verified identities and settings in `~/.config/live_watch/live.env`: `LIVE_EXPECTED_START_BALANCE=50000`, `LIVE_EXPECTED_BUILD=v45`, `LIVE_EXPECTED_MVID=<loaded_guid from Step 29>`, `LIVE_EXPECTED_SOURCE_SHA256=6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a`, `LIVE_EXPECTED_DLL_SHA256=<dll_sha256 from Step 26>`, `LIVE_EXPECTED_MAX_MICROS=1`. Keep `LIVE_EXPECTED_VERIFIED_FEE=-1` through Stage 2 and stopped reconciliation.
    - **Expected result:** `state FastEval50K` exits `0`, outputs `protocol=live_state_read.v1`, `nt.running=True`, `clock.tzId=Central Standard Time`, `rec.account=LIVE`, `id.startup=N/N`, `id.watchdog=N/N`, two advancing heartbeats, and **zero** real account names, stems, or user paths.

31. **[Phase 8 — Stage 1 Clean Switch-Off, Deferred] Switch off Stage 1 and confirm clean shutdown** (`docs/INSTALL_LIVE.md` §7A)
    - **Who:** OWNER (VPS)
    - **What to run or click:** Confirm flat & `0` working orders in Control Center `Positions` / `Orders`, uncheck `Enabled` on the `FastEval50K` row, inspect `<stem>.log` and `<stem>.txt.heartbeat` (two reads `>= 7` s apart), and recheck `Positions` / `Orders`.
    - **Expected result:** Last `<stem>.log` line is `<timestamp> watchdog stopped, recovery required=False , stateOk=True, validated=True, run=<run>`, heartbeat is stationary (two identical reads `>= 7` s apart), and Control Center shows flat with `0` working orders.

32. **[Phase 8 — Stage 2 First Live Trade (`MaxMicros=1`, Fee Discovery), Earliest Tue 22 Dec with Explicit Owner Go] Enable `MaxMicros=1`, supervise trade 1 continuously, and reconcile fees while NinjaTrader is CLOSED** (`docs/INSTALL_LIVE.md` §6C.1; `docs/RECOVERY.md` §5; `"Drills Mon, live Tue 22 (Recommended)"`)
    - **Who:** OWNER (VPS + browser)
    - **What to run or click:** Only after Monday 21 Dec drills + readiness review passed, Stage 1 passed, and the owner gives explicit go (Tuesday 22 Dec at the earliest): Complete Step 34’s Stage 2 preparation before enabling. Check the running row afterward. Check the calendar and active monitoring, retain the VPS’s own build pins and keep fees unknown. Avoid overlapping critical DEMO work. The owner must switch off before Wednesday 23 Dec 17:00 CT and stay off for the shortened session (decision 16).
      1. Reopen the saved disabled `FastEval50K` row `Properties`, verify exact LucidPro eval account, `BacktestChain=False`, **`DrillOnly=False`**, empty `DrillTimes` and `DrillAccount`, `ProfitTarget=3025`, **`Size -> MaxMicros = 1`** (Q10), **`VerifiedRoundTurn=-1`**, **`CashOnlyEntryPerMicro=-1`**. Read this last value back independently in Properties because the startup settings line omits it. Click `OK`, check **`Enabled`**, and click **`OK`** on the `"Order Confirmation"` popup (Q5 `"Keep ON (Recommended)"`).
      2. Immediately check Output / `<stem>.log` for `MaxMicros 1` and `fees per micro=unknown, first fill requires reconciliation` (disable immediately via §7A if not `1`).
         - **Session on Linux, Tuesday 22 Dec after 17:00 CT.** From `bot/impl_livewatch` run `bash live_watch/live_check.sh evidence FastEval50K` after startup with advancing audits. Repeat promptly at the first post-close HOLD while still running if possible. The owner must **never wait** for either read, a retry or a result before emergency action or switch-off. The session uses a separate 30-second read with no scheduled cache, lock or wake. No new timer is needed.
         - Exit 0 means the running sample passed. Exit 1 requires attention. Expect HOLD, recovery required and open reservation after a fill. Inspect `$LIVE_RUN_DIR/FastEval50K/on-demand/<check>/evidence.json` privately. A missing result, other alerts or missing measurement require independent investigation. The stopped run cannot supply a running fee measurement. Follow `RUNBOOK_live_watch.md` §3 and reconcile while stopped regardless of outcome.
      3. **Supervise continuously** with BOTH independent emergency routes ready (Control Center Cancel/Close AND Tradovate web/mobile Flatten). Remember: with `VerifiedRoundTurn=-1`, an entry-side cash debit can block a strategy exit before the reconciliation HOLD — never assume the bot will close the trade.
      4. Allow one ordinary 1-micro trade to open and close; confirm the expected post-close `HOLD: commission unverified, reconcile calibration trade and cash manually`. Verify flatness and `0` working orders independently, disable the row (§7A), inspect Control Center + Tradovate statement to measure exact per-MNQ round-turn fee (`U1`), whether `Execution.Commission` is populated or cash-only (`U2` -> `CashOnlyEntryPerMicro`), and order/execution IDs (`C9`). Check the private watcher evidence for `measuredFeePerSideUSD` if available. It cannot clear a HOLD or verify the fee. Never use DEMO fees for live settings.
      5. **Close NinjaTrader completely** (`Get-Process NinjaTrader -ErrorAction SilentlyContinue` empty) **before** reconciling or replacing the durable record `<stem>.txt` per `docs/RECOVERY.md` §5.
    - **Expected result:** Exactly 1 micro traded; actual Lucid TDV/NT fee (`U1`) and posting model (`U2`) measured; NinjaTrader closed; `<stem>.txt` reconciled with all 17 keys, `recoveryRequired=0`, cleared `pendingSignal`/`pendingDate`, reconciled cash/model/daily/dates/floor, and empty `status=`.

33. **[Phase 8 — Stage 3 Verified Full-Size Live Run (`MaxMicros=40`), Deferred — ONLY After Stage 2 Reconciliation AND Tue 22–Wed 23 Multi-Micro DEMO] Enable full size ONLY after both prerequisites pass** (`docs/INSTALL_LIVE.md` §6C.2; `"Drills Mon, live Tue 22 (Recommended)"`)
    - **Who:** OWNER (VPS)
    - **What to run or click:** Require separate full-size owner approval and an eligible full session. Complete Step 34’s Stage 3 preparation before enabling. Confirm **BOTH** prerequisites are complete: (a) Stage 2 stopped fee reconciliation (`Step 32`), **AND** (b) the **Tuesday 22 (`17:02 CT`) – Wednesday 23 Dec multi-micro DEMO session on `a7-max`** passed (`"Drills Mon, live Tue 22 (Recommended)"`). *(Note Q11 `"Off for shortened days (Recommended)"`: do NOT leave a live row running into Thu 24 Dec Christmas Eve — switch off before `17:00 CT` Wed 23 Dec.)* Reopen NinjaTrader, connect ONLY the LucidPro eval account, reopen the disabled `FastEval50K` row `Properties`, verify all fields, set **`Size -> MaxMicros = 40`**, **`VerifiedRoundTurn = <verified USD/micro RT>`**, and **`CashOnlyEntryPerMicro = <verified entry debit, or -1 if Execution.Commission is populated>`**, click `OK`, check **`Enabled`**, and click **`OK`** on the `"Order Confirmation"` popup (Q5 `"Keep ON (Recommended)"`). Observe startup Output/`<stem>.log` and the next eligible full-session `17:00 CT` rollover (`U6` / `C9`).
    - **Expected result:** Startup `LogSettings()` prints `MaxMicros 40` and `fees per micro=<verified>` (not `unknown`); clean startup + two advancing heartbeats with `held=False`, `recoveryRequired=False`; first `17:00 CT` rollover passes without `IdleHistory` or unexplained history HOLD.

34. **[Phase 8 — Activate Automated Read-Only `live_watch` Systemd Timers, Deferred] Update `live.env`, archive prior Stage 1/2 cache, check `shortened.txt`, and enable the 5 `FastEval50K` timers** (`RUNBOOK_live_watch.md` §2B.5–2B.6, §3)
    - **Who:** OWNER (Linux machine)
    - **Before enabling either row configuration**, complete the preparation below. This step requires no running-row result.
      1. For verified Stage 3 set `LIVE_EXPECTED_VERIFIED_FEE=<verified live round turn>` and `LIVE_EXPECTED_MAX_MICROS=40`. For Stage 2 keep `LIVE_EXPECTED_VERIFIED_FEE=-1` and `LIVE_EXPECTED_MAX_MICROS=1`.
      2. If prior Stage 1/2 checks wrote `$LIVE_RUN_DIR/FastEval50K/state.json` and `masked_log.txt`, archive or move them aside after the verified stop so the next authorized `run` ID starts a clean pin (otherwise `live_eval.py` alerts `run changed`).
      3. Re-check `bot/impl_livewatch/live_watch/shortened.txt` against CME's holiday calendar. **If first activation is Wednesday 23 Dec 2026 after `08:31 CT`**, the morning reminder for Thu 24 Dec has already passed — note that you must manually switch the row off **before `17:00 CT` Wed 23 Dec**.
      4. Copy the 10 template files from `bot/impl_livewatch/live_watch/systemd/` into `~/.config/systemd/user/`, replacing `__LIVE_WATCH_DIR__` with `/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_livewatch/live_watch` and `__LIVE_ENV_PATH__` with `/home/<linux_user>/.config/live_watch/live.env` (MUST be an absolute path — **never** `~`, which systemd leaves literal).
      5. Reload and enable the 5 `FastEval50K` timers (for `FastFunded50K` later, enable ONLY `morning`, `open`, `midday`, `close` — **never** `night`):
         ```bash
         systemctl --user daemon-reload
         systemctl --user enable --now \
           live-watch-morning@FastEval50K.timer \
           live-watch-night@FastEval50K.timer \
           live-watch-open@FastEval50K.timer \
           live-watch-midday@FastEval50K.timer \
           live-watch-close@FastEval50K.timer
         systemctl --user list-timers 'live-watch-*'
         loginctl show-user "$USER" -p Linger
         ```
      6. Confirm the session's `/mnt/data/orderflox-research/box/watch/wait_finding.sh` waiter is armed so `/mnt/data/orderflox-research/box/wake.sh live` findings wake the session (zero desktop popups).
    - **Expected result:** All 5 `FastEval50K` timers show active/scheduled in `America/Chicago` (`Mon..Fri 08:31`, `Sun 17:05 & Mon..Fri 08:35`, `Mon..Fri 11:20`, `Mon..Fri 14:35`, `Mon..Fri 15:35`), `Linger=yes`.
    - **After enabling** the authorized row, verify startup locally. For Stage 2 on Tuesday evening use the on-demand command in Step 32. All five scheduled slots still raise `slot boundary` that evening. The first scheduled check is Wednesday 08:31 CT if the row is still running. After a valid scheduled boundary on a qualified running row, check for `LIVE OK FastEval50K <slot>` (exit 0). Stage 2’s post-fill HOLD and recovery require attention. Verify exposure independently and follow Step 32 without waiting for a check.

35. **[Phase 9 — Routine Live Monitoring & "Off for Shortened Days", Ongoing] Run scheduled read-only checks, verify post-slot flatness, and switch off before shortened holidays** (`RUNBOOK_live_watch.md` §3; `docs/INSTALL_LIVE.md` §6C.3; `SATURDAY_1219.md` §E)
    - **Who:** AGENT (Linux machine over restricted read-only SSH — automated scheduled checks & day-before shortened-day reminders via `wake.sh live`) + OWNER (VPS — independent Control Center/Tradovate checks & all row switch-offs)
    - **What to run or click:**
      - **AGENT:** Systemd timers invoke `live_check.sh <morning|night|open|midday|close> FastEval50K` over restricted read-only SSH and emit one sanitized line (`LIVE OK` or `LIVE ATTENTION`) plus `LIVE REMINDER: <date> shortened, switch the row off before 17:00 CT` on the morning before each date in `shortened.txt`. Never writes on the VPS or switches anything off.
      - **OWNER:** Independently confirm flat positions & `0` working orders after slot flats (`08:35`, `11:20`, `14:35`, and **`15:35 CT`** — 10 min before Lucid's `15:45 CT` cutoff; funded has no `08:35` check). On **any** `LIVE ATTENTION`, inspect Control Center and Tradovate web/mobile directly and follow `docs/RECOVERY.md` (a later `LIVE OK` never clears an unresolved `LIVE ATTENTION`).
      - **Shortened holiday policy (`"Off for shortened days (Recommended)"`, Q11):** Before **every** shortened CME session — starting with **before `17:00 CT` Wed 23 Dec 2026** for Thu 24 Dec Christmas Eve (and verifying Fri 25 Dec and Thu 31 Dec–Fri 1 Jan schedules) — OWNER confirms flat & `0` working orders, disables the live row (`docs/INSTALL_LIVE.md` §7A), pauses the `live-watch-*` timers while intentionally off, and re-enables only for the next full session. Also roll contract on NinjaTrader's rollover date while flat and ensure >= `$1` net P&L trade within every 30 calendar days (inactivity rule).
    - **Expected result:** Routine checks report `LIVE OK`; account is flat before `15:45 CT` every normal day and switched off before `17:00 CT` the evening before every shortened holiday session.

36. **[Phase 9 — Emergency Manual Handoff (`"Live helpers (Recommended)"`, Only If Needed During Live Exposure)] Execute the gated manual handoff locally on the VPS in PowerShell 7 (`pwsh -NoProfile`)** (`vps_bundle/HANDOFF_LIVE.md`; `docs/INSTALL_LIVE.md` §7; `docs/RECOVERY.md` §§2–6; `OPEN_FOR_SESSION.md` C5 & C10)
    - **Who:** OWNER (VPS — locally as `<trading_user>` running NinjaTrader; **never** via remote agent)
    - **What to run or click:** Keep NinjaTrader **open** through `-CheckStop`; **close** NinjaTrader before replacing any durable record. Open ONE clean **PowerShell 7** console (`pwsh -NoProfile`) in **`C:\ats-owner-tools\`** — **NEVER** Windows PowerShell 5.1 (`powershell.exe`, see the correction in [OPEN_FOR_SESSION.md](OPEN_FOR_SESSION.md) C5). Do NOT dot-source scripts; keep this exact `pwsh` console open through release; substitute `FastFunded50K` throughout for funded. *(If the Lucid account name starts with `DEMO` or `Sim` and a C10 patch has not been applied, use the fallback local interactive snippets in `docs/RECOVERY.md` §§2 and 6.)*
      1. Request manual HOLD while the verified row is running:
         ```powershell
         .\manual_on_live.ps1 -Bot FastEval50K
         $LASTEXITCODE
         ```
      2. Confirm `MANUAL ON UTC` in Output/`<stem>.log` and two fresh advancing heartbeats with `manualHold=True` (`docs/RECOVERY.md` §3). Resolve all working orders & signed exposure independently via Control Center Cancel/Close or Tradovate web/mobile Flatten (§4; do not delay independent action if platform/heartbeat is stalled).
      3. Once independently confirmed flat with `0` working orders, **disable the exact strategy row** (leaving NinjaTrader running), verify `<stem>.log` ends with that run's complete `watchdog stopped` line and `<stem>.txt.heartbeat` is stationary (`>= 7` s), then capture the accepted stop in the **same** PowerShell 7 console:
         ```powershell
         .\manual_release_live.ps1 -Bot FastEval50K -CheckStop
         $LASTEXITCODE
         ```
      4. **Close NinjaTrader** (`Get-Process NinjaTrader -ErrorAction SilentlyContinue` empty), keeping the switch in place and the PowerShell 7 console open. Complete independent reconciliation under `docs/RECOVERY.md` §5 and install the reconciled 17-key `<stem>.txt` (`recoveryRequired=0`, empty `pendingSignal`/`pendingDate`, no `RECOVERY` status).
      5. Only after reconciliation and replacement setup are complete, release the switch in that **same** PowerShell 7 console and allow the full 20 seconds:
         ```powershell
         .\manual_release_live.ps1 -Bot FastEval50K
         $LASTEXITCODE
         ```
      6. Follow `docs/RECOVERY.md` §6 before any separately authorized restart.
    - **Expected result:** Each script prints exactly one masked `LIVE` success line with `$LASTEXITCODE` = `0`:
      - Step 1: `LIVE request created UTC … to … - verify acknowledgment`
      - Step 3: `LIVE stop captured in this session - switch kept, reconcile before release`
      - Step 5: `LIVE switch removed after 20 seconds still - lock and gate kept`
      On any failure or nonzero exit, leave `.manual` in place, preserve all files, and follow `C:\ats-owner-tools\HANDOFF_LIVE.md`.

37. **[Phase 9 — Evaluation End (`PASSED` / `FAILED` / `REPLACE`) & Later Funded Transition] Disable, archive, check 4-attempt cap, or transition to `FastFunded50K v5`** (`docs/INSTALL_LIVE.md` §7B; `SATURDAY_1219.md` §A, §B, §E; `RUNBOOK_live_watch.md` §2A.4, §2B.6)
    - **Who:** OWNER (browser + VPS + Linux machine)
    - **What to run or click:**
      - **On `PASSED`** (`FirmPassProfit = 3000.0`; configured `ProfitTarget = 3025`): disable `FastEval50K` (§7A), verify flat & `0` orders, **confirm pass on Lucid's dashboard** (after fees settle), wait for funded upgrade (5–30 min published), complete KYC if prompted, read & save the **actual** presented LucidPro Funded Agreement offline (rechecking VPS clause, DLL OFF, minimum days, 40% consistency, payout caps, and breach wording), archive `Documents\NinjaTrader 8\FastEval50K\<stem>.*` privately (including an encrypted local off-VPS copy per Q6 `"Snapshots + local copy (Recommended)"`), remove the `FastEval50K` row, and stop `FastEval50K` systemd timers. Before starting funded: confirm `FastFunded50K v5` approval, copy `later_funded/FastFunded50K.cs` (`sha256: ed483d359a75a59a11f04d6cb7d8c56312ea13aa1145c0e6284d43cc6d474376`) directly to `Documents\NinjaTrader 8\bin\Custom\Strategies\FastFunded50K.cs`, compile (`F5` + 60 s), update `sshd_config` `-VerifyBot "FastFunded50K" -VerifyBuild "v5" -VerifySha256 "ed483d359a75a59a11f04d6cb7d8c56312ea13aa1145c0e6284d43cc6d474376"`, verify local (`powershell.exe`) & SSH `verify`, check the funded account name privately (non-numeric and C10 `DEMO`/`Sim` prefix check), run Stage 1 (`DrillOnly=True`, `MaxMicros=1`, `AccountStartBalance=50000`, `FloorOverride=0`, `ProfitTarget=3000` unused, verify `mode funded 11`), Stage 2 (`MaxMicros=1` fee parity check), and Stage 3 (`MaxMicros=40`), enable ONLY the **4** `FastFunded50K` timers (`morning`, `open`, `midday`, `close` — **never `night`**), and preserve the `$52,100` buffer plus `$2,000` bot reserve on payouts (stopping & reviewing before any LucidLive transition). **Never** reuse `FastEval50K` state files in `FastFunded50K\`.
      - **On `FAILED` or `REPLACE`:** disable the row (§7A), verify flat & `0` orders, archive `Documents\NinjaTrader 8\FastEval50K\<stem>.*` privately (mandatory before any in-place Lucid reset so stale floor/balance state is never loaded; update Q6 encrypted local copy), remove the old row, stop timers, and check cumulative attempts against the owner's Q7 **`"Cap at 4 attempts (Recommended)"`** (stop and re-examine after 4 failed attempts).
    - **Expected result:** Evaluation cleanly closed and archived; either budget cap is respected before any next purchase/reset, or `FastFunded50K v5` starts cleanly on the new funded account with zero reused eval state and 4 funded timers (`night` excluded).
