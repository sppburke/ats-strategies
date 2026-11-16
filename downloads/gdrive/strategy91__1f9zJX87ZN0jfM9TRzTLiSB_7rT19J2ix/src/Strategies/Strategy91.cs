#region Using declarations
using System;
using System.Linq;
using System.Collections.Generic;
using System.ComponentModel;         // For [Category], [Description], etc.
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.Gui;
using NinjaTrader.Gui.Chart;
using NinjaTrader.Gui.Tools;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy91 : Strategy
    {
        // --------------------------------------------------------------------
        // 1) STRATEGY PARAMETERS
        // --------------------------------------------------------------------
        
        [NinjaScriptProperty]
        [Category("FD/ATR/ADX Params")]
        [Description("Lookback period for Fractal Dimension calculation")]
        public int FdLookback { get; set; }

        [NinjaScriptProperty]
        [Category("FD/ATR/ADX Params")]
        [Description("Lower threshold for FD (trend detection)")]
        public double FdCriticalLower { get; set; }

        [NinjaScriptProperty]
        [Category("FD/ATR/ADX Params")]
        [Description("Upper threshold for FD (choppy detection)")]
        public double FdCriticalUpper { get; set; }

        [NinjaScriptProperty]
        [Category("FD/ATR/ADX Params")]
        [Description("Multiplier for volatility check (ATR vs price)")]
        public double AtrMult { get; set; }

        [NinjaScriptProperty]
        [Category("FD/ATR/ADX Params")]
        [Description("Stop loss (in ticks) for each trade")]
        public int StopLossTicks { get; set; }

        [NinjaScriptProperty]
        [Category("FD/ATR/ADX Params")]
        [Description("ADX period (for ADX indicator)")]
        public int AdxPeriod { get; set; }

        [NinjaScriptProperty]
        [Category("FD/ATR/ADX Params")]
        [Description("Minimum ADX required to allow trading (set 0 to ignore)")]
        public double AdxThreshold { get; set; }

        // --------------------------------------------------------------------
        // DAY OF WEEK FILTERS
        // --------------------------------------------------------------------
        [NinjaScriptProperty]
        [Category("Day/Hour Filters")]
        [Description("Allow trades on Sunday?")]
        public bool TradeOnSunday { get; set; }

        [NinjaScriptProperty]
        [Category("Day/Hour Filters")]
        [Description("Allow trades on Monday?")]
        public bool TradeOnMonday { get; set; }

        [NinjaScriptProperty]
        [Category("Day/Hour Filters")]
        [Description("Allow trades on Tuesday?")]
        public bool TradeOnTuesday { get; set; }

        [NinjaScriptProperty]
        [Category("Day/Hour Filters")]
        [Description("Allow trades on Wednesday?")]
        public bool TradeOnWednesday { get; set; }

        [NinjaScriptProperty]
        [Category("Day/Hour Filters")]
        [Description("Allow trades on Thursday?")]
        public bool TradeOnThursday { get; set; }

        [NinjaScriptProperty]
        [Category("Day/Hour Filters")]
        [Description("Allow trades on Friday?")]
        public bool TradeOnFriday { get; set; }

        [NinjaScriptProperty]
        [Category("Day/Hour Filters")]
        [Description("Allow trades on Saturday?")]
        public bool TradeOnSaturday { get; set; }

        // --------------------------------------------------------------------
        // HOUR OF DAY FILTERS
        // --------------------------------------------------------------------
        [NinjaScriptProperty]
        [Category("Day/Hour Filters")]
        [Description("Start trading hour (0 to 23)")]
        public int StartHour { get; set; }

        [NinjaScriptProperty]
        [Category("Day/Hour Filters")]
        [Description("End trading hour (0 to 24)")]
        public int EndHour { get; set; }

        // --------------------------------------------------------------------
        // 2) PRIVATE FIELDS
        // --------------------------------------------------------------------
        private ATR atrIndicator;
        private SMA sma20;
        private ADX adxIndicator;

        // --------------------------------------------------------------------
        // 3) STRATEGY STATE SETUP
        // --------------------------------------------------------------------
        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name        = "Strategy91";
                Description = "Single-file strategy with FD, ADX, variable SL, plus day-of-week and hour-of-day filters.";

                Calculate   = Calculate.OnBarClose;
                EntriesPerDirection          = 1;
                EntryHandling                = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = false;
                
                // We suspect we may need ~64 bars for FD + ADX
                BarsRequiredToTrade = 64;

                // Default FD/ATR/ADX values
                FdLookback      = 25;
                FdCriticalLower = 1.2;
                FdCriticalUpper = 1.8;
                AtrMult         = 1.5;
                StopLossTicks   = 20;
                AdxPeriod       = 14;
                AdxThreshold    = 20;

                // Default Day-of-week filters: trade all days
                TradeOnSunday    = true;
                TradeOnMonday    = true;
                TradeOnTuesday   = true;
                TradeOnWednesday = true;
                TradeOnThursday  = true;
                TradeOnFriday    = true;
                TradeOnSaturday  = true;

                // Default Hour-of-Day filter: 0 to 24 (i.e. 24 means up to 23:59)
                StartHour = 0;
                EndHour   = 24;
            }
            else if (State == State.Configure)
            {
                // Use a variable stop loss in ticks
                SetStopLoss(CalculationMode.Ticks, StopLossTicks);
            }
            else if (State == State.DataLoaded)
            {
                // Standard indicators
                atrIndicator = ATR(14);
                sma20        = SMA(20);
                adxIndicator = ADX(AdxPeriod);

                // (Optional) Add them to the chart
                // AddChartIndicator(atrIndicator);
                // AddChartIndicator(sma20);
                // AddChartIndicator(adxIndicator);
            }
        }

        // --------------------------------------------------------------------
        // 4) MAIN BAR UPDATE
        // --------------------------------------------------------------------
        protected override void OnBarUpdate()
        {
            // If we don't have enough bars, skip
            int needed = Math.Max(FdLookback, Math.Max(20, AdxPeriod));
            if (CurrentBar < needed)
                return;

            // ----------------------------------------------------------------
            // (A) CHECK DAY OF WEEK FILTER
            // ----------------------------------------------------------------
            DayOfWeek dow = Time[0].DayOfWeek;
            if (
                (dow == DayOfWeek.Sunday    && !TradeOnSunday)    ||
                (dow == DayOfWeek.Monday    && !TradeOnMonday)    ||
                (dow == DayOfWeek.Tuesday   && !TradeOnTuesday)   ||
                (dow == DayOfWeek.Wednesday && !TradeOnWednesday) ||
                (dow == DayOfWeek.Thursday  && !TradeOnThursday)  ||
                (dow == DayOfWeek.Friday    && !TradeOnFriday)    ||
                (dow == DayOfWeek.Saturday  && !TradeOnSaturday)
               )
            {
                return; // skip all logic on disallowed days
            }

            // ----------------------------------------------------------------
            // (B) CHECK HOUR-OF-DAY FILTER
            // ----------------------------------------------------------------
            int currentHour = Time[0].Hour;  // 0..23
            // If e.g. StartHour=8, EndHour=14, only trade from 8:00 to 13:59
            // You can interpret "EndHour=24" to allow trading through 23:59
            if (currentHour < StartHour || currentHour >= EndHour)
            {
                return; // skip all logic outside these hours
            }

            // ----------------------------------------------------------------
            // (C) FETCH INDICATOR VALUES
            // ----------------------------------------------------------------
            double fdValue  = GetFractalDimensionFD(FdLookback);
            double atrValue = atrIndicator[0];
            double smaValue = sma20[0];
            double adxValue = adxIndicator[0];

            if (AdxThreshold > 0 && adxValue < AdxThreshold)
                return; // skip trades if ADX < threshold

            // Volatility ratio
            double avgPrice = (High[0] + Low[0]) / 2.0;
            if (avgPrice <= 0)
                avgPrice = Close[0];

            double volRatio    = atrValue / avgPrice;
            bool isVolHigh     = (volRatio > AtrMult * 0.01);
            bool isFdCritical  = (fdValue <= FdCriticalLower || fdValue >= FdCriticalUpper);

            // ----------------------------------------------------------------
            // (D) MAIN TRADING LOGIC
            // ----------------------------------------------------------------
            if (Position.MarketPosition == MarketPosition.Flat)
            {
                if (Close[0] > smaValue && fdValue < FdCriticalLower)
                    EnterLong("SOCLong");
                else if (Close[0] < smaValue && fdValue < FdCriticalLower)
                    EnterShort("SOCShort");
            }
            else if (Position.MarketPosition == MarketPosition.Long)
            {
                if (isFdCritical && isVolHigh)
                {
                    ExitLong("ExitLongSOC", "SOCLong");
                    EnterShort("FlipToShortSOC");
                }
                else
                {
                    // If FD is back in mid-range, exit
                    if (fdValue > (FdCriticalLower + 0.1) && fdValue < (FdCriticalUpper - 0.1))
                        ExitLong("NormalExitLong", "SOCLong");
                }
            }
            else if (Position.MarketPosition == MarketPosition.Short)
            {
                if (isFdCritical && isVolHigh)
                {
                    ExitShort("ExitShortSOC", "SOCShort");
                    EnterLong("FlipToLongSOC");
                }
                else
                {
                    // If FD is back in mid-range, exit
                    if (fdValue > (FdCriticalLower + 0.1) && fdValue < (FdCriticalUpper - 0.1))
                        ExitShort("NormalExitShort", "SOCShort");
                }
            }
        }

        // --------------------------------------------------------------------
        // 5) HELPER: Compute FD for the current bar (internal logic)
        // --------------------------------------------------------------------
        private double GetFractalDimensionFD(int lookback)
        {
            if (CurrentBar < lookback)
                return 0;

            // Segment sizes
            int[] segmentSizes = new int[] { 2, 4, 8, 16, 32 };

            List<double> logSizes  = new List<double>();
            List<double> logRanges = new List<double>();

            foreach (int segSize in segmentSizes)
            {
                if (segSize >= lookback)
                    break;

                int numSegments = lookback / segSize;
                if (numSegments < 1)
                    break;

                double totalRange = 0.0;
                for (int s = 0; s < numSegments; s++)
                {
                    int startIdx = (CurrentBar - lookback + 1) + s * segSize;
                    int endIdx   = startIdx + segSize - 1;

                    // Clamp
                    if (startIdx < 0) startIdx = 0;
                    if (endIdx   > CurrentBar) endIdx = CurrentBar;
                    if (startIdx > endIdx) continue;

                    double segHigh = double.MinValue;
                    double segLow  = double.MaxValue;
                    for (int i = startIdx; i <= endIdx; i++)
                    {
                        segHigh = Math.Max(segHigh, High[i]);
                        segLow  = Math.Min(segLow,  Low[i]);
                    }
                    totalRange += (segHigh - segLow);
                }

                double avgRange = (numSegments > 0) ? totalRange / numSegments : 0.00001;
                if (avgRange <= 0) avgRange = 0.00001;

                logSizes.Add(Math.Log(segSize));
                logRanges.Add(Math.Log(avgRange));
            }

            double fdVal = 0;
            if (logSizes.Count >= 2)
            {
                double slope = CalcRegressionSlope(logSizes, logRanges);
                fdVal = 2.0 - slope;
            }
            return fdVal;
        }

        // --------------------------------------------------------------------
        // 6) HELPER: Linear Regression Slope (logSizes vs. logRanges)
        // --------------------------------------------------------------------
        private double CalcRegressionSlope(List<double> xVals, List<double> yVals)
        {
            if (xVals.Count != yVals.Count || xVals.Count < 2)
                return 0;

            double xAvg = xVals.Average();
            double yAvg = yVals.Average();

            double num = 0, den = 0;
            for(int i = 0; i < xVals.Count; i++)
            {
                double xDiff = xVals[i] - xAvg;
                double yDiff = yVals[i] - yAvg;
                num += xDiff * yDiff;
                den += xDiff * xDiff;
            }
            return (den == 0) ? 0 : (num / den);
        }
    }
}
