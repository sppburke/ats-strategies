// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 3-minute bars, the defaults of this class (last block of SetDefaults; its clock settings are US Eastern times, which the class converts from the platform's time zone itself).
// ES and MES: 3-minute bars, and set StopPoints = 96, DailyLossLimit = 200.
// On the micros the settings in account currency are one tenth: MNQ DailyLossLimit = 100; MES DailyLossLimit = 20 (set them: nothing is converted by itself; a whole-number setting is rounded, as in the runs on the micros).
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy253 (Strategy 253; not the author's settings).
// Reference file: boxsrc/Strategies/ATS/Strategies_251_252_253/Strategy253.cs
// Archived source: downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy253.cs
// MinimumStopTicks (the author's literal: 1) replaces the one-tick lower bound on the stop attached to new entries.
// Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.
// Every pass of the optimizer gets its own object in this copy (the author's class reuses one, so that a pass starts with what the pass before it left behind).
// Read once, not on every bar: the running result only when a trade has closed, and a bar's Eastern time. Log files (Documents\ATS) are written in real time only.
// None of this changes an order.

#region Using declarations
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using System.Globalization;
using System.IO;
using System.Linq;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
#endregion

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    /// <summary>
    /// Strategy253 = ThorpEventEveNQ from "The Thorp Shuffle" series (renamed for distribution, 10 Nov 2026; logic identical).
    /// Strategy253 - "The Thorp Shuffle" series, 27 Oct 2026. Primary series: NQ 1-minute (24-hour session), Calculate.OnBarClose, 1 contract.
    /// HYPOTHESIS UNDER TEST: the 24 hours BEFORE a scheduled number (FOMC 14:00 ET, CPI and payrolls 08:30 ET) carry directional order.
    /// RULE (pre-announcement drift, Lucca and Moench 2015, generalized from FOMC to CPI/payrolls): be in the market in Direction from
    /// WindowHours before each event until ExitMinutesBefore the event, then flat through the number. Never holds across an event,
    /// never enters within NoEntryMinutesAfter an earlier event. A protective stop of StopPoints guards the overnight hold.
    /// The daily CME break (17:00-18:00 ET) flattens the position via the session-close exit; it re-enters on the first bar after the break if the window is still open.
    /// RESTART (10 Nov 2026 fix): StartBehavior is forced to AdoptAccountPosition in State.Configure (the saved row still says WaitUntilFlat).
    /// On a restart mid-hold the strategy adopts whatever the account holds, re-arms the protective stop, and keeps the hold; if the account is flat
    /// and the window is still open it re-enters on the next bar. Only a stop-out or the pre-event exit ends the attempt for an event; NT8's
    /// session-close exit (order name "Close"), an account flatten or a restart does not. (The 9 Nov 2026 CPI-eve hold was cut at the session
    /// close and never re-entered: WaitUntilFlat with a virtual 1L after the 17:53 reconnect restart, plus the old check looked for "session" in an exit named "Close".)
    /// EventTimes are US Eastern; dates verified against the BLS and Federal Reserve calendars on 27 Oct 2026. Add new dates as they are published.
    /// </summary>
    public class Strategy253Optimized : Strategy
    {
        // Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.
        private new void Print(object value) { }

        public enum EveDirection { Long, Short }
        private List<DateTime> events = new List<DateTime>();
        private HashSet<DateTime> doneEvents = new HashSet<DateTime>();
        private DateTime heldFor = DateTime.MinValue;
        private bool adoptPending;   // set on the real-time transition when the account already holds a position (restart mid-hold)

        // ===== SHARED SCAFFOLD (identical in Strategy251 / Strategy252 / Strategy253) =====
        // All clock rules are evaluated in US Eastern time, converted from NinjaTrader's configured time zone,
        // so the strategy behaves the same on any PC. Bars are timestamped at their CLOSE (NT8 convention).
        // Logging: Documents/ATS/{Name}/trades.csv (one row per trade) and sessions.csv (one row per session).
        private double sessionStartCumProfit; private bool dailyHalt; private int tradesToday, sessionTradeCount;
        private double sessionNet; private DateTime sessionDate = DateTime.MinValue;
        private string logDir, tradesPath, sessionsPath;
        private double openEntryPrice; private int openDir; private string openEntryNote = "";
        private string lastExitName = "";
        private TimeZoneInfo etZone;

        private DateTime Et(DateTime t)
        {
            try { return TimeZoneInfo.ConvertTime(t, Core.Globals.GeneralOptions.TimeZoneInfo, etZone); }
            catch { return t; }
        }
        private int cumTrades = -1; private double cumProfit;
        private double Cum()
        {
            int n = SystemPerformance.AllTrades.Count;
            if (n != cumTrades) { cumProfit = SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit; cumTrades = n; }
            return cumProfit;
        }
        private int etBar = -1; private DateTime etNow, etPrev;
        private void EtBars()
        {
            if (etBar == CurrentBar) return;
            if (CurrentBar >= 1) etPrev = etBar == CurrentBar - 1 ? etNow : Et(Time[1]);
            etNow = Et(Time[0]); etBar = CurrentBar;
        }
        private static int Hms(DateTime t) { return t.Hour * 10000 + t.Minute * 100 + t.Second; }
        // true on the first bar whose Eastern close time reaches hhmmss (same Eastern date as the previous bar, or a new date)
        private bool Crossed(int hhmmss)
        {
            if (CurrentBar < 1) return false;
            EtBars();
            DateTime now = etNow, prev = etPrev;
            return Hms(now) >= hhmmss && (prev.Date != now.Date || Hms(prev) < hhmmss);
        }
        private void ScaffoldInit()
        {
            try { etZone = TimeZoneInfo.FindSystemTimeZoneById("Eastern Standard Time"); } catch { etZone = TimeZoneInfo.Local; }
            try
            {
                logDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments), "ATS", Name);
                tradesPath = Path.Combine(logDir, "trades.csv"); sessionsPath = Path.Combine(logDir, "sessions.csv");
            }
            catch (Exception ex) { Print("[" + Name + "] log init failed: " + ex.Message); }
        }
        private bool realtime, logReady;
        private bool Logging()
        {
            if (!realtime || logDir == null) return false;
            if (!logReady)
            {
                logReady = true;
                try
                {
                    Directory.CreateDirectory(logDir);
                    if (!File.Exists(tradesPath)) File.AppendAllText(tradesPath, "timestamp,direction,entryPrice,exitPrice,exitReason,pnl,note\n");
                    if (!File.Exists(sessionsPath)) File.AppendAllText(sessionsPath, "session,net,tradeCount,haltHit\n");
                }
                catch (Exception ex) { Print("[" + Name + "] log init failed: " + ex.Message); }
            }
            return true;
        }
        private void ScaffoldBar()
        {
            if (Bars.IsFirstBarOfSession)
            {
                if (sessionDate != DateTime.MinValue) WriteSessionRow();
                sessionDate = Time[0].Date; dailyHalt = false; tradesToday = 0; sessionTradeCount = 0; sessionNet = 0;
                sessionStartCumProfit = Cum();
            }
            if (Cum() - sessionStartCumProfit <= -DailyLossLimit) dailyHalt = true;
        }
        private void WriteSessionRow()
        {
            if (!Logging()) return;
            try { File.AppendAllText(sessionsPath, sessionDate.ToString("yyyy-MM-dd") + "," + sessionNet.ToString("F2") + "," + sessionTradeCount + "," + (dailyHalt ? "Y" : "N") + "\n"); }
            catch (Exception ex) { Print("[" + Name + "] session log failed: " + ex.Message); }
        }
        private void Flatten(string why)
        {
            if (Position.MarketPosition == MarketPosition.Long) ExitLong(why, "");
            else if (Position.MarketPosition == MarketPosition.Short) ExitShort(why, "");
        }
        protected override void OnExecutionUpdate(Execution execution, string executionId, double price, int quantity, MarketPosition marketPosition, string orderId, DateTime time)
        {
            if (execution == null || execution.Order == null) return;
            if (openDir == 0 && Position.MarketPosition != MarketPosition.Flat)
            { openDir = Position.MarketPosition == MarketPosition.Long ? 1 : -1; openEntryPrice = price; }
            else if (openDir != 0 && Position.MarketPosition == MarketPosition.Flat)
            {
                double pnl = (price - openEntryPrice) * openDir * Instrument.MasterInstrument.PointValue * Math.Max(quantity, 1);
                sessionNet += pnl; sessionTradeCount++; lastExitName = execution.Order.Name;
                if (Logging())
                try { File.AppendAllText(tradesPath, time.ToString("yyyy-MM-dd HH:mm:ss") + "," + (openDir > 0 ? "Long" : "Short") + "," + openEntryPrice + "," + price + "," + execution.Order.Name.Replace(',', ';') + "," + pnl.ToString("F2") + "," + openEntryNote.Replace(',', ';') + "\n"); }
                catch (Exception ex) { Print("[" + Name + "] trade log failed: " + ex.Message); }
                openDir = 0; openEntryNote = "";
            }
        }

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy253Optimized";
                Description = "OPTIMIZED version of the author's open-source ATS class Strategy253 (Strategy 253; not the author's settings). Thorp Shuffle series: hold through the 24 hours before scheduled releases, flat for the number.";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                ExitOnSessionCloseSeconds = 30;
                IsInstantiatedOnEachOptimizationIteration = true;
                StartBehavior = StartBehavior.AdoptAccountPosition; IsAdoptAccountPositionAware = true;   // NT8 refuses AdoptAccountPosition without this flag (10 Nov fix, part 2)
                RealtimeErrorHandling = RealtimeErrorHandling.IgnoreAllErrors;
                DisconnectDelaySeconds = 8000;
                ConnectionLossHandling = ConnectionLossHandling.Recalculate;
                DefaultQuantity = 1;
                BarsRequiredToTrade = 2;
                MinimumStopTicks = 1;
                DailyLossLimit = 1000;
                IsExitOnSessionCloseStrategy = true;
                EventTimes = "2026-06-17 14:00;2026-07-02 08:30;2026-07-14 08:30;2026-07-29 14:00;2026-08-07 08:30;2026-08-12 08:30;2026-09-04 08:30;2026-09-11 08:30;2026-09-16 14:00;2026-10-02 08:30;2026-10-14 08:30;2026-10-28 14:00;2026-11-06 08:30;2026-11-10 08:30;2026-12-04 08:30;2026-12-09 14:00;2026-12-10 08:30";
                WindowHours = 24; ExitMinutesBefore = 5; NoEntryMinutesAfter = 30; Direction = EveDirection.Long; StopPoints = 200;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 3-minute bars; its clock settings are US Eastern times, which the class converts from the platform's time zone itself; see README.md beside this file). The lines above are the values this class started from. ----
                WindowHours = 15; ExitMinutesBefore = 2; StopPoints = 480;
            }
            else if (State == State.Configure)
            {
                // Forced here so a row seeded/saved with WaitUntilFlat cannot block the re-entry after a restart mid-hold.
                StartBehavior = StartBehavior.AdoptAccountPosition; IsAdoptAccountPositionAware = true;   // NT8 refuses AdoptAccountPosition without this flag (10 Nov fix, part 2)
            }
            else if (State == State.DataLoaded)
            {
                ScaffoldInit();
                events.Clear();
                foreach (string s in (EventTimes ?? "").Split(new[] { ';', ',' }, StringSplitOptions.RemoveEmptyEntries))
                {
                    DateTime d;
                    if (DateTime.TryParseExact(s.Trim(), "yyyy-MM-dd HH:mm", CultureInfo.InvariantCulture, DateTimeStyles.None, out d)) events.Add(d);
                    else Print("[" + Name + "] could not parse event time '" + s + "'");
                }
                events.Sort();
            }
            else if (State == State.Realtime)
            {
                realtime = true;
                // AdoptAccountPosition: the strategy now owns whatever the account holds (restart mid-hold, or an orphan lot).
                // Re-arm the hold for the next event; the protective stop is re-submitted on the first real-time bar (orders belong in OnBarUpdate).
                if (Position.MarketPosition != MarketPosition.Flat)
                {
                    DateTime prevEv; DateTime nextEv = NextEvent(Et(Core.Globals.Now), out prevEv);
                    heldFor = nextEv; lastExitName = ""; adoptPending = true;
                    if (openDir == 0)
                    {
                        openDir = Position.MarketPosition == MarketPosition.Long ? 1 : -1; openEntryPrice = Position.AveragePrice;
                        openEntryNote = "adopted on restart event=" + (nextEv == DateTime.MaxValue ? "none" : nextEv.ToString("yyyy-MM-dd HH:mm", CultureInfo.InvariantCulture));
                    }
                    Print("[" + Name + "] adopted account position " + Position.MarketPosition + " " + Position.Quantity + " @ " + Position.AveragePrice + " for event " + (nextEv == DateTime.MaxValue ? "none" : nextEv.ToString("yyyy-MM-dd HH:mm", CultureInfo.InvariantCulture)));
                }
                else Print("[" + Name + "] real-time start flat; heldFor=" + (heldFor == DateTime.MinValue ? "none" : heldFor.ToString("yyyy-MM-dd HH:mm", CultureInfo.InvariantCulture)) + " lastExit='" + lastExitName + "'");
            }
            else if (State == State.Terminated) { if (sessionDate != DateTime.MinValue) WriteSessionRow(); }
        }

        private DateTime NextEvent(DateTime et, out DateTime prev)
        {
            DateTime next = DateTime.MaxValue; prev = DateTime.MinValue;
            foreach (DateTime e in events) { if (e > et) { next = e; break; } prev = e; }
            return next;
        }
        // Only these exits end the attempt for an event. NT8 names its session-close exit "Close" (same as a manual/account flatten),
        // so anything that is not the stop or the pre-event exit is treated as a temporary flatten and the hold may resume.
        private bool TerminalExit(string exitName)
        {
            return exitName.IndexOf("stop", StringComparison.OrdinalIgnoreCase) >= 0 || exitName == "PreEventExit";
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || CurrentBar < BarsRequiredToTrade) return;
            ScaffoldBar();
            EtBars();
            DateTime et = etNow;
            DateTime prev; DateTime next = NextEvent(et, out prev);
            bool inWindow = next != DateTime.MaxValue
                            && et >= next.AddHours(-WindowHours)
                            && et < next.AddMinutes(-ExitMinutesBefore)
                            && (prev == DateTime.MinValue || et >= prev.AddMinutes(NoEntryMinutesAfter));
            if (Position.MarketPosition != MarketPosition.Flat)
            {
                if (!inWindow || heldFor != next) { adoptPending = false; Flatten("PreEventExit"); if (heldFor != DateTime.MinValue) doneEvents.Add(heldFor); return; }
                if (adoptPending && State == State.Realtime)
                {
                    // adopted position carries no strategy stop: re-arm it at StopPoints from the account's average price
                    adoptPending = false;
                    double stop = Instrument.MasterInstrument.RoundToTickSize(Position.MarketPosition == MarketPosition.Long ? Position.AveragePrice - StopPoints : Position.AveragePrice + StopPoints);
                    if (Position.MarketPosition == MarketPosition.Long) ExitLongStopMarket(0, true, Position.Quantity, stop, "Stop loss", "");
                    else ExitShortStopMarket(0, true, Position.Quantity, stop, "Stop loss", "");
                    Print("[" + Name + "] re-armed stop at " + stop + " on adopted position");
                }
                return;
            }
            adoptPending = false;
            // a stop-out or the pre-event exit ends the attempt for this event; a session-close flatten ("Close"), account flatten or restart does not
            if (heldFor != DateTime.MinValue && TerminalExit(lastExitName)) doneEvents.Add(heldFor);
            if (!inWindow || doneEvents.Contains(next) || dailyHalt) return;
            heldFor = next; tradesToday++; lastExitName = "";
            openEntryNote = "event=" + next.ToString("yyyy-MM-dd HH:mm", CultureInfo.InvariantCulture) + " hoursBefore=" + (next - et).TotalHours.ToString("F2", CultureInfo.InvariantCulture);
            SetStopLoss("Eve", CalculationMode.Ticks, Math.Max(MinimumStopTicks, (int)Math.Round(StopPoints / TickSize)), false);
            if (Direction == EveDirection.Long) EnterLong("Eve"); else EnterShort("Eve");
        }

        #region Properties
        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MinimumStopTicks", Order = 1, GroupName = "0. Optimized version")]
        public int MinimumStopTicks { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Event times (ET, 'yyyy-MM-dd HH:mm' separated by ;)", GroupName = "1. Events", Order = 1)]
        public string EventTimes { get; set; }
        [NinjaScriptProperty, Range(1, 240)]
        [Display(Name = "Window before event (hours)", GroupName = "1. Events", Order = 2)]
        public int WindowHours { get; set; }
        [NinjaScriptProperty, Range(0, 600)]
        [Display(Name = "Exit before event (minutes)", GroupName = "1. Events", Order = 3)]
        public int ExitMinutesBefore { get; set; }
        [NinjaScriptProperty, Range(0, 1440)]
        [Display(Name = "No entry after an earlier event (minutes)", GroupName = "1. Events", Order = 4)]
        public int NoEntryMinutesAfter { get; set; }
        [NinjaScriptProperty]
        [Display(Name = "Direction", GroupName = "1. Events", Order = 5)]
        public EveDirection Direction { get; set; }
        [NinjaScriptProperty, Range(1, 5000)]
        [Display(Name = "Protective stop (points)", GroupName = "1. Events", Order = 6)]
        public double StopPoints { get; set; }
        [NinjaScriptProperty, Range(0, 100000)]
        [Display(Name = "Daily Loss Limit ($)", GroupName = "9. Shared risk", Order = 1)]
        public double DailyLossLimit { get; set; }
        #endregion
    }
}
