# FastFunded50K diagnostic Strategy Analyzer install (conditional Wednesday 23 December, 16:00–16:50 CT break)

**Wake 15:25 CT on Wednesday 23 Dec.** Proceed only after FastEval’s DEMO session is reconciled and switched off, and only if `install_ff.sh` accepts the reviewed V45 predecessor. If shutdown, the pin or the break is missed, defer. Keep the owner’s separate VPS switch-off before 17:00 CT.

Compile `FastFunded50K` beside the installed `FastEval50K` and `FastPass50K` and run RFF2 section 6's single historical diagnostic Strategy Analyzer check against the v11 reference. **No flat tests, no DEMO row, no live or simulated trading.**

    B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
    I=$B/install_ff

All times CT. `TAG` is the install day in CT (`MMDD`, e.g. `1223`), written by A0 into `I/target.env`. Do not start A1 before A0 passes. Direct supervision throughout; stop at the first failed check.

## Procedure

| # | Step | Command | Pass when |
|---|---|---|---|
| A0 | Stage the reviewed build before 16:00 (after logging the build choice). | `bash $I/stage_ff.sh v5`, `bash $I/stage_ff.sh v4`, `bash $I/stage_ff.sh v3`, or `bash $I/stage_ff.sh v2`. For v5 the session fills `V5=` in `$I/pins_ff.env` only after review. Both `review_ff5/FastFunded50K_v5.cs` and `impl_ff5/FastFunded50K.cs` must match that pin. The ordinary kit requires `BUILD=v5`. | `src = <BUILD>` and the installer header test ends `INSTALL <TAG> DONE ...` with no `STOP`. `$I/target.env` holds `NEW` equal to the reviewed SHA-256 (`v2` = `30451279a695a0d27e219d5f66f5684f2a19ed0b735815b26dd57ba649191bd4`, or `v5`/`v4`/`v3` from `$I/pins_ff.env`), `CHECK='FastFunded50K <BUILD>, module '`, `BUILD`, and `TAG`. `$B/install_fe/pins.env` has the final reviewed `V45` SHA-256. |
| A1 | Launch before 16:00 CT (runs `$I/install_ff.sh` once at 16:00:15 CT; refuses after 16:50 or on weekends). | `bash $I/launch_ff.sh` | Launcher prints `installer exit 0` and the log ends `INSTALL <TAG> DONE ...` with every step passing (below). |

## What passes (steps 1–12)

- **Header:** `$I/target.env` matches `$B/src/FastFunded50K.cs`, `$B/install_fe/pins.env` supplies the newest FastEval pin (V45), outside guard window, inside weekday 16:00–16:50 CT.
- **Step 1 (row check):** Complete Strategies-grid scan via `$I/fp_5_fastfunded_check.py`: `DEMO FastFunded50K rows: 0`, `enabled accounts: []`, and DEMO inventory is `VORB Open / MNQ MAR27` (off) with at most one disabled `FastEval50K / MNQ 03-27|MAR27` row.
- **Steps 2–3 (chart close):** Forward ES/NQ MAR27 capture charts closed (`kept: []`) and paper label chart closed (`label charts after: 0`).
- **Step 4 (placement):** Prints both existing hashes: `FastEval50K.cs` matches only the newest pinned hash (V45) from `$B/install_fe/pins.env`, `FastPass50K.cs` matches `v33`, `v32` or `v31`; places `FastFunded50K.cs` as `NEW` (or keeps an existing file already equal to `NEW`), saving `04_fe_sha256.txt` and `04_fp_sha256.txt`.
- **Step 5 (compile & DLL):** `Custom.dll rewritten`, DLL contains `FastFunded50K <BUILD>, module ` and UTF-8 `NinjaTrader.NinjaScript.Strategies.FastFunded`, DLL hash and single `05_mvid.txt` recorded.
- **Steps 6–8 (paper & forward restore):** Paper `expected_dll_sha256.txt` updated, paper chart restored (`INDICATOR=1`), forward ES and NQ MAR27 capture charts repaired and Live (exit 0 or 3).
- **Step 9 (snapshot & picker):** `SNAPSHOT OK` (`Strategies/FastFunded50K.cs` = `NEW`, `Strategies/FastEval50K.cs` = step 4, `Strategies/FastPass50K.cs` = step 4, DLL = step 5) and `PF PICKER OK` for `FastFunded50K`.
- **Step 10 (single funded diagnostic Analyzer check):**
  - Output 1 opened and verified clear (`OUTPUT CLEARED`) before the run.
  - Runner started (`runner started, pid`), single job `fastfunded_funded_<TAG>_<sfx>` finishes (`done=1 of 1`), runner stopped (`alive after wait: 0`).
  - NinjaTrader log count (`ntlog_count.ps1` for `FastFunded50K`): `log acquired: True`, `relevant error lines: 0`, `unparsed lines in the window: 0`, `untimed lines at the window boundary: 0`.
  - Both CSVs (`ff_funded_<TAG>_<sfx>.csv` and `..._payouts.csv`), `meta.json`, and `output.txt` downloaded; Output 1 re-read in the same window handle (`OUTPUT READ`).
  - Loaded module ID seeded once (`10_loaded_mvid.txt`) from the single verified build line `FastFunded50K <BUILD>, module <id>, Calculate=OnBarClose`.
  - `check_meta.py` prints `META: OK`: fresh timestamps, `status=ok`, `FastFunded50K`, `MNQ 12-26`, `05/05/2019`–`12/08/2026`, Minute 1, Last data, Backtest, Standard fills, Tick Replay off, Slippage 0, Limit-on-touch off, `OnBarClose`, all queued settings (`BacktestChain=True`, `FundedEndDate=2026-12-08`, the four `FundedDataExceptions`, explicit `TradeLogPath`), and reference economic defaults (`ChainStart=2019-11-25`, `MaxMicros=40`, `CostPerMicro=2`, `TrailingDrawdown=2000`, `FloorLock=100`).
  - `check_funded.py --build "$BUILD"` prints `OUTPUT CHECK: OK` and `RESULT: IDENTICAL`: exact single completion line `<prefix>: funded range COMPLETE, requested 2026-12-08, primary 2026-12-08, secondary 2026-12-08, historical data exceptions=True` (`FastFunded50K:` for `v4` and later, `FastEval50K:` for `v3` and `v2`) in both verified Output 1 and captured `output.txt`; zero callback exceptions, `FAILED`, unconfirmed submissions, `Unbound funded FPX`, or `Reused funded FPX`; `compare_funded.py` + exact Decimal comparison against `funded_chain_v11.csv` and `funded_payouts_v11.csv` (3,173 trades, 1 account, 45 payouts, $110,612.00, 0 differences, exact four documented exception markers).
- **Step 11:** Skipped (single funded queue already ran in step 10).
- **Step 12 (no DEMO state):** `12_state_check.py` reports predecessor DEMO files read-only and confirms `DEMO files now: 0` in `Documents\NinjaTrader 8\FastFunded50K`.

## What stops (exit 9, or exit 2 from stage/launch)

- Empty corresponding pin (`V5=`, `V4=` or `V3=`) in `$I/pins_ff.env` when staging `v5`, `v4` or `v3`, mismatched source hash, weekend or time past 16:50 CT, or active guard window.
- Any enabled strategy row on any account, any DEMO `FastFunded50K` row, any DEMO `FastPass50K` row, more than one disabled `FastEval50K` row, or an incomplete scan.
- Placeholder, empty or malformed V45, or installed `FastEval50K.cs` differing from the newest pin in `$B/install_fe/pins.env` (legacy fallback only if V45 is absent, insufficient for Wednesday), unknown `FastPass50K.cs` (not v31/v32/v33), or an existing `FastFunded50K.cs` whose SHA-256 differs from `NEW`.
- Missing build text or `NinjaTrader.NinjaScript.Strategies.FastFunded` namespace in `NinjaTrader.Custom.dll`, snapshot mismatch on any of the three source files or DLL, or `FastFunded50K` missing from the Analyzer picker.
- Output 1 not cleared/read in the same window, NinjaTrader log error/unparsed line, missing/mismatched setting or reference economic default, wrong or multiple build line, missing/wrong completion line, any callback exception / `FAILED` / unconfirmed submission / `Unbound funded FPX` / `Reused funded FPX`, any CSV or exception-marker difference from the v11 reference (including a difference in installed session-close availability — keep both CSVs and reconcile before judging).
- Any `DEMO.*` file present in `Documents\NinjaTrader 8\FastFunded50K`.
- If a stop happens after step 2 or 3 (charts closed) and before step 7 or 8 completes, restore the paper and forward charts before leaving the break. Do not create or enable any `FastFunded50K` DEMO row.
