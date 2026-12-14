// Generated per-future strategy: Strategy1EnhancedOptimized_MNQ_S0
// Future: MNQ (CME)
// Study: "Per-future optimization of ATS, NinjaBot and OrderFlox (full-history finalist figures are in-sample)" (2026-12-08)
// Source: Strategy1EnhancedOptimized (independent-strategies/optimized/Strategy1EnhancedOptimized.cs)
// Source SHA-256: 244c80445709838ee264ad47fdfb7ac8597832dbd8a6d83c06b0768ab7e69770
// Source set SHA-256: b23b79d8398081de6cbd13acbb066dcdc616e2bb419b73f780f588c95acbf2cc
// Bar series: "28 Minute (<Use instrument settings>)"
// NinjaTrader's continuous futures prices are back-adjusted for every market. Absolute price levels are shifted, which can affect percentage-of-price filters. The study excludes any session with a minute low at or below zero and any trade entered in one. On CL this removes 218 sessions from 2020-03-06 through 2021-01-08, when NinjaTrader could refuse stops or targets at non-positive prices.
// The pre-2025 holdout remains optimistic, especially on equity futures. The Optimized base classes inherit November study defaults optimized on NQ and ES using data through 2026. Some strategy sources were published in 2025–2026.
// Fill resolution High (Minute/1)
// Tick Replay off
// Analyzer slippage 0 ticks
// Limit fills require trade-through
// Analyzer commissions off
// Trading hours <Use instrument settings>
// Instrument MNQ 03-27
// Installed DLL SHA-256: 95d82e680ce5c4c8af7b6ed5a651a64f92167210640076a7d19b67cf8e40e59e
// Finalist or screening score: 1.123200909310619
// Sessions: 1965
// Trades: 1113
// Net P&L (USD): 11579.560000000005
// Net USD/day: 5.8929058524173055
// Annual return on 3× initial margin (%): 10.666191718428951
// Full-history in-sample Sharpe: 0.6787282187982941
// 2024 onward in-sample Sharpe: 1.5676735998229439
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): 0.7235038562782005
// Max drawdown USD: 2484.680000000003
// Calmar: 0.5976674158479801
// Gross win rate (%): 35.0404312668463600
// Net win rate (%): 34.5013477088948800
// Trades/year: 142.73587786259543
// Average holding time (min): 212.48247978436657
// Worst day USD: -308.64
// Worst day date: 2025-08-14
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
// NQ and MNQ: 28-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 28-minute bars, and set StopLossTicks = 40, TakeProfitTicks = 80, TrailActivationTicks = 6, TrailStepTicks = 2.
// How they were chosen, and the results: README.md beside this file.
// OPTIMIZED version of the independent replica of ATS Strategy 1 Enhanced (not the author's settings).
// Source: Strategy1EnhancedIndep.cs.
// New setting: CrossoverBars (default 1), the shared look-back for both directions.
using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using System.Globalization;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy1EnhancedOptimized_MNQ_S0 : Strategy
    {
        public enum RegimeMode { TimeOnly, VolatilityOnly, TimeAndVolatility }
        public enum MissingInputAction { BlockEntries, BypassFilter }
        public enum OppositeCrossAction { ExitThenEnter, ReverseOnEligibleCross, ExitOnOppositeCross, Hold }
        public enum RiskDayBasis { TradingDay, SignalClockDate }
        public enum DrawdownReset { Daily, Continuous }

        private const string LongEntry = "Long";
        private const string ShortEntry = "Short";
        private LinReg linReg;
        private VWMA vwma;
        private ATR atr;
        private SMA averageAtr;
        private int[] hourlyScores;
        private TimeZoneInfo easternTimeZone;

        private SessionIterator sessions;
        private DateTime riskDate;
        private int closedTradesRead;
        private double cumulativeRealized;
        private double dailyRealized;
        private bool dailyLimitHit;
        private bool drawdownHit;
        private bool realtimeSeen;
        private double peakEquity;
        private bool trackDrawdown;
        private bool useVolatility;
        private bool useRegimeTime;

        private readonly object entryCountLock = new object();
        private HashSet<string> countedEntries;
        private Dictionary<DateTime, int> dailyEntryCounts;
        private MarketPosition trailSide;
        private double? trailStopPrice;

        private bool TrackDailyPnl
        {
            get { return UseDailyProfitTarget || UseDailyStopLoss; }
        }

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy1EnhancedOptimized_MNQ_S0";
                Description = "OPTIMIZED version of the independent replica of ATS Strategy 1 Enhanced (not the author's settings).";
                Calculate = Calculate.OnBarClose;
                BarsRequiredToTrade = 20;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                IsFillLimitOnTouch = false;
                Slippage = 0;
                SetOrderQuantity = SetOrderQuantity.Strategy;
                TimeInForce = TimeInForce.Gtc;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                IncludeTradeHistoryInBacktest = true;
                IsInstantiatedOnEachOptimizationIteration = true;
                DefaultQuantity = 1;

                LinRegPeriod = 14;
                VWMAPeriod = 14;
                AllowLongs = true;
                AllowShorts = false;
                OnOppositeCross = OppositeCrossAction.ExitThenEnter;
                UseHMMFilter = true;
                HMMFilterMode = RegimeMode.TimeAndVolatility;
                MinHMMScore = 1;
                UseAdaptiveDirection = false;
                HourlyScores = "2,-2,-2,2,2,2,2,-2,-2,2,-2,2,2,-2,-2,2,0,-2,-2,2,-2,-2,-2,2";
                AtrPeriod = 14;
                AtrAveragePeriod = 20;
                LowVolatilityRatio = 0.8d;
                HighVolatilityRatio = 1.2d;
                LowVolatilityScore = -1;
                HighVolatilityScore = 1;
                AdaptiveLongMinScore = 2;
                OnMissingRegimeInput = MissingInputAction.BlockEntries;

                UseWeekFilter = false;
                TradeWeek1 = TradeWeek2 = TradeWeek3 = TradeWeek4 = TradeWeek5 = true;
                UseSessionFilter = true;
                SessionStartTime = 23000;
                SessionEndTime = 150000;
                UseEasternClock = false;
                FlattenAtSessionFilterEnd = false;

                UseStopLoss = true;
                StopLossTicks = 200;
                UseTakeProfit = false;
                TakeProfitTicks = 400;
                UseTrailingStop = false;
                TrailActivationTicks = 30;
                TrailStepTicks = 10;
                TrailDistanceTicks = 0;
                UseDailyProfitTarget = false;
                DailyProfitTarget = 2000d;
                UseDailyStopLoss = false;
                DailyStopLoss = 900d;
                UseMaxDailyTrades = false;
                MaxDailyTrades = 100;
                UseDrawdownLimit = true;
                MaxDrawdownPercent = 9d;
                StartingEquity = 100000d;
                OnMissingStartingEquity = MissingInputAction.BlockEntries;
                RiskDay = RiskDayBasis.SignalClockDate;
                DrawdownResetPeriod = DrawdownReset.Daily;
                IncludeOpenPnlInDrawdown = false;
                DrawdownCheckedInPosition = true;
                DrawdownStopsCrossExit = true;
                FlattenOnPnlLimit = false;

                CrossoverBars = 1;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 28-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                UseAdaptiveDirection = false; TradeWeek1 = true; TradeWeek2 = true; TradeWeek3 = true; TradeWeek4 = true;
                SessionStartTime = 23000; UseStopLoss = true; StopLossTicks = 200; TakeProfitTicks = 400;
                TradeWeek5 = true;
            }
            else if (State == State.Configure)
            {
                if (UseSessionFilter && (!IsClockTime(SessionStartTime) || !IsClockTime(SessionEndTime)))
                    throw new ArgumentException("Session times must be valid HHMMSS values.");

                if (UseStopLoss)
                {
                    SetStopLoss(LongEntry, CalculationMode.Ticks, StopLossTicks, false);
                    SetStopLoss(ShortEntry, CalculationMode.Ticks, StopLossTicks, false);
                }
                if (UseTakeProfit)
                {
                    SetProfitTarget(LongEntry, CalculationMode.Ticks, TakeProfitTicks);
                    SetProfitTarget(ShortEntry, CalculationMode.Ticks, TakeProfitTicks);
                }
            }
            else if (State == State.DataLoaded)
            {
                linReg = LinReg(Close, LinRegPeriod);
                vwma = VWMA(Close, VWMAPeriod);
                if (UseEasternClock)
                    easternTimeZone = TimeZoneInfo.FindSystemTimeZoneById("Eastern Standard Time");

                bool useRegime = UseHMMFilter;                         // adaptive direction without the filter changes nothing
                useVolatility = useRegime && HMMFilterMode != RegimeMode.TimeOnly;
                useRegimeTime = useRegime && HMMFilterMode != RegimeMode.VolatilityOnly;
                if (useVolatility)
                {
                    atr = ATR(AtrPeriod);
                    averageAtr = SMA(atr, AtrAveragePeriod);
                }
                if (useRegimeTime)
                {
                    hourlyScores = ParseHourlyScores(HourlyScores);
                    if (hourlyScores == null)
                        Print(Name + ": supply 24 hourly scores or change OnMissingRegimeInput.");
                }

                trackDrawdown = UseDrawdownLimit && StartingEquity > 0 && !double.IsInfinity(StartingEquity);
                if (UseDrawdownLimit && !trackDrawdown)
                    Print(Name + ": supply positive StartingEquity or change OnMissingStartingEquity.");
                peakEquity = StartingEquity;
                if ((TrackDailyPnl || UseMaxDailyTrades || (trackDrawdown && DrawdownResetPeriod == DrawdownReset.Daily))
                    && RiskDay == RiskDayBasis.TradingDay)
                    sessions = new SessionIterator(Bars);
                if (UseMaxDailyTrades)
                {
                    countedEntries = new HashSet<string>();
                    dailyEntryCounts = new Dictionary<DateTime, int>();
                }
            }
        }

        private TradeCollection ClosedTrades
        {
            get { return State == State.Realtime ? SystemPerformance.RealTimeTrades : SystemPerformance.AllTrades; }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || CurrentBar < 1)
                return;

            if (State == State.Realtime && !realtimeSeen)
            {
                // The keyed build starts its books in real time (it does not trade on historical bars).
                realtimeSeen = true;
                closedTradesRead = 0;
                cumulativeRealized = 0.0;
                dailyRealized = 0.0;
                dailyLimitHit = false;
                drawdownHit = false;
                peakEquity = StartingEquity;
            }

            DateTime signalTime = ToSignalClock(Time[0]);
            bool inWindow = !UseSessionFilter || InSessionWindow(ToTime(signalTime));
            if (TrackDailyPnl || trackDrawdown)
                UpdatePnlLimits(Time[0]);

            MarketPosition side = Position.MarketPosition;
            if (trailSide != side)
            {
                trailSide = side;
                trailStopPrice = null;
            }

            if (side != MarketPosition.Flat)
            {
                if (FlattenOnPnlLimit && (dailyLimitHit || drawdownHit))
                {
                    Flatten(side, "PnL limit");
                    return;
                }
                if (FlattenAtSessionFilterEnd && !inWindow)
                {
                    Flatten(side, "Filter window end");
                    return;
                }
                if (UseTrailingStop && TrailTriggered(side))
                {
                    Flatten(side, "Trailing stop");
                    return;
                }
            }

            if (CurrentBar < BarsRequiredToTrade)
                return;
            if (drawdownHit && DrawdownStopsCrossExit)
                return;

            bool crossUp = CrossAbove(linReg, vwma, CrossoverBars);
            bool crossDown = CrossBelow(linReg, vwma, CrossoverBars);
            if (!crossUp && !crossDown)
                return;

            MarketPosition desired = crossUp ? MarketPosition.Long : MarketPosition.Short;
            if (side == desired)
                return;
            if (side != MarketPosition.Flat && OnOppositeCross != OppositeCrossAction.ReverseOnEligibleCross)
            {
                // The keyed build leaves on the opposite cross whatever its entry gates say ("ExitLong", "ExitShort") and enters the
                // other side on the same bar when that entry is allowed.
                if (OnOppositeCross == OppositeCrossAction.Hold)
                    return;
                Flatten(side, side == MarketPosition.Long ? "ExitLong" : "ExitShort");
                if (OnOppositeCross == OppositeCrossAction.ExitOnOppositeCross)
                    return;
            }

            if (!inWindow || (UseWeekFilter && !TradeThisWeek(signalTime.Day)) || !RiskAllowsEntries())
                return;
            if (crossUp ? !AllowLongs : !AllowShorts)
                return;
            if (!RegimeAllowsEntry(signalTime.Hour, crossUp))
                return;

            if (crossUp)
                EnterLong(DefaultQuantity, LongEntry);
            else
                EnterShort(DefaultQuantity, ShortEntry);
        }

        private void Flatten(MarketPosition side, string reason)
        {
            if (side == MarketPosition.Long)
                ExitLong(reason, LongEntry);
            else
                ExitShort(reason, ShortEntry);
        }

        private DateTime ToSignalClock(DateTime platformTime)
        {
            if (!UseEasternClock)
                return platformTime;
            return TimeZoneInfo.ConvertTime(DateTime.SpecifyKind(platformTime, DateTimeKind.Unspecified),
                NinjaTrader.Core.Globals.GeneralOptions.TimeZoneInfo, easternTimeZone);
        }

        private static bool IsClockTime(int value)
        {
            return value >= 0 && value <= 235959 && value / 100 % 100 < 60 && value % 100 < 60;
        }

        private bool InSessionWindow(int now)
        {
            return SessionStartTime <= SessionEndTime
                ? now >= SessionStartTime && now < SessionEndTime
                : now >= SessionStartTime || now < SessionEndTime;
        }

        private bool TradeThisWeek(int day)
        {
            switch ((day - 1) / 7)
            {
                case 0: return TradeWeek1;
                case 1: return TradeWeek2;
                case 2: return TradeWeek3;
                case 3: return TradeWeek4;
                default: return TradeWeek5;
            }
        }

        private static int[] ParseHourlyScores(string input)
        {
            if (string.IsNullOrWhiteSpace(input))
                return null;

            string[] fields = input.Split(',');
            if (fields.Length != 24)
                return null;

            var scores = new int[fields.Length];
            for (int index = 0; index < fields.Length; index++)
            {
                if (!int.TryParse(fields[index], NumberStyles.Integer, CultureInfo.InvariantCulture, out scores[index])
                    || scores[index] < -2 || scores[index] > 2)
                    return null;
            }
            return scores;
        }

        // Regime score of the keyed build as its Playback runs of 2026-11-30 show it (every one of 316 signals in 14 rows): the hour's
        // score (the hour of the signal bar's closing time on the platform clock), plus one when ATR(14) is above 1.2 times its 20-bar
        // average and minus one when it is below 0.8 times. An entry needs the minimum score; with adaptive direction a long needs 2.
        private bool RegimeAllowsEntry(int hour, bool isLong)
        {
            if (!UseHMMFilter)
                return true;

            if (useRegimeTime && hourlyScores == null)
                return OnMissingRegimeInput == MissingInputAction.BypassFilter;

            int score = useRegimeTime ? hourlyScores[hour] : 0;
            if (useVolatility && CurrentBar >= (long)AtrPeriod + AtrAveragePeriod - 2 && averageAtr[0] > 0.0)
            {
                double ratio = atr[0] / averageAtr[0];
                if (ratio > HighVolatilityRatio)
                    score += HighVolatilityScore;
                else if (ratio < LowVolatilityRatio)
                    score += LowVolatilityScore;
            }

            return score >= MinHMMScore && (!UseAdaptiveDirection || !isLong || score >= AdaptiveLongMinScore);
        }

        private bool TrailTriggered(MarketPosition side)
        {
            int direction = side == MarketPosition.Long ? 1 : -1;
            if (trailStopPrice.HasValue && direction * (Close[0] - trailStopPrice.Value) <= 0.0)
                return true;

            decimal favorableTicks = direction * ((decimal)Close[0] - (decimal)Position.AveragePrice)
                / (decimal)TickSize;
            if (favorableTicks < TrailActivationTicks)
                return false;

            decimal steps = Math.Floor((favorableTicks - TrailActivationTicks) / TrailStepTicks);
            int distance = TrailDistanceTicks == 0 ? TrailStepTicks : TrailDistanceTicks;
            decimal lockedTicks = TrailActivationTicks + steps * TrailStepTicks - distance;
            double nextStop = Instrument.MasterInstrument.RoundToTickSize(
                Position.AveragePrice + direction * (double)lockedTicks * TickSize);
            if (!trailStopPrice.HasValue || direction * (nextStop - trailStopPrice.Value) > 0.0)
                trailStopPrice = nextStop;
            return false;
        }

        private DateTime GetRiskDate(DateTime platformTime)
        {
            if (RiskDay == RiskDayBasis.SignalClockDate)
                return ToSignalClock(platformTime).Date;

            lock (sessions)
                return sessions.GetTradingDay(platformTime).Date;
        }

        private void UpdatePnlLimits(DateTime platformTime)
        {
            bool resetDrawdownDaily = trackDrawdown && DrawdownResetPeriod == DrawdownReset.Daily;
            DateTime previousRiskDate = riskDate;
            bool newDay = false;
            if (TrackDailyPnl || resetDrawdownDaily)
            {
                DateTime date = GetRiskDate(platformTime);
                newDay = date != riskDate;
                if (newDay)
                {
                    dailyRealized = 0.0;
                    dailyLimitHit = false;
                    riskDate = date;
                }
            }

            var closedTrades = ClosedTrades;
            while (closedTradesRead < closedTrades.Count)
            {
                Trade trade = closedTrades[closedTradesRead++];
                cumulativeRealized += trade.ProfitCurrency;
                if (TrackDailyPnl && GetRiskDate(trade.Exit.Time) == riskDate)
                    dailyRealized += trade.ProfitCurrency;
            }

            dailyLimitHit |= (UseDailyProfitTarget && dailyRealized >= DailyProfitTarget)
                || (UseDailyStopLoss && dailyRealized <= -DailyStopLoss);

            if (!trackDrawdown)
                return;

            double equity = StartingEquity + cumulativeRealized;
            if (IncludeOpenPnlInDrawdown && Position.MarketPosition != MarketPosition.Flat)
                equity += Position.GetUnrealizedProfitLoss(PerformanceUnit.Currency, Close[0]);

            if (resetDrawdownDaily && newDay && previousRiskDate != DateTime.MinValue)
            {
                peakEquity = equity;
                drawdownHit = false;
            }
            peakEquity = Math.Max(peakEquity, equity);
            if (DrawdownCheckedInPosition && Position.MarketPosition == MarketPosition.Flat)
                return;
            drawdownHit |= peakEquity <= 0.0 || 100.0 * (peakEquity - equity) >= MaxDrawdownPercent * peakEquity;
        }

        private bool RiskAllowsEntries()
        {
            if (dailyLimitHit || drawdownHit)
                return false;
            if (UseDrawdownLimit && !trackDrawdown && OnMissingStartingEquity == MissingInputAction.BlockEntries)
                return false;
            if (!UseMaxDailyTrades)
                return true;

            lock (entryCountLock)
            {
                int count;
                dailyEntryCounts.TryGetValue(GetRiskDate(Time[0]), out count);
                return count < MaxDailyTrades;
            }
        }

        protected override void OnExecutionUpdate(Execution execution, string executionId, double price,
            int quantity, MarketPosition marketPosition, string orderId, DateTime time)
        {
            if (!UseMaxDailyTrades || execution.Order == null)
                return;

            Order order = execution.Order;
            bool isEntry = (order.Name == LongEntry && order.OrderAction == OrderAction.Buy)
                || (order.Name == ShortEntry && order.OrderAction == OrderAction.SellShort);
            if (!isEntry)
                return;

            lock (entryCountLock)
            {
                if (!countedEntries.Add(orderId))
                    return;
                DateTime date = GetRiskDate(time);
                int count;
                dailyEntryCounts.TryGetValue(date, out count);
                dailyEntryCounts[date] = count + 1;
            }
        }

        #region Parameters
        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "LinRegPeriod", GroupName = "Signal", Order = 0)]
        public int LinRegPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "VWMAPeriod", GroupName = "Signal", Order = 1)]
        public int VWMAPeriod { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "AllowLongs", GroupName = "Signal", Order = 2)]
        public bool AllowLongs { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "AllowShorts", GroupName = "Signal", Order = 3)]
        public bool AllowShorts { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "OnOppositeCross", GroupName = "Signal", Order = 4)]
        public OppositeCrossAction OnOppositeCross { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseHMMFilter", GroupName = "Regime", Order = 0)]
        public bool UseHMMFilter { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "HMMFilterMode", GroupName = "Regime", Order = 1)]
        public RegimeMode HMMFilterMode { get; set; }

        [NinjaScriptProperty]
        [Range(-2, 2)]
        [Display(Name = "MinHMMScore", GroupName = "Regime", Order = 2)]
        public int MinHMMScore { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseAdaptiveDirection", GroupName = "Regime", Order = 3)]
        public bool UseAdaptiveDirection { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "HourlyScores", GroupName = "Regime", Order = 4, Description = "24 comma-separated scores from -2 to 2, midnight hour first.")]
        public string HourlyScores { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "AtrPeriod", GroupName = "Regime", Order = 5)]
        public int AtrPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "AtrAveragePeriod", GroupName = "Regime", Order = 6)]
        public int AtrAveragePeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "LowVolatilityRatio", GroupName = "Regime", Order = 7, Description = "Below this ATR ratio LowVolatilityScore is added.")]
        public double LowVolatilityRatio { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "HighVolatilityRatio", GroupName = "Regime", Order = 8, Description = "Above this ATR ratio HighVolatilityScore is added.")]
        public double HighVolatilityRatio { get; set; }

        [NinjaScriptProperty]
        [Range(-2, 2)]
        [Display(Name = "LowVolatilityScore", GroupName = "Regime", Order = 9)]
        public int LowVolatilityScore { get; set; }

        [NinjaScriptProperty]
        [Range(-2, 2)]
        [Display(Name = "HighVolatilityScore", GroupName = "Regime", Order = 10)]
        public int HighVolatilityScore { get; set; }

        [NinjaScriptProperty]
        [Range(-4, 4)]
        [Display(Name = "AdaptiveLongMinScore", GroupName = "Regime", Order = 11, Description = "With UseAdaptiveDirection (and the filter) a long needs at least this score.")]
        public int AdaptiveLongMinScore { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "OnMissingRegimeInput", GroupName = "Regime", Order = 12)]
        public MissingInputAction OnMissingRegimeInput { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseWeekFilter", GroupName = "Week", Order = 0)]
        public bool UseWeekFilter { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TradeWeek1", GroupName = "Week", Order = 1)]
        public bool TradeWeek1 { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TradeWeek2", GroupName = "Week", Order = 2)]
        public bool TradeWeek2 { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TradeWeek3", GroupName = "Week", Order = 3)]
        public bool TradeWeek3 { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TradeWeek4", GroupName = "Week", Order = 4)]
        public bool TradeWeek4 { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TradeWeek5", GroupName = "Week", Order = 5)]
        public bool TradeWeek5 { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseSessionFilter", GroupName = "Session", Order = 0)]
        public bool UseSessionFilter { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "SessionStartTime", GroupName = "Session", Order = 1)]
        public int SessionStartTime { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "SessionEndTime", GroupName = "Session", Order = 2)]
        public int SessionEndTime { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseEasternClock", GroupName = "Session", Order = 3)]
        public bool UseEasternClock { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "FlattenAtSessionFilterEnd", GroupName = "Session", Order = 4)]
        public bool FlattenAtSessionFilterEnd { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseStopLoss", GroupName = "Trade risk", Order = 0)]
        public bool UseStopLoss { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "StopLossTicks", GroupName = "Trade risk", Order = 1)]
        public int StopLossTicks { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseTakeProfit", GroupName = "Trade risk", Order = 2)]
        public bool UseTakeProfit { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TakeProfitTicks", GroupName = "Trade risk", Order = 3)]
        public int TakeProfitTicks { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseTrailingStop", GroupName = "Trade risk", Order = 4)]
        public bool UseTrailingStop { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "TrailActivationTicks", GroupName = "Trade risk", Order = 5)]
        public int TrailActivationTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TrailStepTicks", GroupName = "Trade risk", Order = 6)]
        public int TrailStepTicks { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "TrailDistanceTicks", GroupName = "Trade risk", Order = 7, Description = "Zero uses TrailStepTicks as the distance.")]
        public int TrailDistanceTicks { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseDailyProfitTarget", GroupName = "Strategy risk", Order = 0)]
        public bool UseDailyProfitTarget { get; set; }

        [NinjaScriptProperty]
        [Range(double.Epsilon, double.MaxValue)]
        [Display(Name = "DailyProfitTarget", GroupName = "Strategy risk", Order = 1)]
        public double DailyProfitTarget { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseDailyStopLoss", GroupName = "Strategy risk", Order = 2)]
        public bool UseDailyStopLoss { get; set; }

        [NinjaScriptProperty]
        [Range(double.Epsilon, double.MaxValue)]
        [Display(Name = "DailyStopLoss", GroupName = "Strategy risk", Order = 3)]
        public double DailyStopLoss { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseMaxDailyTrades", GroupName = "Strategy risk", Order = 4)]
        public bool UseMaxDailyTrades { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MaxDailyTrades", GroupName = "Strategy risk", Order = 5)]
        public int MaxDailyTrades { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseDrawdownLimit", GroupName = "Strategy risk", Order = 6)]
        public bool UseDrawdownLimit { get; set; }

        [NinjaScriptProperty]
        [Range(double.Epsilon, 100.0)]
        [Display(Name = "MaxDrawdownPercent", GroupName = "Strategy risk", Order = 7)]
        public double MaxDrawdownPercent { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "StartingEquity", GroupName = "Strategy risk", Order = 8, Description = "Zero leaves the drawdown equity input unset.")]
        public double StartingEquity { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "OnMissingStartingEquity", GroupName = "Strategy risk", Order = 9)]
        public MissingInputAction OnMissingStartingEquity { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "RiskDay", GroupName = "Strategy risk", Order = 10)]
        public RiskDayBasis RiskDay { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "DrawdownResetPeriod", GroupName = "Strategy risk", Order = 11)]
        public DrawdownReset DrawdownResetPeriod { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "IncludeOpenPnlInDrawdown", GroupName = "Strategy risk", Order = 12)]
        public bool IncludeOpenPnlInDrawdown { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "DrawdownCheckedInPosition", GroupName = "Strategy risk", Order = 13, Description = "A reached limit is noticed only while a position is open (as the keyed build's runs show): the next entry still happens.")]
        public bool DrawdownCheckedInPosition { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "DrawdownStopsCrossExit", GroupName = "Strategy risk", Order = 14, Description = "A reached limit also stops the exit on the opposite cross; the session-close exit remains.")]
        public bool DrawdownStopsCrossExit { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "FlattenOnPnlLimit", GroupName = "Strategy risk", Order = 15)]
        public bool FlattenOnPnlLimit { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "CrossoverBars", Order = 1, GroupName = "0. Optimized version")]
        public int CrossoverBars { get; set; }

        #endregion
    }
}
