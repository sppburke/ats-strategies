Work alone: do not start, invoke or delegate to any other agent or tool that runs agents (no multicodex, no subagents, no workflows),
even if other instructions you have suggest it. Your commands have no network and everything outside your current folder is
read-only; write only your report files into your current folder (`bot/review_golive`). This is an analysis: change no code and no
tool anywhere.

Context: this is the owner's own trading project. Two NinjaTrader 8 strategies on MNQ micro futures: FastEval50K (to pass a prop
firm's $50K evaluation quickly) and FastFunded50K (to trade the funded account afterwards). Until now they run only on NinjaTrader's
simulated DEMO account. The owner wants both "ready as soon as possible" for real use. Tonight the first one-micro calibration trade
runs on DEMO with FastEval50K v41; a round generalizing the protections to ordinary multi-micro trades (v42) is being built now.

## Read (all readable on this machine)

- The state: `/mnt/data/ats-strategies-backtests/NOTES/FASTEVAL50K_STATE.md` (decisions, rules, builds), the backlog
  `/mnt/data/ats-strategies-backtests/NOTES/BACKLOG_before_real_money.md`, today's plan `/mnt/data/ats-strategies-backtests/NOTES/PLAN_1216_today.md`.
- The plan behind the bots: `/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/README.md` and
  `/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/HANDOVER_1215_evening.md`; the prop-firm study `/mnt/data/prop-firm-plan-2026-12-02.md`
  and `/mnt/data/prop-firm-redo4-2026-12-14.md` (the firm's rules as captured there; do not assume rules from memory).
- The code: FastEval50K v41 `/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_v41/FastEval50K.cs` and its operator
  procedure `RECOVERY.md` beside it; FastFunded50K v3 `/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_ff3/FastFunded50K.cs`.
- The latest reviews: `/mnt/data/ats-strategies-backtests/2026-12-08-per-future/reports/R140_fasteval_live38.md` (v41),
  `.../reports/RFF2_fastfunded50k_v2.md` (funded), `.../reports/R137_fasteval_live37.md`.
- The tools that install and operate the bot today: `/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/install_fe/`,
  `.../bot/rehearsal_fe/` (RUNBOOK_fe.md), `.../bot/cal_fe/RUNBOOK_cal_fe.md`.

## Write `GOLIVE.md`

Every blocker between "the DEMO calibration has passed" and "the first real session" for (1) FastEval50K on the evaluation account
and (2) FastFunded50K on the funded account. For each: what it is, the evidence (file and line, or the document and section), why it
blocks, the smallest change or step that resolves it, who does it (code round, tool change, configuration, the owner by hand), and
whether it can be done now in parallel or must wait for something. Group them: code (for example account selection or DEMO-only
checks that would refuse a non-DEMO account, rule parameters versus the firm's captured rules, fees: `VerifiedRoundTurn`),
configuration (every property value for the evaluation start and for the funded account), installation and connection (which
machine and NinjaTrader instance, which connection, how the tools that assume DEMO would apply), procedures (the owner's steps:
purchase, credentials typed by the owner only, first start, daily checks, switch-off), monitoring and emergency, and the review gates
already decided (full approval before real money). Mark the ones a code round must contain so that they can join the current
multi-micro round instead of a later one, and keep that list short and exact.

Rules for the report: facts only from the files (cite them); where the files do not say something, write "unknown" and what would
establish it; no speculation about the firm's rules beyond the captured documents; never include account numbers, names, e-mail
addresses or credentials. End with a one-page summary table and the word "DONE".
