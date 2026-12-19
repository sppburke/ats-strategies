# Live Watch Runbook — `FastEval50K` & `FastFunded50K`

**Owner decisions in force (16 Dec 2026):**
- **Q2:** `"Restricted read-only SSH (Recommended)"` — dedicated non-administrator Windows user on the VPS with an owner-installed SSH key and strict forced-command allowlist.
- **Q3:** `"Slot + morning checks (Recommended)"` — automated read-only checks after each slot end (`08:35`, `11:20`, `14:35`, `15:35 CT`) and each morning (`08:31 CT`), plus Sunday evening start (`17:05 CT`) for the `FastEval50K` night slot; reports in the session via `/mnt/data/orderflox-research/box/wake.sh live "<line>"`.
- **Q11:** `"Off for shortened days"` — `shortened.txt` lists shortened CME holiday sessions (starting with `2026-12-24`; check CME's holiday calendar). On the morning before a listed date, the morning check adds `LIVE REMINDER: <date> shortened, switch the row off before 17:00 CT`.
- **Hard rules:** No popups or desktop notifications of any kind. Tools never switch anything off, never submit or cancel orders, never flatten positions, never create `.manual` switches, and never write on the VPS. All times are **US Central (`America/Chicago`)**.

---

## 1. Kit Contents

| File | Side | Purpose |
|---|---|---|
| `live_state_read.ps1` | VPS (read-only) | Shared-read (`ReadWrite \| Delete`) reader for the single live account stem in `Documents\NinjaTrader 8\<Bot>\`; requires one stem, refuses digits-only and applies the selected C10 exclusions; replaces stem, raw account name, and paths with `LIVE` / safe tokens before emitting. |
| `ssh_dispatch.ps1` | VPS (`ForceCommand`) | Accepts **only** exact `verify`, `state FastEval50K [offset]`, or `state FastFunded50K [offset]` (`offset` = `0` or `[1-9][0-9]{0,7}`); refuses everything else (`REFUSED: disallowed request`, exit `126`) without echoing or evaluating input. |
| `SETUP_HOST.diff` | Documentation | Minimal unified diff updating `bot/impl_livehost/SETUP_HOST.md` Step 10 for `ssh_dispatch.ps1` and `live_state_read.ps1`. |
| `live_check.sh` | Local (`quantum`) | Reads private `live.env`, connects via fail-closed `ssh` (`BatchMode=yes`, `StrictHostKeyChecking=yes`, pinned `known_hosts`), pipes output to `live_eval.py`, saves evidence privately outside any repo, prints one line (`LIVE OK` / `LIVE ATTENTION`, plus `LIVE REMINDER` when due), and calls `wake.sh live`. |
| `live_eval.py` & `log_grammar.py` | Local (`quantum`) | Evaluates heartbeats, log grammar, startup vs. later connection pairs, post-slot flatness/working orders, record/model consistency, eval/funded status, hashes, and `shortened.txt`. |
| `live.env.example` | Local template | Template filled on Saturday and saved privately outside any git repository (`~/.config/live_watch/live.env`, `chmod 600`). |
| `shortened.txt` | Local calendar | Shortened CME holiday sessions (starts with `2026-12-24`, marked to check CME's holiday calendar). |
| `systemd/*.timer`, `*.service` | Local templates | Systemd user unit templates for the five checks (**not installed** by this kit). |

---

## 2. Saturday Setup Steps (Owner)

Follow `bot/impl_vpskit/SATURDAY_RUN.md` as the single ordered procedure. Use the selected C10 manifest and reconciled `docs/SETUP_HOST.md`. Keep both strategies staged outside NinjaTrader on Saturday. No strategy install, compile, activation, flat tests or orders. The earliest authorized VPS install is Tuesday 22 Dec 16:00–16:50 CT after qualification and explicit owner approval.

### 2A. VPS Side (Windows VPS, Owner Admin Session)

1. **Use the reconciled Step 10 controls** in `impl_vpskit/docs/SETUP_HOST.md`. The standalone diff records the change to the earlier guide.
2. **Place the three owner-controlled PowerShell scripts** in an administrator-writable, read-only-user-non-writable folder outside `Documents\NinjaTrader 8\`, e.g. `C:\ats-live\`:
   - `C:\ats-live\verify_live_install.ps1`
   - `C:\ats-live\live_state_read.ps1`
   - `C:\ats-live\ssh_dispatch.ps1`
   Lock NTFS ACLs on `C:\ats-live\` and its scripts so the dedicated read-only SSH user has **Read & Execute only** (no Write, Modify, or Delete).
3. **Configure dedicated read-only Windows SSH user (e.g. `livewatch_ro`):**
   - Non-administrator local user; no RDP / interactive desktop logon rights.
   - Grant **Read-Only** NTFS permissions strictly to:
     - `C:\Users\<trading_user>\Documents\NinjaTrader 8\bin\Custom\Strategies\` (list + read `.cs`)
     - `C:\Users\<trading_user>\Documents\NinjaTrader 8\bin\Custom\NinjaTrader.Custom.dll` (read)
     - `C:\Users\<trading_user>\Documents\NinjaTrader 8\FastEval50K\` (list + read)
     - `C:\Users\<trading_user>\Documents\NinjaTrader 8\FastFunded50K\` (list + read)
   - Grant **NO access** to `db\NinjaTrader.sqlite`, NinjaTrader `log\`, credentials, desktop, or backups, and **NO write/modify/create/delete permission anywhere**.
4. **Configure Windows OpenSSH Server (`sshd_config`):**
   - Enable key-only auth (`PasswordAuthentication no`, `PubkeyAuthentication yes`), install the local agent's dedicated public key for `livewatch_ro`, and restrict SSH port access in the VPS firewall/security group to the owner's management host only.
   - Add a `Match User livewatch_ro` block with PTY, forwarding, and subsystems disabled, and `ForceCommand` pointing to `ssh_dispatch.ps1` with owner-fixed paths and pins (verify exact Windows OpenSSH quoting on the chosen Windows Server/Desktop edition):
     ```text
     Match User livewatch_ro
         AllowTcpForwarding no
         AllowAgentForwarding no
         X11Forwarding no
         PermitTTY no
         PermitTunnel no
         ForceCommand powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "C:\ats-live\ssh_dispatch.ps1" -NinjaTraderDir "C:\Users\<trading_user>\Documents\NinjaTrader 8" -VerifyScript "C:\ats-live\verify_live_install.ps1" -StateScript "C:\ats-live\live_state_read.ps1" -VerifyBot "FastEval50K" -VerifyBuild "v45" -VerifySha256 "6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a"
     ```
     *(When transitioning to `FastFunded50K`, update `-VerifyBot`, `-VerifyBuild`, and `-VerifySha256`.)*
5. **Record the VPS SSH host key fingerprint directly on the VPS** (e.g. `ssh-keygen -lf C:\ProgramData\ssh\ssh_host_ed25519_key.pub`) for out-of-band verification on the local machine.

### 2B. Local Side (`quantum`, Owner)

1. **Generate a dedicated keypair for read-only watch only:**
   ```bash
   mkdir -p -m 700 ~/.config/live_watch ~/.local/state/live_watch
   ssh-keygen -t ed25519 -N "" -C "live_watch_ro" -f ~/.ssh/live_watch_ro_ed25519
   chmod 600 ~/.ssh/live_watch_ro_ed25519
   ```
   Install `~/.ssh/live_watch_ro_ed25519.pub` on the VPS for `livewatch_ro`.
2. **Pin the VPS host key (fail closed):**
   Capture the VPS host key into `~/.config/live_watch/known_hosts`, verify its SHA-256 fingerprint matches Step 2A.5 **exact character-for-character**, and set `chmod 600 ~/.config/live_watch/known_hosts`.
3. **Create private `live.env` outside any git repository:**
   ```bash
   cp live_watch/live.env.example ~/.config/live_watch/live.env
   chmod 600 ~/.config/live_watch/live.env
   ```
   Fill in `LIVE_SSH_HOST`, `LIVE_SSH_USER`, `LIVE_SSH_PORT`, `LIVE_SSH_KEY`, `LIVE_KNOWN_HOSTS`, and `LIVE_RUN_DIR` (e.g. `/home/<user>/.local/state/live_watch` — `live_check.sh` refuses any path inside a `.git` repository). Check `LIVE_EXPECTED_BUILD=v45` and the FINAL source hash against the selected package. Use the VPS's own verified identities. Pin `LIVE_EXPECTED_DLL_SHA256` to the verifier’s local DLL hash and `LIVE_EXPECTED_MVID` to the loaded GUID from matching VPS Output and startup log lines. Keep the disk MVID separate. Never reuse test-machine identities. Confirm the account start and cost settings, keep `LIVE_EXPECTED_MAX_MICROS=1` and `LIVE_EXPECTED_VERIFIED_FEE=-1` through Stage 2. Independently read back `CashOnlyEntryPerMicro=-1` in the disabled row’s Properties before each enable. The startup settings line omits this field. For a later authorized funded transition replace all pins with the verified funded v5 identities.
4. **Verify positive and negative SSH dispatcher controls from `quantum`:**
   - Saturday `verify` must give a sanitized `RESULT: FAIL` with `source_missing` for v45. Require `RESULT: PASS` after the authorized install and compile.
   - Before the first start expect `error=state_dir_missing` for the absent state directory. During Stage 1 require a successful masked `state FastEval50K` response.
   - Interactive SSH (`ssh ... livewatch_ro@<host>`), `whoami`, `state FastEval50K -1`, `state FastEval50K 0; whoami`, `sftp`, and port forwarding are all denied (`REFUSED: disallowed request`).
5. **Check `shortened.txt` against CME's holiday calendar:**
   Confirm `2026-12-24` and add any upcoming CME Equity Index Futures ETH early-close dates. **If first activation is Wednesday 23 December 2026 after 08:31 CT**, check the calendar before enabling monitoring. The morning reminder for 24 December has already passed. Verify flatness and zero working orders, then manually switch the row off before 17:00 CT on 23 December and leave it off for the shortened session.
6. **Install and enable the systemd user timers (only when ready to monitor a live session):**
   When copying templates from `live_watch/systemd/` into `~/.config/systemd/user/`, substitute the absolute path to the deployed `live_watch/` for `__LIVE_WATCH_DIR__` and the absolute path to the private configuration for `__LIVE_ENV_PATH__`. For example, use `Environment=LIVE_ENV=/home/OWNER/.config/live_watch/live.env` with the actual home directory. Systemd leaves a leading `~` literal in this value. Then reload and enable the timers.
   - For **`FastEval50K`** (all 5 checks, including Sunday `17:05 CT` night-slot start):
     ```bash
     systemctl --user daemon-reload
     systemctl --user enable --now \
       live-watch-morning@FastEval50K.timer \
       live-watch-night@FastEval50K.timer \
       live-watch-open@FastEval50K.timer \
       live-watch-midday@FastEval50K.timer \
       live-watch-close@FastEval50K.timer
     systemctl --user list-timers 'live-watch-*'
     ```
   - For **`FastFunded50K`** (4 checks — **do NOT enable `night`**, preset 11 has no night slot):
     ```bash
     systemctl --user daemon-reload
     systemctl --user enable --now \
       live-watch-morning@FastFunded50K.timer \
       live-watch-open@FastFunded50K.timer \
       live-watch-midday@FastFunded50K.timer \
       live-watch-close@FastFunded50K.timer
     ```
   Confirm user linger (`loginctl show-user "$USER" -p Linger`) and that the session's `box/watch/wait_finding.sh` waiter is armed so `wake.sh live` findings wake the session.

---

## 3. Schedule & Routine Operations

| Check | Bot(s) | Timer (CT) | Window Covered |
|---|---|---|---|
| `morning` | Eval + Funded | `Mon..Fri 08:31 CT` | Daily running-state & rollover check + day-before `shortened.txt` reminder |
| `night` | **Eval only** | `Sun 17:05 CT`, `Mon..Fri 08:35 CT` | Sunday evening night-slot start (`17:00 CT` CME reopen before `17:59 CT` S6 bar) & post-slot check after `08:30 CT` flat |
| `open` | Eval + Funded | `Mon..Fri 11:20 CT` | Post-slot check 5 min after `11:15 CT` VORB flat |
| `midday` | Eval + Funded | `Mon..Fri 14:35 CT` | Post-slot check 5 min after `14:30 CT` VBreak2 flat |
| `close` | Eval + Funded | `Mon..Fri 15:35 CT` | Pre-cutoff flat check 10 min before Lucid's `15:45 CT` cutoff |

- **Shortened holiday days:** When `morning` prints `LIVE REMINDER: <date> shortened, switch the row off before 17:00 CT`, the owner verifies flat & zero working orders and manually disables the row before `17:00 CT` that evening (`INSTALL_LIVE.md` §7A). Disable/pause the timers while the row is intentionally off, then re-enable when the next full session starts.
- **Planned restart / new run:** Because `live_eval.py` pins the active `run` ID and log hash chain in `$LIVE_RUN_DIR/<bot>/state.json`, an unexpected NinjaTrader restart raises `LIVE ATTENTION ...: run changed`. After an intentional owner restart (e.g., Stage 2 -> Stage 3 or new account), archive or move aside `$LIVE_RUN_DIR/<bot>/state.json` and `masked_log.txt` so the new run starts a clean pin.

### Tuesday 22 December 2026 evening · Stage 2 on demand

After Step 34 preparation and the owner's authorized enable, the **session** runs the following from `bot/impl_livewatch` on Linux. Run once at startup after the audits are advancing and again promptly at the first post-close HOLD if the row is still running. **Never wait for a read, retry or measurement before independent intervention or switch-off.** The owner follows Step 32 on the VPS even if the read is in progress or missed.

```bash
bash live_watch/live_check.sh evidence FastEval50K
```

Use the private Step 30 identity and start pins, v45, cost 2, `LIVE_EXPECTED_MAX_MICROS=1`, `LIVE_EXPECTED_VERIFIED_FEE=-1`, no status or HOLD exception and the independent disabled-row readback of `CashOnlyEntryPerMicro=-1`. The check is limited to Tuesday after 17:00 CT until midnight, with startup at or after the reopen and an advancing post-reopen audit for the Wednesday trading date. All five scheduled checks still report `slot boundary` that evening. The first timer is Wednesday 08:31 CT if monitoring is still active.

- **Exit 0, LIVE OK** means the running sample passed. It cannot authorize an enable, certify a fee or establish continuity between samples.
- **Exit 1, LIVE ATTENTION** requires independent inspection. A filled first trade must stay on HOLD with recovery required and an open reservation. For zero execution fees inspect `$LIVE_RUN_DIR/FastEval50K/on-demand/<check>/evidence.json` privately for `measuredFeePerSideUSD`. Scheduled reports use `checks/<check>/evidence.json`. The value is the observed one-micro side debit. It is available only for complete, consistent, unconfirmed evidence with the exact commission HOLD and those three alerts. Reported nonzero commissions never yield this cash-only measurement.
- **Other alerts, missing measurement, timeout, failed read or no usable result** require manual investigation. A stopped run cannot supply the running measurement. Preserve the evidence and reconcile independently while stopped under `RECOVERY.md` §5. A later OK cannot clear an alert.

The command makes one full restricted state read. It has a 30-second deadline, uses the reader's shared handles and takes no switch, gate, instance or scheduled lock. It writes only to a new private Linux evidence directory, skips the scheduled cache entirely and sends no wake. No timer runs this command. The session reads its sanitized result directly.

### Cash-only verification and attribution limits

For one unambiguous fill per side with matching quantities and zero reported execution fees, check sequential postings in callback order within two seconds of each fill. Each debit must reduce cash. All debits in a burst must arrive within five milliseconds of its first debit, inclusive. A separate exact gross posting follows exit fees when gross is nonzero, except for the verified combined exit below.

- **Discovery** requires one micro, four entry debits and four identical ordered exit debits. It measures the side total without assuming any component amounts. A duplicated two-component sequence presented as four components on both sides can pass.
- **Verified mode** checks at least two components per side, equal counts and exact side totals of half the verified round turn times filled quantity. Different component amounts on the two sides, including substitutions that restore the same totals, can pass. After a complete split entry, a combined exit can instead be one post-execution posting of opening cash plus gross less the full verified fee. The combined exit requires a positive independent `LIVE_EXPECTED_VERIFIED_FEE` pin matching the settings banner. If any intermediate exit debit appears, the full exit fee must precede gross. After two distinct entry debits, an FPX return or remaining-entry cancellation requires the verified entry debit for the quantity filled at dispatch. A preliminary FPX check alone can still lead to a veto.
- **Both modes** can accept an unrelated posting with indistinguishable evidence. These checks cannot identify the economic source of a debit or prove that each fee was charged exactly once. Multiple fills, asymmetric fees and alternative posting order require manual investigation. Never assume DEMO component prices.

For Stage 3 only, replace `LIVE_EXPECTED_VERIFIED_FEE=-1` with the independently reconciled live round turn. For cash-only monitoring independently verify the entry debit and confirm in Properties that `CashOnlyEntryPerMicro` equals half that pin. The banner omits it. Resolve any difference manually. Full size also requires successful multi-micro DEMO and separate owner go. The owner switches off before Wednesday 23 Dec 17:00 CT and stays off for the shortened session.

---

## 4. What Each Check Proves

For a **scheduled check**, `LIVE OK <bot> <slot>` covers the following at sampling time.

1. **Authenticated read-only transport & VPS health:** `ssh` connected with `BatchMode=yes` and the pinned `known_hosts` key; `ssh_dispatch.ps1` ran the fixed `live_state_read.ps1`; NinjaTrader is running (`processCount=1`); VPS timezone is Central (`Central Standard Time`) and clock matches local UTC within tolerance (`<= 60s`).
2. **Single valid live account & masking:** Exactly one live stem exists in `Documents\NinjaTrader 8\<Bot>\` (C10 case 1 excludes DEMO and Sim prefixes, case 2 excludes exact local built-ins, both reject digits-only names), `account=` sanitizes to the filename stem, raw box-side startup/watchdog/manual identity fractions are `N/N`, and all stem/account/path strings were replaced by `LIVE` / safe tokens on the VPS.
3. **Fresh, advancing watchdog:** Two shared-read heartbeat samples taken `>= 7s` apart are both fresh (`<= 30s` old, within `2s` forward tolerance), strictly advancing (`d1 <= c1 < d2 <= c2`), newer than the prior check's last audit (no replay), from the pinned `run` ID, with `completed=True`, `stateOk=True`, `validated=True`, `held=False`, `manualHold=False`, `recoveryRequired=False`.
4. **Append-only log integrity & exact grammar:** On incremental reads (`state <Bot> <offset>`), the VPS `log.prefix_sha256` matches the prior check's full-log line hash; every log line passes `log_grammar.py`; the active run has valid build/settings preamble (`Calculate=OnBarClose`, `>= 120` cash sessions, `>= 10` ranges, no startup warnings), no `watchdog stopped`, no `HOLD:` (an explicit exception applies only with verified fees), no `additional safety fault:`, no `MANUAL` switch or `Simulation drills`, no `FPX exhausted`, and no `cash changed outside a trade`.
5. **Startup connection check.** v45 and v5 allow repeated qualifying `Connecting/Connecting` reports before the first watchdog timer check to share one deferral. Each report must show `live Status=Connected`, `live PriceStatus=Connected` and `deferred=True`. The watcher requires a single `connection confirmed, deferred update cleared` within 60 seconds of watchdog start, before any trade, subsequent rollover or prior check. The initial reconciliation of a prior trading date is part of startup. All other updates must be fully `Connected`. A renewed or uncleared deferral, a loss after watchdog start, or an unavailable live service raises `connection problem`.
6. **Strategy-reported flatness & zero working orders after slot end:** `recoveryRequired=0`, empty `pendingSignal`/`pendingDate`, no unretired `recovery marker`, zero net signed executions, all logged order callbacks in terminal state (`Filled`/`Cancelled`, none `Rejected`), latest `signed strategy ...` is all-zero `agree`, and no unresolved `account obstacle`.
7. **Record, model, and evaluation/funded consistency:** All 17 format-9 keys are present and unchanged during the 7-second read; `mode`/`FundedVersion` match (`evaluation`/`10` for `FastEval50K`, `funded`/`11` for `FastFunded50K`); all four dates match the current CT trading day; trade-by-trade cash, modeled net, daily P&L, EOD floor ratchet, and funded payout reminders match `<stem>.txt`; no unexpected terminal status (`PASSED`/`FAILED`/`REPLACE`/`STUCK`) and no `night` entry on `FastFunded50K`. Optional `source.sha256`, `dll.sha256`, build, MVID, start balance, verified fee, and `MaxMicros` match if pinned in `live.env`.
8. **Shortened-session check:** `shortened.txt` parsed cleanly; the current trading date is not a shortened day; on `morning` the day before a shortened date, `LIVE REMINDER: <date> shortened, switch the row off before 17:00 CT` is emitted and delivered via `wake.sh`.

---

## 5. What This Kit NEVER Does (Hard Boundaries & Operational Limits)

1. **Zero write or trading authority:** Never enables or disables a strategy row, never submits/modifies/cancels orders, never closes positions, never creates/removes `.manual` files, never opens `.lock` or `.manual.gate`, never edits `<stem>.txt`, and never writes any file on the VPS.
2. **Non-blocking reads:** Opens strategy state/heartbeat/log files exclusively with `FileShare.ReadWrite | FileShare.Delete` so NinjaTrader's atomic `SaveState` replacement, heartbeat write, and log append are never blocked.
3. **Zero UI, database, or credential access:** Never runs `pywinauto` / Control Center automation, never opens `NinjaTrader.sqlite` or NinjaTrader's platform `log\`, and never sees or stores NinjaTrader, Lucid, Tradovate, or Windows credentials.
4. **Zero secret or log leakage:** Never prints account names, account numbers, balances, VPS paths/usernames, SSH stderr, or raw log lines to stdout, stderr, `wake.sh`, or `evidence.json`. All raw masked reads stay inside `0700`/`0600` private directories outside any git repository.
5. **Zero desktop popups:** Never invokes `notify-send` or any desktop notification tool.
6. **Honest visibility limits:**
   - Checks are **point-in-time** at the scheduled times or on demand and can miss intratrade anomalies between checks.
   - Flatness and zero working orders are proven from the **strategy's own state files and advancing audits**, NOT from a direct Tradovate broker API or NinjaTrader UI scan. An external order placed directly on Tradovate web/mobile while the strategy is disconnected or stopped would not be independently queried until the strategy audits or the owner checks directly.
   - A stopped local systemd user manager or broken network cannot alert on its own outage (though an unreachable VPS when the timer runs produces `LIVE ATTENTION ...: ssh failed`).
   - A later `LIVE OK` **never** clears an unresolved `LIVE ATTENTION`. On any `LIVE ATTENTION`, the owner inspects NinjaTrader Control Center and Tradovate web/mobile directly and follows `RECOVERY.md`.
