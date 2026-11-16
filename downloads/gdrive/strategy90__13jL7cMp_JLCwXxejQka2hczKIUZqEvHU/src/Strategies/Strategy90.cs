#region Using declarations
using System;
using System.Collections.Generic;
using System.Linq;
using System.ComponentModel.DataAnnotations;  // For Display and Range attributes
using NinjaTrader.Cbi;                      // For MarketPosition, Position, Trade
using NinjaTrader.Gui;
using NinjaTrader.Gui.Chart;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
using System.Windows.Media;
#endregion

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy90 : Strategy
    {
        // *** Input Parameters ***
        [NinjaScriptProperty]
        [Range(1, 200)]
        [Display(Name = "FastEMAPeriod", Order = 1, GroupName = "Parameters")]
        public int FastEMAPeriod { get; set; } = 20;

        [NinjaScriptProperty]
        [Range(1, 200)]
        [Display(Name = "SlowEMAPeriod", Order = 2, GroupName = "Parameters")]
        public int SlowEMAPeriod { get; set; } = 50;

        [NinjaScriptProperty]
        [Display(Name = "ATRPeriod", Order = 3, GroupName = "Parameters")]
        public int ATRPeriod { get; set; } = 14;

        [NinjaScriptProperty]
        [Display(Name = "RegimeSlopeThreshold", Order = 4, GroupName = "Parameters")]
        public double RegimeSlopeThreshold { get; set; } = 0.2;

        [NinjaScriptProperty]
        [Display(Name = "VolatilityThreshold", Order = 5, GroupName = "Parameters")]
        public double VolatilityThreshold { get; set; } = 18;

        [NinjaScriptProperty]
        [Display(Name = "BreakoutLookbackBars", Order = 6, GroupName = "Trend Params")]
        public int BreakoutLookbackBars { get; set; } = 9;

        [NinjaScriptProperty]
        [Display(Name = "ATRStopMultiplierTrend", Order = 7, GroupName = "Trend Params")]
        public double ATRStopMultiplierTrend { get; set; } = 5.0;

        [NinjaScriptProperty]
        [Display(Name = "RSIPeriod", Order = 8, GroupName = "Range Params")]
        public int RSIPeriod { get; set; } = 14;

        [NinjaScriptProperty]
        [Display(Name = "OverboughtLevel", Order = 9, GroupName = "Range Params")]
        public int OverboughtLevel { get; set; } = 80;

        [NinjaScriptProperty]
        [Display(Name = "OversoldLevel", Order = 10, GroupName = "Range Params")]
        public int OversoldLevel { get; set; } = 20;

        [NinjaScriptProperty]
        [Display(Name = "BBPeriod", Order = 11, GroupName = "Range Params")]
        public int BBPeriod { get; set; } = 73;

        [NinjaScriptProperty]
        [Display(Name = "BBStdDev", Order = 12, GroupName = "Range Params")]
        public double BBStdDev { get; set; } = 20.0;

        [NinjaScriptProperty]
        [Display(Name = "ATRStopMultiplierRange", Order = 13, GroupName = "Range Params")]
        public double ATRStopMultiplierRange { get; set; } = 5.0;

        [NinjaScriptProperty]
        [Display(Name = "LookbackPeriodForPerformance", Order = 14, GroupName = "Weighting")]
        public int LookbackPeriodForPerformance { get; set; } = 36;

        [NinjaScriptProperty]
        [Display(Name = "PositionSizingAdjustmentFactor", Order = 15, GroupName = "Risk")]
        public double PositionSizingAdjustmentFactor { get; set; } = 0.5;

        [NinjaScriptProperty]
        [Display(Name = "BasePositionSize", Order = 16, GroupName = "Risk")]
        public int BasePositionSize { get; set; } = 1;

        [NinjaScriptProperty]
        [Display(Name = "MaxPositionSize", Order = 17, GroupName = "Risk")]
        public int MaxPositionSize { get; set; } = 3;

        [NinjaScriptProperty]
        [Display(Name = "PredictiveFactor", Order = 18, GroupName = "General")]
        public double PredictiveFactor { get; set; } = 13.0;

        [NinjaScriptProperty]
        [Display(Name = "ShowOutputPanel", Order = 19, GroupName = "General")]
        public bool ShowOutputPanel { get; set; } = true;

        // Additional updated parameters
        private double NoTradeZoneRatio = 0.3; 
        private double RangePositionSizeFactor = 0.5;
        private double RangeTighterStopMultiplier = 3.0; 
        private double RangeShorterTargetFactor = 0.5;

        // *** Internal Variables ***
        private EMA fastEMA;
        private EMA slowEMA;
        private ATR atr;
        private RSI rsi;
        private Bollinger bb;
        private MACD macd;

        private enum RegimeType { TrendingBullish, TrendingBearish, Range, Mixed }
        private RegimeType CurrentRegime;

        private List<double> trendTradesTrending = new List<double>();
        private List<double> trendTradesRange = new List<double>();
        private List<double> rangeTradesTrending = new List<double>();
        private List<double> rangeTradesRange = new List<double>();

        private double TrendWeight;
        private double RangeWeight;

        private double lastEntryPrice;
        private string lastSignalType;
        private RegimeType entryRegimeForLastTrade;

        private MarketPosition lastMarketPosition = MarketPosition.Flat;

        // Updated confirmation logic
        private RegimeType prevRegime;
        private int confirmationBars = 0;
        private double TREND_THRESHOLD = 0.60;
        private int CONFIRMATION_REQUIRED = 5; // Increased from 3 to 5 for more stability
        private int RSI_BULLISH_THRESHOLD = 65;
        private int RSI_BEARISH_THRESHOLD = 35;
        private int PrintInterval = 20; // print less frequently

        // UPDATED: Add a factor to scale position size based on volatility and RSI extremes
        private double VolatilityAdaptiveFactor = 1.0;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy90 - Fully Updated";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                IsInstantiatedOnEachOptimizationIteration = false;
            }
            else if (State == State.DataLoaded)
            {
                fastEMA = EMA(FastEMAPeriod);
                slowEMA = EMA(SlowEMAPeriod);
                atr = ATR(ATRPeriod);
                rsi = RSI(RSIPeriod, 3);
                bb = Bollinger(BBStdDev, BBPeriod);
                macd = MACD(12, 26, 9);

                AddChartIndicator(fastEMA);
                AddChartIndicator(slowEMA);
                AddChartIndicator(rsi);
                AddChartIndicator(bb);
                AddChartIndicator(macd);
                AddChartIndicator(atr);

                prevRegime = RegimeType.Mixed;
                confirmationBars = 0;
            }
        }

        protected override void OnBarUpdate()
        {
            if (CurrentBar < Math.Max(SlowEMAPeriod, BBPeriod))
                return;

            RegimeType rawRegime = DetectRawRegime();
            UpdateProbabilisticWeights();
            RegimeType tentativeRegime = DetermineTentativeRegime();

            // Confirmation and hysteresis logic
            if (tentativeRegime == prevRegime)
                confirmationBars++;
            else
            {
                if (confirmationBars >= CONFIRMATION_REQUIRED)
                {
                    prevRegime = tentativeRegime;
                    confirmationBars = 1;
                }
                else
                    confirmationBars++;
                tentativeRegime = prevRegime;
            }

            bool regimeChanged = (CurrentRegime != tentativeRegime);
            CurrentRegime = tentativeRegime;

            double currentATR = atr[0];
            double rsiValue = rsi[0];

            // Adjust position sizes based on RSI and volatility
            VolatilityAdaptiveFactor = 1.0;
            if (currentATR > VolatilityThreshold) VolatilityAdaptiveFactor = 0.5; 
            if (rsiValue > 90 || rsiValue < 10) VolatilityAdaptiveFactor *= 0.5; 

            bool trendLongSignal = false;
            bool trendShortSignal = false;
            bool rangeLongSignal = false;
            bool rangeShortSignal = false;

            switch (CurrentRegime)
            {
                case RegimeType.TrendingBullish:
                    if (rsiValue < 90) // Avoid entering if RSI extremely high
                        trendLongSignal = CheckTrendLongSignal();
                    break;
                case RegimeType.TrendingBearish:
                    if (rsiValue > 10) // Avoid entering if RSI extremely low
                        trendShortSignal = CheckTrendShortSignal();
                    break;
                case RegimeType.Range:
                    rangeLongSignal = CheckRangeLongSignal();
                    rangeShortSignal = CheckRangeShortSignal();
                    break;
                case RegimeType.Mixed:
                    // In mixed conditions, be more cautious
                    if (PredictiveFactor > 10 && rsiValue > OversoldLevel && rsiValue < OverboughtLevel)
                    {
                        if (fastEMA[0] > slowEMA[0]) trendLongSignal = CheckTrendLongSignal(true);
                        else if (fastEMA[0] < slowEMA[0]) trendShortSignal = CheckTrendShortSignal(true);
                        rangeLongSignal = CheckRangeLongSignal(true);
                        rangeShortSignal = CheckRangeShortSignal(true);
                    }
                    break;
            }

            ExecuteTrades(trendLongSignal, trendShortSignal, rangeLongSignal, rangeShortSignal);

            if (ShowOutputPanel && ((CurrentBar % PrintInterval == 0) || regimeChanged))
                PrintCondensedOutput();
        }

        private RegimeType DetectRawRegime()
        {
            double fastSlope = (fastEMA[0] - fastEMA[1]) / Instrument.MasterInstrument.PointValue;
            double slowSlope = (slowEMA[0] - slowEMA[1]) / Instrument.MasterInstrument.PointValue;
            double currentATR = atr[0];

            bool bullishTrend = fastEMA[0] > slowEMA[0] && fastSlope > RegimeSlopeThreshold && slowSlope > 0;
            bool bearishTrend = fastEMA[0] < slowEMA[0] && fastSlope < -RegimeSlopeThreshold && slowSlope < 0;

            bool flatMA = Math.Abs(slowSlope) < RegimeSlopeThreshold / 2.0 && Math.Abs(fastSlope) < RegimeSlopeThreshold;
            bool inBands = Close[0] < bb.Upper[0] && Close[0] > bb.Lower[0] && currentATR < VolatilityThreshold;

            if (bullishTrend) return RegimeType.TrendingBullish;
            else if (bearishTrend) return RegimeType.TrendingBearish;
            else if (flatMA && inBands && rsi[0] > OversoldLevel && rsi[0] < OverboughtLevel)
                return RegimeType.Range;
            else return RegimeType.Mixed;
        }

        private RegimeType DetermineTentativeRegime()
        {
            double rsi_value = rsi[0];
            double tw = TrendWeight;

            if (tw > TREND_THRESHOLD && rsi_value > RSI_BULLISH_THRESHOLD)
                return RegimeType.TrendingBullish;
            else if (tw > TREND_THRESHOLD && rsi_value < RSI_BEARISH_THRESHOLD)
                return RegimeType.TrendingBearish;
            else
            {
                if (rsi_value > OversoldLevel && rsi_value < OverboughtLevel)
                    return RegimeType.Range;
                else
                    return RegimeType.Mixed;
            }
        }

        private bool CheckTrendLongSignal(bool predictive = false)
        {
            double recentHigh = MAX(High, BreakoutLookbackBars)[0];
            bool macdConfirm = macd.Avg[0] < macd[0] && macd[0] > 0;
            return predictive ? (Close[0] > fastEMA[0] && macdConfirm) : (Close[0] > recentHigh && macdConfirm);
        }

        private bool CheckTrendShortSignal(bool predictive = false)
        {
            double recentLow = MIN(Low, BreakoutLookbackBars)[0];
            bool macdConfirm = macd.Avg[0] > macd[0] && macd[0] < 0;
            return predictive ? (Close[0] < fastEMA[0] && macdConfirm) : (Close[0] < recentLow && macdConfirm);
        }

        private bool IsInNoTradeZone()
        {
            double mid = bb.Middle[0];
            double upper = bb.Upper[0];
            double lower = bb.Lower[0];
            double zoneSize = (upper - lower) * NoTradeZoneRatio;
            double zoneHigh = mid + zoneSize / 2.0;
            double zoneLow = mid - zoneSize / 2.0;

            return Close[0] >= zoneLow && Close[0] <= zoneHigh;
        }

        private bool CheckRangeLongSignal(bool predictive = false)
        {
            if (IsInNoTradeZone()) return false;
            bool oversold = rsi[0] < OversoldLevel;
            bool nearLowerBand = Close[0] <= bb.Lower[0];
            return predictive ? (oversold || (Close[0] < bb.Middle[0] && rsi[0] < (OversoldLevel + 10))) && !IsInNoTradeZone()
                              : oversold && nearLowerBand && !IsInNoTradeZone();
        }

        private bool CheckRangeShortSignal(bool predictive = false)
        {
            if (IsInNoTradeZone()) return false;
            bool overbought = rsi[0] > OverboughtLevel;
            bool nearUpperBand = Close[0] >= bb.Upper[0];
            return predictive ? (overbought || (Close[0] > bb.Middle[0] && rsi[0] > (OverboughtLevel - 10))) && !IsInNoTradeZone()
                              : overbought && nearUpperBand && !IsInNoTradeZone();
        }

        private void UpdateProbabilisticWeights()
        {
            double trendPfTrending = ComputeProfitFactor(trendTradesTrending);
            double rangePfTrending = ComputeProfitFactor(rangeTradesTrending);
            double trendPfRange = ComputeProfitFactor(trendTradesRange);
            double rangePfRange = ComputeProfitFactor(rangeTradesRange);

            double tpf;
            double rpf;

            if (CurrentRegime == RegimeType.TrendingBullish || CurrentRegime == RegimeType.TrendingBearish)
            {
                tpf = trendPfTrending > 0 ? trendPfTrending : 0.1;
                rpf = rangePfTrending > 0 ? rangePfTrending : 0.1;
            }
            else if (CurrentRegime == RegimeType.Range)
            {
                tpf = trendPfRange > 0 ? trendPfRange : 0.1;
                rpf = rangePfRange > 0 ? rangePfRange : 0.1;
            }
            else
            {
                tpf = (ComputeProfitFactor(trendTradesTrending) + ComputeProfitFactor(trendTradesRange)) / 2.0;
                rpf = (ComputeProfitFactor(rangeTradesTrending) + ComputeProfitFactor(rangeTradesRange)) / 2.0;
                if (tpf <= 0) tpf = 0.1;
                if (rpf <= 0) rpf = 0.1;
            }

            double sum = tpf + rpf;
            TrendWeight = tpf / sum;
            RangeWeight = rpf / sum;

            // If Trend PF < 1 for a while or Range PF < 1, consider adjusting:
            // This could be integrated if needed
        }

        private double ComputeProfitFactor(List<double> trades)
        {
            if (trades.Count == 0) return 1.0;
            double gains = trades.Where(x => x > 0).Sum();
            double losses = Math.Abs(trades.Where(x => x < 0).Sum());
            if (losses == 0) return gains > 0 ? 10.0 : 1.0; 
            return gains / losses;
        }

        private int DeterminePositionSize()
        {
            int totalSize = BasePositionSize;

            if (CurrentRegime == RegimeType.Mixed)
                totalSize = (int)Math.Ceiling(BasePositionSize * PositionSizingAdjustmentFactor);
            else if (CurrentRegime == RegimeType.Range)
                totalSize = (int)Math.Ceiling(BasePositionSize * RangePositionSizeFactor);

            totalSize = (int)(totalSize * VolatilityAdaptiveFactor);
            totalSize = Math.Max(1, totalSize);
            totalSize = Math.Min(totalSize, MaxPositionSize);
            return totalSize;
        }

        private void ExecuteTrades(bool trendLong, bool trendShort, bool rangeLong, bool rangeShort)
        {
            int totalSize = DeterminePositionSize();

            int signalsCount = 0;
            if (trendLong || trendShort) signalsCount++;
            if (rangeLong || rangeShort) signalsCount++;

            if (signalsCount == 0) return; 

            double tw = TrendWeight;
            double rw = RangeWeight;
            int finalTrendSize = 0;
            int finalRangeSize = 0;

            if (signalsCount == 1)
            {
                if (trendLong || trendShort) finalTrendSize = totalSize;
                if (rangeLong || rangeShort) finalRangeSize = totalSize;
            }
            else
            {
                finalTrendSize = (int)Math.Round(totalSize * tw);
                finalRangeSize = totalSize - finalTrendSize;
            }

            double currentAtr = atr[0];
            lastEntryPrice = Close[0];

            if ((trendLong || rangeLong) && Position.MarketPosition == MarketPosition.Short)
                ExitShort();
            if ((trendShort || rangeShort) && Position.MarketPosition == MarketPosition.Long)
                ExitLong();

            // Trend Trades
            if (trendLong && finalTrendSize > 0)
            {
                double stopLevel = lastEntryPrice - currentAtr * ATRStopMultiplierTrend;
                SetStopLoss("TrendLong", CalculationMode.Price, stopLevel, false);
                EnterLong(finalTrendSize, "TrendLong");
                lastSignalType = "Trend";
                entryRegimeForLastTrade = CurrentRegime;
            }
            else if (trendShort && finalTrendSize > 0)
            {
                double stopLevel = lastEntryPrice + currentAtr * ATRStopMultiplierTrend;
                SetStopLoss("TrendShort", CalculationMode.Price, stopLevel, false);
                EnterShort(finalTrendSize, "TrendShort");
                lastSignalType = "Trend";
                entryRegimeForLastTrade = CurrentRegime;
            }

            // Range Trades
            if (rangeLong && finalRangeSize > 0)
            {
                double stopLevel = bb.Lower[0] - currentAtr * RangeTighterStopMultiplier;
                double targetLevel = bb.Middle[0] + (bb.Upper[0] - bb.Middle[0]) * RangeShorterTargetFactor;

                SetStopLoss("RangeLong", CalculationMode.Price, stopLevel, false);
                SetProfitTarget("RangeLong", CalculationMode.Price, targetLevel);

                EnterLong(finalRangeSize, "RangeLong");
                lastSignalType = "Range";
                entryRegimeForLastTrade = CurrentRegime;
            }
            else if (rangeShort && finalRangeSize > 0)
            {
                double stopLevel = bb.Upper[0] + currentAtr * RangeTighterStopMultiplier;
                double targetLevel = bb.Middle[0] - (bb.Middle[0] - bb.Lower[0]) * RangeShorterTargetFactor;

                SetStopLoss("RangeShort", CalculationMode.Price, stopLevel, false);
                SetProfitTarget("RangeShort", CalculationMode.Price, targetLevel);

                EnterShort(finalRangeSize, "RangeShort");
                lastSignalType = "Range";
                entryRegimeForLastTrade = CurrentRegime;
            }
        }

        protected override void OnPositionUpdate(Position position, double averagePrice, int quantity, MarketPosition marketPosition)
        {
            if (lastMarketPosition != MarketPosition.Flat && marketPosition == MarketPosition.Flat)
            {
                if (SystemPerformance.AllTrades.Count > 0)
                {
                    Trade lastTrade = SystemPerformance.AllTrades[SystemPerformance.AllTrades.Count - 1];
                    double tradePnl = lastTrade.ProfitCurrency;
                    switch (lastSignalType)
                    {
                        case "Trend":
                            if (entryRegimeForLastTrade == RegimeType.TrendingBullish || entryRegimeForLastTrade == RegimeType.TrendingBearish)
                                AddTradeResult(trendTradesTrending, tradePnl);
                            else
                                AddTradeResult(trendTradesRange, tradePnl);
                            break;
                        case "Range":
                            if (entryRegimeForLastTrade == RegimeType.Range)
                                AddTradeResult(rangeTradesRange, tradePnl);
                            else
                                AddTradeResult(rangeTradesTrending, tradePnl);
                            break;
                    }
                }

                if (ShowOutputPanel)
                    PrintCondensedOutput();
            }
            lastMarketPosition = marketPosition;
        }

        private void AddTradeResult(List<double> tradeList, double pnl)
        {
            tradeList.Add(pnl);
            while (tradeList.Count > LookbackPeriodForPerformance)
                tradeList.RemoveAt(0);
        }

        private void PrintCondensedOutput()
        {
            double tpfTrend = ComputeProfitFactor(trendTradesTrending);
            double rpfTrend = ComputeProfitFactor(rangeTradesTrending);
            double tpfRange = ComputeProfitFactor(trendTradesRange);
            double rpfRange = ComputeProfitFactor(rangeTradesRange);

            double avgTrendPF = (tpfTrend + tpfRange) / 2.0;
            double avgRangePF = (rpfTrend + rpfRange) / 2.0;

            Print(
                $"Bar:{CurrentBar} | Regime:{CurrentRegime} | TW:{TrendWeight:F2} RW:{RangeWeight:F2} | " +
                $"PF(T):{avgTrendPF:F2} PF(R):{avgRangePF:F2} | RSI:{rsi[0]:F1} ATR:{atr[0]:F2}"
            );

            if ((CurrentRegime == RegimeType.TrendingBullish || CurrentRegime == RegimeType.TrendingBearish) && avgTrendPF < 1.0)
                Print("Suggestion: Trend PF < 1.0, consider adjusting parameters.");
            else if (CurrentRegime == RegimeType.Range && avgRangePF < 1.0)
                Print("Suggestion: Range PF < 1.0, consider adjusting parameters.");
        }
    }
}
