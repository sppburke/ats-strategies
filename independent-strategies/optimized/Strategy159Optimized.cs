// ---- OPTIMIZED DEFAULTS (2026-11-29) ----
// NQ and MNQ: 8-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 8-minute bars, and set VolatilityThreshold = 3.6.
// How they were chosen, and the results: README.md beside this file.
// OPTIMIZED version of the independent replica of ATS Strategy 159 (not the author's settings).
// Replica source: Strategy159Indep.cs
// New settings (replica literal defaults):
//   RSISmooth (3)
//   MACDFast (12)
//   MACDSlow (26)
//   MACDSmooth (9)
//   MomentumLevel (0.0)
//   ConfirmationBars (3)
//   TrendThreshold (0.6)
//   NoTradeZoneRatio (0.3)
//   BullishRSIThreshold (65)
//   BearishRSIThreshold (35)
//   ExtremeRSIHigh (90)
//   ExtremeRSILow (10)
//   MixedPredictiveThreshold (10.0)
//   MixedRSIOffset (10)
//   NonPositiveProfitFactor (0.1)
//   NoLossProfitFactor (10.0)
//   EmptyProfitFactor (1.0)
//   RangeSizeFactor (0.5)
//   HighVolatilitySizeFactor (0.5)
//   ExtremeRSISizeFactor (0.5)

// Strategy159Indep - independent NinjaScript reading of ATS Strategy 159 ("Thick Skin").
//
// Specification: the Strategy 159 post (2026-09-16, lines 86-115), the Strategy Analyzer
// parameter panel and standard-fill settings from the 2026-11-17 audit, and the publisher's
// open Strategy90.cs (lines 170-321, 323-498) as a related executable specification.
// No build internals were opened. Fixed readings were scored against headerless Strategy
// Analyzer exports. See FINDINGS_R2.md and analysis/replay.py for the round-two audit.

using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy159Optimized : Strategy
    {
        private const string TrendLong = "TrendLong";
        private const string TrendShort = "TrendShort";
        private const string RangeLong = "RangeLong";
        private const string RangeShort = "RangeShort";

        private enum Regime { Bullish, Bearish, Range, Mixed }

        private EMA fast;
        private EMA slow;
        private ATR atr;
        private RSI rsi;
        private Bollinger bands;
        private MACD macd;
        private MAX recentHigh;
        private MIN recentLow;

        private Regime regime;
        private Regime confirmed;
        private int confirmation;
        private double trendWeight;
        private int processedTrades;
        private string activeSignal;
        private string lastSubmittedSignal;
        private Regime lastSubmittedRegime;
        private readonly Queue<double> trendInTrend = new Queue<double>();
        private readonly Queue<double> trendInRange = new Queue<double>();
        private readonly Queue<double> rangeInTrend = new Queue<double>();
        private readonly Queue<double> rangeInRange = new Queue<double>();

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = "OPTIMIZED version of the independent replica of ATS Strategy 159 (not the author's settings). Independent Strategy 159 reading with a time-gated adaptive trend and range playbook.";
                Name = "Strategy159Optimized";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                IsFillLimitOnTouch = false;
                IncludeCommission = false;
                IncludeTradeHistoryInBacktest = true;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                Slippage = 0;
                StartBehavior = StartBehavior.WaitUntilFlat;
                TimeInForce = TimeInForce.Gtc;
                TraceOrders = false;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                BarsRequiredToTrade = 20;
                IsInstantiatedOnEachOptimizationIteration = true;

                RSISmooth = 3;
                MACDFast = 12;
                MACDSlow = 26;
                MACDSmooth = 9;
                MomentumLevel = 0.0;
                ConfirmationBars = 3;
                TrendThreshold = 0.6;
                NoTradeZoneRatio = 0.3;
                BullishRSIThreshold = 65;
                BearishRSIThreshold = 35;
                ExtremeRSIHigh = 90;
                ExtremeRSILow = 10;
                MixedPredictiveThreshold = 10.0;
                MixedRSIOffset = 10;
                NonPositiveProfitFactor = 0.1;
                NoLossProfitFactor = 10.0;
                EmptyProfitFactor = 1.0;
                RangeSizeFactor = 0.5;
                HighVolatilitySizeFactor = 0.5;
                ExtremeRSISizeFactor = 0.5;

                PredictiveFactor = 13;
                ShowOutputPanel = true;
                EnableTimeFilter = true;
                StartTime = 20000;
                EndTime = 50000;
                FlattenAtWindowEnd = true;
                RSIPeriod = 14;
                OverboughtLevel = 80;
                OversoldLevel = 20;
                BBPeriod = 73;
                BBStdDev = 20;
                ATRStopMultiplierRange = 5;
                PositionSizingAdjustmentFactor = 0.5;
                BasePositionSize = 1;
                MaxPositionSize = 3;
                BreakoutLookbackBars = 9;
                ATRStopMultiplierTrend = 5;
                LookbackPeriodForPerformance = 36;
                FastEMAPeriod = 20;
                SlowEMAPeriod = 50;
                ATRPeriod = 14;
                RegimeSlopeThreshold = 0.2;
                VolatilityThreshold = 18;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 8-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                MACDFast = 17; TrendThreshold = 1; ShowOutputPanel = false; StartTime = 83000; EndTime = 150000; MaxPositionSize = 1;
            }
            else if (State == State.DataLoaded)
            {
                fast = EMA(FastEMAPeriod);
                slow = EMA(SlowEMAPeriod);
                atr = ATR(ATRPeriod);
                rsi = RSI(RSIPeriod, RSISmooth);
                bands = Bollinger(BBStdDev, BBPeriod);
                macd = MACD(MACDFast, MACDSlow, MACDSmooth);
                recentHigh = MAX(High, BreakoutLookbackBars);
                recentLow = MIN(Low, BreakoutLookbackBars);
                regime = Regime.Bullish;
                confirmed = Regime.Mixed;
                confirmation = 0;
                trendWeight = 0.5;
                processedTrades = 0;
                activeSignal = null;
                lastSubmittedSignal = null;
                lastSubmittedRegime = Regime.Mixed;
                trendInTrend.Clear();
                trendInRange.Clear();
                rangeInTrend.Clear();
                rangeInRange.Clear();
            }
        }

        protected override void OnBarUpdate()
        {
            int warmup = Math.Max(BarsRequiredToTrade,
                Math.Max(BreakoutLookbackBars, Math.Max(SlowEMAPeriod, BBPeriod)));
            if (CurrentBar < warmup)
                return;

            RecordClosedTrades();
            if (Position.MarketPosition == MarketPosition.Flat)
                activeSignal = null;

            int clock = ToTime(Time[0]);
            if (EnableTimeFilter && !InsideWindow(clock))
            {
                if (FlattenAtWindowEnd && clock >= EndTime)
                    ExitPosition();
                return;
            }

            Regime previous = regime;
            double rsiValue = rsi[0];
            double volatility = atr[0];
            UpdateRegime(rsiValue);

            double price = Close[0];
            double middle = bands.Middle[0];
            double upper = bands.Upper[0];
            double lower = bands.Lower[0];
            double distance = (upper - lower) * NoTradeZoneRatio / 2.0;
            bool outsideZone = price < middle - distance || price > middle + distance;
            bool momentumUp = macd[0] > MomentumLevel && macd[0] > macd.Avg[0];
            bool momentumDown = macd[0] < MomentumLevel && macd[0] < macd.Avg[0];
            bool oversold = rsiValue < OversoldLevel;
            bool overbought = rsiValue > OverboughtLevel;
            int trend = 0;
            int range = 0;

            switch (regime)
            {
                case Regime.Bullish:
                    if (rsiValue < ExtremeRSIHigh && price > recentHigh[0] && momentumUp)
                        trend = 1;
                    break;
                case Regime.Bearish:
                    if (rsiValue > ExtremeRSILow && price < recentLow[0] && momentumDown)
                        trend = -1;
                    break;
                case Regime.Range:
                    if (outsideZone && oversold && price <= lower)
                        range = 1;
                    else if (outsideZone && overbought && price >= upper)
                        range = -1;
                    break;
                case Regime.Mixed:
                    if (PredictiveFactor <= MixedPredictiveThreshold)
                        break;
                    if (fast[0] > slow[0] && price > fast[0] && momentumUp)
                        trend = 1;
                    else if (fast[0] < slow[0] && price < fast[0] && momentumDown)
                        trend = -1;
                    if (oversold || (price < middle && rsiValue < OversoldLevel + MixedRSIOffset))
                        range = 1;
                    else if (overbought || (price > middle && rsiValue > OverboughtLevel - MixedRSIOffset))
                        range = -1;
                    break;
            }

            SubmitOrders(trend, range, rsiValue, volatility, price, middle);

            if (ShowOutputPanel && (previous != regime || CurrentBar % 20 == 0))
                Print(string.Format("{0} | {1} | Trend weight {2:F2} | RSI {3:F1} | ATR {4:F2}",
                    Time[0], regime, trendWeight, rsiValue, volatility));
        }

        private bool InsideWindow(int clock)
        {
            if (StartTime <= EndTime)
                return clock >= StartTime && clock < EndTime;
            return clock >= StartTime || clock < EndTime;
        }

        private void ExitPosition()
        {
            if (Position.MarketPosition == MarketPosition.Long)
                ExitLong();
            else if (Position.MarketPosition == MarketPosition.Short)
                ExitShort();
        }

        private void UpdateRegime(double rsiValue)
        {
            double trendFactor;
            double rangeFactor;
            if (regime == Regime.Mixed)
            {
                trendFactor = (ProfitFactor(trendInTrend) + ProfitFactor(trendInRange)) / 2.0;
                rangeFactor = (ProfitFactor(rangeInTrend) + ProfitFactor(rangeInRange)) / 2.0;
            }
            else
            {
                bool inRange = regime == Regime.Range;
                trendFactor = ProfitFactor(inRange ? trendInRange : trendInTrend);
                rangeFactor = ProfitFactor(inRange ? rangeInRange : rangeInTrend);
            }
            if (trendFactor <= 0)
                trendFactor = NonPositiveProfitFactor;
            if (rangeFactor <= 0)
                rangeFactor = NonPositiveProfitFactor;
            trendWeight = trendFactor / (trendFactor + rangeFactor);

            Regime tentative;
            if (trendWeight > TrendThreshold && rsiValue > BullishRSIThreshold)
                tentative = Regime.Bullish;
            else if (trendWeight > TrendThreshold && rsiValue < BearishRSIThreshold)
                tentative = Regime.Bearish;
            else
                tentative = rsiValue > OversoldLevel && rsiValue < OverboughtLevel
                    ? Regime.Range : Regime.Mixed;

            // A pending disagreement advances the same counter in the open source.
            // Saturation preserves comparisons and keeps the counter bounded.
            if (tentative != confirmed && confirmation >= ConfirmationBars)
            {
                confirmed = tentative;
                confirmation = 1;
            }
            else
            {
                confirmation = Math.Min(ConfirmationBars, confirmation + 1);
            }
            regime = confirmed;
        }

        private void RecordClosedTrades()
        {
            while (processedTrades < SystemPerformance.AllTrades.Count)
            {
                Trade trade = SystemPerformance.AllTrades[processedTrades++];
                if (lastSubmittedSignal == null)
                    continue;

                // The archive stores these tags on submission. On a same-bar reversal,
                // the pending order's tags are already present when the old trade closes.
                bool trend = lastSubmittedSignal == TrendLong || lastSubmittedSignal == TrendShort;
                Regime entryRegime = lastSubmittedRegime;
                Queue<double> bucket;
                if (trend)
                    bucket = entryRegime == Regime.Bullish || entryRegime == Regime.Bearish
                        ? trendInTrend : trendInRange;
                else
                    bucket = entryRegime == Regime.Range ? rangeInRange : rangeInTrend;

                bucket.Enqueue(trade.ProfitCurrency);
                if (bucket.Count > LookbackPeriodForPerformance)
                    bucket.Dequeue();
            }
        }

        private double ProfitFactor(Queue<double> outcomes)
        {
            double gains = 0;
            double losses = 0;
            foreach (double result in outcomes)
            {
                if (result > 0)
                    gains += result;
                else
                    losses -= result;
            }
            return losses > 0 ? gains / losses : gains > 0 ? NoLossProfitFactor : EmptyProfitFactor;
        }

        private void SubmitOrders(int trend, int range, double rsiValue, double volatility,
            double price, double middle)
        {
            if (trend == 0 && range == 0)
                return;

            double regimeScale = regime == Regime.Mixed ? PositionSizingAdjustmentFactor
                : regime == Regime.Range ? RangeSizeFactor : 1.0;
            double volatilityScale = (volatility > VolatilityThreshold ? HighVolatilitySizeFactor : 1.0)
                * (rsiValue > ExtremeRSIHigh || rsiValue < ExtremeRSILow ? ExtremeRSISizeFactor : 1.0);
            int total = Math.Max(1, (int)Math.Min(MaxPositionSize,
                Math.Ceiling(BasePositionSize * regimeScale) * volatilityScale));
            int trendSize = trend == 0 ? 0 : range == 0 ? total : (int)Math.Round(total * trendWeight);
            int rangeSize = range == 0 ? 0 : total - trendSize;

            string trendSignal = trend > 0 ? TrendLong : TrendShort;
            string rangeSignal = range > 0 ? RangeLong : RangeShort;
            lastSubmittedSignal = rangeSize > 0 ? rangeSignal : trendSignal;
            lastSubmittedRegime = regime;

            int currentSide = Position.MarketPosition == MarketPosition.Long ? 1
                : Position.MarketPosition == MarketPosition.Short ? -1 : 0;
            if (currentSide != 0 && (trend == -currentSide || range == -currentSide))
                ExitPosition();

            if (trendSize > 0 && trendSignal == activeSignal)
                SetProtection(trendSignal, trend, true, volatility, price, middle);
            if (rangeSize > 0 && rangeSignal == activeSignal)
                SetProtection(rangeSignal, range, false, volatility, price, middle);

            if (trendSize > 0 && trend != currentSide)
                EnterSignal(trendSignal, trend, trendSize, true, volatility, price, middle);
            else if (rangeSize > 0 && range != currentSide)
                EnterSignal(rangeSignal, range, rangeSize, false, volatility, price, middle);
        }

        private void EnterSignal(string signal, int side, int quantity, bool trend,
            double volatility, double price, double middle)
        {
            SetProtection(signal, side, trend, volatility, price, middle);
            activeSignal = signal;
            if (side > 0)
                EnterLong(quantity, signal);
            else
                EnterShort(quantity, signal);
        }

        private void SetProtection(string signal, int side, bool trend,
            double volatility, double price, double middle)
        {
            double multiple = trend ? ATRStopMultiplierTrend : ATRStopMultiplierRange;
            double anchor = trend ? price : (side > 0 ? bands.Lower[0] : bands.Upper[0]);
            double stop = Instrument.MasterInstrument.RoundToTickSize(anchor - side * multiple * volatility);
            SetStopLoss(signal, CalculationMode.Price, stop, false);
            if (!trend)
                SetProfitTarget(signal, CalculationMode.Price, Instrument.MasterInstrument.RoundToTickSize(middle));
        }

        #region Properties
        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RSISmooth", Order = 1, GroupName = "0. Optimized version")]
        public int RSISmooth { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MACDFast", Order = 2, GroupName = "0. Optimized version")]
        public int MACDFast { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MACDSlow", Order = 3, GroupName = "0. Optimized version")]
        public int MACDSlow { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MACDSmooth", Order = 4, GroupName = "0. Optimized version")]
        public int MACDSmooth { get; set; }

        [NinjaScriptProperty]
        [Range(double.MinValue, double.MaxValue)]
        [Display(Name = "MomentumLevel", Order = 5, GroupName = "0. Optimized version")]
        public double MomentumLevel { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "ConfirmationBars", Order = 6, GroupName = "0. Optimized version")]
        public int ConfirmationBars { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "TrendThreshold", Order = 7, GroupName = "0. Optimized version")]
        public double TrendThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "NoTradeZoneRatio", Order = 8, GroupName = "0. Optimized version")]
        public double NoTradeZoneRatio { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "BullishRSIThreshold", Order = 9, GroupName = "0. Optimized version")]
        public int BullishRSIThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "BearishRSIThreshold", Order = 10, GroupName = "0. Optimized version")]
        public int BearishRSIThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "ExtremeRSIHigh", Order = 11, GroupName = "0. Optimized version")]
        public int ExtremeRSIHigh { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "ExtremeRSILow", Order = 12, GroupName = "0. Optimized version")]
        public int ExtremeRSILow { get; set; }

        [NinjaScriptProperty]
        [Range(double.MinValue, double.MaxValue)]
        [Display(Name = "MixedPredictiveThreshold", Order = 13, GroupName = "0. Optimized version")]
        public double MixedPredictiveThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "MixedRSIOffset", Order = 14, GroupName = "0. Optimized version")]
        public int MixedRSIOffset { get; set; }

        [NinjaScriptProperty]
        [Range(double.Epsilon, double.MaxValue)]
        [Display(Name = "NonPositiveProfitFactor", Order = 15, GroupName = "0. Optimized version")]
        public double NonPositiveProfitFactor { get; set; }

        [NinjaScriptProperty]
        [Range(double.Epsilon, double.MaxValue)]
        [Display(Name = "NoLossProfitFactor", Order = 16, GroupName = "0. Optimized version")]
        public double NoLossProfitFactor { get; set; }

        [NinjaScriptProperty]
        [Range(double.Epsilon, double.MaxValue)]
        [Display(Name = "EmptyProfitFactor", Order = 17, GroupName = "0. Optimized version")]
        public double EmptyProfitFactor { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "RangeSizeFactor", Order = 18, GroupName = "0. Optimized version")]
        public double RangeSizeFactor { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "HighVolatilitySizeFactor", Order = 19, GroupName = "0. Optimized version")]
        public double HighVolatilitySizeFactor { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "ExtremeRSISizeFactor", Order = 20, GroupName = "0. Optimized version")]
        public double ExtremeRSISizeFactor { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "PredictiveFactor", Order = 1, GroupName = "General")]
        public double PredictiveFactor { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ShowOutputPanel", Order = 2, GroupName = "General")]
        public bool ShowOutputPanel { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableTimeFilter", Order = 3, GroupName = "General")]
        public bool EnableTimeFilter { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "StartTime", Order = 4, GroupName = "General")]
        public int StartTime { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "EndTime", Order = 5, GroupName = "General")]
        public int EndTime { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "FlattenAtWindowEnd", Order = 6, GroupName = "General")]
        public bool FlattenAtWindowEnd { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RSIPeriod", Order = 7, GroupName = "Range")]
        public int RSIPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "OverboughtLevel", Order = 8, GroupName = "Range")]
        public int OverboughtLevel { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "OversoldLevel", Order = 9, GroupName = "Range")]
        public int OversoldLevel { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "BBPeriod", Order = 10, GroupName = "Range")]
        public int BBPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "BBStdDev", Order = 11, GroupName = "Range")]
        public double BBStdDev { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "ATRStopMultiplierRange", Order = 12, GroupName = "Range")]
        public double ATRStopMultiplierRange { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "PositionSizingAdjustmentFactor", Order = 13, GroupName = "Risk")]
        public double PositionSizingAdjustmentFactor { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "BasePositionSize", Order = 14, GroupName = "Risk")]
        public int BasePositionSize { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MaxPositionSize", Order = 15, GroupName = "Risk")]
        public int MaxPositionSize { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "BreakoutLookbackBars", Order = 16, GroupName = "Trend")]
        public int BreakoutLookbackBars { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "ATRStopMultiplierTrend", Order = 17, GroupName = "Trend")]
        public double ATRStopMultiplierTrend { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "LookbackPeriodForPerformance", Order = 18, GroupName = "Regime")]
        public int LookbackPeriodForPerformance { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "FastEMAPeriod", Order = 19, GroupName = "Regime")]
        public int FastEMAPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "SlowEMAPeriod", Order = 20, GroupName = "Regime")]
        public int SlowEMAPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "ATRPeriod", Order = 21, GroupName = "Regime")]
        public int ATRPeriod { get; set; }

        // The archival raw EMA slope classifier is outside the effective regime decision.
        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "RegimeSlopeThreshold", Order = 22, GroupName = "Regime")]
        public double RegimeSlopeThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "VolatilityThreshold", Order = 23, GroupName = "Regime")]
        public double VolatilityThreshold { get; set; }
        #endregion
    }
}
