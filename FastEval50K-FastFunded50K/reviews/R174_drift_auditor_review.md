# R174: Live Fill vs. Backtest Drift Auditor

**NO-GO, with one Blocking finding.** It is a small fix that I tested in a scratch copy. It is rare and did not occur in your live FastEval50K lane's history. Everything else on your checklist passed, apart from two items that need `chi1`.

## Blocking

**B1. The audit merges two genuine live trades into one** (`drift_audit.py:564-569`, called from `_trade` at line 651)

`same_trade()` treats two trades as one if day, slot, side, size, entry price and exit price are equal, even an hour apart. VBreak2 re-enters every 30 minutes with a fixed target, so an equal entry price usually means an equal exit price.

- **Effect:** One live trade disappears and its P&L drops out of the drift totals. The report shows `MISSED_UNEXPLAINED` and a false P1 `MODEL_PARITY_MISMATCH`.
- **Reproduction:** With two stored wire trades 90 minutes apart, the audit sees one and books $512 of $1,024.
- **Frequency on real bars, 2020–2026:** The FastFunded50K model takes such a pair on 2023-10-20 and 2026-03-13 (2 pairs in 3,157 trades). FastEval50K has none in 2,746.
- **With simulated slippage:** 2 of 4 fixed-seed funded runs (198 sessions each) lost a trade.

Minimal fix, replacing lines 564-565:
```python
    if a["entryBar"] and b["entryBar"]:
        gap = abs(a["entryBar"] - b["entryBar"])
        if gap <= 1 or gap >= 30:  # Slots re-enter on 30-minute bars.
            return gap <= 1
```
With this fix, both failing runs match every trade (471 and 603) and the 26 related tests pass. Please add a regression test with two equal-price trades.

## Non-blocking

1. **Deploy by 23 Dec, or fix the first request** (`ncd_bars.py:177-183`).
   - An empty cache asks for only 14 days, but the history ends 2026-12-08 19:31.
   - From 23 Dec there is no overlap left to validate against, and zero overlap passes silently.
   - From 24 Dec whole days are never fetched. A similar gap in real data left 19 of the next 26 sessions at `INSUFFICIENT_HISTORY`.
   - Fix: start the first request at the history's last day.
2. **A missing minute can raise a false phantom** (`drift_audit.py:211-239`).
   - Only the last bar is checked. Removing one bar before a real signal gave `PHANTOM_SIGNAL` with status `COMPLETE`.
   - 3 of 214 sessions since February have such gaps. A false alert also requires that the strategy saw the missing bar.
3. **"Parity OK" appears when nothing was audited** (`drift_audit.py:926`). Your current data renders as "Parity OK · 0 of 2 sessions audited". `NO_DATA` would be clearer.
4. **Full trade list goes to the journal** (`telemetry_sync.sh:83-84`). `--json` prints the whole document daily, although the file is already written.
5. **MFFU eval settings are ignored** (`drift_audit.py:336-338`). Its log prints `EvalRiskFrac`, `DailyTargetCap`, `DailyEntryStop` and `MaxEntriesPerSlot`. Non-default values would cause false mismatches.

## Checklist results

| Area | Result |
|---|---|
| VPS script | Read-only, shared open, disposed in `finally`, strict allowlists and caps. Encoded command is 4,630 of 8,191 characters. |
| PowerShell 5.1 | No version-7-only syntax. File reading and output use the same calls as `vps_log_pull.ps1`, which already runs through `powershell.exe`. |
| Decoder and roll | The 36-bar real sample matches history exactly. The roll matches your runbook's 2026-12-14. |
| Sizing | 200,000 random cases per bot match the C# rules. The one exception is the MFFU eval night slot, which is disabled. |
| Drift math | Signs are consistent and the components sum to total drift within rounding. |
| Pending bars | Unflushed or partly flushed days and open positions raise no false alerts. |
| `realized model` fix | Changes 1 of 278 real log lines, from 2026.0 to the correct -202.0. |
| v46 logs, privacy | The 21 Dec trade counts once. No private patterns in the JSON, Markdown or report. |
| Fail-open sync | Offline-host and bad-file tests pass. Packages import under a minimal service-like environment. |
| Frozen files | v46, ff7 and v46 bundle hashes match. Nothing in `impl_livewatch` is newer than 19 Dec. |
| Test suite | 109 tests: 108 passed, 1 skipped (needs real `.ncd` files). |

I ran the suite in parallel parts from identical scratch copies, because the tests create folders inside the project. The reviewed files are unchanged. The strategy sources moved to v48, v9 and v2 at 11:03 during this review, and I checked sizing and log parsing against those versions.

## Not yet verified

- **`vps_bars_pull.ps1` on `chi1` itself:** I did not contact the VPS.
- **Whether `chi1`'s 8 Dec file matches the history:** One differing price blocks the stitched file, and every session stays pending.
- **Next check:** After deploying, run `bash bars_pull.sh` once and expect `"ok": true` with a non-null `bars_through`.

VERDICT: NO-GO — B1, `drift_audit.py:564-569`: two real same-day trades with equal prices are merged, which drops one from the drift totals and raises a false P1 parity alert. Fix: treat entries 30 or more minutes apart as separate trades.
