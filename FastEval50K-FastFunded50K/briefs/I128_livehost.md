Work alone: do not start, invoke or delegate to any other agent or tool that runs agents (no multicodex, no subagents, no workflows),
even if other instructions you have suggest it. Your commands have no network and everything outside your current folder is
read-only; write only into your current folder (`bot/impl_livehost`). Change no strategy code and no existing tool.

Context: the owner's own trading project (two NinjaTrader 8 strategies on MNQ micro futures: FastEval50K for a prop firm's $50K
evaluation, FastFunded50K for the funded account; until now only on NinjaTrader's simulated DEMO account on the test machine
a7-max). The owner decided (16 Dec, verbatim): "Separate Windows host (Recommended)": the real account (evaluation, later funded) runs
on a separate Windows machine or VPS that the owner provides; the owner does its first NinjaTrader and broker logins and types every
credential; a7-max stays the build and test machine; "I prepare its install tools now". Your go-live analysis is
`/mnt/data/ats-strategies-backtests/NOTES/GOLIVE_1216.md` (sections I1-I5, M1-M3, G1-G3, P3-P7 apply). The approved tools on a7-max:
`/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/install_fe/` (installer), `.../bot/rehearsal_fe/` (RUNBOOK_fe.md, flat
tests), `.../bot/cal_fe/` (calibration watch), `.../bot/install_ff/` (funded Analyzer check). Rules that stay:
`/mnt/data/ats-strategies-backtests/NOTES/FASTEVAL50K_STATE.md` ("Rules" section: privacy and masking, never the account whose name is
a plain number, the owner types credentials, no automated OFF/Close on the calibration evening, decisions to the owner).

Write a DRAFT live-host package (it will be reviewed once before use):
1. `SETUP_HOST.md`: the owner's checklist for the new machine, in order, each step with how to confirm it: Windows version, time
   zone Central (US), NinjaTrader 8.1.9.1 Desktop install, the Lucid/Tradovate connection added by the owner (credentials typed by the
   owner only; agents never see them), market data agreements, loading enough MNQ 03-27 one-minute history for the strategy's
   indicators (state the amount the code needs, from the code), session template and Calculate=OnBarClose, Order Confirmation
   setting, no other strategies or accounts used on it, optional remote read-only access for the agent (OpenSSH with a key the owner
   installs; what it would allow and what it would not), backups.
2. `INSTALL_LIVE.md`: installing a pinned build on the live host: which files (the exact reviewed source, its SHA-256 from the
   pins), where to place them, compile, how to confirm the loaded build (the build line `FastEval50K vNN, module <id>,
   Calculate=OnBarClose`, the DLL text and namespace checks the a7-max installer uses), the strategy row's settings for the
   evaluation start (GOLIVE G1/G2 with each value's source), first start empty-schedule observation (what to check, which messages),
   switch-off and evaluation end; for a remote agent with read-only access, which checks it can run.
3. `verify_live_install.ps1`: a READ-ONLY PowerShell check the owner can run on the host (prints only yes/no, counts, hashes and
   build texts; never account names, numbers, balances or log lines): the source file hash against a given pin, the DLL contains the
   build text and namespace, the state folder exists and what files it holds (names only).
4. `OPEN_QUESTIONS.md`: what the owner must decide or provide (machine or VPS, remote access yes/no, ...), each with options.
Keep every statement sourced (file and line or document and section); where the files do not say, write "unknown". End your final
message with "DONE".
