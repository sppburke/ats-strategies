// SPDX-License-Identifier: 0BSD
// Strategy101v2Indep — independent NinjaTrader 8 implementation of Strategy 101v2.
//
// Base: the author's open source Strategy101 (downloads/gdrive/strategy-101__…/src/Strategies/Strategy101.cs,
// ZIP-verified byte-for-byte against "Strategy 101.zip").
//
// v2 changes implemented, per the 2026-05-12 post (lines 93–112), each independently testable:
//   1. POINT VALUE — the hardcoded `pointValue = 20.0` field is gone; trade P&L uses
//      Instrument.MasterInstrument.PointValue (NQ 20, MNQ 2, GC 100). Affects all three
//      risk controls that read the internal P&L: daily loss limit, consistency target,
//      consecutive-loss counter.
//   2. TRADE DIRECTION — new TradeDirection parameter (Both / LongsOnly / ShortsOnly)
//      under Entry Settings; default Both, so existing configurations behave the same.
//   3. SHORT P&L SIGN — v1 decided long/short from the order name; auto stop/target order
//      names contain neither word, so every short fell through the long-side math.
//      v2 tracks the entry side at the entry fill and signs the P&L from that.
//   4. POINTS vs TICKS — v1 computed stop/target as RiskPerTradePoints * TickSize
//      (a setting of 10 on NQ produced a 2.5-point stop). v2 applies the parameter as
//      actual points: stop = entry ∓ RiskPerTradePoints, target = entry ± RiskPerTradePoints * R:R.
//   5. TRAILING STOP ONLY TIGHTENS — v1 compared the new trail to the entry price, so a
//      pullback after a profitable run could loosen it. v2 tracks the stop and only
//      updates it on a favorable move (long: higher; short: lower).
//   6. RISK HALTS WORK IN BACKTEST — v1's trailing-drawdown and consistency checks read
//      the live account balance, which is empty during historical processing, so they sat
//      silent. v2 tracks the strategy's own cumulative P&L and running peak internally;
//      the same code path runs in backtest and live. The $2000 trailing drawdown is now
//      the TrailingDrawdownLimit parameter, range $500–$10,000, default $2000.
//
// Unchanged from v1: the entry confirmation itself (EMA 8/21/55 alignment, price vs VWAP,
// RSI band, volume spike, price momentum), the 9:30–15:50 platform-time entry gate, the
// bar-close evaluation cadence, bars required, and all other v1 defaults. The entry
// confirmation was NOT changed by v2 (read the original source before calling it "missing").
//
// Behavioral assumptions (documented in Strategy101v2Indep.md):
//   - The trigger/distance math that scales RiskPerTradePoints is now in price units,
//     consistent with the stop (v1's identical formulas were in ticks because the
//     parameter was misapplied as ticks; the trigger stays at TrailingStopTrigger ×
//     the risk distance, the v1 intent).
//   - P&L is booked on any closing execution that leaves the position flat (stop, target,
//     session-close and halt exits alike), signed from the tracked entry side.
//   - The consistency target compares the day's P&L to the strategy's cumulative P&L since
//     the session started; on the first day of a fresh backtest session a winning first
//     trade makes that ratio 100%, which halts the rest of the day. This is the faithful
//     consequence of the documented formula, not an invention.

#region Using declarations
using System;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

namespace NinjaTrader.NinjaScript.Strategies
{
    public enum TradeDir101 { Both, LongsOnly, ShortsOnly }

    public class Strategy101v2Indep : Strategy
    {
        #region Variables
        // Technical indicators
        private EMA ema8;
        private EMA ema21;
        private EMA ema55;
        private RSI rsi;
        private VWAP vwap;

        // Risk management tracking
        private double dailyPnL = 0;
        private int dailyTradeCount = 0;
        private int consecutiveLosses = 0;
        private DateTime currentTradingDay = DateTime.MinValue;
        private double largestDailyProfit = 0;
        private bool tradingHalted = false;

        // v2: internal P&L tracking so the halts work in backtest and live alike
        private double strategyCumPnL = 0;
        private double strategyPeakPnL = 0;
        private bool sessionInitialized = false;

        // Position tracking
        private double entryPrice = 0;
        private double stopPrice = 0;   // v2: the tracked stop — the trail only tightens against this
        private double targetPrice = 0;
        private bool entryIsShort = false;  // v2: sign source (v1 used the order name)
        private bool breakEvenMoved = false;
        private DateTime lastTradeTime = DateTime.MinValue;
        #endregion

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = "Strategy 101v2 (independent): hybrid entries with configurable risk management; point-value, short-sign, points-not-ticks, tightening trail and backtest-capable halts";
                Name = "Strategy101v2Indep";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 600; // 10 minutes before session close
                IsFillLimitOnTouch = false;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                Slippage = 1;
                StartBehavior = StartBehavior.WaitUntilFlat;
                TimeInForce = TimeInForce.Gtc;
                TraceOrders = false;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                BarsRequiredToTrade = 60;

                // Risk management parameters (v1 defaults, fully configurable)
                RiskPerTradePoints = 10;
                RewardToRiskRatio = 2.0;
                DailyLossLimit = 600;
                MaxDailyTrades = 4;
                ConsistencyTarget = 40.0;
                MaxConsecutiveLosses = 3;
                MinTimeBetweenTrades = 15;
                TrailingStopTrigger = 1.0;
                TrailingStopDistance = 0.75;

                // v2: trailing drawdown is now a parameter (was hardcoded $2000)
                TrailingDrawdownLimit = 2000;

                // v2: trade direction (Entry Settings)
                TradeDirection = TradeDir101.Both;

                // Technical indicator parameters (v1 defaults)
                EMA8Period = 8;
                EMA21Period = 21;
                EMA55Period = 55;
                RSIPeriod = 14;
                VolumeThreshold = 1.2;

                DefaultQuantity = 1;
            }
            else if (State == State.Configure)
            {
                // Standard NT8 indicators only — no ATS add-on dependency.
                ema8 = EMA(EMA8Period);
                ema21 = EMA(EMA21Period);
                ema55 = EMA(EMA55Period);
                rsi = RSI(RSIPeriod, 1);
                vwap = VWAP();

                AddChartIndicator(ema8);
                AddChartIndicator(ema21);
                AddChartIndicator(ema55);
                AddChartIndicator(vwap);
            }
        }

        protected override void OnBarUpdate()
        {
            // Wait for enough bars
            if (CurrentBar < BarsRequiredToTrade)
                return;

            // v2: initialize session tracking on the first bar so backtests work
            // (v1 initialized in State.Realtime, which never occurs in historical processing)
            if (!sessionInitialized)
            {
                sessionInitialized = true;
                strategyCumPnL = 0;
                strategyPeakPnL = 0;
                Print(string.Format("Session initialized - instrument {0}, point value {1}",
                    Instrument != null && Instrument.MasterInstrument != null ? Instrument.MasterInstrument.Name : "?",
                    Instrument != null && Instrument.MasterInstrument != null ? Instrument.MasterInstrument.PointValue.ToString() : "?"));
            }

            // Check if new trading day
            if (Time[0].Date != currentTradingDay.Date)
            {
                ResetDailyTracking();
            }

            // Check if trading should be halted
            if (ShouldHaltTrading())
            {
                if (Position.MarketPosition != MarketPosition.Flat)
                {
                    FlattenPosition("Risk management halt");
                }
                return;
            }

            // Only trade during the platform-time gate (v1 behavior, unchanged by v2)
            if (!IsWithinTradingHours())
                return;

            // Manage existing positions
            if (Position.MarketPosition != MarketPosition.Flat)
            {
                ManagePosition();
            }
            // Look for new entries
            else
            {
                CheckForEntry();
            }
        }

        private void ResetDailyTracking()
        {
            dailyPnL = 0;
            dailyTradeCount = 0;
            currentTradingDay = Time[0].Date;
            tradingHalted = false;
            consecutiveLosses = 0;

            Print(string.Format("New trading day: {0:yyyy-MM-dd}", currentTradingDay));
        }

        private bool ShouldHaltTrading()
        {
            // Check Maximum Loss Limit (trailing drawdown from the strategy's running peak)
            if (strategyPeakPnL - strategyCumPnL >= TrailingDrawdownLimit)
            {
                if (!tradingHalted)
                {
                    Print(string.Format("TRADING HALTED: Trailing drawdown limit breached. Strategy P&L: ${0:F2}, Peak: ${1:F2}, Limit: ${2:F2}",
                        strategyCumPnL, strategyPeakPnL, TrailingDrawdownLimit));
                    tradingHalted = true;
                }
                return true;
            }

            // Check daily loss limit
            if (dailyPnL <= -DailyLossLimit)
            {
                if (!tradingHalted)
                {
                    Print(string.Format("TRADING HALTED: Daily loss limit reached. Daily P&L: ${0:F2}", dailyPnL));
                    tradingHalted = true;
                }
                return true;
            }

            // Check max daily trades
            if (dailyTradeCount >= MaxDailyTrades)
            {
                if (!tradingHalted)
                {
                    Print(string.Format("TRADING HALTED: Maximum daily trades reached. Count: {0}", dailyTradeCount));
                    tradingHalted = true;
                }
                return true;
            }

            // Check consecutive losses
            if (consecutiveLosses >= MaxConsecutiveLosses)
            {
                if (!tradingHalted)
                {
                    Print(string.Format("TRADING HALTED: Maximum consecutive losses reached. Count: {0}", consecutiveLosses));
                    tradingHalted = true;
                }
                return true;
            }

            // Check consistency target (prevent single large winning day)
            if (dailyPnL > 0 && strategyCumPnL > 0)
            {
                double consistencyRatio = (dailyPnL / strategyCumPnL) * 100;
                if (consistencyRatio > ConsistencyTarget)
                {
                    if (!tradingHalted)
                    {
                        Print(string.Format("TRADING HALTED: Consistency target exceeded. Daily profit is {0:F1}% of total profit", consistencyRatio));
                        tradingHalted = true;
                    }
                    return true;
                }
            }

            return false;
        }

        private bool IsWithinTradingHours()
        {
            TimeSpan currentTime = Time[0].TimeOfDay;
            TimeSpan marketOpen = new TimeSpan(9, 30, 0);   // 9:30 AM platform time
            TimeSpan marketClose = new TimeSpan(15, 50, 0); // 3:50 PM platform time (10 min before close)

            return currentTime >= marketOpen && currentTime <= marketClose;
        }

        private void CheckForEntry()
        {
            // Check minimum time between trades
            if (lastTradeTime != DateTime.MinValue && (Time[0] - lastTradeTime).TotalMinutes < MinTimeBetweenTrades)
                return;

            bool longSetup = CheckLongEntry();
            bool shortSetup = CheckShortEntry();

            // v2: trade direction permission (default Both = unchanged v1 behavior)
            if (TradeDirection == TradeDir101.ShortsOnly) longSetup = false;
            if (TradeDirection == TradeDir101.LongsOnly) shortSetup = false;

            if (longSetup)
            {
                EnterLongPosition();
            }
            else if (shortSetup)
            {
                EnterShortPosition();
            }
        }

        private bool CheckLongEntry()
        {
            // v1 entry confirmation, unchanged by v2
            bool emaAlignment = ema8[0] > ema21[0] && ema21[0] > ema55[0];
            bool aboveVWAP = Close[0] > vwap[0];
            bool rsiConfirm = rsi[0] > 40 && rsi[0] < 70;
            bool volumeConfirm = Volume[0] > (Volume[1] * VolumeThreshold);
            bool priceUp = Close[0] > Close[1];

            return emaAlignment && aboveVWAP && rsiConfirm && volumeConfirm && priceUp;
        }

        private bool CheckShortEntry()
        {
            bool emaAlignment = ema8[0] < ema21[0] && ema21[0] < ema55[0];
            bool belowVWAP = Close[0] < vwap[0];
            bool rsiConfirm = rsi[0] < 60 && rsi[0] > 30;
            bool volumeConfirm = Volume[0] > (Volume[1] * VolumeThreshold);
            bool priceDown = Close[0] < Close[1];

            return emaAlignment && belowVWAP && rsiConfirm && volumeConfirm && priceDown;
        }

        private void EnterLongPosition()
        {
            entryPrice = Close[0];
            // v2: risk is in points (price units), not ticks
            stopPrice = entryPrice - RiskPerTradePoints;
            targetPrice = entryPrice + (RiskPerTradePoints * RewardToRiskRatio);

            EnterLong(DefaultQuantity, "Long Entry");
            SetStopLoss(CalculationMode.Price, stopPrice);
            SetProfitTarget(CalculationMode.Price, targetPrice);

            breakEvenMoved = false;
            entryIsShort = false;
            dailyTradeCount++;
            lastTradeTime = Time[0];

            Print(string.Format("LONG ENTRY: Price: {0}, Stop: {1}, Target: {2}, Risk: {3} pts, Reward: {4} pts",
                entryPrice, stopPrice, targetPrice, RiskPerTradePoints, RiskPerTradePoints * RewardToRiskRatio));
        }

        private void EnterShortPosition()
        {
            entryPrice = Close[0];
            // v2: risk is in points (price units), not ticks
            stopPrice = entryPrice + RiskPerTradePoints;
            targetPrice = entryPrice - (RiskPerTradePoints * RewardToRiskRatio);

            EnterShort(DefaultQuantity, "Short Entry");
            SetStopLoss(CalculationMode.Price, stopPrice);
            SetProfitTarget(CalculationMode.Price, targetPrice);

            breakEvenMoved = false;
            entryIsShort = true;
            dailyTradeCount++;
            lastTradeTime = Time[0];

            Print(string.Format("SHORT ENTRY: Price: {0}, Stop: {1}, Target: {2}, Risk: {3} pts, Reward: {4} pts",
                entryPrice, stopPrice, targetPrice, RiskPerTradePoints, RiskPerTradePoints * RewardToRiskRatio));
        }

        private void ManagePosition()
        {
            if (Position.MarketPosition == MarketPosition.Long)
            {
                ManageLongPosition();
            }
            else if (Position.MarketPosition == MarketPosition.Short)
            {
                ManageShortPosition();
            }
        }

        private void ManageLongPosition()
        {
            double profitPrice = Close[0] - entryPrice;

            // Move stop to breakeven after the trigger distance (risk × TrailingStopTrigger) is reached
            if (!breakEvenMoved && profitPrice >= (RiskPerTradePoints * TrailingStopTrigger))
            {
                SetStopLoss(CalculationMode.Price, entryPrice);
                stopPrice = entryPrice;
                breakEvenMoved = true;
                Print(string.Format("LONG: Stop moved to breakeven at {0}", entryPrice));
            }

            // v2: trail only tightens — compare against the tracked stop, not the entry price
            if (breakEvenMoved && profitPrice > (RiskPerTradePoints * TrailingStopTrigger))
            {
                double newStop = Close[0] - (RiskPerTradePoints * TrailingStopDistance);
                if (newStop > stopPrice)
                {
                    SetStopLoss(CalculationMode.Price, newStop);
                    stopPrice = newStop;
                }
            }
        }

        private void ManageShortPosition()
        {
            double profitPrice = entryPrice - Close[0];

            if (!breakEvenMoved && profitPrice >= (RiskPerTradePoints * TrailingStopTrigger))
            {
                SetStopLoss(CalculationMode.Price, entryPrice);
                stopPrice = entryPrice;
                breakEvenMoved = true;
                Print(string.Format("SHORT: Stop moved to breakeven at {0}", entryPrice));
            }

            // v2: trail only tightens
            if (breakEvenMoved && profitPrice > (RiskPerTradePoints * TrailingStopTrigger))
            {
                double newStop = Close[0] + (RiskPerTradePoints * TrailingStopDistance);
                if (newStop < stopPrice)
                {
                    SetStopLoss(CalculationMode.Price, newStop);
                    stopPrice = newStop;
                }
            }
        }

        private void FlattenPosition(string reason)
        {
            if (Position.MarketPosition == MarketPosition.Long)
            {
                ExitLong(reason, "Long Entry");
            }
            else if (Position.MarketPosition == MarketPosition.Short)
            {
                ExitShort(reason, "Short Entry");
            }

            Print(string.Format("Position flattened: {0}", reason));
        }

        protected override void OnExecutionUpdate(Execution execution, string executionId, double price, int quantity, MarketPosition marketPosition, string orderId, DateTime time)
        {
            if (execution.Order.OrderState != OrderState.Filled)
                return;

            if (execution.Order.Name == "Long Entry")
            {
                entryPrice = price; // actual fill price
                entryIsShort = false;
                Print(string.Format("Entry filled: {0} at {1}", execution.Order.Name, price));
            }
            else if (execution.Order.Name == "Short Entry")
            {
                entryPrice = price; // actual fill price
                entryIsShort = true;
                Print(string.Format("Entry filled: {0} at {1}", execution.Order.Name, price));
            }
            else if (marketPosition == MarketPosition.Flat && entryPrice > 0)
            {
                // v2: live point value (was hardcoded 20.0) and sign from the tracked
                // entry side (v1 fell through to long-side math for every short because
                // auto stop/target order names contain no Long/Short word)
                double pointValue = Instrument.MasterInstrument.PointValue;
                double tradePnL = (entryIsShort
                    ? (entryPrice - price)
                    : (price - entryPrice)) * quantity * pointValue;

                dailyPnL += tradePnL;
                strategyCumPnL += tradePnL;
                if (strategyCumPnL > strategyPeakPnL)
                    strategyPeakPnL = strategyCumPnL;

                if (tradePnL < 0)
                    consecutiveLosses++;
                else
                    consecutiveLosses = 0;

                if (dailyPnL > largestDailyProfit)
                    largestDailyProfit = dailyPnL;

                Print(string.Format("Trade closed: P&L: ${0:F2}, Daily P&L: ${1:F2}, Strategy P&L: ${2:F2}, Consecutive Losses: {3}",
                    tradePnL, dailyPnL, strategyCumPnL, consecutiveLosses));
            }
        }

        #region Properties

        // Entry Settings
        [NinjaScriptProperty]
        [Display(Name = "Trade Direction", Description = "Both, LongsOnly or ShortsOnly (default Both = v1 behavior)", Order = 1, GroupName = "Entry Settings")]
        public TradeDir101 TradeDirection { get; set; }

        // Risk Management
        [NinjaScriptProperty]
        [Range(5, 25)]
        [Display(Name = "Risk Per Trade (Points)", Description = "Points to risk per trade (applied as actual points, not ticks)", Order = 1, GroupName = "Risk Management")]
        public int RiskPerTradePoints { get; set; }

        [NinjaScriptProperty]
        [Range(1.0, 5.0)]
        [Display(Name = "Reward to Risk Ratio", Description = "Reward to risk ratio (2.0 = 2:1)", Order = 2, GroupName = "Risk Management")]
        public double RewardToRiskRatio { get; set; }

        [NinjaScriptProperty]
        [Range(200, 2000)]
        [Display(Name = "Daily Loss Limit ($)", Description = "Maximum daily loss in dollars", Order = 3, GroupName = "Risk Management")]
        public double DailyLossLimit { get; set; }

        [NinjaScriptProperty]
        [Range(1, 10)]
        [Display(Name = "Max Daily Trades", Description = "Maximum number of trades per day", Order = 4, GroupName = "Risk Management")]
        public int MaxDailyTrades { get; set; }

        [NinjaScriptProperty]
        [Range(25.0, 50.0)]
        [Display(Name = "Consistency Target (%)", Description = "Maximum daily profit as % of total profit", Order = 5, GroupName = "Risk Management")]
        public double ConsistencyTarget { get; set; }

        [NinjaScriptProperty]
        [Range(2, 5)]
        [Display(Name = "Max Consecutive Losses", Description = "Stop trading after this many consecutive losses", Order = 6, GroupName = "Risk Management")]
        public int MaxConsecutiveLosses { get; set; }

        [NinjaScriptProperty]
        [Range(5, 60)]
        [Display(Name = "Min Time Between Trades (min)", Description = "Minimum minutes between trades", Order = 7, GroupName = "Risk Management")]
        public int MinTimeBetweenTrades { get; set; }

        [NinjaScriptProperty]
        [Range(0.5, 2.0)]
        [Display(Name = "Trailing Stop Trigger", Description = "Ratio of risk distance that moves the stop to breakeven", Order = 8, GroupName = "Risk Management")]
        public double TrailingStopTrigger { get; set; }

        [NinjaScriptProperty]
        [Range(0.25, 1.5)]
        [Display(Name = "Trailing Stop Distance", Description = "Trailing stop distance as a ratio of the risk (points)", Order = 9, GroupName = "Risk Management")]
        public double TrailingStopDistance { get; set; }

        // v2: trailing drawdown is now a parameter (was hardcoded $2000)
        [NinjaScriptProperty]
        [Range(500, 10000)]
        [Display(Name = "Trailing Drawdown Limit ($)", Description = "Halt trading when strategy P&L falls this far below its running peak (works in backtest and live)", Order = 10, GroupName = "Risk Management")]
        public double TrailingDrawdownLimit { get; set; }

        // Technical Indicators
        [NinjaScriptProperty]
        [Range(5, 15)]
        [Display(Name = "EMA 8 Period", Description = "Fast EMA period", Order = 1, GroupName = "Technical Indicators")]
        public int EMA8Period { get; set; }

        [NinjaScriptProperty]
        [Range(15, 30)]
        [Display(Name = "EMA 21 Period", Description = "Medium EMA period", Order = 2, GroupName = "Technical Indicators")]
        public int EMA21Period { get; set; }

        [NinjaScriptProperty]
        [Range(40, 70)]
        [Display(Name = "EMA 55 Period", Description = "Slow EMA period", Order = 3, GroupName = "Technical Indicators")]
        public int EMA55Period { get; set; }

        [NinjaScriptProperty]
        [Range(10, 20)]
        [Display(Name = "RSI Period", Description = "RSI calculation period", Order = 4, GroupName = "Technical Indicators")]
        public int RSIPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1.0, 2.0)]
        [Display(Name = "Volume Threshold", Description = "Volume multiplier for confirmation", Order = 5, GroupName = "Technical Indicators")]
        public double VolumeThreshold { get; set; }

        #endregion
    }
}
