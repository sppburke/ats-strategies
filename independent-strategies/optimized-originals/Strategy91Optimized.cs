// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 69-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 69-minute bars, and set StopLossTicks = 4.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy91 (Strategy 91; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy91/Strategy91.cs
// Archive: downloads/gdrive/strategy91__1f9zJX87ZN0jfM9TRzTLiSB_7rT19J2ix/src/Strategies/Strategy91.cs
// AtrPeriod replaces 14 for the ATR period.
// SmaPeriod replaces 20 for the SMA period and the same lookback in the minimum-bars check.
// FdExitMargin replaces 0.1 for the inward offset at each end of the normal-exit band on both sides.
// FirstSegmentBars replaces 2 for the first fractal-dimension segment length.
// SecondSegmentBars replaces 4 for the second fractal-dimension segment length.
// ThirdSegmentBars replaces 8 for the third fractal-dimension segment length.
// FourthSegmentBars replaces 16 for the fourth fractal-dimension segment length.
// FifthSegmentBars replaces 32 for the fifth fractal-dimension segment length.
// ZeroRangeFallback replaces 0.00001 for the positive substitute for an unavailable or nonpositive mean segment range.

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

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy91Optimized : Strategy
    {
        // --------------------------------------------------------------------
        // 1) STRATEGY PARAMETERS
        // --------------------------------------------------------------------
        
        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(1, int.MaxValue)]
        [System.ComponentModel.DataAnnotations.Display(Name = "AtrPeriod", Order = 1, GroupName = "0. Optimized version")]
        public int AtrPeriod { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(1, int.MaxValue)]
        [System.ComponentModel.DataAnnotations.Display(Name = "SmaPeriod", Order = 2, GroupName = "0. Optimized version")]
        public int SmaPeriod { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(0.0, double.MaxValue)]
        [System.ComponentModel.DataAnnotations.Display(Name = "FdExitMargin", Order = 3, GroupName = "0. Optimized version")]
        public double FdExitMargin { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(1, int.MaxValue)]
        [System.ComponentModel.DataAnnotations.Display(Name = "FirstSegmentBars", Order = 4, GroupName = "0. Optimized version")]
        public int FirstSegmentBars { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(1, int.MaxValue)]
        [System.ComponentModel.DataAnnotations.Display(Name = "SecondSegmentBars", Order = 5, GroupName = "0. Optimized version")]
        public int SecondSegmentBars { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(1, int.MaxValue)]
        [System.ComponentModel.DataAnnotations.Display(Name = "ThirdSegmentBars", Order = 6, GroupName = "0. Optimized version")]
        public int ThirdSegmentBars { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(1, int.MaxValue)]
        [System.ComponentModel.DataAnnotations.Display(Name = "FourthSegmentBars", Order = 7, GroupName = "0. Optimized version")]
        public int FourthSegmentBars { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(1, int.MaxValue)]
        [System.ComponentModel.DataAnnotations.Display(Name = "FifthSegmentBars", Order = 8, GroupName = "0. Optimized version")]
        public int FifthSegmentBars { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(double.Epsilon, double.MaxValue)]
        [System.ComponentModel.DataAnnotations.Display(Name = "ZeroRangeFallback", Order = 9, GroupName = "0. Optimized version")]
        public double ZeroRangeFallback { get; set; }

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
                Name        = "Strategy91Optimized";
                Description = "OPTIMIZED version of the author's open-source ATS class Strategy91 (Strategy 91; not the author's settings). Single-file strategy with FD, ADX, variable SL, plus day-of-week and hour-of-day filters.";

                Calculate   = Calculate.OnBarClose;
                EntriesPerDirection          = 1;
                EntryHandling                = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = false;
                
                // We suspect we may need ~64 bars for FD + ADX
                BarsRequiredToTrade = 64;

                AtrPeriod = 14;
                SmaPeriod = 20;
                FdExitMargin = 0.1;
                FirstSegmentBars = 2;
                SecondSegmentBars = 4;
                ThirdSegmentBars = 8;
                FourthSegmentBars = 16;
                FifthSegmentBars = 32;
                ZeroRangeFallback = 0.00001;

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
                // ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 69-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                FdLookback = 66; FdCriticalLower = 48; FdCriticalUpper = 100; AtrMult = 18.7; AdxThreshold = 21; TradeOnSaturday = false;
                StartHour = 17; EndHour = 22;
            }
            else if (State == State.Configure)
            {
                // Use a variable stop loss in ticks
                SetStopLoss(CalculationMode.Ticks, StopLossTicks);
            }
            else if (State == State.DataLoaded)
            {
                // Standard indicators
                atrIndicator = ATR(AtrPeriod);
                sma20        = SMA(SmaPeriod);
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
            int needed = Math.Max(FdLookback, Math.Max(SmaPeriod, AdxPeriod));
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
                    if (fdValue > (FdCriticalLower + FdExitMargin) && fdValue < (FdCriticalUpper - FdExitMargin))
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
                    if (fdValue > (FdCriticalLower + FdExitMargin) && fdValue < (FdCriticalUpper - FdExitMargin))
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
            int[] segmentSizes = new int[] { FirstSegmentBars, SecondSegmentBars, ThirdSegmentBars, FourthSegmentBars, FifthSegmentBars };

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

                double avgRange = (numSegments > 0) ? totalRange / numSegments : ZeroRangeFallback;
                if (avgRange <= 0) avgRange = ZeroRangeFallback;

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
