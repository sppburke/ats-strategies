You are conducting a strict, **read-only** independent code review (`R173`) of two operational kits we just built/upgraded:
1. **NEW Eval → Funded (`FastFunded50K v8`) Rapid Promotion Kit:** `/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_promote/`
   - `promote_eval_to_funded_v8.ps1`
   - `fleet_promote_cutover.py`
   - `README.md`
   - `tests/test_promote.py` (31/31 tests PASS)
2. **Upgraded Live Telemetry Log Pull & Schema Fixes:** `/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_telemetry/`
   - `vps_log_pull.ps1`
   - `log_pull.sh`
   - `telemetry_sync.sh`
   - `schema.py`
   - `tests/test_log_pull.py` (42/42 tests PASS, live `chi1` E2E verified `rejected=0`, `ZERO_LEAKS`)

## Hard Constraints
- **STRICTLY READ-ONLY.** Do NOT modify any file anywhere.
- **Realistic-Impact Calibration:** Report a finding as Blocking ONLY if it demonstrates a concrete, realistic failure on real `chi1` Windows Server 2022 (`pwsh 7.6.11` / Windows PS 5.1) or Linux (`Fleet v2`, `telemetry_sync.sh`, `systemd`) paths, or a real secret/account-ID leak, or a real violation of frozen-file invariants (`impl_v46`, `impl_ff7`, `impl_livewatch`, `impl_vpskit/vps_bundle_v46`). Do NOT flag synthetic edge cases or style nitpicks as Blocking.

## Focus Checks
1. **`impl_promote/`:**
   - Does `promote_eval_to_funded_v8.ps1` safely archive `FastEval50K` state, enforce CME break window (`16:00–16:48 CT`), verify `FastFunded50K v8` hash (`98c2efd4...`), avoid corrupting `fleet_accounts.json` / `profiles.json` on failure, and avoid leaking `-FundedAccount`?
   - Does `fleet_promote_cutover.py` match `impl_fleet/linux/fleet_eval.py`'s exact retirement/enrollment/cursor/permissions invariants?
   - Does `README.md`'s `FastFunded50K v8` Preset 11 row table accurately match `impl_ff8/FastFunded50K.cs`?
2. **`impl_telemetry/`:**
   - Does `vps_log_pull.ps1` open the live NT8 `.log` file non-exclusively (`FileShare.ReadWrite|Delete`) on Windows PS 5.1 without blocking NinjaTrader, and stay safely below Windows's 8,191-char command line limit?
   - Does `log_pull.sh` strictly validate allowlisted inputs, enforce SSH safety flags, reject unmasked leaks, write snapshots atomically (`0600`), and fail-open inside `telemetry_sync.sh`?
   - Are the `schema.py` null-measurement and `RECOVERY` fixes safe and accurate without masking real safety faults?
3. **Frozen Files & Privacy:**
   - Confirm zero secrets/IPs/account IDs/MVIDs in either directory and zero edits to frozen Monday files.

Return a concise review with explicit `VERDICT: GO` or `VERDICT: NO-GO`, listing any Blocking findings with exact `file:line` and concrete failure path.
