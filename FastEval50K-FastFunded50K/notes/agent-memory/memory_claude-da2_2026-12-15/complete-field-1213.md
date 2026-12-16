---
name: complete-field-1213
description: "2026-12-13: the complete field of the per-future study (55 open classes x 18 futures), done and pushed to main of all three repos at 23:52; basket, top three prop-firm pairs, hand-off path, owner decisions, closing steps, lessons"
metadata:
  type: project
---

On 2026-12-13 ~14:00 CT the owner re-sent the original prompt (best strategy for EACH of 18 futures, best basket for $50M, repos and
READMEs updated) and asked: "wasn't the prompt to test every strategy version on every future ... why was it never tested?"
Two shortcuts had never been told plainly: only the top three families per future got the accurate (High fill) run, and ten
open classes were never screened on MNQ/MES. Follow-up work: package
`P=/mnt/data/ats-strategies-backtests/2026-12-13-results` (g2 = runs and queue scripts `cycle.sh`, `order.txt`; g3 = selection
`qualify.py`, `basket_all.py`; h1 = records and class files; b1/c1 statistics and capacity; r4-r6 prop-firm replays).

Owner decisions that day: results and READMEs go to `main` of all three repos after a review ("pushing that data"); catalogue
entries of the six published-rule classes plus their source on ats `main` ("Entries and source"); basket provisional = ES
PressureFlow 9, NQ VORB 3, MNQ VORB 12, MES VBreak2 7 until the complete field is tested; Sim101 sessions start Tue 12-15; the
other agent (prop-firm recommendation) gets `P/HANDOFF.md` only after ALL data is in; scope stays open-source classes only
(owner 12-08).

Owner, 2026-12-13 ~15:50 CT: "can you make sure that the corresponding ATS and ninjabot and orderflox strategy repos are up to date
after you have completely optimized ... once everything is done and also push to main at that time as well" = authority to push the final
commits of all three repos to `main` once ALL runs are in (compile check and review first, read-back after).

Owner, 2026-12-13 ~15:55 CT: each repo must have "a clear md file with regards to rank ordering the strategies for each futures, along
with all relevant stats" = `PER-FUTURE-RANKINGS.md` (builder `P/final/rankings.py`).

Owner, 2026-12-13 ~21:05 CT (AskUserQuestion): the pages name the mix "Recommended" (4 ES VBreak1 Opt, 6 MES PressureFlow Opt, 11 MNQ VBreak2, 3 NQ VORB);
alternatives were "Smoothest" and "More money". Do not ask again unless the final runs change it.
Owner, ~21:10 CT: rescinded the request for one single best pair and asked for "the top 3 strategy / future pairs, along with all of their stats ... to be
given when all is complete" (for running the same pair at every prop firm). Built by `P/top3/top3.py`, checked by R69: only VORB and VORB Optimized on MNQ
pass every check; the third (Range Optimized on MNQ) is for research only.

**DONE, pushed 2026-12-13 23:52 CT** (`main` and `per-future-optimization`): ats-strategies dbd171e7b3fc, ninja-bot 00788892f22e, orderflox-strategies a215a8bf7afc.
990 combinations (55 versions x 18 futures), 931 ranked, 120 passed (95 of them with only one setting in the test over time), passes only on MNQ, NQ, ES, MES, CL, NG
(CL and NG: size limit 0). Basket: 4 ES VBreak1 Opt, 6 MES PressureFlow Opt, 11 MNQ VBreak2, 3 NQ VORB; 321,837 USD a year, Sharpe 2.66, drawdown 69,472, capital 956,682
of the 50M; hard test (strategies chosen each January) Sharpe 1.50. Top three pairs for prop firms: VORB MNQ x1 (835 USD per attempt), VORB Optimized MNQ x1 (724),
Momentum MNQ x2 (989, only since 2024, research only). Reviews R67-R71 (Astra). Hand-off for the owner's other agent: `P/HANDOFF.md`.
Still open after that night: Sim101 trial (set-up Mon 12-14 15:45, sessions Tue 12-15 to Mon 12-21, scripts `P/r63/fixed`), clean-up of scratch folders, the owner's
letter to Lucid. The local checkout /mnt/data/ats-strategies stays on 6c553ce with the uncommitted archive sync (git pull there will refuse; the owner knows).

**How the closing steps work:** `P/final/last_mile.sh` (selection + `finalize.sh final run_final final/out_final build`, about 11 minutes), `commit.sh msg_final.txt`, short
review of the changes, `push_pinned.sh build/<r>.pins check|push`. Before a second build, reset the clones `P/build/*` to their base commits. Read back with `git clone
--filter=blob:none` over SSH: the `gh` command here is signed in to an account that cannot see the private repositories (404).
Review R65 found 12 problems that a first rehearsal had hidden: rehearse the whole chain with provisional data and have it reviewed BEFORE the last data is in.
Also from that night: review the dress rehearsal while the last tests run, so that only a short check of the changes is left at the end. A second setting of a pair can pass late:
rank each pair only with the setting that has a file. The runner remembers finished runs: results that were set back need a runner restart (`g1/recover.sh`).
Delivered code must come from the corrected base classes, not from frozen ports (plain VORB: original class, same trades). Hanging back-tests (Range/Impulse Optimized
on MES) stopped the machine 15 minutes: `P/g1/recover.sh <run id>`, hold list `P/g2/hold.txt`; the runner never repeats a result that ended with an error by itself
(`g1/clear_errors.ps1` does, every round).

More lessons of the evening: NinjaBot classes hang in NinjaTrader on MES when the period starts on 1 May 2019 (before the first MES day); start on 6 May 2019.
Results left on the test box from earlier days make the runner skip a queued run and never reach the collector: move them away first. A "test over time" with one
setting to choose from proves little: say so. When a figure mixes two outcomes ("accounts alive" = still open + finished by the fifth payout), show both.

Results page for the owner (claude.ai Docs, made 2026-12-14 on request, two tabs "Report" and "All figures"): https://claude.ai/artifact/EQd35AzEprt2jz3EkxiZH9.
Private when made at 08:33 CT, shown as public at 08:53 without any call of mine: check `get_artifact` -> `read` before saying who can see a page. My chat report of 12-13 had
left out the half-size start (1 NQ, 2 ES, 5 MNQ, 3 MES for two weeks) and the plan's fallback to FundedNext after a week without Lucid's written answer: rules that cost money belong in the first report.

**Lucid's approval, 2026-12-14 ~10:45 CT (owner, from the support chat):** "We give our express written consent for you to trade your AI-generated Automated Strategy on our platform". Minutes later they
confirmed in the chat that it refers to section 1(c) of the LucidFlex funded agreement and "covers both the evaluation and the funded account": approval gate closed for this strategy and one account. **Owner, 2026-12-14 ~10:51 CT:** wants to buy as soon as possible; chose "After one clean session (Recommended)": buy the LucidFlex evaluation ($88.90) after one clean simulated session with a trade, earliest Tue 12-15 after 15:10 CT;
the other four sessions and all failure tests go on and must pass before any funded account. **Trial runs since 12-14 ~11:22 CT on NinjaTrader's simulated demo account** (DEMO + digits, server-side; Sim101 does not exist while multi-provider mode is off;
never the account with a plain number); scripts, five fixes found on the machine and log: `2026-12-13-results/demo_trial/STATE.md`. The Lucid connection will probably need multi-provider mode (NinjaTrader restart). Lucid was not told that VORB Open re-implements a commercial product (owner knows, see [[keep-strategy-details-private]]).

**GitHub main since 2026-12-14 11:36 CT:** ats-strategies 2bafeb0 (archive update of 10 Dec merged on the owner's word; local folder clean, git pull works), orderflox-strategies eef8dc1 (capital ladder marked as older estimate), ninja-bot 0078889.
The owner plans to share the repositories with friends: no credentials, keys or account numbers in any version (scan of 12-14), but paid posts, course material, vendor builds and the owner's commit e-mail are in them; a clean share copy was offered.

**Why:** I had called the study complete without checking coverage against the owner's own words.
**How to apply:** before saying a study is complete, build the full list (every class x every market), count what is missing at
every stage, and state each shortcut in the first report. Never offer a hand-off while runs are still changing the answer.
See [[per-future-study-takeover]], [[ask-with-options]], [[work-style-parallel-and-data]].
