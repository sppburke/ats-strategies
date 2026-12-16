# FastEval50K + FastFunded50K: the combined prop-firm bot

**Purpose.** One automated NinjaTrader 8 bot, built to pass a LucidPro $50K evaluation quickly and then trade the funded account. It
combines three strategies, each in its own time slot on MNQ and flat at the end of each slot: ATS Strategy 6 at night, VORB at the
open and VBreak2 at midday. It comes in two versions:

- **FastEval50K** (formerly **FastPass50K**): the evaluation bot, aimed at reaching the evaluation's profit target quickly while
  staying inside the firm's rules.
- **FastFunded50K**: the funded-account bot. It uses preset 11 only (the owner's two-level choice): 7.5% of the room to the floor
  until the floor locks at +$100, then 10%. It keeps its own state files, separate from FastEval50K's.

**Status (16 Dec 2026).** Not yet trading. Every build is reviewed independently before it is installed, and runs only on a simulated
DEMO account until the drills pass. The purchase of the evaluation is the owner's decision. The current state, the owner's
decisions and the plan are in [STATE.md](STATE.md); it is refreshed at each milestone.

**Name.** Builds up to v34 carry the name FastPass50K in their code, in NinjaTrader, in their state folder and in their logs. The
rename to FastEval50K (owner, 15 Dec 2026) takes effect with v35, the first build after Wednesday's v33 that will be installed,
together with all tools and runbooks; v36 also renames the code namespace.

| Folder | What |
|---|---|
| [`FastEval50K/`](FastEval50K) | Every build: `v31` (installed 15 Dec), `v32`, `v33` (installed 16 Dec for regressions and flat-account tests), `v34`, `v35` (the first named FastEval50K), later `v36`. Each with its source, notes (CHANGES, SCENARIOS, ANALYZER, RECOVERY), test harness and compile receipt; the reviews are in `reviews/`. |
| [`FastFunded50K/`](FastFunded50K) | `v1` (built on v33; not for live use before it absorbs v34's corrections) and `preset11-reference/` (the funded model, the reference trade chain and payouts it must reproduce). |
| [`tools/`](tools) | The installation, the flat-account tests and the calibration tools for the test machine, with their runbook and checklist, the offline tests and their results, and the test kits. |
| [`reviews/`](reviews) | Every independent code review, tools review and build report, in order. |
| [`briefs/`](briefs) | The briefs that produced them. |
| [`log/`](log) | The study log (every step with its time) and the 15 Dec handover. |
| [`notes/`](notes) | The shared notes and the agents' archived notes. |

**Updating.** On the working machine: `bash /mnt/data/ats-strategies-backtests/NOTES/build_repo_folder.sh <empty dir>`, then copy the
built folder over this one in each repository and commit. The same folder is kept in all three repositories (ats-strategies,
ninja-bot, orderflox-strategies) until the owner consolidates them.

Private working material: do not publish.
