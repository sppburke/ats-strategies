// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 10-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 10-minute bars, and set DailyLossGuard = -1530, DailyLockProfit = 280, MaxDrawdownFromHigh = 54.
// On the micros the settings in account currency are one tenth: MNQ RiskPerTrade = 7.5, DailyLossGuard = -765, DailyLockProfit = 140, MaxDrawdownFromHigh = 27; MES RiskPerTrade = 1.5, DailyLossGuard = -153, DailyLockProfit = 28, MaxDrawdownFromHigh = 5 (set them: nothing is converted by itself; a whole-number setting is rounded, as in the runs on the micros).
// The study's ES runs also had RiskPerTrade = 15 (MES 1.5), which the rules never read.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class OpenAI03 (Strategy 101; not the author's settings).
// Reference: boxsrc/Strategies/ATS/AI_Created_Strategies_Grok_Manus_OpenAI3/OpenAI03.cs
// Archive: downloads/gdrive/ai-created-strategies-grok-manus-openai3-4__1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/src/Strategies/OpenAI03.cs
// New settings and the original literals:
//   PrimaryStartTime (the author's literal: 83000: the literal 93000 on a Central clock)
//   PrimaryEndTime (the author's literal: 150000: the literal 160000 on a Central clock)
//   OpeningRangeEndTime (the author's literal: 90000: the literal 100000 on a Central clock)
//   OrbExitTime (the author's literal: 130000: the literal 140000 on a Central clock)
//   VwapStartTime (the author's literal: 100000: the literal 110000 on a Central clock)
//   VwapEndTime (the author's literal: 133000: the literal 143000 on a Central clock)
//   OrbStopAtrMultiple (the author's literal: 1.2)
//   OrbTargetStopMultiple (the author's literal: 2)
//   VwapStopDeviations (the author's literal: 0.8)
//   MicroTrendTrailAtrMultiple (the author's literal: 3)
//   MaxDrawdownFromHigh (the author's literal: 550)
//   VwapDeviationPeriod (the author's literal: 30)
//   AdxPeriod (the author's literal: 14)
//   OrbAtrPeriod (the author's literal: 14)
//   MicroTrendEmaPeriod (the author's literal: 21)
//   MicroTrendAtrPeriod (the author's literal: 10)
//   OrbMinimumAdx (the author's literal: 25)
//   OrbBufferAtrMultiple (the author's literal: 0.2)
//   VwapBandDeviations (the author's literal: 1.5)
//   StochOverbought (the author's literal: 75)
//   StochOversold (the author's literal: 25)
//   PrimaryWarmupBars (the author's literal: 40)
//   TickWarmupBars (the author's literal: 30)
// The deviation bands of the indicator VWAPx are switched off in this copy (NumDeviations = 0): it would paint seven regions on every bar. The VWAP value is the same; no order changes.
// Platform settings of the study's runs: trading hours "CME US Index Futures RTH" (choose them in the Analyzer or chart: a class cannot set them).

#region Using declarations
using System;
using NinjaTrader.Cbi;
using NinjaTrader.Gui.Tools;
using NinjaTrader.NinjaScript;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript.Strategies;
using NinjaTrader.NinjaScript.Indicators;
using NinjaTrader.NinjaScript.DrawingTools;
using System.Windows.Media;
using System.ComponentModel.DataAnnotations;
#endregion

// *** TopStepIntradayNQ ***
// Black‑box intraday strategy engineered to pass Topstep 2025 Combine on MNQ.
// Three edges (Opening‑Range Breakout, VWAP σ‑band reversion, Micro‑Trend momentum)
// plus an always‑on equity/risk manager that enforces Daily Loss Limit and locks profits.
// Default session: CME RTH 09:30–16:00 ET.

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class OpenAI03Optimized : Strategy
    {
        #region Inputs
        [NinjaScriptProperty] [Display(Name="Enable ORB", Order=0, GroupName="Edges")]
        public bool EnableORB { get; set; } = true;

        [NinjaScriptProperty] [Display(Name="Enable VWAP Reversion", Order=1, GroupName="Edges")]
        public bool EnableVWAPRev { get; set; } = true;

        [NinjaScriptProperty] [Display(Name="Enable MicroTrend", Order=2, GroupName="Edges")]
        public bool EnableMicroTrend { get; set; } = true;

        [NinjaScriptProperty] [Display(Name="Risk $ per 1‑contract trade", Order=3, GroupName="Risk")]
        public double RiskPerTrade { get; set; } = 75;   // dollars per micro

        [NinjaScriptProperty] [Display(Name="Daily Loss Guard ($)", Order=4, GroupName="Risk")]
        public double DailyLossGuard { get; set; } = -850;

        [NinjaScriptProperty] [Display(Name="Daily Lock‑Profit ($)", Order=5, GroupName="Risk")]
        public double DailyLockProfit { get; set; } = 1400;

        [NinjaScriptProperty] [Range(3, 21)] [Display(Name="Stochastic K Period", Order=6, GroupName="Indicators")]
        public int StochKPeriod { get; set; } = 14;
        
        [NinjaScriptProperty] [Range(1, 10)] [Display(Name="Stochastic D Period", Order=7, GroupName="Indicators")]
        public int StochDPeriod { get; set; } = 3;
        
        [NinjaScriptProperty] [Range(1, 10)] [Display(Name="Stochastic Slowing", Order=8, GroupName="Indicators")]
        public int StochSlowing { get; set; } = 3;
        #endregion

        #region Optimized version
        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "PrimaryStartTime", Order = 1, GroupName = "0. Optimized version")]
        public int PrimaryStartTime { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "PrimaryEndTime", Order = 2, GroupName = "0. Optimized version")]
        public int PrimaryEndTime { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "OpeningRangeEndTime", Order = 3, GroupName = "0. Optimized version")]
        public int OpeningRangeEndTime { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "OrbExitTime", Order = 4, GroupName = "0. Optimized version")]
        public int OrbExitTime { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "VwapStartTime", Order = 5, GroupName = "0. Optimized version")]
        public int VwapStartTime { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "VwapEndTime", Order = 6, GroupName = "0. Optimized version")]
        public int VwapEndTime { get; set; }

        [NinjaScriptProperty]
        [Range(0.001, double.MaxValue)]
        [Display(Name = "OrbStopAtrMultiple", Order = 7, GroupName = "0. Optimized version")]
        public double OrbStopAtrMultiple { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "OrbTargetStopMultiple", Order = 8, GroupName = "0. Optimized version")]
        public int OrbTargetStopMultiple { get; set; }

        [NinjaScriptProperty]
        [Range(0.001, double.MaxValue)]
        [Display(Name = "VwapStopDeviations", Order = 9, GroupName = "0. Optimized version")]
        public double VwapStopDeviations { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MicroTrendTrailAtrMultiple", Order = 10, GroupName = "0. Optimized version")]
        public int MicroTrendTrailAtrMultiple { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MaxDrawdownFromHigh", Order = 11, GroupName = "0. Optimized version")]
        public int MaxDrawdownFromHigh { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "VwapDeviationPeriod", Order = 12, GroupName = "0. Optimized version")]
        public int VwapDeviationPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "AdxPeriod", Order = 13, GroupName = "0. Optimized version")]
        public int AdxPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "OrbAtrPeriod", Order = 14, GroupName = "0. Optimized version")]
        public int OrbAtrPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MicroTrendEmaPeriod", Order = 15, GroupName = "0. Optimized version")]
        public int MicroTrendEmaPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MicroTrendAtrPeriod", Order = 16, GroupName = "0. Optimized version")]
        public int MicroTrendAtrPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "OrbMinimumAdx", Order = 17, GroupName = "0. Optimized version")]
        public int OrbMinimumAdx { get; set; }

        [NinjaScriptProperty]
        [Range(0, double.MaxValue)]
        [Display(Name = "OrbBufferAtrMultiple", Order = 18, GroupName = "0. Optimized version")]
        public double OrbBufferAtrMultiple { get; set; }

        [NinjaScriptProperty]
        [Range(0.001, double.MaxValue)]
        [Display(Name = "VwapBandDeviations", Order = 19, GroupName = "0. Optimized version")]
        public double VwapBandDeviations { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "StochOverbought", Order = 20, GroupName = "0. Optimized version")]
        public int StochOverbought { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "StochOversold", Order = 21, GroupName = "0. Optimized version")]
        public int StochOversold { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "PrimaryWarmupBars", Order = 22, GroupName = "0. Optimized version")]
        public int PrimaryWarmupBars { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "TickWarmupBars", Order = 23, GroupName = "0. Optimized version")]
        public int TickWarmupBars { get; set; }
        #endregion

        #region Variables / indicators
        private VWAPx        vwap;
        private StdDev      vwapSD;
        private ADX         adx;
        private ATR         atr;
        private EMA         ema21;
        private Stochastics stoch;
        // Note: SuperTrend needs to be implemented or added via reference
        private ATR         superT; // Temporarily using ATR instead of SuperTrend

        private double orHigh, orLow;
        private bool   orBuilt;

        private double sessionHigh;
        private bool   tradingHalted;
        private string currentSignalName = string.Empty;
        #endregion

        #region NinjaTrader plumbing
        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name        = "OpenAI03Optimized";
                Description = "OPTIMIZED version of the author's open-source ATS class OpenAI03 (Strategy 101; not the author's settings).";
                Calculate   = Calculate.OnBarClose;    // Combine‑friendly
                EntriesPerDirection = 2;
                EntryHandling       = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds    = 30;
                DefaultQuantity     = 1;
                
                // Set BarsRequiredToTrade to avoid premature order placement
                BarsRequiredToTrade = 40;
                
                // Initialize indicator parameters
                StochKPeriod = 14;
                StochDPeriod = 3;
                StochSlowing = 3;

                // Defaults match the literals in the reference.
                PrimaryStartTime = 83000;
                PrimaryEndTime = 150000;
                OpeningRangeEndTime = 90000;
                OrbExitTime = 130000;
                VwapStartTime = 100000;
                VwapEndTime = 133000;
                OrbStopAtrMultiple = 1.2;
                OrbTargetStopMultiple = 2;
                VwapStopDeviations = 0.8;
                MicroTrendTrailAtrMultiple = 3;
                MaxDrawdownFromHigh = 550;
                VwapDeviationPeriod = 30;
                AdxPeriod = 14;
                OrbAtrPeriod = 14;
                MicroTrendEmaPeriod = 21;
                MicroTrendAtrPeriod = 10;
                OrbMinimumAdx = 25;
                OrbBufferAtrMultiple = 0.2;
                VwapBandDeviations = 1.5;
                StochOverbought = 75;
                StochOversold = 25;
                PrimaryWarmupBars = 40;
                TickWarmupBars = 30;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 10-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                EnableVWAPRev = false; EnableMicroTrend = false; DailyLossGuard = -7650; PrimaryStartTime = 73000; PrimaryEndTime = 130000;
                OrbExitTime = 140000; OrbStopAtrMultiple = 1.8; OrbTargetStopMultiple = 1; MaxDrawdownFromHigh = 274;
            }
            else if (State == State.Configure)
            {
                // secondary tick series for Micro‑Trend
                AddDataSeries(Data.BarsPeriodType.Tick, 1000);
            }
            else if (State == State.DataLoaded)
            {
                vwap   = VWAPx();
                vwap.NumDeviations = 0;
                vwapSD = StdDev(Close, VwapDeviationPeriod);
                adx    = ADX(AdxPeriod);
                atr    = ATR(OrbAtrPeriod);
                stoch  = Stochastics(StochKPeriod, StochDPeriod, StochSlowing);
                ema21  = EMA(Close, MicroTrendEmaPeriod);
                superT = ATR(MicroTrendAtrPeriod); // Temporarily using ATR instead of SuperTrend
            }
        }
        #endregion

        #region OnBarUpdate
        protected override void OnBarUpdate()
        {
            // Basic safety check - ensure we have enough bars
            if (CurrentBar < BarsRequiredToTrade) return;
                
            // Handle different data series appropriately
            if (BarsInProgress == 0)
            {
                // Primary series (minute data) logic
                ProcessPrimaryDataSeries();
            }
            else if (BarsInProgress == 1 && EnableMicroTrend && !tradingHalted)
            {
                // Secondary series (tick data) logic - only if we have enough data
                if (CurrentBars[1] >= TickWarmupBars) // Make sure we have at least 30 bars in the tick series
                {
                    TryMicroTrend();
                }
            }
        }
        
        private void ProcessPrimaryDataSeries()
        {
            // Make sure we have enough bars for all calculations
            if (CurrentBar < PrimaryWarmupBars) return;
            
            // RTH filter (09:30–16:00 ET)
            int hhmmss = ToTime(Time[0]);
            if (hhmmss < PrimaryStartTime || hhmmss > PrimaryEndTime) return;

            // Reset OR range each session
            if (Bars.IsFirstBarOfSession)
            {
                orHigh = double.MinValue;
                orLow  = double.MaxValue;
                orBuilt = false;
                sessionHigh = SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit;
                tradingHalted = false;
            }

            // Equity/risk guard
            ManageSessionRisk();
            if (tradingHalted) return;

            // Build opening range (first 30 minutes)
            if (!orBuilt)
                BuildOpeningRange();

            // Edge logic
            if (EnableORB)       TryOpenRangeBreakout();
            if (EnableVWAPRev)   TryVwapReversion();
        }
        #endregion

        #region Opening‑Range logic
        private void BuildOpeningRange()
        {
            if (ToTime(Time[0]) <= OpeningRangeEndTime)
            {
                orHigh = Math.Max(orHigh, High[0]);
                orLow  = Math.Min(orLow,  Low[0]);
            }
            if (ToTime(Time[0]) == OpeningRangeEndTime)
                orBuilt = true;
        }

        private void TryOpenRangeBreakout()
        {
            if (!orBuilt) return;
            
            // Make sure ADX has a value before checking it
            double adxValue = 0;
            try {
                adxValue = adx[0];
            } catch {
                return; // Exit if ADX doesn't have a value yet
            }
            
            if (adxValue < OrbMinimumAdx) return;   // trend filter

            double buffer = OrbBufferAtrMultiple * atr[0];
            double longTrig  = orHigh + buffer;
            double shortTrig = orLow  - buffer;
            int qty = CalcSize();

            if (Position.MarketPosition == MarketPosition.Flat)
            {
                if (Close[0] > longTrig)
                {
                    EnterLong(qty, "ORB_Long");
                    currentSignalName = "ORB_Long";
                }
                else if (Close[0] < shortTrig)
                {
                    EnterShort(qty, "ORB_Short");
                    currentSignalName = "ORB_Short";
                }
            }

            // Manage open ORB positions
            if (Position.MarketPosition != MarketPosition.Flat &&
                Position.Quantity > 0 &&
                (currentSignalName == "ORB_Long" || currentSignalName == "ORB_Short"))
            {
                double stopTicks = OrbStopAtrMultiple * atr[0] / Instrument.MasterInstrument.TickSize;
                double targetTicks = OrbTargetStopMultiple * stopTicks;

                if (Position.MarketPosition == MarketPosition.Long)
                {
                    double stop   = Position.AveragePrice - stopTicks * Instrument.MasterInstrument.TickSize;
                    double target = Position.AveragePrice + targetTicks * Instrument.MasterInstrument.TickSize;
                    ExitLongLimit(Position.Quantity, target, "ORB_Long_T", "ORB_Long");
                    ExitLongStopMarket(Position.Quantity, stop, "ORB_Long_S", "ORB_Long");
                }
                else
                {
                    double stop   = Position.AveragePrice + stopTicks * Instrument.MasterInstrument.TickSize;
                    double target = Position.AveragePrice - targetTicks * Instrument.MasterInstrument.TickSize;
                    ExitShortLimit(Position.Quantity, target, "ORB_Short_T", "ORB_Short");
                    ExitShortStopMarket(Position.Quantity, stop, "ORB_Short_S", "ORB_Short");
                }

                // Time‑exit at 14:00
                if (ToTime(Time[0]) >= OrbExitTime)
                {
                    if (Position.MarketPosition == MarketPosition.Long)
                        ExitLong("ORB_TClose", "ORB_Long");
                    else
                        ExitShort("ORB_TClose", "ORB_Short");
                }
            }
        }
        #endregion

        #region VWAP Reversion logic
        private void TryVwapReversion()
        {
            int hhmmss = ToTime(Time[0]);
            if (hhmmss < VwapStartTime || hhmmss > VwapEndTime) return;
            
            // Check VWAP and Stochastic values are available
            double vwapValue = 0;
            double stochValue = 0;
            double vwapSDValue = 0;
            
            try {
                vwapValue = vwap[0];
                vwapSDValue = vwapSD[0];
                stochValue = stoch.K[0];
            } catch {
                return; // Exit if any values aren't available
            }

            double upper = vwapValue + VwapBandDeviations * vwapSDValue;
            double lower = vwapValue - VwapBandDeviations * vwapSDValue;
            int qty = CalcSize();

            if (Position.MarketPosition == MarketPosition.Flat)
            {
                // Short - using Stochastic K line instead of RSI
                // Values are 0-100 for Stochastic, so 75 means overbought
                if (Close[0] > upper && stochValue > StochOverbought)
                {
                    EnterShort(qty, "VWAP_Short");
                    currentSignalName = "VWAP_Short";
                }
                // Long - using Stochastic K line instead of RSI
                // Values are 0-100 for Stochastic, so 25 means oversold
                if (Close[0] < lower && stochValue < StochOversold)
                {
                    EnterLong(qty, "VWAP_Long");
                    currentSignalName = "VWAP_Long";
                }
            }

            // Manage exits
            if (Position.MarketPosition == MarketPosition.Short && currentSignalName == "VWAP_Short")
            {
                double target = vwapValue;
                double stop   = Close[0] + VwapStopDeviations * vwapSDValue;
                ExitShortLimit(Position.Quantity, target, "VWAP_S_T", "VWAP_Short");
                ExitShortStopMarket(Position.Quantity, stop, "VWAP_S_S", "VWAP_Short");
            }
            else if (Position.MarketPosition == MarketPosition.Long && currentSignalName == "VWAP_Long")
            {
                double target = vwapValue;
                double stop   = Close[0] - VwapStopDeviations * vwapSDValue;
                ExitLongLimit(Position.Quantity, target, "VWAP_L_T", "VWAP_Long");
                ExitLongStopMarket(Position.Quantity, stop, "VWAP_L_S", "VWAP_Long");
            }
        }
        #endregion

        #region Micro‑Trend logic (tick series)
        private void TryMicroTrend()
        {
            // Check that required indicators have values
            double emaValue = 0;
            double superTValue = 0;
            
            try {
                emaValue = ema21[0];
                superTValue = superT[0];
            } catch {
                return; // Exit if values aren't available
            }
            
            int qty = CalcSize();
            if (Position.MarketPosition == MarketPosition.Flat)
            {
                if (Close[0] > emaValue && superTValue < Close[0])
                {
                    EnterLong(qty, "MT_Long");
                    currentSignalName = "MT_Long";
                }
                else if (Close[0] < emaValue && superTValue > Close[0])
                {
                    EnterShort(qty, "MT_Short");
                    currentSignalName = "MT_Short";
                }
            }

            // trailing stop
            if (Position.MarketPosition == MarketPosition.Long && currentSignalName == "MT_Long")
            {
                double trail = Close[0] - MicroTrendTrailAtrMultiple * superTValue;
                ExitLongStopMarket(Position.Quantity, trail, "MT_Long_Trail", "MT_Long");
            }
            else if (Position.MarketPosition == MarketPosition.Short && currentSignalName == "MT_Short")
            {
                double trail = Close[0] + MicroTrendTrailAtrMultiple * superTValue;
                ExitShortStopMarket(Position.Quantity, trail, "MT_Short_Trail", "MT_Short");
            }
        }
        #endregion

        #region Risk manager
        private void ManageSessionRisk()
        {
            double cum = SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit;
            sessionHigh = Math.Max(sessionHigh, cum);

            // Daily Loss or equity drawdown guard
            if (cum <= DailyLossGuard || (sessionHigh - cum) >= MaxDrawdownFromHigh)
            {
                FlattenAll("RiskCut");
                tradingHalted = true;
                return;
            }

            // Lock‑in profits
            if (cum >= DailyLockProfit)
                // Subsequent CalcSize() will return 1
                return;
        }

        private void FlattenAll(string tag)
        {
            if (Position.MarketPosition == MarketPosition.Long)
                ExitLong(tag);
            else if (Position.MarketPosition == MarketPosition.Short)
                ExitShort(tag);
        }
        #endregion

        #region Size helper
        private int CalcSize()
        {
            double cum = SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit;
            if (cum >= DailyLockProfit)
                return 1;   // size throttle after lock

            // risk‑based: default 1 micro
            return 1;
        }
        #endregion
    }
}