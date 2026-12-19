Context (please read first): the owner's own NinjaTrader 8 strategies FastEval50K and FastFunded50K, their offline checkers and the
read-only live watcher (`impl_livewatch/live_watch`: it reads the strategy's state files through a restricted read-only SSH command
and raises alerts; it never places, cancels or changes anything). The account it will watch is the owner's prop-firm evaluation
account, a simulated account at the firm. This round touches no account and no machine: files and offline tests only, no network.

You are implementing ONE live-package round in your current folder (`bot/impl_livepkg2`). Owner's rules: required fixes are applied
with failing tests first; work alone (start no other agents); no network. `bot/` and `prev/bot/` are exact mirrors of the deployed
kits: edit only `bot/` (editable kits: `impl_livewatch`, `impl_vpskit`, `install_ff`); `prev/bot/` stays the reference for
before-runs. References beside you: `ref/R163_livepkg.md` (the scoped review of the last live-package round: owner-first items A and
B, and its §Backlog), `ref/LIVE_WATCHER_REPORT.md` (R165 checker findings 2-5 reproduced in `live_eval.py`, with locations, fixes
and tests), `ref/R165_ff6.md`, `ref/I184_CHANGES.md` (how the same four fixes were made in the checkers: `bot/ord_ff/state_eval.py`
and `bot/ord_fe/state_eval.py` are the fixed versions), `I179_v45_plan.md`, `R149_cal_evidence.md`.

## Owner decisions this round implements (verbatim labels; do not re-open them)
- Decision 37 (R163 item A), "Yes, add the check (Recommended)": a separate ON-DEMAND, read-only startup and first-trade evidence
  check that the session runs on Tuesday evening 22 Dec (after 17:00 CT), so that a held first trade's evidence and fee measurement
  are captured while the run is still going (R163 A: after 17:00 every scheduled slot raises `slot boundary`, the first scheduled
  check is Wednesday 08:31, and a stopped run cannot produce the measurement later). Keep every existing scheduled check, timer and
  `slot boundary` behaviour exactly as it is. The check must never delay or block the owner's switch-off: read-only, bounded
  runtime, no lock or file the switch-off needs, no new timer, no state the scheduled checks would then misread. Also resolve the
  `impl_vpskit/SATURDAY_RUN.md` Step 32 / Step 34 contradiction R163 A names (Step 34 asks for a successful running-row check while
  Step 32 requires completing Step 34 before enabling).
- Decision 38 (R163 item B), "Totals, limits written down (Recommended)": KEEP the aggregate cash/fee verification exactly as it is
  (no logic change) and write its limits down precisely in `impl_livewatch/live_watch/RUNBOOK_live_watch.md` (around :122-125) and
  `impl_vpskit/docs/RECOVERY.md` (:323-327): what verified mode and discovery establish and what they cannot (component amounts that
  differ between the two sides but restore the same totals; a duplicated two-component sequence presented as four components; an
  unrelated posting with indistinguishable evidence), that multiple fills, asymmetric fees and alternative posting order need manual
  investigation, and that DEMO component prices are never assumed. Add tests that pin these documented accepted cases as
  accepted-by-design, so documentation and code cannot drift apart.

## Fixes
1. R165 findings 2-5 in `impl_livewatch/live_watch/live_eval.py`, as `ref/LIVE_WATCHER_REPORT.md` describes (bracket migration
   evidence; dispatch during an incomplete split entry; combined exit settlement after a split entry; the `exit (...) waiting for
   unresolved account evidence` diagnostic), each with the failing tests it names, consistent with the fixed `ord_fe`/`ord_ff`.
2. R163 §Backlog "Floating-point serialization" (`live_eval.py` :772-773, 788-813, 1814-1817 at review time): normalize only the
   demonstrated one-ULP raw round-trip serialization noise; every monetary comparison stays as strict as it is today. Tests: the
   one-ULP case passes; a real one-cent difference still fails.
3. R163 §Backlog "Execution-reported first-trade fees" (`live_eval.py` :1857-1875): a correctly reported nonzero commission on a held
   unknown-fee trade must not raise an extra `model inconsistent`. Keep the HOLD and recovery alerts, keep the malformed-model alert
   for a genuinely malformed model, never publish a cash-only measurement for that trade.
4. R163 §Backlog "Installer resume" (`install_ff/install_ff.sh`; R163 cited :19-20, 87-110, 179-189 before a later change, so find
   the current lines): a resumed install after step 4 must be bound to its saved predecessor hash and the current newest pin, and
   refuse any mismatch. Tests in `install_ff/tests/`.
5. Backlog 15: `impl_vpskit/contingency_c10/tests/test_preflight.py` copies `impl_vpskit`, `impl_livewatch` and `impl_livehandoff`
   with `shutil.copytree`; make the copy ignore `.handoff-test.*`, `__pycache__` and every non-regular file (FIFOs, sockets), so it
   cannot race the handoff suite's .NET pipe files.
R163 §Backlog "C10 source coverage" is NOT part of this round (`APPLY.md` is frozen; the session compares all five source copies
itself when it applies C10).

## Frozen: byte-identical at the end (check with cmp against prev/bot and list the result)
- everything in `impl_vpskit/vps_bundle/` (the nine files and `SHA256SUMS`: the owner transfers this bundle to the host today);
- `impl_vpskit/contingency_c10/` except `tests/test_preflight.py` (`APPLY.md`, `case1/`, `case2/`, `TEST_RESULTS.txt`, other tests);
- in `impl_livewatch/live_watch/`: `live_state_read.ps1`, `ssh_dispatch.ps1`, `live.env.example`, `systemd/`, `tests/test_live_watch.py`,
  `tests/fixture.py`, `tests/stub_ssh.py` (C10 pins or patches some of them; the owner copies `live.env.example` today). Put new
  tests in a NEW file, e.g. `live_watch/tests/test_livepkg2.py`, which may import the existing fixtures. Any new setting must have a
  safe default when it is absent from the owner's private `live.env`;
- `RUNBOOK_live_watch.md` before the heading `## 3. Schedule & Routine Operations`, and `impl_vpskit/SATURDAY_RUN.md` up to and
  including Step 22 (the owner follows those parts today): change only later parts;
- all strategy sources and every other kit.
If a fix seems to need a frozen file, do not change it: describe it in CHANGES.md under "Needs a frozen file".

## Rules
Never reuse a variable name an enclosing scope uses. Each new test must FAIL on `prev/bot` and pass on `bot` (doc-pinning tests for
decision 38 may pass on both because the behaviour is unchanged by design; say so for each). Every existing suite keeps passing, run
from the kit folder in `bot/`:
- `impl_livewatch`: `python3 -B live_watch/tests/test_live_watch.py` and your new `python3 -B live_watch/tests/test_livepkg2.py`
- `install_ff`: `python3 -B tests/test_install_ff.py` and `python3 -B tests/test_v6.py`
- `impl_vpskit/contingency_c10`: `python3 -B tests/test_matrix.py`, `python3 -B tests/test_preflight.py`,
  `python3 -B tests/run_suites.py case1` and `... case2` (both exit 0), `... case2 --reviewed` (exits 1 by design)
- with PowerShell available for the C10 suites: `mkdir -p /tmp/h/.local && ln -sfn /home/<user>/.local/pwsh /tmp/h/.local/pwsh &&
  ln -sfn /home/<user>/.dotnet-sdk /tmp/h/.dotnet-sdk`; `HOME=/tmp/h DOTNET_ROOT=/home/<user>/.dotnet-sdk
  PATH=/tmp/h/.local/pwsh:/home/<user>/.dotnet-sdk:$PATH`.
Tests must use only paths inside the kits (no workspace-only paths). No account names or numbers, balances or log lines in any file.

Deliverables here: `CHANGES.md` (per item: file:line, the reproduction, the test that failed before; for decision 37 the exact
command the session runs on Tuesday evening, what each outcome means and why it cannot delay the switch-off), `TEST_RESULTS.txt`
(every suite above with counts, before and after), `CHANGED_FILES.sha256` (sha256 of every changed or added file under `bot/`), and
the frozen-files cmp list. End your final message with "IMPLEMENTED" or "NOT COMPLETE".
