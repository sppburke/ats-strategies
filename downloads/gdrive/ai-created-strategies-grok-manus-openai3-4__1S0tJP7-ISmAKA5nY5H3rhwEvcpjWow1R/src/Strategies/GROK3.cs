using System;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies
{
    public class GROK3 : Strategy
    {
        private EMA ema20;
        private EMA ema50;
        private RSI rsi;
        private VWAP vwap;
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
                Description = "Automated MNQ Intraday Breakout and Reversal for Topstep";
                Name = "GROK3";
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
                TraceOrders = true;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                BarsRequiredToTrade = 20;
            }
            else if (State == State.Configure)
            {
                AddDataSeries(BarsPeriodType.Minute, 15); // 15-min for trend
                AddDataSeries(BarsPeriodType.Day, 1); // Daily bars for VWAP
            }
            else if (State == State.DataLoaded)
            {
                ema20 = EMA(BarsArray[0], 20); // 5-min bars
                ema50 = EMA(BarsArray[0], 50);
                rsi = RSI(BarsArray[1], rsiPeriod, 3); // 15-min bars
                vwap = VWAP(); // Default VWAP with session reset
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
            if (ToTime(currentTime) == ToTime(17, 0, 0) && currentTime.DayOfWeek == DayOfWeek.Sunday ||
                (IsFirstTickOfBar && currentTime.Hour == 17 && currentTime.Minute == 0))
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
            bool isBullish = ema20[1] > ema50[1] && Close[0] > vwap[0] && rsi[1] > 50 && rsi[1] < 70;
            bool isBearish = ema20[1] < ema50[1] && Close[0] < vwap[0] && rsi[1] < 50 && rsi[1] > 30;
            bool isRange = Math.Abs(ema20[1] - ema50[1]) < 5 && Math.Abs(Close[0] - vwap[0]) < 10 && rsi[1] >= 40 && rsi[1] <= 60;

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
                bool isOversold = rsi[1] < 30 && rsi[0] > rsi[1];
                bool isOverbought = rsi[1] > 70 && rsi[0] < rsi[1];
                bool atSupport = Math.Abs(Close[0] - vwap[0]) < 5 || Math.Abs(Close[0] - ema20[0]) < 5;
                bool atResistance = Math.Abs(Close[0] - vwap[0]) < 5 || Math.Abs(Close[0] - ema20[0]) < 5;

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
                double trailStop = atr[0] * 0.5 / TickSize;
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
                    (price - execution.Order.AverageFillPrice) : (execution.Order.AverageFillPrice - price)) * quantity * 2;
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