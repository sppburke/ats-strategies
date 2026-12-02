// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 7-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 7-minute bars, and set RangeEmaGapPoints = 1, RangeVwapGapPoints = 2, ReversalProximityPoints = 1, RiskPerTradeTicks = 6, MaxDailyLoss = 1000.
// On the micros the settings in account currency are one tenth: MNQ MaxDailyLoss = 500, ExecutionPnlMultiplier = 0.2; MES MaxDailyLoss = 100, ExecutionPnlMultiplier = 0.2 (set them: nothing is converted by itself; a whole-number setting is rounded, as in the runs on the micros).
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class GROK3 (Strategy 101; not the author's settings).
// Test-machine reference: boxsrc/Strategies/ATS/AI_Created_Strategies_Grok_Manus_OpenAI3/GROK3.cs
// Archived download: downloads/gdrive/ai-created-strategies-grok-manus-openai3-4__1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/src/Strategies/GROK3.cs
// FastEmaPeriod replaces 20 (primary fast EMA length).
// SlowEmaPeriod replaces 50 (primary slow EMA length).
// RsiSmoothing replaces 3 (15-minute RSI smoothing argument).
// DailyResetHour replaces 17 (hour in both reset tests).
// DailyResetMinute replaces 0 (minute in both reset tests).
// SundayResetSecond replaces 0 (second in the exact Sunday reset timestamp).
// TrendRsiMidpoint replaces 50 (breakout RSI midpoint).
// OverboughtRsi replaces 70 (bullish trend ceiling and overbought reversal threshold).
// OversoldRsi replaces 30 (bearish trend floor and oversold reversal threshold).
// RangeEmaGapPoints replaces 5 (maximum EMA separation in the range filter).
// RangeVwapGapPoints replaces 10 (maximum close-to-VWAP distance in the range filter).
// RangeRsiFloor replaces 40 (inclusive lower RSI bound in the range filter).
// RangeRsiCeiling replaces 60 (inclusive upper RSI bound in the range filter).
// ReversalProximityPoints replaces 5 (EMA and VWAP proximity in the two reversal tests).
// TrailAtrMultiplier replaces 0.5 (ATR multiple in the breakout trail).
// ExecutionPnlMultiplier replaces 2 (point-value factor in the fill-based daily loss calculation).
// TrendEmaBarsAgo replaces 1 (primary EMA lookback in trend and range tests).
// SignalRsiBarsAgo replaces 1 (15-minute RSI lookback in trend, range and reversal tests).
// Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.
// The deviation bands of the indicator VWAPx are switched off in this copy (NumDeviations = 0): it would paint seven regions on every bar. The VWAP value is the same; no order changes.

using System;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class GROK3Optimized : Strategy
    {
        // Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.
        private new void Print(object value) { }

        private EMA ema20;
        private EMA ema50;
        private RSI rsi;
        private VWAPx vwap;
        private ATR atr;
        private double openingRangeHigh;
        private double openingRangeLow;
        private bool isOpeningRangeSet;
        private double dailyLoss;
        private int dailyTradeCount;

        // Properties
        private int rsiPeriod = 14;
        private int atrPeriod = 14;
        private int contracts = 4;
        private int riskPerTradeTicks = 48;
        private double rewardToRisk = 2;
        private int tradingStartHour = 9;
        private int tradingStartMinute = 30;
        private int tradingEndHour = 15;
        private int openingRangeMinutes = 30;
        private double maxDailyLoss = 500;
        private int maxDailyTrades = 3;
        private int volumeThreshold = 1500;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = "OPTIMIZED version of the author's open-source ATS class GROK3 (Strategy 101; not the author's settings). Automated MNQ Intraday Breakout and Reversal for Topstep";
                Name = "GROK3Optimized";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 300; // Close 5 min before 15:10 CT
                IsFillLimitOnTouch = false;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                Slippage = 1; // 1 tick for MNQ
                StartBehavior = StartBehavior.WaitUntilFlat;
                TimeInForce = TimeInForce.Gtc;
                TraceOrders = false;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                BarsRequiredToTrade = 20;

                FastEmaPeriod = 20;
                SlowEmaPeriod = 50;
                RsiSmoothing = 3;
                DailyResetHour = 17;
                DailyResetMinute = 0;
                SundayResetSecond = 0;
                TrendRsiMidpoint = 50;
                OverboughtRsi = 70;
                OversoldRsi = 30;
                RangeEmaGapPoints = 5;
                RangeVwapGapPoints = 10;
                RangeRsiFloor = 40;
                RangeRsiCeiling = 60;
                ReversalProximityPoints = 5;
                TrailAtrMultiplier = 0.5;
                ExecutionPnlMultiplier = 2;
                TrendEmaBarsAgo = 1;
                SignalRsiBarsAgo = 1;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 7-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                RSIPeriod = 14; ATRPeriod = 14; Contracts = 1; RiskPerTradeTicks = 30; RewardToRisk = 10; TradingStartHour = 9;
                TradingStartMinute = 38; TradingEndHour = 12; OpeningRangeMinutes = 90; MaxDailyLoss = 5000; MaxDailyTrades = 3000;
                VolumeThreshold = 1500;
            }
            else if (State == State.Configure)
            {
                AddDataSeries(BarsPeriodType.Minute, 15); // 15-min for trend
                AddDataSeries(BarsPeriodType.Day, 1); // Daily bars for VWAP
            }
            else if (State == State.DataLoaded)
            {
                ema20 = EMA(BarsArray[0], FastEmaPeriod); // 5-min bars
                ema50 = EMA(BarsArray[0], SlowEmaPeriod);
                rsi = RSI(BarsArray[1], rsiPeriod, RsiSmoothing); // 15-min bars
                vwap = VWAPx();
                vwap.NumDeviations = 0; // Default VWAP with session reset
                atr = ATR(BarsArray[1], atrPeriod);
                ClearOutputWindow();
            }
            else if (State == State.Historical)
            {
                dailyLoss = 0;
                dailyTradeCount = 0;
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0) return; // Process 5-min bars
            if (CurrentBar < BarsRequiredToTrade) return;

            DateTime currentTime = Time[0];
            bool isTradingWindow = currentTime.Hour >= tradingStartHour && currentTime.Hour < tradingEndHour &&
                                  (currentTime.Hour > tradingStartHour || currentTime.Minute >= tradingStartMinute);

            // Reset daily metrics at session start (17:00 CT Sunday or daily)
            if (ToTime(currentTime) == ToTime(DailyResetHour, DailyResetMinute, SundayResetSecond) && currentTime.DayOfWeek == DayOfWeek.Sunday ||
                (IsFirstTickOfBar && currentTime.Hour == DailyResetHour && currentTime.Minute == DailyResetMinute))
            {
                dailyLoss = 0;
                dailyTradeCount = 0;
                isOpeningRangeSet = false;
                openingRangeHigh = 0;
                openingRangeLow = double.MaxValue;
            }

            // Set opening range (09:30-10:00 ET)
            if (currentTime.Hour == tradingStartHour && currentTime.Minute >= tradingStartMinute &&
                currentTime.Minute < tradingStartMinute + openingRangeMinutes)
            {
                openingRangeHigh = Math.Max(openingRangeHigh, High[0]);
                openingRangeLow = Math.Min(openingRangeLow, Low[0]);
                isOpeningRangeSet = true;
            }

            // Exit if outside trading window or max trades reached
            if (!isTradingWindow || dailyTradeCount >= MaxDailyTrades) return;

            // Trend (15-min bars)
            bool isBullish = ema20[TrendEmaBarsAgo] > ema50[TrendEmaBarsAgo] && Close[0] > vwap[0] && rsi[SignalRsiBarsAgo] > TrendRsiMidpoint && rsi[SignalRsiBarsAgo] < OverboughtRsi;
            bool isBearish = ema20[TrendEmaBarsAgo] < ema50[TrendEmaBarsAgo] && Close[0] < vwap[0] && rsi[SignalRsiBarsAgo] < TrendRsiMidpoint && rsi[SignalRsiBarsAgo] > OversoldRsi;
            bool isRange = Math.Abs(ema20[TrendEmaBarsAgo] - ema50[TrendEmaBarsAgo]) < RangeEmaGapPoints && Math.Abs(Close[0] - vwap[0]) < RangeVwapGapPoints && rsi[SignalRsiBarsAgo] >= RangeRsiFloor && rsi[SignalRsiBarsAgo] <= RangeRsiCeiling;

            // Breakout
            if (isOpeningRangeSet && Position.MarketPosition == MarketPosition.Flat)
            {
                if (isBullish && Close[0] > openingRangeHigh && Volume[0] > volumeThreshold)
                {
                    EnterLong(contracts, "BreakoutLong");
                    dailyTradeCount++;
                    SetStopLoss("BreakoutLong", CalculationMode.Ticks, riskPerTradeTicks, false);
                    SetProfitTarget("BreakoutLong", CalculationMode.Ticks, riskPerTradeTicks * rewardToRisk);
                }
                else if (isBearish && Close[0] < openingRangeLow && Volume[0] > volumeThreshold)
                {
                    EnterShort(contracts, "BreakoutShort");
                    dailyTradeCount++;
                    SetStopLoss("BreakoutShort", CalculationMode.Ticks, riskPerTradeTicks, false);
                    SetProfitTarget("BreakoutShort", CalculationMode.Ticks, riskPerTradeTicks * rewardToRisk);
                }
            }

            // Reversal
            if (isRange && Position.MarketPosition == MarketPosition.Flat)
            {
                bool isOversold = rsi[SignalRsiBarsAgo] < OversoldRsi && rsi[0] > rsi[SignalRsiBarsAgo];
                bool isOverbought = rsi[SignalRsiBarsAgo] > OverboughtRsi && rsi[0] < rsi[SignalRsiBarsAgo];
                bool atSupport = Math.Abs(Close[0] - vwap[0]) < ReversalProximityPoints || Math.Abs(Close[0] - ema20[0]) < ReversalProximityPoints;
                bool atResistance = Math.Abs(Close[0] - vwap[0]) < ReversalProximityPoints || Math.Abs(Close[0] - ema20[0]) < ReversalProximityPoints;

                if (isOversold && atSupport && Close[0] > Open[0])
                {
                    EnterLong(contracts, "ReversalLong");
                    dailyTradeCount++;
                    SetStopLoss("ReversalLong", CalculationMode.Ticks, riskPerTradeTicks, false);
                    SetProfitTarget("ReversalLong", CalculationMode.Ticks, riskPerTradeTicks * rewardToRisk);
                }
                else if (isOverbought && atResistance && Close[0] < Open[0])
                {
                    EnterShort(contracts, "ReversalShort");
                    dailyTradeCount++;
                    SetStopLoss("ReversalShort", CalculationMode.Ticks, riskPerTradeTicks, false);
                    SetProfitTarget("ReversalShort", CalculationMode.Ticks, riskPerTradeTicks * rewardToRisk);
                }
            }

            // Trailing stop
            if (Position.MarketPosition != MarketPosition.Flat && atr[0] > 0)
            {
                double trailStop = atr[0] * TrailAtrMultiplier / TickSize;
                if (Position.MarketPosition == MarketPosition.Long)
                    SetTrailStop("BreakoutLong", CalculationMode.Ticks, trailStop, false);
                else if (Position.MarketPosition == MarketPosition.Short)
                    SetTrailStop("BreakoutShort", CalculationMode.Ticks, trailStop, false);
            }
        }

        protected override void OnExecutionUpdate(Execution execution, string executionId, double price, int quantity, MarketPosition marketPosition, string orderId, DateTime time)
        {
            if (execution.Order.OrderState == OrderState.Filled)
            {
                double tradePnl = (marketPosition == MarketPosition.Long ?
                    (price - execution.Order.AverageFillPrice) : (execution.Order.AverageFillPrice - price)) * quantity * ExecutionPnlMultiplier;
                dailyLoss -= tradePnl; // Negative for losses
                if (dailyLoss >= MaxDailyLoss)
                {
                    Print($"{time}: Daily loss limit (${MaxDailyLoss}) reached. Stopping trading.");
                    ExitLong("DailyLossExitLong", "BreakoutLong");
                    ExitShort("DailyLossExitShort", "BreakoutShort");
                    ExitLong("DailyLossExitLong", "ReversalLong");
                    ExitShort("DailyLossExitShort", "ReversalShort");
                    dailyTradeCount = MaxDailyTrades;
                }
            }
        }

        #region Properties
        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(1, int.MaxValue)]
        [System.ComponentModel.DataAnnotations.Display(Name = "FastEmaPeriod", Order = 1, GroupName = "0. Optimized version")]
        public int FastEmaPeriod { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(1, int.MaxValue)]
        [System.ComponentModel.DataAnnotations.Display(Name = "SlowEmaPeriod", Order = 2, GroupName = "0. Optimized version")]
        public int SlowEmaPeriod { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(1, int.MaxValue)]
        [System.ComponentModel.DataAnnotations.Display(Name = "RsiSmoothing", Order = 3, GroupName = "0. Optimized version")]
        public int RsiSmoothing { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(0, 23)]
        [System.ComponentModel.DataAnnotations.Display(Name = "DailyResetHour", Order = 4, GroupName = "0. Optimized version")]
        public int DailyResetHour { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(0, 59)]
        [System.ComponentModel.DataAnnotations.Display(Name = "DailyResetMinute", Order = 5, GroupName = "0. Optimized version")]
        public int DailyResetMinute { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(0, 59)]
        [System.ComponentModel.DataAnnotations.Display(Name = "SundayResetSecond", Order = 6, GroupName = "0. Optimized version")]
        public int SundayResetSecond { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(0, 100)]
        [System.ComponentModel.DataAnnotations.Display(Name = "TrendRsiMidpoint", Order = 7, GroupName = "0. Optimized version")]
        public int TrendRsiMidpoint { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(0, 100)]
        [System.ComponentModel.DataAnnotations.Display(Name = "OverboughtRsi", Order = 8, GroupName = "0. Optimized version")]
        public int OverboughtRsi { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(0, 100)]
        [System.ComponentModel.DataAnnotations.Display(Name = "OversoldRsi", Order = 9, GroupName = "0. Optimized version")]
        public int OversoldRsi { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(0, int.MaxValue)]
        [System.ComponentModel.DataAnnotations.Display(Name = "RangeEmaGapPoints", Order = 10, GroupName = "0. Optimized version")]
        public int RangeEmaGapPoints { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(0, int.MaxValue)]
        [System.ComponentModel.DataAnnotations.Display(Name = "RangeVwapGapPoints", Order = 11, GroupName = "0. Optimized version")]
        public int RangeVwapGapPoints { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(0, 100)]
        [System.ComponentModel.DataAnnotations.Display(Name = "RangeRsiFloor", Order = 12, GroupName = "0. Optimized version")]
        public int RangeRsiFloor { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(0, 100)]
        [System.ComponentModel.DataAnnotations.Display(Name = "RangeRsiCeiling", Order = 13, GroupName = "0. Optimized version")]
        public int RangeRsiCeiling { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(0, int.MaxValue)]
        [System.ComponentModel.DataAnnotations.Display(Name = "ReversalProximityPoints", Order = 14, GroupName = "0. Optimized version")]
        public int ReversalProximityPoints { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(0.01, double.MaxValue)]
        [System.ComponentModel.DataAnnotations.Display(Name = "TrailAtrMultiplier", Order = 15, GroupName = "0. Optimized version")]
        public double TrailAtrMultiplier { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(0.01, double.MaxValue)]
        [System.ComponentModel.DataAnnotations.Display(Name = "ExecutionPnlMultiplier", Order = 16, GroupName = "0. Optimized version")]
        public double ExecutionPnlMultiplier { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(1, 20)]
        [System.ComponentModel.DataAnnotations.Display(Name = "TrendEmaBarsAgo", Order = 17, GroupName = "0. Optimized version")]
        public int TrendEmaBarsAgo { get; set; }

        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(1, 2)]
        [System.ComponentModel.DataAnnotations.Display(Name = "SignalRsiBarsAgo", Order = 18, GroupName = "0. Optimized version")]
        public int SignalRsiBarsAgo { get; set; }

        [NinjaScriptProperty]
        public int RSIPeriod
        {
            get { return rsiPeriod; }
            set { rsiPeriod = Math.Max(1, value); }
        }

        [NinjaScriptProperty]
        public int ATRPeriod
        {
            get { return atrPeriod; }
            set { atrPeriod = Math.Max(1, value); }
        }

        [NinjaScriptProperty]
        public int Contracts
        {
            get { return contracts; }
            set { contracts = Math.Max(1, value); }
        }

        [NinjaScriptProperty]
        public int RiskPerTradeTicks
        {
            get { return riskPerTradeTicks; }
            set { riskPerTradeTicks = Math.Max(1, value); }
        }

        [NinjaScriptProperty]
        public double RewardToRisk
        {
            get { return rewardToRisk; }
            set { rewardToRisk = Math.Max(1, value); }
        }

        [NinjaScriptProperty]
        public int TradingStartHour
        {
            get { return tradingStartHour; }
            set { tradingStartHour = Math.Max(0, Math.Min(23, value)); }
        }

        [NinjaScriptProperty]
        public int TradingStartMinute
        {
            get { return tradingStartMinute; }
            set { tradingStartMinute = Math.Max(0, Math.Min(59, value)); }
        }

        [NinjaScriptProperty]
        public int TradingEndHour
        {
            get { return tradingEndHour; }
            set { tradingEndHour = Math.Max(0, Math.Min(23, value)); }
        }

        [NinjaScriptProperty]
        public int OpeningRangeMinutes
        {
            get { return openingRangeMinutes; }
            set { openingRangeMinutes = Math.Max(1, value); }
        }

        [NinjaScriptProperty]
        public double MaxDailyLoss
        {
            get { return maxDailyLoss; }
            set { maxDailyLoss = Math.Max(0, value); }
        }

        [NinjaScriptProperty]
        public int MaxDailyTrades
        {
            get { return maxDailyTrades; }
            set { maxDailyTrades = Math.Max(0, value); }
        }

        [NinjaScriptProperty]
        public int VolumeThreshold
        {
            get { return volumeThreshold; }
            set { volumeThreshold = Math.Max(0, value); }
        }
        #endregion
    }
}