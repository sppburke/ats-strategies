You are preparing the installation and flat-test tools for the next build of a NinjaTrader 8 strategy, as a small, mechanical
change to a tool set that an independent review has already approved. Work only in your current folder (`impl_toolsfe`).
Do not start other agents. Do not use the network. Write only inside this folder.

Context: everything here runs on the owner's own Windows machine (a7-max) against NinjaTrader's simulated DEMO account (no real
money, no broker, no third-party system). The scripts are the owner's own operating tools: PowerShell over ssh, and desktop-UI
automation jobs for NinjaTrader's own windows. Words like "account", "order", "position", "cash" or "execution" refer to that
simulated account and its local database.

## What exists

- `approved/` is the evening tool set exactly as approved by review R127 (`reviews/R127_fastpass_tools41.md`, "TOOLS READY",
  "Required fixes: None") for Wednesday 16 Dec: the runbook `RUNBOOK_1216_evening.md` (v17), the checklist `FLAT_1216_checklist.md`,
  the installer folder `install_1216/` (stage_v33.sh, launch_1600.sh, install_1216.sh, check_meta.py, queues, outclear/,
  12_state_aside_v31.py) and the rehearsal tools (row_setup.sh, enable_row.sh, disable_row.sh, fp_*.py jobs, state_read.ps1,
  state_eval.py, log_grammar.py, runs_check.py, reconcile.sh, demo_reconcile2.py, manual_on.ps1, manual_release.ps1, tabs_full.py, ...).
  On the box machine's Linux controller they live at `/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/install_1216`
  (installer, "I") and `/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/rehearsal` ("H"); the installer also uses
  `bot/install_1214/sa_reopen_fastpass.py` (copied here as `approved/install_1214/sa_reopen_fastpass.py`) and other helpers by
  absolute path that do not depend on the strategy's name (they stay as they are).
- On Wednesday these tools install build v33 of the strategy class `FastPass50K` (source `src/FastPass50K_v33.cs`, sha256
  f357f723f00b8a43220310f5923cb164059cbbc6de4b3029fcf2505bb99dcdbd) and run the flat tests A2-A13; A13 removes the flat-test row.
- The owner renamed the strategy: from v35 on it is `FastEval50K` (class `FastEval50K`, namespace
  `NinjaTrader.NinjaScript.Strategies.FastEval`, UI name `FastEval50K`, state folder `Documents\NinjaTrader 8\FastEval50K`, log
  and Output prefix `FastEval50K`, build line `FastEval50K vNN, module <id>, Calculate=OnBarClose`). `src/FastEval50K_v39.cs` shows
  every name (v40, being built now, keeps all of them; only the build number differs).
- The owner's decision (16 Dec, verbatim): "Approved tools + small change (Recommended)": the next installation reuses the
  R127-approved tools with only the rename (FastPass50K -> FastEval50K) and the old-to-new class switch, reviewed as a small delta.
- Review notes that bear on the switch: `reviews/R135_fasteval_live36.md` section 4.1 (flat-account qualification of the new class:
  "Confirmation that the previous `FastPass50K` instance is disabled", "Correct loaded module, namespace, class, strategy name and new
  state folder", "Preserve the old class and files as evidence. The separate state folders create independent locks, so cross-class
  exclusivity still requires external confirmation"); `reviews/R128_fasteval_live32.md` section 1.4; `reviews/R129_fasteval_tools42.md`
  section 1 (its check of an earlier rename, I111, which it found "substantially correct"; the rest of that earlier tool set was
  rejected). That earlier rename is in `reference/i111_rename/` for cross-checking names only: do not copy its other changes.
- Offline test kits: `tests/tests_harness/README.md` and `tests/tests_1216/` (results of the last rounds: se_conn 307/307,
  runs_check 31/31, rc107 26/26 and t113 6/6, installer blocks i2 16/16, stage 5/5).

## What to produce

1. `install_fe/` and `rehearsal_fe/`: the files of `approved/` that the approved runbook (sections A, A-abort, B and C), the
   checklist and the installer use, directly or through each other (list the set and how you found it), with these changes only:
   a. The rename for the new class: every reference that selects, reads or checks the strategy that is being installed and tested
      (UI strategy name, Analyzer picker and queues, Output and DLL check texts, build line, log and property-grid prefixes, state
      folder and its files, manual switch files, new-order strategy names in the reconciliation) becomes `FastEval50K` (namespace
      `...Strategies.FastEval` wherever the namespace appears). Historical identities stay as they are where they denote history:
      the historical orders and executions on DEMO that the reconciliation checks keep their original strategy names (R129 1).
   b. Paths: the tools refer to their own folders as `/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/install_fe` and
      `/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/rehearsal_fe` (they will be copied there after review; write
      them under `install_fe/` and `rehearsal_fe/` here). File and run names that carry the old name or the date 1216 get the new
      name and a tag: `TAG` (the install day, MMDD, Central time) written by the stager into `install_fe/target.env`; for example
      `queue_fasteval_eval_base.json`, run id `fasteval_eval_base_<TAG>`, box CSV `C:/ats/results/fe_eval_base_<TAG>.csv`.
   c. The old-to-new class switch, and nothing else:
      - Before the installation, the old class's row must be gone and its runs stopped: keep the approved
        `fp_5_remove_old_check.py`/`fp_5_remove_old_remove.py` for the OLD name `FastPass50K` (copy them under names that say so,
        for example `fp_5_old_class_check.py`/`fp_5_old_class_remove.py`, unchanged except the header comment), and make renamed
        copies for the new class. Install step 1 then requires: no enabled row, no DEMO `FastPass50K` row and no DEMO
        `FastEval50K` row (both checks complete scans; each must pass).
      - Predecessor state (replaces A0a's 15 Dec reference): `a0a_check.py` takes the reference state read as a second argument
        instead of the fixed 15 Dec file (no other change); the runbook's A0a compares a fresh read of the OLD state folder (with the
        approved, unchanged `bot/rehearsal/state_read.ps1`, which reads `Documents\NinjaTrader 8\FastPass50K`) to the last
        successful read taken after Wednesday's sequence ended, and runs the approved `bot/rehearsal/runs_check.py` on it
        (`ALL RUNS STOPPED`). If Wednesday ended by A-abort, or no such read exists, the runbook stops and the owner decides.
      - Step 4 places `FastEval50K.cs` as a NEW file next to the old one and leaves `FastPass50K.cs` in place (R135 4.1: preserve
        the old class and files): it refuses if a `FastEval50K.cs` other than NEW is already there, and it reads and prints the
        old file's sha256 and refuses unless it is one of the known installed builds (v33 f357f723f00b8a43220310f5923cb164059cbbc6de4b3029fcf2505bb99dcdbd,
        v32 f5717ac3230476be3e1829915af5d8ef8c2ee45f3eb56fb607f4dab9dfa64d81, v31 dcffcf43fdd50ed78fc4caab6cf71878b871c6be4f4b2e1e7a50beafdd1e6f9f).
      - Step 5 additionally confirms the new namespace in the compiled DLL (the namespace string
        `NinjaTrader.NinjaScript.Strategies.FastEval` is stored as UTF-8 in the metadata; one more `True` line in 05_strings.ps1).
      - Step 9's snapshot check requires `Strategies/FastEval50K.cs` = NEW and `Strategies/FastPass50K.cs` = the old file's
        sha256 printed in step 4 (unchanged); the picker check requires `FastEval50K`.
      - Step 12 no longer sets anything aside: after the same fresh account-only reconciliation, it confirms that the new state
        folder `Documents\NinjaTrader 8\FastEval50K` holds no `DEMO.*` file (a fresh state for the new class; any such file stops
        the installation) and prints the old folder's DEMO file names and sizes unchanged (evidence; nothing in it is moved,
        changed or deleted).
   d. The build pin: `install_fe/stage_fe.sh <build>` replaces stage_v33.sh/stage_v32.sh: the same steps (keep the reviewed file,
      copy it to `bot/src/FastEval50K.cs`, write target.env with NEW, CHECK, BUILD and TAG, then the installer's header test), for
      `v40` (sha256 to be filled after its review into `install_fe/pins.env` as `V40=<sha256>`; the stager refuses while it is
      empty; the reviewed copies are `bot/review_live37/FastEval50K_v40.cs` and `bot/impl_v40/FastEval50K.cs`) or `v39`
      (15042cc43a987cd21ec6e36ccbac3093909fc71d230c31165cafa7440b9e164a; `bot/review_live36/FastEval50K_v39.cs` and
      `bot/impl_v39/FastEval50K.cs`). It refuses any other build.
   e. `launch_fe.sh` = launch_1600.sh for `install_fe.sh` (same rules: weekday, 16:00-16:50 CT, once).
   Nothing else changes: no new mechanism, check, retry, timing or message beyond what a-e require. Pre-existing behaviour that
   you think is wrong is reported in a separate section of DELTA.md, not changed.
2. `rehearsal_fe/RUNBOOK_fe.md` and `rehearsal_fe/FLAT_fe_checklist.md`: the approved runbook's sections A and A-abort and the
   checklist for the new build, with the names, paths and the switch above (A0: `stage_fe.sh`; A0a: predecessor state as in c;
   A0b: remove a remaining DEMO `FastPass50K` row with the old-class job if one exists, then the two complete-scan checks; DAY =
   the trading date of the evening session, a parameter at the top, e.g. 2026-12-18 for an install on Thursday 17 Dec). Section B
   and C are NOT part of this delta: write in place of B "the calibration has its own runbook (`RUNBOOK_cal_fe.md`)" and keep C's
   text only where A-abort refers to it.
3. `DELTA.md`: every changed file with every hunk and the rule (a-e) it follows; the list of files copied unchanged; and the
   result of `normalize_check.py` (write it): it maps the new names, paths and tags back to the old ones and diffs each new file
   against its approved original, so that only the hunks of rule c, d and e (and comments) remain; show its complete output.
4. Tests: run every offline kit against the new tools with mechanically renamed fixtures (new names, new folder, new build line;
   historical order names unchanged) and report the counts next to the approved results. Add cases only for the switch checks of
   rule c (old-class row present -> stop; FastEval50K.cs other than NEW -> stop; unknown old file -> stop; a DEMO.* file in the new
   folder -> stop; a0a_check with an explicit reference: unchanged -> pass, one changed key line -> fail). Run the shell scripts'
   syntax checks (`bash -n`) and Python compile checks.

End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
