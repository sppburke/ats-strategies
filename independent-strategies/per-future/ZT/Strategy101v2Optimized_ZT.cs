// Generated per-future strategy: Strategy101v2Optimized_ZT
// not recommended, not in the basket
// Future: ZT (CBOT)
// Study: "Per-future optimization of ATS, NinjaBot and OrderFlox (full-history finalist figures are in-sample)" (2026-12-08)
// Source: Strategy101v2Optimized (independent-strategies/optimized/Strategy101v2Optimized.cs)
// Source SHA-256: a729fa79b8ffc6557d66e31a7e373b954196c1c5cdc2ae8da124415b320140e4
// Source set SHA-256: b0c7333eaca31eaa8c00e34490217f12907ac5c96f4ac6891abfc283f3ff4095
// Bar series: "90 Minute (<Use instrument settings>)"
// NinjaTrader's continuous futures prices are back-adjusted for every market. Absolute price levels are shifted, which can affect percentage-of-price filters. The study excludes any session with a minute low at or below zero and any trade entered in one. On CL this removes 218 sessions from 2020-03-06 through 2021-01-08, when NinjaTrader could refuse stops or targets at non-positive prices.
// The pre-2025 holdout remains optimistic, especially on equity futures. The Optimized base classes inherit November study defaults optimized on NQ and ES using data through 2026. Some strategy sources were published in 2025–2026.
// Fill resolution High (Minute/1)
// Tick Replay off
// Analyzer slippage 0 ticks
// Limit fills require trade-through
// Analyzer commissions off
// Trading hours <Use instrument settings>
// Instrument ZT 03-27
// Installed DLL SHA-256: f9a4bdff3b7baf8e3b821b73c930067b2fbf20a33686c9366e10fce74a361b68
// Finalist or screening score: -0.05397752764392108
// Sessions: 1961
// Trades: 221
// Net P&L (USD): 671.0949999999987
// Net USD/day: 0.3422208057113711
// Annual return on 3× initial margin (%): 2.177768763617816
// Full-history in-sample Sharpe: 0.13480822007334425
// 2024 onward in-sample Sharpe: -0.24276327536118641
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): -0.10787856596221215
// Max drawdown USD: 1490.5574999999992
// Calmar: 0.057857307107753685
// Gross win rate (%): 57.0135746606334800
// Net win rate (%): 46.6063348416289600
// Trades/year: 28.39979602243753
// Average holding time (min): 383.6018099547511
// Worst day USD: -511.4925
// Worst day date: 2021-11-30
// Capacity contracts: 1
// The walk-forward and holdout figures test settings chosen on pre-2025 results from grids scaled with 2025–2026 volatility and are therefore optimistic.
//
// Distance scale relative to NQ. Factor = 2024-12-31 ratio ÷ 2026-12-08 ratio.
//
// | Future | Factor |
// | --- | ---: |
// | CL | 1.568 |
// | ES | 1.086 |
// | FESX | 1.319 |
// | FGBL | 2.716 |
// | FGBM | 2.581 |
// | FGBS | 2.415 |
// | MES | 1.092 |
// | MNQ | 1.002 |
// | NG | 1.465 |
// | NQ | 1.000 |
// | TN | 2.281 |
// | UB | 2.448 |
// | ZB | 2.210 |
// | ZC | 1.926 |
// | ZF | 2.266 |
// | ZN | 2.210 |
// | ZQ | 1.700 |
// | ZT | 2.320 |

// ---- OPTIMIZED DEFAULTS (2026-11-29) ----
// NQ and MNQ: 90-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 90-minute bars, and set RiskPerTradePoints = 5.
// How they were chosen, and the results: README.md beside this file.
// OPTIMIZED version of the independent replica of ATS Strategy 101v2 (not the author's settings).
// Source replica: Strategy101v2Indep.cs
// New settings:
//   SessionStartHour (default 9)
//   SessionStartMinute (default 30)
//   SessionStartSecond (default 0)
//   SessionEndHour (default 15)
//   SessionEndMinute (default 50)
//   SessionEndSecond (default 0)
//   RsiSmooth (default 1)
//   LongRsiLower (default 40)
//   LongRsiUpper (default 70)
//   ShortRsiLower (default 30)
//   ShortRsiUpper (default 60)
//   VolumeLookbackBars (default 1)
//   MomentumLookbackBars (default 1)
// SPDX-License-Identifier: 0BSD

#region Using declarations
using System;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    

    public class Strategy101v2Optimized_ZT : Strategy
    {
        #region Variables
        // Technical indicators
        private EMA ema8;
        private EMA ema21;
        private EMA ema55;
        private RSI rsi;
        private VWAPx vwap;

        // Risk management tracking
        private double dailyPnL = 0;
        private int dailyTradeCount = 0;
        private int consecutiveLosses = 0;
        private DateTime currentTradingDay = DateTime.MinValue;
        private double largestDailyProfit = 0;
        private bool tradingHalted = false;

        // In replica back-tests the four P&L halts do not act. The daily entry cap works. Live behavior is untested.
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
                SessionStartHour = 8;
                SessionStartMinute = 20;
                SessionStartSecond = 0;
                SessionEndHour = 10;
                SessionEndMinute = 40;
                SessionEndSecond = 0;
                RsiSmooth = 1;
                LongRsiLower = 63;
                LongRsiUpper = 70;
                ShortRsiLower = 30;
                ShortRsiUpper = 72;
                VolumeLookbackBars = 1;
                MomentumLookbackBars = 1;

                Description = "OPTIMIZED version of the independent replica of ATS Strategy 101v2 (not the author's settings).";
                Name = "Strategy101v2Optimized_ZT";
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
                RiskPerTradePoints = 5;
                RewardToRiskRatio = 1d;
                DailyLossLimit = 600d;
                MaxDailyTrades = 4;
                ConsistencyTarget = 40d;
                MaxConsecutiveLosses = 3;
                MinTimeBetweenTrades = 15;
                TrailingStopTrigger = 0.5d;
                TrailingStopDistance = 0.75d;

                // v2: trailing drawdown is now a parameter (was hardcoded $2000)
                TrailingDrawdownLimit = 2000d;

                // v2: trade direction (Entry Settings)
                TradeDirection = TradeDir101.Both;

                // Technical indicator parameters (v1 defaults)
                EMA8Period = 8;
                EMA21Period = 21;
                EMA55Period = 55;
                RSIPeriod = 14;
                VolumeThreshold = 1.2d;

                DefaultQuantity = 1;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 90-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                SessionEndHour = 10; LongRsiLower = 63; RewardToRiskRatio = 1d; TrailingStopDistance = 0.75d;
            }
            else if (State == State.Configure)
            {
                // Standard NT8 indicators only — no ATS add-on dependency.
                ema8 = EMA(EMA8Period);
                ema21 = EMA(EMA21Period);
                ema55 = EMA(EMA55Period);
                rsi = RSI(RSIPeriod, RsiSmooth);
                vwap = VWAPx(); vwap.NumDeviations = 0;   // the author's open indicator, its unread deviation bands switched off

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
            TimeSpan marketOpen = new TimeSpan(SessionStartHour, SessionStartMinute, SessionStartSecond);
            TimeSpan marketClose = new TimeSpan(SessionEndHour, SessionEndMinute, SessionEndSecond);

            return currentTime >= marketOpen && currentTime <= marketClose;
        }

        private void CheckForEntry()
        {
            // Check minimum time between trades
            if (lastTradeTime != DateTime.MinValue && (Time[0] - lastTradeTime).TotalMinutes < MinTimeBetweenTrades)
                return;

            // Extra history is required only for an extended confirmation lookback.
            int lookback = Math.Max(VolumeLookbackBars, MomentumLookbackBars);
            if (lookback > 1 && CurrentBar < lookback)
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
            bool rsiConfirm = rsi[0] > LongRsiLower && rsi[0] < LongRsiUpper;
            bool volumeConfirm = Volume[0] > (Volume[VolumeLookbackBars] * VolumeThreshold);
            bool priceUp = Close[0] > Close[MomentumLookbackBars];

            return emaAlignment && aboveVWAP && rsiConfirm && volumeConfirm && priceUp;
        }

        private bool CheckShortEntry()
        {
            bool emaAlignment = ema8[0] < ema21[0] && ema21[0] < ema55[0];
            bool belowVWAP = Close[0] < vwap[0];
            bool rsiConfirm = rsi[0] < ShortRsiUpper && rsi[0] > ShortRsiLower;
            bool volumeConfirm = Volume[0] > (Volume[VolumeLookbackBars] * VolumeThreshold);
            bool priceDown = Close[0] < Close[MomentumLookbackBars];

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
        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "SessionStartHour", Order = 1, GroupName = "0. Optimized version")]
        public int SessionStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "SessionStartMinute", Order = 2, GroupName = "0. Optimized version")]
        public int SessionStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "SessionStartSecond", Order = 3, GroupName = "0. Optimized version")]
        public int SessionStartSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "SessionEndHour", Order = 4, GroupName = "0. Optimized version")]
        public int SessionEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "SessionEndMinute", Order = 5, GroupName = "0. Optimized version")]
        public int SessionEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "SessionEndSecond", Order = 6, GroupName = "0. Optimized version")]
        public int SessionEndSecond { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RsiSmooth", Order = 7, GroupName = "0. Optimized version")]
        public int RsiSmooth { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "LongRsiLower", Order = 8, GroupName = "0. Optimized version")]
        public int LongRsiLower { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "LongRsiUpper", Order = 9, GroupName = "0. Optimized version")]
        public int LongRsiUpper { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "ShortRsiLower", Order = 10, GroupName = "0. Optimized version")]
        public int ShortRsiLower { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "ShortRsiUpper", Order = 11, GroupName = "0. Optimized version")]
        public int ShortRsiUpper { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "VolumeLookbackBars", Order = 12, GroupName = "0. Optimized version")]
        public int VolumeLookbackBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MomentumLookbackBars", Order = 13, GroupName = "0. Optimized version")]
        public int MomentumLookbackBars { get; set; }


        // Entry Settings
        [NinjaScriptProperty]
        [Display(Name = "TradeDirection", Description = "Both, LongsOnly or ShortsOnly (default Both = v1 behavior)", Order = 1, GroupName = "Entry Settings")]
        public TradeDir101 TradeDirection { get; set; }

        // Risk Management
        [NinjaScriptProperty]
        [Range(5, 25)]
        [Display(Name = "RiskPerTradePoints", Description = "Points to risk per trade (applied as actual points, not ticks)", Order = 1, GroupName = "Risk Management")]
        public int RiskPerTradePoints { get; set; }

        [NinjaScriptProperty]
        [Range(1.0, 5.0)]
        [Display(Name = "RewardToRiskRatio", Description = "Reward to risk ratio (2.0 = 2:1)", Order = 2, GroupName = "Risk Management")]
        public double RewardToRiskRatio { get; set; }

        [NinjaScriptProperty]
        [Range(200, 2000)]
        [Display(Name = "DailyLossLimit", Description = "Maximum daily loss in dollars", Order = 3, GroupName = "Risk Management")]
        public double DailyLossLimit { get; set; }

        [NinjaScriptProperty]
        [Range(1, 10)]
        [Display(Name = "MaxDailyTrades", Description = "Maximum number of trades per day", Order = 4, GroupName = "Risk Management")]
        public int MaxDailyTrades { get; set; }

        [NinjaScriptProperty]
        [Range(25.0, 50.0)]
        [Display(Name = "ConsistencyTarget", Description = "Maximum daily profit as % of total profit", Order = 5, GroupName = "Risk Management")]
        public double ConsistencyTarget { get; set; }

        [NinjaScriptProperty]
        [Range(2, 5)]
        [Display(Name = "MaxConsecutiveLosses", Description = "Stop trading after this many consecutive losses", Order = 6, GroupName = "Risk Management")]
        public int MaxConsecutiveLosses { get; set; }

        [NinjaScriptProperty]
        [Range(5, 60)]
        [Display(Name = "MinTimeBetweenTrades", Description = "Minimum minutes between trades", Order = 7, GroupName = "Risk Management")]
        public int MinTimeBetweenTrades { get; set; }

        [NinjaScriptProperty]
        [Range(0.5, 2.0)]
        [Display(Name = "TrailingStopTrigger", Description = "Ratio of risk distance that moves the stop to breakeven", Order = 8, GroupName = "Risk Management")]
        public double TrailingStopTrigger { get; set; }

        [NinjaScriptProperty]
        [Range(0.25, 1.5)]
        [Display(Name = "TrailingStopDistance", Description = "Trailing stop distance as a ratio of the risk (points)", Order = 9, GroupName = "Risk Management")]
        public double TrailingStopDistance { get; set; }

        // v2: trailing drawdown is now a parameter (was hardcoded $2000)
        [NinjaScriptProperty]
        [Range(500, 10000)]
        [Display(Name = "TrailingDrawdownLimit", Description = "Trailing drawdown limit in dollars (inactive in replica back-tests, live behavior untested)", Order = 10, GroupName = "Risk Management")]
        public double TrailingDrawdownLimit { get; set; }

        // Technical Indicators
        [NinjaScriptProperty]
        [Range(5, 15)]
        [Display(Name = "EMA8Period", Description = "Fast EMA period", Order = 1, GroupName = "Technical Indicators")]
        public int EMA8Period { get; set; }

        [NinjaScriptProperty]
        [Range(15, 30)]
        [Display(Name = "EMA21Period", Description = "Medium EMA period", Order = 2, GroupName = "Technical Indicators")]
        public int EMA21Period { get; set; }

        [NinjaScriptProperty]
        [Range(40, 70)]
        [Display(Name = "EMA55Period", Description = "Slow EMA period", Order = 3, GroupName = "Technical Indicators")]
        public int EMA55Period { get; set; }

        [NinjaScriptProperty]
        [Range(10, 20)]
        [Display(Name = "RSIPeriod", Description = "RSI calculation period", Order = 4, GroupName = "Technical Indicators")]
        public int RSIPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1.0, 2.0)]
        [Display(Name = "VolumeThreshold", Description = "Volume multiplier for confirmation", Order = 5, GroupName = "Technical Indicators")]
        public double VolumeThreshold { get; set; }

        #endregion
    }
}
