You are performing ONE scoped, independent, read-only adversarial code review of **Fleet v2** in `/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_fleet/`.

## Review Scope & Calibration Rules
- Inspect every implemented file in `impl_fleet/` (`windows/`, `linux/`, `owner/`, `systemd/`, `*.example`, `README.md`, `tests/`) against `impl_fleet/FLEET_V2.md` AND the actual 4 bot sources (`../impl_v46/FastEval50K.cs`, `../impl_ff7/FastFunded50K.cs`, `../impl_mffu_eval_v1/FastEval50K_MFFU.cs`, `../impl_mffu_funded_v1/FastFunded50K_MFFU.cs`).
- Classify findings strictly into **Blocking** (concrete, realistic failure: cross-firm or eval/funded mixup bypass, privacy leak of account IDs/stems/logs across SSH, broken compatibility with real startup/record/log output of any of the 4 bots, broken PowerShell or shell quoting/injection/permission bug, broken cursor/HMAC continuity or anti-hedging logic, broken owner manual handoff/release safety, or modification of frozen files) vs **Non-Blocking / Informational**.
- Actively omit contrived test-only harness attacks or style nits.

## Specific Risk Areas to Audit
1. **4-Firm / 4-Bot Anti-Mixup Matrix:**
   - `lucid` (`tradovate`/`cqg`): `lucid_e* -> FastEval50K (v46, FundedVersion=10)`, `lucid_f* -> FastFunded50K (v7, FundedVersion=11)`, `MaxMicros <= 40`.
   - `boxcar` (`rithmic`): `boxcar_e* -> FastEval50K (v46, FundedVersion=10)`, `boxcar_f* -> FastFunded50K (v7, FundedVersion=11)`, `MaxMicros <= 40`.
   - `fundednext` (`tradovate`/`cqg`): `fundednext_e* -> FastEval50K (v46, FundedVersion=10)`, `fundednext_f* -> FastFunded50K (v7, FundedVersion=11)`, `MaxMicros <= 40`.
   - `mffu` (`tradovate`): `mffu_e* -> FastEval50K_MFFU (v1, FundedVersion=10)`, `mffu_f* -> FastFunded50K_MFFU (v1, FundedVersion=21)`, `MaxMicros <= 30`.
   - Check that BOTH Windows (`fleet_common.ps1`, `ssh_dispatch_fleet.ps1`, `verify_live_install_fleet.ps1`, `fleet_grammar.py`, `fleet_replay.py`) AND Linux (`fleet_eval.py`, `fleet_check.sh`) agree 100% on these rules and cannot be bypassed!
2. **Compatibility with Real Bot Outputs:**
   - Verify `fleet_replay.py` and `verify_live_install_fleet.ps1` match the ACTUAL startup notes, build banners, namespaces, `FundedVersion`, `live on` mode strings, `trading hours` line, `MFFU Tier-1 news:` line, `MFFU:` / `funded:` payout reminder lines, and `entry skipped, MFFU ...` lines emitted by all 4 `.cs` files!
3. **Privacy & SSH Boundary:**
   - Verify `ssh_dispatch_fleet.ps1` allowlist, zero client input echoing, and that `live_state_read_fleet.ps1` + `fleet_replay.py` NEVER emit raw account IDs, stems, paths, order/execution IDs, or log lines over SSH.
4. **Owner Tools (`owner/manual_on_fleet.ps1`, `owner/manual_release_fleet.ps1`):**
   - Verify alias-scoped isolation (never touches sibling accounts), gate/lock/ack/stopped-run/20-second-stillness invariants.
5. **Frozen Pipeline Safety:**
   - Verify ZERO files in `../impl_livewatch/live_watch`, `../impl_vpskit/vps_bundle_v46`, `../impl_v46`, `../impl_ff7` were touched and `impl_fleet` never imports from them at runtime.

Return a crisp verdict (`VERDICT: GO` or `VERDICT: BLOCKED`), an explicit numbered list of any verified realistic **Blocking** findings with exact file:line citations and concrete fix specs, and brief Non-Blocking notes.
