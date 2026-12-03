// ---- DEFAULTS: THE STUDY'S REFERENCE SETTINGS WITH ONE-CONTRACT SIZING (2026-12-01; no candidate qualified for the final comparison) ----
// NQ and MNQ: 30-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 30-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy96NQ (Strategy 96; the study's reference settings with one-contract sizing are its defaults: no candidate qualified for the final comparison).
// Test-machine reference: boxsrc/Strategies/ATS/Strategy96/Strategy96NQ.cs
// Archive source: downloads/gdrive/strategy96__1K3Y_AUCNa6V529wkW3Gp6oSTRDJ3RIWt/src/Strategies/Strategy96NQ.cs
// New settings and the literals they replace:
//   StopAtrMultiplier (the author's literal: 2.5) sets the protective stop multiplier
//   StopAtrPeriod (the author's literal: 14) for the primary ATR period for the protective stop
//   EntryCrossLookback (the author's literal: 1) for the lookback for the upward MACD cross
//   ExitCrossLookback (the author's literal: 1) for the lookback for the downward MACD cross
//   RegimeAtrPeriod (the author's literal: 14) for the secondary ATR period
//   RegimeFastEmaPeriod (the author's literal: 3) for the fast secondary EMA period
//   RegimeSlowEmaPeriod (the author's literal: 7) for the slow secondary EMA period
//   VwapSlopeBars (the author's literal: 3) sets the bars back for the secondary VWAP change
//   VwapSlopeDivisor (the author's literal: 3.0) for the divisor for the secondary VWAP change
//   RelativeVolumePeriod (the author's literal: 14) for the volume SMA period
//   RegimeWarmupBars (the author's literal: 30) for the minimum secondary bar index for classification
//   Regime3FirstAddBars (the author's literal: 2) for the first regime 3 streak threshold
//   Regime3FirstAddQty (the author's literal: 1) sets the contracts added at the first regime 3 threshold
//   Regime3SecondAddBars (the author's literal: 3) for the second regime 3 streak threshold
//   Regime3SecondAddQty (the author's literal: 2) sets the contracts above base at the second regime 3 threshold
//   Regime4AddBars (the author's literal: 2) for the regime 4 streak threshold
//   Regime4AddQty (the author's literal: 1) sets the contracts added at the regime 4 threshold
// The deviation bands of the indicator VWAPx are switched off in this copy (NumDeviations = 0): it would paint seven regions on every bar. The VWAP value is the same; no order changes.

#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Gui.Tools;
using NinjaTrader.NinjaScript;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript.Strategies;
using NinjaTrader.NinjaScript.Indicators;
#endregion

// Strategy96NQ – MACD long-only with 6-regime filter, dynamic sizing, 2.5×ATR protective stop
namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy96NQOptimized : Strategy
    {
        #region Parameters
        [NinjaScriptProperty, Range(1, int.MaxValue), Display(Name="BaseQty", Order=0, GroupName="Parameters")]
        public int BaseQty { get; set; } = 1;

        [NinjaScriptProperty, Range(1, 200), Display(Name="Fast", Order=1, GroupName="MACD")]
        public int Fast { get; set; } = 12;
        [NinjaScriptProperty, Range(2, 200), Display(Name="Slow", Order=2, GroupName="MACD")]
        public int Slow { get; set; } = 26;
        [NinjaScriptProperty, Range(1, 200), Display(Name="Smooth", Order=3, GroupName="MACD")]
        public int Smooth { get; set; } = 9;

        // Regime enable flags (optimisable)
        [NinjaScriptProperty, Display(Name="Enable Regime 0", GroupName="Regime", Order=10)] public bool Reg0 { get; set; } = false;
        [NinjaScriptProperty, Display(Name="Enable Regime 1", GroupName="Regime", Order=11)] public bool Reg1 { get; set; } = false;
        [NinjaScriptProperty, Display(Name="Enable Regime 2", GroupName="Regime", Order=12)] public bool Reg2 { get; set; } = false;
        [NinjaScriptProperty, Display(Name="Enable Regime 3", GroupName="Regime", Order=13)] public bool Reg3 { get; set; } = true;
        [NinjaScriptProperty, Display(Name="Enable Regime 4", GroupName="Regime", Order=14)] public bool Reg4 { get; set; } = true;
        [NinjaScriptProperty, Display(Name="Enable Regime 5", GroupName="Regime", Order=15)] public bool Reg5 { get; set; } = true;

        [NinjaScriptProperty]
        [Range(0.000001, double.MaxValue)]
        [Display(Name = "StopAtrMultiplier", Order = 1, GroupName = "0. Optimized version")]
        public double StopAtrMultiplier { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "StopAtrPeriod", Order = 2, GroupName = "0. Optimized version")]
        public int StopAtrPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "EntryCrossLookback", Order = 3, GroupName = "0. Optimized version")]
        public int EntryCrossLookback { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "ExitCrossLookback", Order = 4, GroupName = "0. Optimized version")]
        public int ExitCrossLookback { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RegimeAtrPeriod", Order = 5, GroupName = "0. Optimized version")]
        public int RegimeAtrPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RegimeFastEmaPeriod", Order = 6, GroupName = "0. Optimized version")]
        public int RegimeFastEmaPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RegimeSlowEmaPeriod", Order = 7, GroupName = "0. Optimized version")]
        public int RegimeSlowEmaPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, 14)]
        [Display(Name = "VwapSlopeBars", Order = 8, GroupName = "0. Optimized version")]
        public int VwapSlopeBars { get; set; }

        [NinjaScriptProperty]
        [Range(0.000001, double.MaxValue)]
        [Display(Name = "VwapSlopeDivisor", Order = 9, GroupName = "0. Optimized version")]
        public double VwapSlopeDivisor { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RelativeVolumePeriod", Order = 10, GroupName = "0. Optimized version")]
        public int RelativeVolumePeriod { get; set; }

        [NinjaScriptProperty]
        [Range(14, int.MaxValue)]
        [Display(Name = "RegimeWarmupBars", Order = 11, GroupName = "0. Optimized version")]
        public int RegimeWarmupBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Regime3FirstAddBars", Order = 12, GroupName = "0. Optimized version")]
        public int Regime3FirstAddBars { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "Regime3FirstAddQty", Order = 13, GroupName = "0. Optimized version")]
        public int Regime3FirstAddQty { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Regime3SecondAddBars", Order = 14, GroupName = "0. Optimized version")]
        public int Regime3SecondAddBars { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "Regime3SecondAddQty", Order = 15, GroupName = "0. Optimized version")]
        public int Regime3SecondAddQty { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Regime4AddBars", Order = 16, GroupName = "0. Optimized version")]
        public int Regime4AddBars { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "Regime4AddQty", Order = 17, GroupName = "0. Optimized version")]
        public int Regime4AddQty { get; set; }
        #endregion

        private MACD macd;

        // regime model constants
        private readonly double[] mu  = { 17.6, 0.1, 0.00, 2.10, 1.00 };
        private readonly double[] sig = { 10.4, 12.0, 0.08, 1.10, 0.60 };
        private readonly double[,] C = new double[6,5] {
            {  4.3, -0.5, -0.02, 1.1, 0.6 },
            {  7.1,  1.8,  0.03, 0.8, 0.9 },
            { 12.6, -3.2, -0.05, 1.4, 1.1 },
            { 19.9,  4.0,  0.08, 2.0, 1.4 },
            { 27.7, -6.4, -0.11, 3.0, 2.0 },
            { 43.2,  9.9,  0.22, 4.4, 2.7 }
        };

        private int currentRegime = -1;
        private int prevRegime = -1;
        private int streakBars = 0;
        private int liveQty;

        // indicators
        private ATR atr14Reg;
        private EMA ema3, ema7;
        private VWAPx vwap;
        private ATR atrTrade;           // ATR on primary series for stop calculation

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy96NQOptimized";
                Description = "OPTIMIZED version of the author's open-source ATS class Strategy96NQ (Strategy 96; the study's reference settings with one-contract sizing are its defaults: no candidate qualified for the final comparison).";
                Calculate = Calculate.OnBarClose;
                BarsRequiredToTrade = 50;
                IsExitOnSessionCloseStrategy = true;

                StopAtrMultiplier = 2.5;
                StopAtrPeriod = 14;
                EntryCrossLookback = 1;
                ExitCrossLookback = 1;
                RegimeAtrPeriod = 14;
                RegimeFastEmaPeriod = 3;
                RegimeSlowEmaPeriod = 7;
                VwapSlopeBars = 3;
                VwapSlopeDivisor = 3.0;
                RelativeVolumePeriod = 14;
                RegimeWarmupBars = 30;
                Regime3FirstAddBars = 2;
                Regime3FirstAddQty = 1;
                Regime3SecondAddBars = 3;
                Regime3SecondAddQty = 2;
                Regime4AddBars = 2;
                Regime4AddQty = 1;
                // ---- OPTIMIZED DEFAULTS (2026-12-01: the study's reference settings with one-contract sizing; none of the candidates compared improved on them). The lines above are the values this class started from. ----
                Regime3FirstAddQty = 0; Regime3SecondAddQty = 0; Regime4AddQty = 0;
            }
            else if (State == State.Configure)
            {
                AddDataSeries(BarsPeriodType.Minute, 30); // regime detection stream
            }
            else if (State == State.DataLoaded)
            {
                macd      = MACD(Fast, Slow, Smooth);
                atr14Reg  = ATR(BarsArray[1], RegimeAtrPeriod);
                ema3      = EMA(BarsArray[1], RegimeFastEmaPeriod);
                ema7      = EMA(BarsArray[1], RegimeSlowEmaPeriod);
                vwap      = VWAPx(BarsArray[1]);
                vwap.NumDeviations = 0;
                atrTrade  = ATR(StopAtrPeriod);                 // primary series ATR for stops
                liveQty   = BaseQty;
            }
        }

        // ----------------- regime detection (30‑min bars) -----------------
        private void UpdateRegime()
        {
            double atr        = atr14Reg[0];
            double emaGap     = ema3[0] - ema7[0];
            double vwapSlope  = (vwap[0] - vwap[VwapSlopeBars]) / VwapSlopeDivisor;
            double rangeComp  = (Highs[1][0] - Lows[1][0]) / atr;
            double relVol     = Volumes[1][0] / SMA(Volumes[1], RelativeVolumePeriod)[0];

            double[] x = { atr, emaGap, vwapSlope, rangeComp, relVol };
            int best = 0; double bestDist = double.MaxValue;
            for (int k = 0; k < 6; k++)
            {
                double d = 0;
                for (int j = 0; j < 5; j++)
                {
                    double z = (x[j] - mu[j]) / sig[j] - C[k, j];
                    d += z * z;
                }
                if (d < bestDist) { bestDist = d; best = k; }
            }
            currentRegime = best;

            // dynamic sizing based on regime streak
            if (currentRegime == prevRegime)
                streakBars++;
            else
                streakBars = 1;

            switch (currentRegime)
            {
                case 3:
                    liveQty = streakBars >= Regime3SecondAddBars ? BaseQty + Regime3SecondAddQty : (streakBars >= Regime3FirstAddBars ? BaseQty + Regime3FirstAddQty : BaseQty);
                    break;
                case 4:
                    liveQty = streakBars >= Regime4AddBars ? BaseQty + Regime4AddQty : BaseQty;
                    break;
                default:
                    liveQty = BaseQty;
                    break;
            }
            prevRegime = currentRegime;
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress == 1)
            {
                if (CurrentBars[1] < RegimeWarmupBars) return;
                UpdateRegime();
                return;
            }

            if (BarsInProgress != 0 || CurrentBars[0] < BarsRequiredToTrade || currentRegime == -1)
                return;

            bool[] enabled = { Reg0, Reg1, Reg2, Reg3, Reg4, Reg5 };
            if (!enabled[currentRegime]) return;

            bool crossUp   = CrossAbove(macd.Default, macd.Avg, EntryCrossLookback);
            bool crossDown = CrossBelow(macd.Default, macd.Avg, ExitCrossLookback);

            if (crossUp && Position.MarketPosition == MarketPosition.Flat)
            {
                // protective 2.5×ATR stop (primary series)
                double atrTicks = (atrTrade[0] / TickSize) * StopAtrMultiplier;
                SetStopLoss(CalculationMode.Ticks, atrTicks);
                EnterLong(liveQty, "MACDRegimeLong");
            }

            if (crossDown && Position.MarketPosition == MarketPosition.Long)
                ExitLong("MACDRegimeExit", "MACDRegimeLong");
        }
    }
}
