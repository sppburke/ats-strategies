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
namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy96NQ : Strategy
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
        private VWAP vwap;
        private ATR atrTrade;           // ATR on primary series for stop calculation

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy96NQ";
                Calculate = Calculate.OnBarClose;
                BarsRequiredToTrade = 50;
                IsExitOnSessionCloseStrategy = true;
            }
            else if (State == State.Configure)
            {
                AddDataSeries(BarsPeriodType.Minute, 30); // regime detection stream
            }
            else if (State == State.DataLoaded)
            {
                macd      = MACD(Fast, Slow, Smooth);
                atr14Reg  = ATR(BarsArray[1], 14);
                ema3      = EMA(BarsArray[1], 3);
                ema7      = EMA(BarsArray[1], 7);
                vwap      = VWAP(BarsArray[1]);
                atrTrade  = ATR(14);                 // primary series ATR for stops
                liveQty   = BaseQty;
            }
        }

        // ----------------- regime detection (30‑min bars) -----------------
        private void UpdateRegime()
        {
            double atr        = atr14Reg[0];
            double emaGap     = ema3[0] - ema7[0];
            double vwapSlope  = (vwap[0] - vwap[3]) / 3.0;
            double rangeComp  = (Highs[1][0] - Lows[1][0]) / atr;
            double relVol     = Volumes[1][0] / SMA(Volumes[1], 14)[0];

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
                    liveQty = streakBars >= 3 ? BaseQty + 2 : (streakBars >= 2 ? BaseQty + 1 : BaseQty);
                    break;
                case 4:
                    liveQty = streakBars >= 2 ? BaseQty + 1 : BaseQty;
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
                if (CurrentBars[1] < 30) return;
                UpdateRegime();
                return;
            }

            if (BarsInProgress != 0 || CurrentBars[0] < BarsRequiredToTrade || currentRegime == -1)
                return;

            bool[] enabled = { Reg0, Reg1, Reg2, Reg3, Reg4, Reg5 };
            if (!enabled[currentRegime]) return;

            bool crossUp   = CrossAbove(macd.Default, macd.Avg, 1);
            bool crossDown = CrossBelow(macd.Default, macd.Avg, 1);

            if (crossUp && Position.MarketPosition == MarketPosition.Flat)
            {
                // protective 2.5×ATR stop (primary series)
                double atrTicks = (atrTrade[0] / TickSize) * 2.5;
                SetStopLoss(CalculationMode.Ticks, atrTicks);
                EnterLong(liveQty, "MACDRegimeLong");
            }

            if (crossDown && Position.MarketPosition == MarketPosition.Long)
                ExitLong("MACDRegimeExit", "MACDRegimeLong");
        }
    }
}
