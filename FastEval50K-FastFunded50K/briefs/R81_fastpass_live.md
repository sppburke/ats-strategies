You are reviewing a NinjaTrader 8 strategy before it trades a paid prop-firm evaluation account. Your current folder holds
everything you need: read `NOTES.md` first, then `FastPass50K.cs` (the strategy), `README.md`, `twin.py` (the Python
reference that the back-test mode matches trade for trade), `rehearsal_settings_fp_1_configure.py` and `src_ref/`.
Work read-only. Do not start other agents. Do not use the network.

The back-test mode is verified. Your job is the LIVE mode (`BacktestChain` = false) and everything that only happens in real
time. Find every way it could, on a live account:
- open a position without a protective stop, or with the wrong size (above 40 micros, or above what the room allows);
- keep trading after the account passed (balance at or above start + ProfitTarget) or after the floor was hit;
- stop trading when it should not (for example a false PASSED, FAILED or REPLACE, a stuck `pen`/`pex`/`pos` state, an
  exception in OnBarUpdate that disables the strategy, the roll guard refusing on the active contract);
- compute the floor, the room, the profit or the target wrongly (state file, `AccountStartBalance` 0 versus 50000,
  `FloorOverride`, the day change in `LiveDayStart`, the first enable in the middle of a session, a NinjaTrader restart, a lost
  connection and reconnection, `Account.Get(AccountItem.CashValue, ...)` lagging behind fills or reporting a value that is not
  the account balance on Rithmic or Tradovate prop accounts);
- mishandle real-time order events: partial fills, a rejected or cancelled entry, stop or target, an exit order rejected,
  executions arriving in a different order than in the back-test, the platform's exit on session close, early-close days,
  `StartBehavior` = WaitUntilFlat with a position already on the account after a restart, `RealtimeErrorHandling`;
- behave differently in real time from the twin's rules for a reason that is not intended (Calculate.OnBarClose on the 59-minute
  secondary series in real time, the order of BarsInProgress 0 and 1 events, `Bars.IsFirstBarOfSession`, time zones);
- break the roll guard (`ActiveContract` with `MasterInstrument.RolloverCollection`, `Instrument.Expiry`, the trading date
  convention) or the logging/state files (file access, culture, concurrent strategies on two accounts).

Also judge the owner's specific worry: after a winning trade the strategy sets PASSED from its own estimate `xi` (with
`CostPerMicro` = $2.00) instead of the real balance; Lucid charges $1.00 round turn per MNQ. With `ProfitTarget` = 3025, can the
real balance still end below $53,000 while the strategy stops trading?

Answer in English, plain text, as a numbered list of findings, most severe first. For each: severity (blocker, high, medium,
low), the file and line(s), the exact live scenario that goes wrong, why (cite the NinjaTrader behaviour you rely on and say
whether you are sure or inferring), and a concrete code change (a small patch in C# 7.3 that compiles in NinjaTrader 8).
Say explicitly which live paths you checked and found correct. End with: "RESULT: READY", "RESULT: READY WITH FIXES" or
"RESULT: NOT READY", and one paragraph on what a demo rehearsal must still show before real money.
