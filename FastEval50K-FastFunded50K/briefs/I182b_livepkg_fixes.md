Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K and the owner's own live-host tools (a Windows VPS the
owner operates by hand; agents only ever get restricted read-only SSH there), the local Linux watcher and the test-machine installer of
the funded version (simulated DEMO only). Work in your current folder (`bot/impl_livepkg2`): `bot/` is an EXACT mirror of the deployed
kits (round I182 is deployed in it), `prev/bot/` the same mirror for before-runs. Edit ONLY `bot/impl_livewatch/`, `bot/impl_vpskit/`,
`bot/install_ff/`, `bot/impl_livehandoff/` (only if a fix needs it) and `notes/SATURDAY_1219.md`. `R163_livepkg.md` (the one scoped
review of I182) lies beside `bot/`, with `v45/FastEval50K_v45.cs` (FINAL source, the strategy whose behaviour the watcher must mirror)
and `I182_CHANGES.md` / `I182_TEST_RESULTS.txt` (what I182 did). You MAY and SHOULD run read-only local commands and the kits' offline
suites. Do not contact the box, the VPS or any other machine; no network; no other agents; never print account names or numbers.

## The task: R163's required fixes 1-8, exactly (owner's rule: required fixes are applied with failing tests and NO re-review)

Read `R163_livepkg.md` §"Required fixes" and apply each fix as written there, no more:
1. Unknown-fee trades must never advance the watcher: reject confirmation or retirement of any filled unknown-fee trade, remove the
   measurement from the retired-trade branch, allow discovery only through the retained, unconfirmed reservation with `cash expected NaN`,
   keep the existing no-fill cancellation behaviour (v45 behaviour: `v45/FastEval50K_v45.cs` ~5219-5222, 5245, 5364).
2. Publish `measuredFeePerSideUSD` only on complete, consistent evidence (exactly one reservation and submission, matching pending
   signal/date and RECOVERY record, both held/recovery heartbeat samples, the exact commission-unverified HOLD, valid close arithmetic and
   the final observed settlement; reject contradictory faults and additional trade activity); the three required alerts (HOLD, recovery
   required, open reservation) stay independent of measurement eligibility; remove the Stage 2 HOLD-acknowledgment exception from this path.
3. Bind cash timestamps to the reservation and the preceding trades (execution times against the submission/callback chronology with the
   existing execution-time tolerance; globally nondecreasing cash timestamps; a later reservation can never consume an earlier one's
   interval; equal component ticks stay allowed).
4. Discovery uses the validated observed pre-trade sequence; every intervening idle posting must equal the opening balance.
5. First-trade configuration enforces unknown fees: `LIVE_EXPECTED_VERIFIED_FEE=-1` through Stage 2 in `live.env.example`, the watcher
   runbook and `SATURDAY_RUN.md` (R163 cites lines 257, 366, 392), consistently; Stage 3's separately verified configuration unchanged;
   keep the independent readback of `CashOnlyEntryPerMicro`.
6. C10: pin the exact payload `SHA256SUMS` digests before checking their contents (R163 gives case1 `94cbfce8...` and case2 `53ad7786...`
   for the current payloads; if a payload manifest changes in this round, pin its new digest) and reject unlisted bundle files before
   transfer (an exact inventory, not only `sha256sum --strict -c`).
7. `install_ff.sh`: validate the pin file as one complete assignment per declaration (optional `export`; exactly one valid V45 assignment
   when present; same-line, semicolon-separated, exported duplicates and trailing malformed text all stop; genuinely absent-V45 legacy
   files keep working).
8. Saturday contradictions: remove the state-directory pre-creation option in `SATURDAY_RUN.md` (~219, 276, 329) and check permissions
   once NinjaTrader creates the folder; `docs/SETUP_HOST.md` (~209): document both valid pre-install verifier outcomes (no DLL, or an
   existing unrelated DLL giving the build/namespace failures) while still requiring the missing source; `notes/SATURDAY_1219.md` (~83-86):
   add owner decision 31's branch: if Friday's v45 install fails, v44 stays installed and off, v45 is installed Monday 21 Dec in the
   16:00 break, and every dependent qualification step waits until its prerequisites actually pass.

NOT in this round: R163's owner-first items A (Tuesday-evening on-demand check) and B (verified component attribution) wait for the
owner; R163's backlog items stay backlog. Do not change the strategy, the five shipped PowerShell scripts (unless a fix truly requires
it; then say so), funded v5, or anything outside the kits named above.

## Consequences you must carry through

Your watcher test changes alter `impl_livewatch/live_watch/tests/test_live_watch.py`, which C10 case 2 pins: regenerate the case-2 test
input pin, its test-only patch and output pins together (`contingency_c10/APPLY.md`, case manifests) and prove BOTH APPLY blocks
end-to-end again on throwaway copies (`choice=case1`, then `choice=case2` on a fresh copy; then the c10, livewatch and handoff suites on
each applied copy; delete the copies). If any bundle file changes, regenerate `vps_bundle/SHA256SUMS` and the C10 base/final hashes, and
refresh every documentation digest that names them (`CHECK.md`, `BUILD.txt` as a new dated section, `SATURDAY_RUN.md`, bundle README).

## Tests

Every fix gets the failing test R163 names (it must fail on `prev/bot` and pass on yours); keep all existing cases passing. Run from
`bot/` before (`prev/bot`) and after: `(cd impl_vpskit/contingency_c10 && python3 -B tests/test_matrix.py)`, `(cd impl_livewatch &&
python3 -B live_watch/tests/test_live_watch.py)`, `(cd impl_livehandoff && bash ./test_offline.sh /tmp/h/.local/pwsh/pwsh)`, `(cd
install_ff && python3 -B tests/test_install_ff.py)`, `(cd impl_vpskit/vps_bundle && sha256sum --strict -c SHA256SUMS)`, with PowerShell
available (`mkdir -p /tmp/h/.local && ln -sfn /home/<user>/.local/pwsh /tmp/h/.local/pwsh && ln -sfn /home/<user>/.dotnet-sdk
/tmp/h/.dotnet-sdk`; `HOME=/tmp/h DOTNET_ROOT=/home/<user>/.dotnet-sdk PATH=/tmp/h/.local/pwsh:/home/<user>/.dotnet-sdk:$PATH`). The system
/tmp holds an empty `.git` folder that trips the watcher's "run dir inside repository" guard: point TMPDIR at a private folder outside
/tmp for the watcher suite (as I182 did). Never reuse a variable name that an enclosing function already uses for something else. List
every changed file (path, old and new sha256) and every changed PowerShell file separately. Put `CHANGES.md` and `TEST_RESULTS.txt` in
THIS folder (not inside a kit). End your final message with "IMPLEMENTED" or "NOT COMPLETE".
