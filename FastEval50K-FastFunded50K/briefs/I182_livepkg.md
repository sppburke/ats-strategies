Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K and the owner's own live-host tools (a Windows VPS the
owner sets up and operates; agents only ever get read-only SSH there). Work in your current folder (`bot/impl_livepkg`): `bot/` holds an
EXACT mirror of the deployed kits; `prev/bot/` is the same mirror for before-runs. Edit ONLY `bot/impl_vpskit/`, `bot/impl_livewatch/`,
`bot/impl_livehandoff/`, `bot/impl_livehost/`, `bot/install_ff/` and the three files in `notes/` (`SATURDAY_1219.md`,
`run_all_suites.sh`, `mk_ws.sh`: copies of the session's notes; the session deploys them). Everything else is reference.
`v45/FastEval50K_v45.cs` is the FINAL reviewed v45 source (sha256 `6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a`),
with `v45/README_FINAL.md` (review chain) and `v45/CHANGES.md` (what v45 changes against v44). `I179_v45_plan.md` lies beside `bot/`:
read its §2.7 (table + "VPS package references") and §5 item 10 first; this round is that item.
You MAY and SHOULD run read-only local commands and the kits' offline suites. Do not contact the box, the VPS or any other machine; no
network; no other agents. Never print account names or numbers; DEMO evidence only in masked form.

## Facts

- v44 = `5457cd1bab60d972ea15a314412b52871a8a81d1b49d9e95543cc05e005f64f4` (installed on the test machine Thursday). v45 FINAL (above) is
  installed there on Friday 18 Dec 16:00 over the retained calibration state. `bot/install_fe/pins.env` holds `V45=UNREVIEWED_DO_NOT_INSTALL`
  until the session sets the final hash on Friday 14:35 (after this round). Your tools must treat that placeholder as "not pinned" and
  refuse; tests use fixtures, never the live pins file state.
- The VPS bundle `bot/impl_vpskit/vps_bundle/` still carries v44 (`FastEval50K.cs`, `SHA256SUMS`, `README.txt`, `HANDOFF_LIVE.md`).
  Its five PowerShell scripts are byte-identical to their sources today: `impl_livehost/verify_live_install.ps1`,
  `impl_livewatch/live_watch/live_state_read.ps1` and `ssh_dispatch.ps1`, `impl_livehandoff/manual_on_live.ps1` and
  `manual_release_live.ps1`. `later_funded/FastFunded50K.cs` = `install_ff/FastFunded50K_v5_1216.cs` (funded v5; stays UNCHANGED: funded
  strategy changes are a separate owner decision).
- C10 (`impl_vpskit/contingency_c10/`, the Saturday account-prefix contingency: case1 = live name does not start with DEMO/Sim, case2 =
  it does) checks the reviewed bundle's `SHA256SUMS` hash (`061b3f9b...`) and, for case2, the input hashes of
  `impl_livewatch/live_watch/tests/test_live_watch.py` (expects `77df2247...`; the deployed file is now `4adbf26a...` after rounds I177/I181)
  and `impl_livehandoff/test_handoff.ps1` (`e82405da...`, unchanged). As deployed, the case2 procedure would stop on a mismatch.
- Owner decisions that bind the live tools (never weaken them): separate Windows VPS host (Chicago area); restricted read-only SSH;
  numeric refusal only; one micro first, then full size; the first live 1-micro trade only with the owner's explicit go (earliest
  Tuesday 22 Dec, VPS install in the 16:00-16:50 break); VPS Order Confirmation kept ON; snapshots + local copy; the owner switches the
  live row off before Wednesday 17:00 (decision 16). Never carry the DEMO fee values (1.88 per round turn / 0.94 per side) into a live
  configuration: live fees are unknown until measured on the first live trade. The VPS compiles its own build: its module identity
  (MVID, DLL hash) is the VPS's own verified value, never the test machine's.

## The work (I179 §5 item 10 + the §2.7 rows for these kits)

1. **Bundle payload.** Replace `vps_bundle/FastEval50K.cs` with the v45 FINAL (verify the hash), keep `later_funded/` unchanged, update
   every v44 reference in `vps_bundle/README.txt`, `vps_bundle/HANDOFF_LIVE.md`, `SATURDAY_RUN.md`, `docs/SETUP_HOST.md`,
   `docs/INSTALL_LIVE.md`, `docs/RECOVERY.md`, `CHECK.md`, `BUILD.txt`, `OPEN_FOR_SESSION.md` (the lines I179 lists, and any other current
   reference you find; historical records, `docs/orig/` and `*.before_*` files stay untouched). Regenerate `vps_bundle/SHA256SUMS`
   (same nine entries). If a PowerShell script must change, change it at its source kit and copy it; otherwise none changes. Keep
   `BUILD.txt` honest: append a dated section for this refresh rather than rewriting the earlier build log.
2. **C10 rebase.** Rebase both reviewed variants on the refreshed bundle and the CURRENT deployed test files: new expected bundle
   `SHA256SUMS` hash, new final hashes per case, the case2 test-only diffs regenerated against today's `test_live_watch.py` and
   `test_handoff.ps1` (same intent as the reviewed diffs: only the account-prefix expectations change), the case payload scripts unchanged
   unless their base changed, case `SHA256SUMS` regenerated, `tests/test_matrix.py` and `tests/invoke_fixture.ps1` references updated.
   Never bypass or loosen an integrity check. Prove the `APPLY.md` block end-to-end for BOTH cases on throwaway copies of your `bot/`
   tree (run the exact block with `choice=case1`, then on a fresh copy with `choice=case2`; then the c10, livewatch and handoff suites on
   each applied copy); delete the copies afterwards and record the results.
3. **Live watch.** `live_watch/live.env.example` and `RUNBOOK_live_watch.md`: v45 and "the VPS's own verified identities"; keep the
   monitoring schedule and startup diagnostics. Add synthetic tests proving `live_check.sh`/`live_eval.py` accept a v45 configuration and
   refuse a v44 one when v45 is expected. Live cash route (I179 §2.7 row `live_eval.py`): the deployed checker assumes the reported fee
   equals the configured fee and one posting per fill. Add a separately tested cash-only route for providers that post a fill's fee as a
   short burst of cash components (the DEMO provider posts each side's 0.94 as four changes within about 1 ms: 0.35, 0.19, 0.01, 0.39;
   see `R149_cal_evidence.md`): a burst counts as one posting only when it is contiguous, attributable to exactly one fill side, complete,
   and nothing else changes cash in between; with a configured verified fee the burst must sum to it exactly; with the live fee NOT yet
   verified (first live trade) the checker reports the measured per-side fee for the owner and does not treat the configured value as
   truth, while every unexplained cash change (no fill, credits, a second burst, an out-of-window or partial burst) still fails. Keep all
   other checks and the existing single-posting route unchanged. Tests: the R149 burst shape passes; split, interleaved, incomplete,
   duplicated, credit and no-fill variants fail with their reasons; unknown-fee mode reports the measured fee and still fails on each
   adverse variant.
4. **Hand-off.** `HANDOFF_LIVE.md`, `INSTALL_LIVE.diff`, `RECOVERY.diff`: replace current-source/hash and stale C4 references; the
   account-neutral lock and switch helpers keep their behaviour.
5. **FastFunded predecessor.** `install_ff/install_ff.sh` (pin loader ~26-40, validation, allowed hash ~89): add V45 so the FastEval build
   that must be on the machine is the NEWEST pinned one (V45 when it is a sha256); the V45 placeholder or a malformed value stops with a
   clear message; without a V45 line the old V44 behaviour stays. Keep the separate fresh FastFunded-folder check (~306-309) exactly.
   `install_ff` has no tests: add `install_ff/tests/` (offline, fixtures only, no box) covering V45 pinned and installed, V45 placeholder,
   malformed V45, V44-only pins file, installed hash not the newest pin, and an unchanged fresh-folder check. `RUNBOOK_ff.md`: replace
   the stale Friday/V44 text with the conditional Wednesday 23 Dec install after FastEval's session is switched off (wake 15:25, only if
   install_ff accepts V45).
6. **Notes.** `notes/SATURDAY_1219.md`: align with decisions 13-25 and the refreshed kit: Saturday = the owner's VPS host setup, the
   purchase and the C10 prefix answer; no strategy install, compile, row activation or flat tests on Saturday; the earliest VPS install
   is Tuesday 16:00-16:50 with the owner's explicit authorization; point to `impl_vpskit/SATURDAY_RUN.md` as the single ordered
   procedure; keep the purchase and holiday sections. `notes/run_all_suites.sh` and `notes/mk_ws.sh`: also copy `install_ff` and
   `impl_livehost` (both scripts keep their other behaviour) and add a runner line for the new install_ff suite (suite count 24 -> 25 in
   the header comment).

## Tests (owner's rule: regression tests that fail on `prev/` where behaviour changes and pass on yours; no re-review)

Run from `bot/` before (`prev/bot`) and after: `(cd impl_vpskit/contingency_c10 && python3 -B tests/test_matrix.py)`, the livewatch suite
`(cd impl_livewatch && python3 -B live_watch/tests/test_live_watch.py)`, the handoff suite `(cd impl_livehandoff && bash ./test_offline.sh
/tmp/h/.local/pwsh/pwsh)` and your new install_ff suite, all with PowerShell available (`mkdir -p /tmp/h/.local && ln -sfn
/home/<user>/.local/pwsh /tmp/h/.local/pwsh && ln -sfn /home/<user>/.dotnet-sdk /tmp/h/.dotnet-sdk`; `HOME=/tmp/h
DOTNET_ROOT=/home/<user>/.dotnet-sdk PATH=/tmp/h/.local/pwsh:/home/<user>/.dotnet-sdk:$PATH`), plus `(cd vps_bundle && sha256sum --strict -c
SHA256SUMS)`. If a wrapper cannot run in your sandbox, run its cases directly and say so; the session reruns every suite. Never reuse a
variable name that an enclosing function already uses for something else (a previous round broke live_eval that way). List every
changed file (path, old and new sha256) and every changed PowerShell file separately (the session checks those under Windows PowerShell
5.1). Put `CHANGES.md` and `TEST_RESULTS.txt` in THIS folder (not inside a kit). End your final message with "IMPLEMENTED" or
"NOT COMPLETE".
