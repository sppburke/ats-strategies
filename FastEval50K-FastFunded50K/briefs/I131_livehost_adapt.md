Context (please read first): these are the owner's own setup notes for a separate Windows machine that will later run the owner's
own NinjaTrader 8 strategy on the owner's own prop-firm account. You only edit documents in your current folder; you run nothing on
any machine, log in nowhere and handle no credentials.

Work alone: do not start, invoke or delegate to any other agent or tool that runs agents (no multicodex, no subagents, no workflows),
even if other instructions you have suggest it. Do not use the network (your commands have none). Write only inside this folder; the
rest of the file system is read-only for you.

Your current folder holds your own drafts of this morning (`SETUP_HOST.md`, `INSTALL_LIVE.md`, `verify_live_install.ps1`,
`OPEN_QUESTIONS.md`; untouched copies in `i128_original/`). The owner has since answered four of the open questions (16 Dec ~11:03 and
~11:14, verbatim):
- Q1: "Windows VPS (Chicago area)". Before provisioning, the owner first checks Lucid's checkout and funded-account agreements for any
  clause about VPS or remote hosts.
- Q2: "Restricted read-only SSH (Recommended)": an owner-installed key on the VPS, with a read-only allowlist of commands for the agent.
- Q8: "Numeric refusal only (Recommended)": the bot refuses any account whose name is only digits (FastEval50K v43, go-live item C3),
  no `AllowedAccount` property.
- Q10: "1 micro first, then full size (Recommended)": `MaxMicros = 1` for the first live trade; full size only after that trade's fee
  reconciliation.
- Builds: the evaluation bot moves to FastEval50K v43 (`/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_v43/`,
  review R144 pending) and the funded bot to FastFunded50K v4 (`.../bot/impl_ff4/`, review R145 pending); the owner chose "v43 if
  approved, else v41" for today's DEMO install on the test box.

Update the four files to these answers, smallest edits only:
1. `OPEN_QUESTIONS.md`: mark Q1, Q2, Q8 and Q10 as decided, with the owner's verbatim answer and date; leave the other questions open
   (keep your recommendation first in each); add the VPS agreement check as the owner's first item.
2. `SETUP_HOST.md`: written for a Windows VPS in the Chicago area (provider-neutral: no provider, product or price names); step 10
   (restricted read-only OpenSSH) is the chosen route, no longer optional; the VPS agreement check is a precondition before
   provisioning; any step that only made sense for a local PC is adapted or marked "not applicable on a VPS".
3. `INSTALL_LIVE.md`: the pin register names FastEval50K v43 and FastFunded50K v4 with "sha256: pinned after review" (keep v41 and v3 as
   the fallbacks they are today); the account refusal is the numeric one only (remove any `AllowedAccount` text); the first live trade
   runs with `MaxMicros = 1` and full size only after the fee reconciliation, with exactly where that setting is changed and checked.
4. `verify_live_install.ps1`: only the changes the three items above require (for example accepting the v43/v4 build lines); keep it
   read-only (it must change nothing on the machine) and parseable by Windows PowerShell 5.1.
Do not add new procedures, tools or questions beyond these answers. Keep every rule the drafts already state about credentials (only
the owner types them), privacy (no account numbers, names or e-mail addresses in any file) and real money.

Deliverables: the four updated files and `CHANGES_I131.md` (one line per change: file, section, what changed, which answer it follows).
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
