// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 1-minute bars, the defaults of this class (last block of SetDefaults; its clock settings are US Eastern times, which the class converts from the platform's time zone itself).
// ES and MES: 1-minute bars, and set MinMovePoints = 1.
// On the micros the settings in account currency are one tenth: MNQ DailyLossLimit = 100; MES DailyLossLimit = 100 (set them: nothing is converted by itself; a whole-number setting is rounded, as in the runs on the micros).
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy252 (Strategy 252; not the author's settings).
// Reference source: boxsrc/Strategies/ATS/Strategies_251_252_253/Strategy252.cs
// Archive source: downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy252.cs
// New settings: none. The reference exposes the clock, mode, minimum move and daily loss limit.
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
    /// Strategy252 = ThorpReleaseClockNQ from "The Thorp Shuffle" series (renamed for distribution, 10 Nov 2026; logic identical).
    /// Strategy252 - "The Thorp Shuffle" series, 27 Oct 2026. Primary series: NQ 1-minute, Calculate.OnBarClose, 1 contract, weekdays.
    /// HYPOTHESIS UNDER TEST: a scheduled 08:30 ET information shock leaves a 'freshly sorted deck' - the first minutes after 08:30 carry order into the next five.
    /// RULE: at the bar closing at SignalTime (Eastern), measure the move since the bar that closed at AnchorTime.
    /// Mode Follow: trade WITH that move. Exit at the bar closing at ExitTime. One trade per day. Moves smaller than MinMovePoints are skipped.
    /// PRE-REGISTERED from the randomness map (find/pick/test date slices, 15 Jun - 27 Oct 2026); defaults are not optimized.
    /// </summary>
    public class Strategy252Optimized : Strategy
    {
        // Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.
        private new void Print(object value) { }

        public enum ClockMode { Fade, Follow }
        private double anchorPx = double.NaN; private DateTime anchorDay = DateTime.MinValue; private DateTime tradedDay = DateTime.MinValue;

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
                Name = "Strategy252Optimized";
                Description = "OPTIMIZED version of the author's open-source ATS class Strategy252 (Strategy 252; not the author's settings).";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                ExitOnSessionCloseSeconds = 30;
                IsInstantiatedOnEachOptimizationIteration = true;
                StartBehavior = StartBehavior.WaitUntilFlat;
                RealtimeErrorHandling = RealtimeErrorHandling.IgnoreAllErrors;
                DisconnectDelaySeconds = 8000;
                ConnectionLossHandling = ConnectionLossHandling.Recalculate;
                DefaultQuantity = 1;
                BarsRequiredToTrade = 2;
                DailyLossLimit = 1000;
                IsExitOnSessionCloseStrategy = true;
                AnchorTime = 83000; SignalTime = 83600; ExitTime = 84100;
                Mode = ClockMode.Follow; MinMovePoints = 0.25;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 1-minute bars; its clock settings are US Eastern times, which the class converts from the platform's time zone itself; see README.md beside this file). The lines above are the values this class started from. ----
                AnchorTime = 83200; SignalTime = 83400; ExitTime = 85100; MinMovePoints = 5;
            }
            else if (State == State.DataLoaded) ScaffoldInit();
            else if (State == State.Realtime) realtime = true;
            else if (State == State.Terminated) { if (sessionDate != DateTime.MinValue) WriteSessionRow(); }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || CurrentBar < BarsRequiredToTrade) return;
            ScaffoldBar();
            EtBars();
            DateTime et = etNow;
            if (Crossed(AnchorTime)) { anchorPx = Close[0]; anchorDay = et.Date; }
            if (Position.MarketPosition != MarketPosition.Flat)
            {
                if (Crossed(ExitTime) || et.Date != anchorDay || Hms(et) > ExitTime) Flatten("ClockExit");
                return;
            }
            if (!Crossed(SignalTime) || anchorDay != et.Date || tradedDay == et.Date || double.IsNaN(anchorPx)) return;
            if (et.DayOfWeek == DayOfWeek.Saturday || et.DayOfWeek == DayOfWeek.Sunday || dailyHalt) return;
            double move = Close[0] - anchorPx;
            if (Math.Abs(move) < MinMovePoints) return;
            int dir = Math.Sign(move) * (Mode == ClockMode.Fade ? -1 : 1);
            tradedDay = et.Date; tradesToday++;
            openEntryNote = "anchor=" + anchorPx.ToString(CultureInfo.InvariantCulture) + " signal=" + Close[0].ToString(CultureInfo.InvariantCulture) + " move=" + move.ToString("F2", CultureInfo.InvariantCulture) + " mode=" + Mode;
            if (dir > 0) EnterLong("Clock"); else EnterShort("Clock");
        }

        #region Properties
        [NinjaScriptProperty, Range(0, 235959)]
        [Display(Name = "Anchor time (HHmmss ET, bar close)", GroupName = "1. Clock", Order = 1)]
        public int AnchorTime { get; set; }
        [NinjaScriptProperty, Range(0, 235959)]
        [Display(Name = "Signal time (HHmmss ET, bar close)", GroupName = "1. Clock", Order = 2)]
        public int SignalTime { get; set; }
        [NinjaScriptProperty, Range(0, 235959)]
        [Display(Name = "Exit time (HHmmss ET, bar close)", GroupName = "1. Clock", Order = 3)]
        public int ExitTime { get; set; }
        [NinjaScriptProperty]
        [Display(Name = "Mode (Fade = trade against the move, Follow = with it)", GroupName = "1. Clock", Order = 4)]
        public ClockMode Mode { get; set; }
        [NinjaScriptProperty, Range(0, 1000)]
        [Display(Name = "Minimum move (points)", GroupName = "1. Clock", Order = 5)]
        public double MinMovePoints { get; set; }
        [NinjaScriptProperty, Range(0, 100000)]
        [Display(Name = "Daily Loss Limit ($)", GroupName = "9. Shared risk", Order = 1)]
        public double DailyLossLimit { get; set; }
        #endregion
    }
}
