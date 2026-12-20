# Fleet v2 Specification

**Status — Design ready. Monday v46 remains frozen.**

I inspected all five requested files, the 7,473-line `FastEval50K.cs`, the 7,573-line funded strategy, `live_eval.py`, and `log_grammar.py`.

Both strategy SHA-256 hashes match Monday’s runbook. All nine bundle checksums pass. Both frozen directory trees remained byte-for-byte unchanged throughout this review.

The workspace is read-only and automatic approval rejected creating `impl_fleet/FLEET_V2.md` with “approval request failed.” The complete specification follows inline.

## 1. Architecture and compatibility

| Host | Accounts | Connection | Strategy |
|---|---|---|---|
| `chi1` | `lucid_e1…N`, `lucid_f1…N` | ChartVPS / Tradovate | v46 eval + v7 funded |
| `chi2` | `boxcar_e1…5`, `boxcar_f1…5` | Boxcar Chicago / Rithmic | Same binaries, independently qualified |
| `chi3` | Future Tradeify aliases | Dedicated host | Exclusive non-MNQ strategy |

Lucid currently permits ten combined evaluation/funded accounts and five active funded accounts per household. Boxcar permits five active funded accounts across its plans. [Lucid limits](https://support.lucidtrading.com/en/articles/11404617-maximum-number-of-accounts) · [Boxcar limits](https://boxcartrading.com/support/account-and-position-limits)

Tradeify requires exclusive algorithm use and ownership. Give it a completely separate strategy and product allowlist. Reject MNQ/NQ and both Fast bots on `chi3`. [Tradeify algorithm rules](https://help.tradeify.co/en/articles/10468318-guidelines-for-traders)

### Frozen-pipeline constraint

Three existing dependencies make an in-place Monday expansion unsafe.

| Existing file | Constraint |
|---|---|
| `impl_livewatch/live_watch/live_state_read.ps1:199–295` | Explicitly rejects multiple stems. |
| `impl_livewatch/live_watch/live_eval.py:1106–1121` | Requires exactly one stem, record, heartbeat, log and lock. |
| `impl_vpskit/vps_bundle_v46/manual_on_live.ps1:46–65` and `manual_release_live.ps1:25–46` | Owner emergency tools also reject multiple stems. |

Additionally, compiling `FastFunded50K` changes the shared `NinjaTrader.Custom.dll`, invalidating Monday’s compiled DLL pin.

**Mandatory isolation**

- Develop exclusively under `bot/impl_fleet/`.
- Preserve `livewatch_ro`, its ForceCommand, `live.env`, caches, timers, bundle and strategy sources.
- Create a separate `fleetwatch_ro` identity and `C:\ats-fleet\` installation.
- Test against disposable copies or an independent NT8 installation.
- After Monday’s single-account operation ends, perform a separately controlled, flat/stopped migration before introducing multiple stems.

The existing owner handoff tools must remain available for Monday. Multi-account operation requires separate alias-aware owner tools before cutover.

### Source reference key

All paths below are relative to `/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/`.

| Key | Exact file |
|---|---|
| **E** | `impl_v46/FastEval50K.cs` |
| **F** | `impl_vpskit/vps_bundle_v46/later_funded/FastFunded50K.cs` |
| **P** | `impl_livewatch/live_watch/live_eval.py` |
| **G** | `impl_livewatch/live_watch/log_grammar.py` |
| **R** | `impl_livewatch/live_watch/live_state_read.ps1` |
| **D** | `impl_livewatch/live_watch/ssh_dispatch.ps1` |
| **L** | `impl_livewatch/live_watch/live_check.sh` |
| **V** | `impl_vpskit/vps_bundle_v46/verify_live_install.ps1` |
| **M** | `impl_vpskit/MONDAY_GOLIVE_V46.md` |

## 2. Windows Fleet protocol

### 2.1 Private `fleet_accounts.json`

Owner-provisioned file at `C:\ats-fleet\private\fleet_accounts.json`.

```json
{
  "schema": 2,
  "host": "chi1",
  "firm": "lucid",
  "feed": "tradovate",
  "revision": 1,
  "contract": "MNQ 03-27",
  "accounts": {
    "lucid_e1": {
      "bot": "FastEval50K",
      "account": "<PRIVATE_EXACT_ACCOUNT>",
      "stem": "<PRIVATE_DERIVED_STEM>",
      "binding": "<RANDOM_32_HEX>",
      "stage": "verified"
    },
    "lucid_f1": {
      "bot": "FastFunded50K",
      "account": "<PRIVATE_EXACT_ACCOUNT>",
      "stem": "<PRIVATE_DERIVED_STEM>",
      "binding": "<RANDOM_32_HEX>",
      "stage": "observe"
    }
  }
}
```

`chi2` uses its own registry with `firm=boxcar`, `feed=rithmic`.

**Validation contract**

- Reject duplicate JSON keys, unknown fields, empty registries and malformed aliases.
- Require unique aliases, bindings, raw accounts and derived stems across both bot directories.
- Detect Windows case-insensitive collisions.
- Reject digits-only, `DEMO*` and `Sim*` identities, even when registered.
- Recompute the stem exactly as the strategies do.
- Require ordinal equality between registered account and record `account=`.
- Bind each alias permanently to its enrollment. A funded promotion receives a new alias and binding.

The strategies convert every non-letter/non-digit UTF-16 character to `_`. Consequently, different account names can produce identical filenames. Exact private account validation is essential.

**Source:** E:4652–4659, 4728–4739, 4917–4926. F:4759–4766.

### 2.2 Actual file inventory

The heartbeat filename is **`<stem>.txt.heartbeat`**.

```text
Documents\NinjaTrader 8\
├── FastEval50K\
│   ├── <stem>.txt
│   ├── <stem>.txt.heartbeat
│   ├── <stem>.log
│   ├── <stem>.lock
│   └── <stem>.manual.gate       optional
└── FastFunded50K\
    └── same per-account layout
```

`.manual` indicates owner intervention and always generates attention.

**Source:** E:4652–4659, 4704–4716, 4748–4761, 4808–4810, 7062–7066. F:4859, 4917, 7171.

### 2.3 `ssh_dispatch_fleet.ps1`

Dedicated restricted SSH endpoint. Accept exactly two case-sensitive grammars.

```regex
\Averify\z
\Astate ((?:lucid|boxcar)_[ef][1-9][0-9]?)(?: (0|[1-9][0-9]{0,7}))?\z
```

Accepted requests include:

```text
verify
state lucid_e1
state lucid_f1 123
state boxcar_e1 0
```

`verify` checks the entire host. `state` selects one registered alias.

Rules:

- Resolve alias through exact registry membership before child invocation.
- Determine bot, stem, build and paths entirely from owner-controlled configuration.
- Never accept raw account names, paths, bot names, scripts or hash arguments.
- Preserve the existing offset range of 0–99,999,999.
- Reject whitespace variations, newlines, extra arguments, leading-zero offsets and unknown aliases.
- Use absolute executable paths and fixed `-NoProfile -NonInteractive -File` invocation.
- Disable forwarding, interactive sessions, file transfer and TTY allocation separately.

Follow D:59–99 and D:104–175 for dispatch structure. [Windows OpenSSH configuration](https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh-server-configuration) · [ForceCommand semantics](https://man.openbsd.org/sshd_config#ForceCommand)

| Exit | Meaning |
|---:|---|
| 0 | Complete validated response |
| 1 | Unsafe or incomplete read/verification |
| 125 | Dispatcher or registry configuration failure |
| 126 | Refused request |

Errors contain fixed codes only. Never echo client input, exceptions or filesystem paths.

### 2.4 `live_state_read_fleet.ps1`

Replace single-stem discovery with **registry-set equality**.

```text
expected = registered (bot, stem) pairs
observed = discovered (bot, stem) pairs

require observed == expected
```

For every request:

1. Enumerate both bot directories, including hidden entries.
2. Reject unregistered stems, wrong-directory stems, duplicate suffixes, forbidden names, links, unexpected files and subdirectories.
3. Require each registered stem’s four mandatory files.
4. Reject persistent `.tmp` files and `.v8` backups. Allow bounded retries during atomic replacement.
5. Parse every registered record and validate all 17 unique format-9 fields, private account identity and mode.
6. Read the requested alias’s record, heartbeat and log using `FileShare.ReadWrite | FileShare.Delete`.
7. Sample heartbeats seven seconds apart. Require stable record contents, matching runs and advancing successful audits.
8. Validate startup identity, watchdog path, manual path and run chronology across the entire log, including the skipped prefix.
9. Repeat inventory validation before returning.

Never open `.lock` or `.manual.gate`.

Retain R:57–117, 297–357, 409–470 and 507–562 safety behavior.

**Important privacy improvement:** R:385–406 masks the selected account. E:3458–3466 logs provider-supplied comments that could contain other accounts. Masking only the selected stem cannot guarantee fleet-wide confidentiality.

I recommend performing full log replay locally on the VPS using an isolated, owner-pinned Python runtime and a Fleet-owned evaluator port. This adds a Fleet-only dependency but eliminates arbitrary log text from SSH entirely.

### 2.5 Wire format

One UTF-8 JSON object, bounded to 256 KiB, with strict field validation.

Common response fields:

```text
protocol = fleet.v2
op
host
firm
feed
revision
```

Additional `verify` fields:

```text
roster[] = {alias,binding,bot,profileSha256}
sources[] = {bot,build,sha256}
dllSha256
diskMvid
inventoryOk
```

Additional `state` fields:

```text
alias, binding, profileSha256, bot, build
sourceSha256, dllSha256, loadedMvid, contract
processCount, timezone, tradeDate
inventoryOk, identityOk, runTag
heartbeat[2] = {
  sampleUtc, dispatchUtc, auditUtc,
  completed, held, manualHold,
  stateOk, validated, recoveryRequired
}
record = {
  start, floor, confirmedProfit,
  modelProfit, dayPnl, status
}
settings = {maxMicros, verifiedRoundTurn}
since, count, prefixTag, fullTag
signedQty, workingOrders, pendingSides
intervals[] = {fromUtc,toUtc,qty}
issues[]
measuredFeePerSideUSD
```

Use VPS-local keyed HMAC-SHA256 tags for log-prefix continuity and run identity. Keep raw account names, stems, order IDs, execution IDs, run GUIDs, log lines and paths permanently on the VPS.

Use fixed issue enums. Unknown evidence returns `INCOMPLETE`, never an inferred healthy state.

### 2.6 `verify_live_install_fleet.ps1`

The existing verifier already counts multiple stems. Its weakness is that it only rejects particular forbidden patterns and does not establish registry equality. See V:326–357 and V:447–455.

Fleet verification must retain all binary checks from V:170–211 and V:223–302 while enforcing complete registered inventories.

| Check | Required result |
|---|---|
| Eval source | Exactly one v46 matching source |
| Funded source | Exactly one v7 matching source when installed |
| Legacy FastPass | Absent |
| Shared DLL | Newer than both installed sources and pinned per host |
| Build strings | Exact expected active versions |
| Namespaces | Correct FastEval and FastFunded namespaces |
| Registry | Exact set equality and complete per-stem inventory |
| Unexpected files | Fail |
| Forbidden accounts | Fail |

Preserve the distinction between disk MVID and loaded strategy MVID. NT8 may produce different values, explicitly documented in V:261–269.

Exact source pins from M:12–15:

```text
FastEval50K v46
5b1eeadf99b771da44828f0d9e945f31c9588bd2c77bdc9becd233f556282a6c

FastFunded50K v7
86acbce5f91cd02e378b7a3e63e9a51ae24f9e2ebe20a55caaa89fec76f1f4ff
```

## 3. Linux orchestrator

### 3.1 Configuration

```text
~/.config/live_watch/
├── live.env                    unchanged
├── fleet.json                 expected roster and policy
└── fleet.d/
    ├── lucid_e1.env
    ├── lucid_f1.env
    └── boxcar_e1.env
```

Example `boxcar_e1.env`:

```ini
HOST_ID=chi2
FIRM=boxcar
FEED=rithmic
BOT=FastEval50K
CONTRACT=MNQ 03-27
STAGE=calibrate
REVISION=1
BINDING=<random-public-binding>

LIVE_SSH_HOST=<private-host>
LIVE_SSH_USER=fleetwatch_ro
LIVE_SSH_PORT=22
LIVE_SSH_KEY=<absolute-path>
LIVE_KNOWN_HOSTS=<absolute-path>
LIVE_SSH_TIMEOUT=30

LIVE_EXPECTED_BUILD=v46
LIVE_EXPECTED_START_BALANCE=50000
LIVE_EXPECTED_MAX_MICROS=1
LIVE_EXPECTED_VERIFIED_FEE=-1
LIVE_EXPECTED_COST_PER_MICRO=2.0
LIVE_EXPECTED_ABANDON_ROOM=300
CASH_ONLY_ENTRY_PER_MICRO=-1

LIVE_EXPECTED_SOURCE_SHA256=<v46-pin>
LIVE_EXPECTED_DLL_SHA256=<host-dll-pin>
LIVE_EXPECTED_MVID=<loaded-mvid>
DISK_MVID=<disk-mvid>
LIVE_MAX_HB_AGE=30
```

Require an explicit Stage 2 reopen date for calibration.

- Parse configuration as data following L:92–155. Never source shell configuration.
- Require owner-only directories and files, 0700/0600.
- Maintain an independent expected roster in `fleet.json`. Deleting an alias configuration must generate an alert.
- Match Windows and Linux profile pins through a digest of canonical, nonidentifying settings.
- Keep all account names exclusively on Windows.

### 3.2 Execution

```bash
fleet_check.sh morning
fleet_check.sh open
fleet_check.sh midday
fleet_check.sh close
fleet_check.sh evidence boxcar_e1
```

Each scheduled pass:

1. Acquire one fleet-wide `flock`.
2. Load and validate the complete roster.
3. Run one `verify` per host.
4. Read aliases concurrently across hosts, with two simultaneous reads per host.
5. Validate identity, build, evidence continuity and slot boundaries.
6. Compute fleet risk and coverage.
7. Persist private evidence atomically.
8. Send exactly one consolidated wake.

Preserve SSH protections from L:214–235, including pinned host keys, BatchMode, disabled password authentication and disabled forwarding.

Proposed limits are 30 seconds per request and 180 seconds per complete scheduled pass.

Private state layout:

```text
~/.local/state/live_watch_fleet/
├── chi1/lucid_e1/<binding>/state.json
├── chi1/lucid_f1/<binding>/state.json
├── chi2/boxcar_e1/<binding>/state.json
└── checks/<timestamp>/summary.json
```

Advance a cursor only after a healthy read and successful evidence persistence. Reject changed prefixes, stale/replayed audits, changed bindings, unexplained restarts and decreasing floors.

`evidence` remains on-demand, offset-zero, 30-second bounded, without cache updates or wake notifications.

### 3.3 Four consolidated timers

Use one service template and four fixed timers.

| Timer | Weekdays CT | Required audit after |
|---|---:|---:|
| Morning | 08:31 | 08:30 |
| Open | 11:20 | 11:15 |
| Midday | 14:35 | 14:30 |
| Close | **15:06** | **15:05** |

```ini
[Timer]
OnCalendar=Mon..Fri *-*-* 15:06:00 America/Chicago
Unit=fleet-watch@close.service
AccuracySec=5s
Persistent=false
```

All four proposed calendar expressions passed `systemd-analyze calendar`.

Change the Fleet evaluator’s close boundary independently. P:79–80 currently hardcodes 15:35 and would reject the earlier Fleet check.

Keep night disabled. Preserve shortened-session reminders and owner shutdown requirements from M:109–111.

### 3.4 Cross-account anti-hedging

The current files cannot provide guaranteed real-time hedge prevention.

E:5708–5769 compares strategy, PositionAccount, account position and execution ledger. E:7062–7066 confirms the heartbeat contains no position quantity. P:2076–2087 checks flatness at evaluation time.

Fleet should reconstruct signed exposure intervals from deduplicated executions and compare overlapping intervals across aliases.

| Condition | Verdict |
|---|---|
| Same-direction exposure | Report aggregate gross quantity |
| Opposing overlapping exposure | `HEDGE` |
| Uncertain overlap or opposing pending entries | `POSSIBLE_HEDGE` |
| Missing account, stale evidence or incomplete chronology | `UNKNOWN` |
| Tradeify MNQ/NQ exposure | `POLICY` |

Include all expiries and correlated product groups. Boxcar explicitly prohibits opposing positions across firms, including correlated instruments. Lucid also prohibits cross-firm hedging. [Boxcar hedging rules](https://boxcartrading.com/support/hedging-rules) · [Lucid hedging rules](https://support.lucidtrading.com/en/articles/11404734-prohibited-hedging)

**Four scheduled polls provide detection and retrospective auditing.** Guaranteed prevention requires separately verified pre-order coordination or serialized exposure. Identical bots on different feeds can generate divergent signals.

### 3.5 Aggregate drawdown

Use the strategy’s actual accounting model.

```text
floorUSD    = start + floor
cashRoom    = confirmedProfit - floor
sizingRoom  = min(confirmedProfit, modelProfit) - floor
```

Source: E:5467–5471, 5506–5531 and P:1718–1749.

Private consolidated report:

```text
Coverage                 6/6
Gross long micros        0
Gross short micros       0
Confirmed profit sum     $...
Modeled daily P&L sum    $...
Cash room sum            $...
Minimum sizing room      $... (boxcar_e1)
Aggregate EOD drawdown   $...
Hedge status             CLEAR
```

Calculate actual aggregate drawdown from each account’s independently maintained peak EOD equity history. A locked floor alone cannot reconstruct the peak.

Never pool risk across accounts. A single breached account fails fleet health regardless of aggregate profitability. Missing equity history produces unknown drawdown.

Public notifications contain aliases, counts and fixed reasons only.

## 4. Rithmic / BoxcarPrime compatibility audit

**Conclusion — v46/v7 are candidates for Rithmic qualification. They are not yet demonstrated compatible.**

Neither strategy contains an ordinary-trading branch explicitly selecting Tradovate, CQG or Rithmic. The provider dependencies arise from callback, accounting, order and history assumptions.

### 4.1 Connection and market-data assumptions

| Assumption | Source evidence | Rithmic qualification |
|---|---|---|
| Bound account and connection object identity | E:4738–4740, 7093–7126. F:7202–7236 | Confirm the assigned accounts remain bound to the same connection objects. |
| Order and price services must both be `Connected` | E:7093–7097 | Test independent price-feed and order-feed outages. |
| Connection display name | E:2837–2847 | Ordinary trading does not require a specific connection name. Only drills explicitly require `Simulation`. |
| Connecting deferral | E:7019–7050, 7130–7149. G:155–191, 227–275 | Only the initial Connecting/Connecting sequence with live services up can defer. Evaluator requires clearance within 60 seconds. |
| Reconnect | E:7162–7225. F:7286–7335 | Loss latches HOLD. Reconnection does not restore trading authority automatically. |
| NT8 topology | External provider requirement | One Rithmic connection per NinjaTrader Desktop instance. Ensure every Boxcar account is visible through that connection. |
| Plugin mode | External provider requirement | Direct mode leaves plug-in disabled. Bridged mode requires R\|Trader Pro running first with Allow Plugins enabled. |
| Concurrent data sessions | External provider requirement | Boxcar includes one market-data session. Avoid disconnecting NT8 with another data-enabled login. |

[NinjaTrader Rithmic evaluation connection guide](https://vendor-support.ninjatrader.com/s/article/Connecting-To-Evaluation-Services-via-Rithmic-Connection?language=en_US) · [Boxcar platform and session rules](https://boxcartrading.com/support)

### 4.2 Historical data and signal generation

| Assumption | Exact source | Required test |
|---|---|---|
| MNQ 1-minute primary, $2 point value | E:2204–2207 | Confirm instrument mapping. |
| Secondary 59-minute series | E:2174–2178 | Required even with night disabled. |
| Last data, matching ETH templates, 0.25 tick | E:4813–4841 | Verify both series. |
| 120 cash sessions and minimum 10 sizing ranges | E:2389–2398, 4849–4852. P:1433–1449 | Confirm history completeness. Monday additionally specifies ≥20 ranges. |
| Active expiry | E:7285–7293. G:13–28 | Current monitoring grammar accepts only `03-27` or `MAR27`. |
| VORB reference open | E:4490–4512 | Uses **23:01 UTC**, equivalent to 17:01 CST or 18:01 CDT. Test DST and missing reference bars. |
| VORB continuity and volume | E:4502–4536, 4566–4593 | Compare bar gaps, historical volume, momentum and opening ranges across feeds. |
| VBreak2 | E:4603–4641 | Requires the first minute after 17:00 CT, complete 30-minute buckets, prior range and volume-weighted price. |
| Bar freshness | E:2898–2918 | Rejects ages below −2 seconds or above 120 seconds. |
| Timestamp normalization | E:2818–2827, 4053–4056. P:1665–1687 | Verify provider timestamps, Windows/NT time zones and two-second execution tolerance. |

A provider-dependent bar difference can produce different entry directions. Include signal divergence in anti-hedging qualification.

### 4.3 Commission and cash accounting

This is the highest-priority accounting compatibility issue.

Boxcar publishes **MNQ $0.50 per side, $1.00 round trip**. [Official Boxcar commissions](https://boxcartrading.com/support/supported-products-and-commissions)

NinjaTrader documents that Rithmic and CQG account values may exclude commissions and that local commission templates affect reporting. Actual execution and cash behavior must be measured. [NT8 Accounts documentation](https://ninjatrader.com/support/helpGuides/nt8/accounts_tab.htm)

| Assumption | Exact source |
|---|---|
| `IncludeCommission=false` default | E:2130 |
| Still reads `Execution.Commission` directly | E:3887–3903 |
| USD `CashValue` events only | E:5187–5214 |
| Cached `Account.Get(CashValue, USD)` | E:5253–5256 |
| Cash-only route selection | E:5258–5271 |
| Expected final cash | E:5273–5282 |
| Unknown commission HOLD | E:5301–5310 |
| Changed commission detection | E:5333–5373 |
| Post-execution event and cached cash agreement | E:5408–5435 |
| Funded equivalents | F:5370–5417, 5448–5480, 5515–5542 |

The two verified routes are:

| Observed behavior | `VerifiedRoundTurn` | `CashOnlyEntryPerMicro` |
|---|---:|---:|
| Execution commissions explain all actual fees | Measured RT | `-1` |
| Execution commissions zero, cash debits independently proven | Measured RT | Measured entry debit |
| Gross-only cash despite actual commissions | **Unqualified** | **Unqualified** |
| Mixed, delayed or amended unexplained fees | **Unqualified** | **Unqualified** |

Both supported routes require:

```text
finalCash = preCash + gross - filledQty × VerifiedRoundTurn
```

Tolerance is $0.005. Zero-net trades require observed movement and a subsequent return to baseline.

`CostPerMicro=2.0` remains a separate modeling assumption.

#### Critical v46 versus evaluator mismatch

| Behavior | Strategy | Existing Python evaluator |
|---|---|---|
| Unverified entry fee burst | Up to 2,000 ms from first debit | 5 ms component burst |
| Prefill debit | Bounded allowance | Component measurement requires post-fill posting |
| Unknown fee measurement | Latches HOLD after first filled close | Requires exactly four matching components per side |
| Cash-only partial fills | Strategy performs additional reconciliation | Component route requires one fill per side |
| Verified single-component debit | Depends on actual cash path | Component route expects at least two entry components |

Sources: E:825–979, 1025–1050. F:815–950. P:779–780, 839–909, 1915–1938, 2020–2128.

**Do not transplant Lucid’s four-component calibration assumption to Boxcar.** A legitimate Rithmic commission sequence could fail the existing evidence parser.

Implement a separate Rithmic evidence profile only after observing its actual posting sequence. Preserve all final cash, identity and order-reconciliation requirements.

### 4.4 Orders, execution IDs and OCO

| Assumption | Source | Risk |
|---|---|---|
| Temporary bracket ID transitions from 32 hex characters to 1–31 decimal digits | E:423–467. F:413–457. P:425–538, 560–599 | Alternative provider ID formats can fail. |
| Entry and FPX temporary-return aliases | E:3289–3341, 4088–4112. P:602–681 | Different callback/return ordering can create ambiguous identity. |
| Explicit execution IDs remain immutable | E:3905–3977, 4045–4056 | Reused or amended IDs can cause ownership loss. |
| Execution callback matches mutable order/execution object | E:3911–3919 | Simultaneous fills may expose inconsistent snapshots. |
| Four signed position views converge | E:5708–5773 | Out-of-order updates can trigger discrepancy handling. |
| Isolated PositionAccount reduction clears after two clean timer audits | E:782–801, 6930–6947 | Test partial fills and delayed position publication. |
| Exact English bracket names and parent signals | E:1952, 4239–4258 | Verify actual adapter output. |
| OCO groups pair stop and target legs | E:697–731, 5809–5845 | Missing or changed OCO evidence can block exit authority. |
| **OCO equals entry execution ID** | P:729–753 | Additional evaluator-specific assumption. |
| StopMarket, Limit and per-entry protection | E:3093–3106, 6559–6664 | Verify coverage during partial fills and cancellations. |
| Nonblocking account collection access | E:229–279, 1374–1449 | Increased simultaneous callbacks may trigger incomplete-evidence HOLD. |

NinjaTrader explicitly warns that simultaneous Rithmic fills may produce unordered events and incorrect position updates. It recommends using passed-by-value execution information. [NT8 OnExecutionUpdate](https://static.ninjatrader.com/support/helpGuides/nt8/onexecutionupdate.htm)

**The most consequential operational difference is OCO residence.** NinjaTrader documents Rithmic OCO as locally simulated. CQG supports most OCO functionality server-side. A disconnected Rithmic NT8 instance can leave an uncancelled sibling order. [Where NinjaTrader orders reside](https://ninjatrader.com/support/helpGuides/nt8/where_do_your_orders_reside_.htm)

Require an independently tested emergency access route and explicit outage rehearsal before qualifying Boxcar.

### 4.5 Session rollover, history and maintenance

| Assumption | Evidence |
|---|---|
| Bar trading date changes strictly after 17:00 CT | E:2290–2297 |
| Wall-clock/execution trading date changes at 17:00 CT | E:4860–4863, 3980–4007 |
| Prior execution rows must remain represented | E:1115–1124, 1423–1428 |
| Prior terminal orders must remain represented | E:1440–1525 |
| Historical execution identity and fee stability | E:1325–1371 |
| Entry snapshots require unique IDs | E:2983–3046 |
| Unexplained idle history causes HOLD | E:6834–6849 |
| Rollover preserves and ratchets the floor | E:5519–5531 |

**There is no automatic live-history purge or reseed at 17:00 in v46.** If the adapter removes required prior history, the strategy can HOLD. Whether the assigned Boxcar system actually prunes those rows remains unverified.

Rithmic publishes simulator maintenance around 16:20–16:45 CT weekdays and Friday night through approximately Sunday 11:00 CT. Confirm the assigned environment’s actual maintenance notices. [Rithmic maintenance information](https://www.rithmic.com/products/exchange-simulator)

Test ordinary rollover and weekend reconnection independently. Never suppress a genuine connection-loss HOLD.

### 4.6 SafetyFlat and Boxcar cutoff

One correction to the proposed architecture: Boxcar’s current published evaluation and simulated-funded cutoff is **15:45 CT**, equivalent to 16:45 ET. Earlier exchange closes take precedence. [Boxcar trading hours](https://boxcartrading.com/support/trading-hours-and-core-rules)

Retain 15:15 CT as a conservative internal operational deadline pending the owner’s applicable agreement.

| Event | CT | Source |
|---|---:|---|
| VORB exit | 11:15 | E:45 |
| VBreak2 exit | 14:30 | E:48 |
| SafetyFlat | 15:05 | E:49, F:39 |
| Proposed Fleet close check | 15:06 | New Fleet policy |
| Conservative internal cutoff | 15:15 | 10-minute SafetyFlat buffer |
| Published Boxcar cutoff | 15:45 | 40-minute SafetyFlat buffer |

`SafetyFlat` requests an exit. It cannot guarantee a completed liquidation. Connection, ownership, cash, protection or recovery checks can still block submission.

See E:2342–2349, 3151–3156, 6672–6712 and 6877–6947.

### 4.7 BoxcarPrime economic compatibility

[Official BoxcarPrime rules](https://boxcartrading.com/support/boxcarprime-rules) confirm the proposed account economics.

| Parameter | BoxcarPrime $50K | Compatibility |
|---|---:|---|
| Evaluation target | $3,000 | Matches hardcoded pass threshold |
| EOD MLL | $2,000 | Matches |
| Starting floor | $48,000 | Matches |
| Locked floor | $50,100 | Matches |
| DLL | OFF when selected | Confirm privately |
| Maximum micros | 40 | Matches |
| Funded consistency | 40% | Requires independent payout-cycle accounting |
| Funded retained balance | $52,100 | Bot maintains additional strategic reserve |

Specific implementation details:

- E:2143–2172 defaults `ProfitTarget=3000`. Monday explicitly overrides sizing target to `3025`. The actual pass threshold remains $3,000 under E:99 and 5506–5516.
- F:7493–7500 hardwires funded preset 11.
- F:2735–2775 implements 7.5%/10% room sizing, $300 modeled-day entry cap, no overnight slot and forced-one-micro risk capped at 20% room.
- F:2717–2732 implements payout-cycle consistency in Analyzer mode.
- F:5745–5748 and P:1764–1768 provide a live payout reminder using the $2,100 buffer plus $2,000 strategic reserve.

**The live funded bot does not independently certify 40% payout eligibility.** Track actual best net day and positive cycle net profit from the last approved payout. Flag missing cycle history.

## 5. Minimal implementation tree

```text
bot/impl_fleet/
├── FLEET_V2.md
├── fleet_accounts.json.example
├── profiles.json.example
├── fleet.json.example
├── alias.env.example
├── windows/
│   ├── fleet_common.ps1
│   ├── ssh_dispatch_fleet.ps1
│   ├── live_state_read_fleet.ps1
│   ├── verify_live_install_fleet.ps1
│   ├── fleet_replay.py
│   └── fleet_grammar.py
├── linux/
│   ├── fleet_check.sh
│   └── fleet_eval.py
├── systemd/
│   ├── fleet-watch@.service
│   ├── fleet-watch-morning.timer
│   ├── fleet-watch-open.timer
│   ├── fleet-watch-midday.timer
│   └── fleet-watch-close.timer
├── owner/
│   ├── manual_on_fleet.ps1
│   └── manual_release_fleet.ps1
└── tests/
    ├── test_windows.ps1
    ├── test_fleet.py
    └── fixtures/
```

No strategy-source changes. No runtime dependency on importing mutable files from the frozen directories.

The owner scripts are separately installed, desktop-only tools. Preserve the original gate, exclusive lock, acknowledgment, stopped-run proof and 20-second stillness requirements from `impl_vpskit/vps_bundle_v46/manual_release_live.ps1:113–150`.

## 6. Acceptance test matrix

| Suite | Required cases | Pass condition |
|---|---|---|
| Frozen regression | Original tree hashes, nine bundle checksums, original watcher tests on disposable copies | Byte-identical originals and unchanged v1 behavior |
| Dispatch | Valid aliases, boundary offsets, unknown alias, raw stem, wrong case, extra arguments, leading zero, newline | Exact allowlist only |
| Privacy | Sibling names embedded in provider comments, exception messages, paths, old log lines | Zero private identity leakage |
| Inventory | 1, 5 and mixed 5+5 stems, duplicate sanitized names, wrong folder, missing heartbeat, numeric/DEMO/Sim, links, stale temporary files | Exact registry equality |
| Concurrent reads | Atomic state replacement, heartbeat overwrite, log append, busy locks | No strategy interference or false healthy snapshot |
| Binary verification | Wrong source, duplicate source, wrong build, stale DLL, changed loaded MVID | Host rejected |
| Incremental evidence | Edited prefix, truncation, changed run, stale heartbeat, damaged cursor | No unauthorized cursor advancement |
| Rithmic fees | Execution commissions, single cash debit, four-item burst, 5/6 ms and 2,000/2,001 ms boundaries, gross-only cash | Only demonstrated posting patterns accepted |
| Rithmic execution | Partial fills, reordered callbacks, changed IDs, missing OCO, sibling cancellation failure | Unresolved evidence always ATTENTION |
| Rollover | 17:00 CT, history pruning, weekend reconnect, DST, shortened sessions | Correct dates, floor and restart behavior |
| Fleet aggregation | Opposing positions with zero net, historical overlap, missing host, stale alias, locked floor | No false fleet clearance |
| Scheduling | Four timers, overlapping invocation, host timeout, wake failure, evidence mode | Single scheduled notification and bounded execution |
| Owner recovery | Mixed-account handoff, wrong alias, changed stop proof, funded promotion | Exact account isolation |

## 7. Recommended rollout

1. **Monday:** Leave the frozen single-account pipeline completely untouched.
2. **Offline Fleet qualification:** Synthetic five-account and mixed eval/funded fixtures. Complete privacy and regression tests.
3. **Boxcar qualification:** Separate host, one account, observation first, independently supervised one-micro calibration, rollover and outage testing.
4. **Lucid migration:** Owner-controlled flat/stopped transition after Monday’s pinned operation ends. Verify both installed builds and new shared DLL pins.
5. **Multi-account expansion:** Require demonstrated fee, partial-fill, OCO, history and anti-hedging compatibility before adding simultaneous exposure.
6. **Tradeify:** Separate future implementation with exclusive strategy identity and non-MNQ instrument enforcement.

**Bottom line:** Fleet monitoring is feasible without modifying either bot. Rithmic compatibility remains conditional on actual fee posting, order identity, callback sequencing, history retention and local OCO behavior. Those are the release gates.

One final verification detail: the current bundle manifest hashes to `b45ffeef9aebb2d6a03a611040480e39f0e318a5862f4a0c621f42d2ef133294`, which differs from the explicitly pre-C10 hash in M:16–18. All nine individual entries verified successfully. I preserved the existing manifest unchanged.