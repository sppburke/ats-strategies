# FastEval50K Windows PowerShell 5.1 check

## Session only

Use the owner's a7-max test machine and simulated DEMO environment on **Thursday, December 17, 2026, during the day**. A suitable start is **10:00 CT**. Reserve 45 uninterrupted minutes. Stay outside **06:25–06:45, 07:25–07:45 and 08:10–08:30 CT**, including the endpoint minutes. **Never run during a NinjaTrader installation or update.** Confirm that no install will start before the check finishes. Scheduling and install status are session checks.

- The drill payload requires exactly one running NinjaTrader process. Leave the existing 8.1.9.1 instance alone. If it is absent or there are multiple instances, defer. The kit does not install anything, start NinjaTrader, interact with its UI or select an account.
- Use the normal session environment with the existing transport links, guard and mask available. Clear test overrides from the session environment. The runner rejects `DRILL_TEST_*` and `A7_NOKILL`. Keep the kit in its delivered location beside the two original implementation directories.
- The rehearsal wrapper uses its managed `/tmp/.../scratchpad/a7` link. Preflight requires it to resolve to the same helper directory as `/mnt/data/orderflox-research/box/a7`. That link was absent in the offline sandbox. If missing in the session, defer until the normal shared link is available. Do not bypass the wrapper.

From the session's Linux shell, run once with no arguments.

```bash
cd /mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_ps51check
bash ps51check/run_ps51check.sh
```

Accept **exit 0** only with every line below, in order. Report just the fixed verdict lines. An offline test transcript cannot establish Windows compatibility.

```text
PS51 PASS guard
PS51 PASS preflight
PS51 PASS swap-setup
PS51 PASS swap-normal
PS51 PASS swap-wrong-hash
PS51 PASS swap-held-lock
PS51 PASS swap-manual
PS51 PASS swap-cleanup
PS51 PASS install-setup
PS51 PASS install-normal
PS51 PASS install-wrong-hash
PS51 PASS install-held-lock
PS51 PASS install-manual
PS51 PASS install-cleanup
PS51 ALL PASS
```

## What the result covers

The first check runs `/mnt/data/orderflox-research/box/guard.sh`. Only status 1 and zero bytes on both streams clear it. The runner projects the Chicago schedule over 2,700 seconds, then rechecks the guard and remaining time before each call. Cleanup has its own 90-second check. The budget covers 24 ordinary calls at 90 seconds each, two lock holders at 180 seconds each and 180 seconds of local margin. These bounds include timeout recovery, kill grace and local checks. The holder runs concurrently with the probe, writer and release.

Each source SHA-256 must match the reviewed file in `bot/impl_recswap/recswap` or `bot/impl_drillrec/drillrec`. The only edits for Windows redirect the profile and Documents expressions to a fresh `C:\ats\tmp\ps51check\<uuid>\Documents` tree for each payload. The original path comparison, guard, proof-age logic, hash and file operations and installer process check remain in place. Each dispatch uses a fresh Unix timestamp. No clock stub is needed on Windows.

The swap uses `bot/rehearsal_fe/box_ps.sh` and the installer uses `bot/drills/box_ps.sh` for all their calls. The runner measures the exact UTF-16LE base64 after argument substitution and refuses 8,100 characters or more. Both wrappers mask output. The runner repeats `/mnt/data/orderflox-research/playback/mask.py` and `sed -E 's/DEMO[0-9]+/DEMO/g'` and admits only exact receipts with empty stderr.

| Case | Required evidence |
| --- | --- |
| setup | Desktop Windows PowerShell 5.1, a new UUID directory with its own marker and a synthetic 17-line RECOVERY record, log, heartbeat, empty lock and manual gate |
| normal | Exit 0 and exactly `SWAP OK` or `INSTALL OK`. A second call verifies the new SHA-256, the marked archive against the original SHA-256, and the remaining files. It restores the original from that verified copy and removes the test archive. |
| wrong-hash | A zeroed current-record digest causes exit 1 and exactly `STOP: changed`. |
| held-lock | A separate process holds the synthetic `.lock` exclusively. A probe must confirm contention, the writer must exit 1 with `STOP: lock`, and the holder must confirm release. The holder expires after 100 seconds without a release signal. |
| manual | An extra empty `.manual` causes exit 1 with `STOP: inventory`. The drill proof selects the switch-absent branch (`w=0`). |
| cleanup | The helper verifies ownership and rejects links, deletes only the UUID tree, then checks absence by path and parent listing. The shared parent stays in place. |

After each refusal the runner verifies the original record, log and heartbeat digests, exact file inventory, empty marker files and absence of an archive. A wrong refusal reason, unexpected output, missing receipt or a changed file fails the run.

## If the check fails

Treat any `PS51 FAIL <case>: <reason>`, `PS51 NOT PASSED`, nonzero exit, interruption or incomplete transcript as unconfirmed. Stop. Do not proceed to any real record operation on the strength of this check, retry automatically, force a lock or relax the guard. A successful cleanup alone says nothing about the failed case.

After a setup dispatch the runner attempts guarded cleanup even on failure. A private `ps51check/pending-<uuid>` file records the payload, synthetic root and owner token until cleanup is confirmed. If one remains, wait for outstanding calls to end. Keep the file private and refer unresolved cleanup to the owner outside guard windows and installs. Check the exact UUID and matching owner marker before any recovery. Never broaden cleanup to the shared parent, follow links or touch real Documents.

## Offline reproduction

Use the commands at the top of [TEST_RESULTS.txt](TEST_RESULTS.txt) from `bot/impl_ps51check`. The test constructs a private replica with stub transports and synthetic guards. It executes local PowerShell with a mapped filesystem, fixed clock, simulated host version and a test-only NinjaTrader process function. The transcript shows both Windows and offline diffs, the per-command lengths and verified synthetic digests. No Windows, NTFS or live transport result is implied.
