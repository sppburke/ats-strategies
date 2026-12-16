You are implementing version 32 of the NinjaTrader 8 strategy `FastPass50K.cs` in your current folder. Edit that file in place.
It is v31; an untouched copy is `FastPass50K_v31_original.cs`, the v31 notes are `v31_CHANGES.md`, `v31_SCENARIOS.md`,
`v31_ANALYZER.md`, the operator procedure is `RECOVERY.md`, and the v31 harness is `v31_harness.zip` (unpack it into a scratch
folder inside this folder and extend it). v31 compiled against the installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0
warnings (`v31_compile_receipt.txt`; `v31_compile_SHA256SUMS` = v31). The twenty-eighth independent review of v31 is
`R111_twenty-eighth_review.md`: all five R108 corrections were applied correctly, the evaluation regression is unchanged, and v31
is installed tonight for the regressions and flat-account tests. Its section 2 lists the corrections before the first one-micro
calibration trade (sections 2.1-2.5), each with a C# 7.3 correction that the reviewer tested together (cumulative), and it asks
for one successor build with the unique identifier `FastPass50K v32`. Earlier reviews: `R108_twenty-seventh_review.md` ...
`R83_third_review.md`. Other files: `FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`, `twin.py`, `funded.py`,
`funded_select.py`, `funded_versions.json`, `rehearsal_settings_fp_1_configure_v18.py`, `rehearsal_settings_fp_2_press_ok_v18.py`,
`src_ref/`. Do not start other agents. Do not use the network. Write only inside this folder.

## How to work this round (as the last thirteen, which the reviewer confirmed were applied correctly)

1. Apply the C# 7.3 corrections of R111 sections 2.1, 2.2, 2.3 (A and B), 2.4 (A and B) and 2.5 (A and B) as written, every part
   of each, adapting only names or line positions where a snippet must fit the actual code. Do not add any other mechanism,
   logging path, field or refactoring, except the one change item 5 below requires. If a snippet cannot be applied as written,
   apply the smallest equivalent and explain it.
   Keep the FPX limit and the exhaustion notice unchanged, and change no existing log message (the evening tools parse them).
2. Keep the build-identifying message (DataLoaded Print and the Note just before the live startup line) and change only its
   candidate identifier from `FastPass50K v31` to `FastPass50K v32`, in both places, with nothing else changed in the message.
3. Add R111's additional adverse cases (the 256 disputed decisions of its section 2 and the 80 delayed-entry exercises of the
   disputed zero-fill releases) and clean, recovery and release controls to the maintained harness. Where R111 says the quote
   correction changes the expected number of price reads in the R91-R94 fixtures, update only those counts and keep the order-
   action assertions.
4. Keep every existing public property; no new properties. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`,
   `State.Historical`) must produce identical trades to v31.
5. **Item added 15 Dec evening: the startup connection HOLD (found on the box after R111).** Evidence in `evidence_1215/`
   (state reads of the two live starts of v31 on the simulated DEMO account, lines 61-68 of each file): both starts (17:25:25
   and 20:36:55 CT) log `startup ... orders and prices connected=True`; the first watchdog flush 5 s later writes
   `HOLD: connection lost, orders Connecting, prices Connecting, ...`; NinjaTrader's own log for those minutes holds no
   connection event, only the strategy's enable and disable. In v31, `OnConnectionStatusUpdate` (~line 4459) calls
   `ConnectionLost`, whose `LatchFromWorker` only queues the HOLD line until the next `FlushHold`; so the update arrived
   between `StartLive` and the first watchdog tick, while `Connected()` had just been true. It happened on 2 of 2 starts:
   every start of v31 holds. Make the smallest change that removes this without weakening real-loss handling:
   (a) a non-Connected update for the live connection that arrives before this run's first watchdog check has completed,
   while `liveConnection.Status` and `liveConnection.PriceStatus` (the values `Connected()` reads) both say `Connected` when
   the update is handled, does not call `ConnectionLost`; it sets one private flag and keeps the update's status values;
   (b) while that flag is set, no authored order action is taken (entries are gated as `held` gates them; startup already
   requires a flat account with agreeing exposure, so there is nothing to protect; say where the code enforces that);
   (c) the first watchdog tick of the run settles the flag before it does anything else: if `Connected()` is true then, clear
   it and write one note; otherwise call `ConnectionLost` with exactly v31's reason text built from the kept values;
   (d) every other non-Connected update (after that first check, or while the connection object itself reports anything but
   `Connected`) behaves exactly as in v31, and the watchdog's own connection check (~line 4287) is unchanged;
   (e) write one diagnostic note for every connection-status update the strategy receives in Realtime for its live connection:
   the update's Status, PriceStatus, PreviousStatus and PreviousPriceStatus, the connection object's Status and PriceStatus,
   and whether it was deferred under (a).
   The evening tools parse the log with an exact v31 grammar (`evidence_1215/log_grammar.py`). Every new note text must begin
   with the lower-case word `connection`, hold no second time stamp, and contain none of these words in any letter case or
   spacing: `startup`, `watchdog`, `MANUAL`, `Simulation drills`, `HOLD`, `FPX`, `order`, `pending`, `reconnect`, `execution`,
   `signed strategy`. Quote every new text exactly in CHANGES.md. Harness cases to add: the deferred update cleared at the
   first tick with `Connected()` true (no HOLD, entries blocked until then, one note); the same with `Connected()` false at
   the first tick (HOLD with v31's exact text); an update after the first tick (HOLD at once, as v31); an update while the
   object reports a non-Connected status (HOLD at once, as v31); an entry time falling inside the deferral (no entry until it
   is settled); the evaluation Analyzer path unchanged.

Run the extended harness on R111's cases, item 5's cases, all v31 cases and the overnight 3 + 4 + 2 pattern; report the
outcomes, including the 3,853-row evaluation comparison with baseline and extreme settings.

## Deliverables

- `FastPass50K.cs` (v32), compilable, v32 changes in the header comment.
- `CHANGES.md` (one row per item, quoting which reviewer snippet was applied and any adaptation), `SCENARIOS.md`, `ANALYZER.md`,
  `RECOVERY.md` (only if behaviour changed), `v32_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
