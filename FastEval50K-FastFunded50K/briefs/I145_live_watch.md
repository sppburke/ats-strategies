Context (please read first): the owner's own NinjaTrader 8 strategies FastEval50K and FastFunded50K. They will run on the owner's
own Windows VPS on a prop-firm evaluation account. You write a small tool kit and its offline tests in your current folder
(`bot/impl_livewatch`) only. Work alone: do not start other agents. Do not use the network. Run nothing on any machine except offline
tests with stubs in your folder.

The owner's decision (16 Dec ~18:20, verbatim label "Slot + morning checks (Recommended)"): as for the DEMO sessions, through the
restricted read-only SSH an agent checks after each slot end (08:35, 11:20, 14:35, 15:35 CT) and each morning and reports in the
session; no popups or desktop notifications of any kind; tools never switch anything off, never send or cancel orders, never write on
the VPS. Background: `NOTES/GOLIVE_1216.md` M1, I4, I5, P6 (path: /mnt/data/ats-strategies-backtests/NOTES/GOLIVE_1216.md) and
`bot/impl_livehost/OPEN_QUESTIONS.md` Q2/Q3 and Q11. The DEMO equivalents to study and reuse (read them in place; do not edit them):
`bot/ord_fe/` and `bot/ord_ff/` (slot checks: `controller.py`, `slots.py`, `state_eval.py`, `log_grammar.py`, their tests) and
`bot/rehearsal_fe/state_read.ps1` (the DEMO state read). The live host design: `bot/impl_livehost/SETUP_HOST.md` (Step 10: one
dedicated non-administrator user, owner-installed key, a forced command that accepts only the exact request `verify` and runs
`verify_live_install.ps1`), `INSTALL_LIVE.md`, `verify_live_install.ps1`. Strategy code: `bot/review_live41/FastEval50K_v44.cs`
(FastFunded50K v4: `bot/review_ff4/FastFunded50K_v4.cs`; a v5 with the same startup-connection change is being built), recovery guide
`bot/review_live41/RECOVERY.md`.

Deliver in `live_watch/`:
1. `live_state_read.ps1 -Bot FastEval50K|FastFunded50K` (VPS side, read-only, shared-read opens that never block the bot): finds the
   single live account stem in `Documents\NinjaTrader 8\<Bot>\` (refuse 0 or more than 1; refuse DEMO*, Sim* and digits-only stems),
   and prints what the local evaluator needs (record fields, heartbeat age, run ids, the log since a given line, hashes, NinjaTrader
   running, clock), with the stem and any account name replaced by `LIVE`. Encoded size and output size reasonable for SSH.
2. `ssh_dispatch.ps1`: the forced command; accepts exactly `verify`, `state FastEval50K`, `state FastFunded50K` (an optional numeric
   line offset is fine), refuses everything else; plus a minimal unified diff of `SETUP_HOST.md` Step 10 for it (`SETUP_HOST.diff`).
3. Local side: `live_check.sh <slot|morning> <bot>` (ssh with BatchMode and a pinned known_hosts from a `live.env` filled on Saturday;
   fail closed) piping into `live_eval.py` (reuse the ordinary kits' log grammar and checks: heartbeat fresh, no HOLD or terminal status
   unless expected, flat and no working order after each slot end, no connection problems beyond the permitted startup pair, record
   and model consistent, evaluation/funded status), printing exactly one line `LIVE OK <bot> <slot>` or `LIVE ATTENTION <bot> <slot>:
   <reasons>` (never log lines, account names or numbers), saving evidence privately in a run folder outside any repository, and
   reporting it to the session with `/mnt/data/orderflox-research/box/wake.sh live "<line>"`. Systemd user timer templates for the five
   checks (weekdays; Sunday evening start for the night slot), not installed.
4. Shortened sessions (owner decision "Off for shortened days"): `shortened.txt` (start with 2026-12-24, marked "check CME's
   holiday calendar"); the morning check on the day before such a date adds `LIVE REMINDER: <date> shortened, switch the row off
   before 17:00 CT`.
5. `RUNBOOK_live_watch.md` (Saturday setup steps, what each check proves, what it never does) and offline tests with stubs (`pwsh` is
   at `~/.local/pwsh/pwsh` with `DOTNET_ROOT=~/.dotnet-sdk`; synthetic stems only): a normal day, HOLD, stale heartbeat, a position or
   working order after a slot end, the connection pair at startup (accepted) and later (refused), ambiguous or DEMO stems refused, any
   other SSH request refused, ssh failure -> ATTENTION, no account or log text ever printed. Tests use stub `ssh` and stub `wake.sh`
   (never the real ones; make the paths overridable). `TEST_RESULTS.txt` with exact commands.
End your final message with "IMPLEMENTED" or "NOT COMPLETE".
