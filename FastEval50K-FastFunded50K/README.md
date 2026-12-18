# FastEval50K + FastFunded50K: the combined prop-firm bot

**Purpose.** One automated NinjaTrader 8 bot, built to pass a LucidPro $50K evaluation quickly and then trade the funded account. It
combines three strategies, each in its own time slot on MNQ and flat at the end of each slot: ATS Strategy 6 at night, VORB at the
open and VBreak2 at midday. It comes in two versions:

- **FastEval50K** (formerly **FastPass50K**): the evaluation bot, aimed at reaching the evaluation's profit target quickly while
  staying inside the firm's rules.
- **FastFunded50K**: the funded-account bot. It trades VORB and VBreak2 only (no night strategy) with preset 11 only (the owner's
  two-level choice): 7.5% of the room to the floor until the floor locks at +$100, then 10%. It keeps its own state files, separate
  from FastEval50K's, and cannot run the evaluation bot's scheduled drills.

**Status (18 Dec 2026).** Not yet trading with real money. Every build is reviewed independently before it is installed, and runs only
on a simulated DEMO account until the drills pass. FastEval50K v44 was installed on 17 Dec; its flat-account tests and the first one-micro
DEMO calibration passed (fee model verified: 1.88 per round turn, 0.94 per side, charged through cash). The calibration review found
that v44's ordinary-session cash and order-ID handling would misread the simulated provider's real postings, so FastEval50K v45
(three rounds, two scoped reviews, required fixes applied) is staged for the 18 Dec install, followed by the calibration record
recovery, the v45 flat tests and the first ordinary DEMO session on 20 Dec. FastFunded50K v5 is the current funded build; it carries
the same ordinary cash issue and waits for its own fix before DEMO trading. Live tools (slot and morning checks over a read-only SSH, hand-off helpers)
are reviewed; the live package is refreshed for v45 before any live install. Next: ordinary DEMO sessions (one micro, then several; "Bot + morning checks"), then the drills
(connection cut and NinjaTrader restart during DEMO trades). The purchase of the evaluation is the owner's decision. The current
state, the owner's decisions and the plan are in [STATE.md](STATE.md); it is refreshed at each milestone.

**Name.** Builds up to v34 carry the name FastPass50K in their code, in NinjaTrader, in their state folder and in their logs. The
rename to FastEval50K (owner, 15 Dec 2026) takes effect with v35, the first build after Wednesday's v33 that will be installed,
together with all tools and runbooks; v36 also renames the code namespace.

| Folder | What |
|---|---|
| [`FastEval50K/`](FastEval50K) | Every build from `v31` (installed 15 Dec) to `v45` (v43 installed 16 Dec, v44 on 17 Dec; v45 = the final build for the 18 Dec install, with its reviewed rounds 1 and 2); `v35` is the first named FastEval50K. Each with its source, notes (CHANGES, SCENARIOS, ANALYZER, RECOVERY), test harness and compile receipt; where a review required a patch, the reviewed file is kept beside the patched one (`*_as_reviewed.cs`). The reviews are in `reviews/`. |
| [`FastFunded50K/`](FastFunded50K) | `v1` to `v5` (each the funded transformation of the evaluation build of its day; `v5` = `v4` on v43 + C4 is current, with earlier files kept) and `preset11-reference/` (the funded model, the reference trade chain and payouts it must reproduce). |
| [`tools/`](tools) | The current tool sets for the test machine: `install_fe/` (installing FastEval50K), `rehearsal_fe/` (flat-account tests, state checks, emergency tools), `cal_fe/` (the DEMO calibration with its automated watch), `install_ff/` (FastFunded50K's Analyzer check), the reviewed deltas (`review_stagev43/`, `review_ffpred/`) and the live-host notes (`impl_livehost/`: Windows VPS setup, installation, read-only verifier); `ord_fe/` and `ord_ff/` (ordinary DEMO sessions), `drills/` (the connection-cut and restart drills, run by the session alone), `session_off/` (the session's DEMO switch-off and row removal after a flat, no-working-order check), `impl_recrec/` and `impl_recswap/` (the post-calibration record recovery and its session-run swap tool), `impl_archive/` (setting aside old DEMO state), `impl_readiness/` and `impl_ffready/` (readiness reviews before live use), `impl_livewatch/` and `impl_livehandoff/` (live slot checks and hand-off helpers) and `impl_vpskit/` (the Saturday VPS kit, with the account-prefix contingency). Older tool generations (`rehearsal/`, `install_1216/`) and their test kits are kept. Scripts, runbooks, pins and tests only; no box evidence. |
| [`reviews/`](reviews) | Every independent code review, tools review and build report, in order. |
| [`briefs/`](briefs) | The briefs that produced them. |
| [`log/`](log) | The study log (every step with its time) and the 15 Dec handover. |
| [`notes/`](notes) | The shared notes (plans, the backlog before real money, the go-live analysis) and the agents' archived notes. |

**Updating.** On the working machine: `bash /mnt/data/ats-strategies-backtests/NOTES/build_repo_folder.sh <empty dir>`, then copy the
built folder over this one in each repository and commit. The same folder is kept in all three repositories (ats-strategies,
ninja-bot, orderflox-strategies) until the owner consolidates them.

Private working material: do not publish.
