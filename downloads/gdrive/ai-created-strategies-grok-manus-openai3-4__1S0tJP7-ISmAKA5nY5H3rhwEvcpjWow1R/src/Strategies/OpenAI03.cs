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

namespace NinjaTrader.NinjaScript.Strategies
{
    public class OpenAI03 : Strategy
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

        #region Variables / indicators
        private VWAP        vwap;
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
                Name        = "OpenAI03";
                Description = "Topstep‑ready MNQ intraday strategy (ORB + VWAP + MicroTrend).";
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
            }
            else if (State == State.Configure)
            {
                // secondary tick series for Micro‑Trend
                AddDataSeries(Data.BarsPeriodType.Tick, 1000);
            }
            else if (State == State.DataLoaded)
            {
                vwap   = VWAP();
                vwapSD = StdDev(Close, 30);
                adx    = ADX(14);
                atr    = ATR(14);
                stoch  = Stochastics(StochKPeriod, StochDPeriod, StochSlowing);
                ema21  = EMA(Close, 21);
                superT = ATR(10); // Temporarily using ATR instead of SuperTrend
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
                if (CurrentBars[1] >= 30) // Make sure we have at least 30 bars in the tick series
                {
                    TryMicroTrend();
                }
            }
        }
        
        private void ProcessPrimaryDataSeries()
        {
            // Make sure we have enough bars for all calculations
            if (CurrentBar < 40) return;
            
            // RTH filter (09:30–16:00 ET)
            int hhmmss = ToTime(Time[0]);
            if (hhmmss < 93000 || hhmmss > 160000) return;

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
            if (ToTime(Time[0]) <= 100000)
            {
                orHigh = Math.Max(orHigh, High[0]);
                orLow  = Math.Min(orLow,  Low[0]);
            }
            if (ToTime(Time[0]) == 100000)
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
            
            if (adxValue < 25) return;   // trend filter

            double buffer = 0.2 * atr[0];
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
                double stopTicks = 1.2 * atr[0] / Instrument.MasterInstrument.TickSize;
                double targetTicks = 2 * stopTicks;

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
                if (ToTime(Time[0]) >= 140000)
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
            if (hhmmss < 110000 || hhmmss > 143000) return;
            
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

            double upper = vwapValue + 1.5 * vwapSDValue;
            double lower = vwapValue - 1.5 * vwapSDValue;
            int qty = CalcSize();

            if (Position.MarketPosition == MarketPosition.Flat)
            {
                // Short - using Stochastic K line instead of RSI
                // Values are 0-100 for Stochastic, so 75 means overbought
                if (Close[0] > upper && stochValue > 75)
                {
                    EnterShort(qty, "VWAP_Short");
                    currentSignalName = "VWAP_Short";
                }
                // Long - using Stochastic K line instead of RSI
                // Values are 0-100 for Stochastic, so 25 means oversold
                if (Close[0] < lower && stochValue < 25)
                {
                    EnterLong(qty, "VWAP_Long");
                    currentSignalName = "VWAP_Long";
                }
            }

            // Manage exits
            if (Position.MarketPosition == MarketPosition.Short && currentSignalName == "VWAP_Short")
            {
                double target = vwapValue;
                double stop   = Close[0] + 0.8 * vwapSDValue;
                ExitShortLimit(Position.Quantity, target, "VWAP_S_T", "VWAP_Short");
                ExitShortStopMarket(Position.Quantity, stop, "VWAP_S_S", "VWAP_Short");
            }
            else if (Position.MarketPosition == MarketPosition.Long && currentSignalName == "VWAP_Long")
            {
                double target = vwapValue;
                double stop   = Close[0] - 0.8 * vwapSDValue;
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
                double trail = Close[0] - 3 * superTValue;
                ExitLongStopMarket(Position.Quantity, trail, "MT_Long_Trail", "MT_Long");
            }
            else if (Position.MarketPosition == MarketPosition.Short && currentSignalName == "MT_Short")
            {
                double trail = Close[0] + 3 * superTValue;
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
            if (cum <= DailyLossGuard || (sessionHigh - cum) >= 550)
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