// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 27-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 27-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class OpenAI04Reversed (Strategy 101; not the author's settings).
// Reference: boxsrc/Strategies/ATS/AI_Created_Strategies_Grok_Manus_OpenAI3/OpenAI04.cs
// Archive: downloads/gdrive/ai-created-strategies-grok-manus-openai3-4__1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/src/Strategies/OpenAI04.cs
// SessionStartTime replaces 93000 (opening of the outer window, the range clock and the trade window).
// SessionEndTime replaces 160000 (inclusive end of the outer window).
// TradeWindowEndTime replaces 113000 (inclusive cutoff for entries and price exits).
// StochThreshold replaces 50 (stochastic K boundary shared by both entry directions).
// EquitySizingMinAtr replaces 0 (ATR must exceed this many price points to use cash-based sizing).
// EquityRiskFraction replaces 0.005 (fraction of cash value in both sizing calculations).
// FallbackQuantity replaces 0 (quantity when ATR does not exceed the sizing threshold).

#region Using declarations
using System;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using System.Linq;
using NinjaTrader.Cbi;
using NinjaTrader.Gui.Tools;
using NinjaTrader.NinjaScript;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript.Strategies;
using NinjaTrader.NinjaScript.Indicators;
using NinjaTrader.NinjaScript.DrawingTools;
#endregion

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class OpenAI04ReversedOptimized : Strategy
    {
        #region Properties
        [NinjaScriptProperty]
        [Range(1, 100)]
        [Display(Name = "ATR Period", Order = 1)]
        public int AtrPeriod { get; set; } = 10;

        [NinjaScriptProperty]
        [Range(1, 60)]
        [Display(Name = "Opening Range (min)", Order = 2)]
        public int OrWindowMinutes { get; set; } = 5;

        [NinjaScriptProperty]
        [Display(Name = "Profit Target Multiplier", Order = 3)]
        public double ProfitTargetMultiplier { get; set; } = 1.5;

        [NinjaScriptProperty]
        [Range(3, 21)]
        [Display(Name = "Stochastic K Period", Order = 4)]
        public int StochKPeriod { get; set; } = 14;
        
        [NinjaScriptProperty]
        [Range(1, 10)]
        [Display(Name = "Stochastic D Period", Order = 5)]
        public int StochDPeriod { get; set; } = 3;
        
        [NinjaScriptProperty]
        [Range(1, 10)]
        [Display(Name = "Stochastic Slowing", Order = 6)]
        public int StochSlowing { get; set; } = 3;

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "SessionStartTime", Order = 1, GroupName = "0. Optimized version")]
        public int SessionStartTime { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "SessionEndTime", Order = 2, GroupName = "0. Optimized version")]
        public int SessionEndTime { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "TradeWindowEndTime", Order = 3, GroupName = "0. Optimized version")]
        public int TradeWindowEndTime { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "StochThreshold", Order = 4, GroupName = "0. Optimized version")]
        public int StochThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "EquitySizingMinAtr", Order = 5, GroupName = "0. Optimized version")]
        public int EquitySizingMinAtr { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "EquityRiskFraction", Order = 6, GroupName = "0. Optimized version")]
        public double EquityRiskFraction { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "FallbackQuantity", Order = 7, GroupName = "0. Optimized version")]
        public int FallbackQuantity { get; set; }
        #endregion

        private ATR atr;
        private VWAPx vwap;
        private Stochastics stoch;
        private double orHigh;
        private double orLow;
        private bool orSet;
        private double stopPrice;
        private double targetPrice;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description                             = "OPTIMIZED version of the author's open-source ATS class OpenAI04Reversed (Strategy 101; not the author's settings). Reversed intraday breakout strategy for NQ.";
                Name                                    = "OpenAI04ReversedOptimized";
                Calculate                               = Calculate.OnBarClose;
                EntriesPerDirection                     = 1;
                EntryHandling                           = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy            = true;
                ExitOnSessionCloseSeconds               = 60;
                IsInstantiatedOnEachOptimizationIteration = false;
                
                // Initialize property defaults
                AtrPeriod = 10;
                OrWindowMinutes = 5;
                ProfitTargetMultiplier = 1.5;
                StochKPeriod = 14;
                StochDPeriod = 3;
                StochSlowing = 3;

                SessionStartTime = 93000;
                SessionEndTime = 160000;
                TradeWindowEndTime = 113000;
                StochThreshold = 50;
                EquitySizingMinAtr = 0;
                EquityRiskFraction = 0.005;
                FallbackQuantity = 0;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 27-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                AtrPeriod = 14; OrWindowMinutes = 2; StochThreshold = 65; EquitySizingMinAtr = 1000000; EquityRiskFraction = 0;
                FallbackQuantity = 1;
            }
            else if (State == State.Configure)
            {
                AddDataSeries(Data.BarsPeriodType.Minute, 5);
            }
            else if (State == State.DataLoaded)
            {
                atr   = ATR(AtrPeriod);
                vwap  = VWAPx();
                stoch = Stochastics(StochKPeriod, StochDPeriod, StochSlowing);
                orSet = false;
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0)
                return;

            // Only RTH: 9:30–16:00
            int now = ToTime(Time[0]);
            if (now < SessionStartTime || now > SessionEndTime)
                return;

            // Set opening range high/low once
            if (!orSet && now >= SessionStartTime + OrWindowMinutes * 100)
            {
                orHigh = MAX(High, OrWindowMinutes)[0];
                orLow  = MIN(Low, OrWindowMinutes)[0];
                orSet  = true;
            }

            // Trade only between 9:30–11:30
            if (now >= SessionStartTime && now <= TradeWindowEndTime)
            {
                // Flat: check for entry
                if (Position.MarketPosition == MarketPosition.Flat)
                {
                    // REVERSED LOGIC: Short on breakout above high, Long on breakout below low
                    bool shortCond = Close[0] > orHigh && stoch.K[0] >= StochThreshold && Close[0] > vwap[0];
                    bool longCond = Close[0] < orLow && stoch.K[0] <= StochThreshold && Close[0] < vwap[0];

                    if (longCond)
                    {
                        double equity = Account.Get(AccountItem.CashValue, Currency.UsDollar);
                        double risk   = atr[0];
                        int qty       = risk > EquitySizingMinAtr ? (int)(equity * EquityRiskFraction / risk) : FallbackQuantity;
                        if (qty > 0)
                            EnterLong(qty, "LongEntry");
                    }
                    else if (shortCond)
                    {
                        double equity = Account.Get(AccountItem.CashValue, Currency.UsDollar);
                        double risk   = atr[0];
                        int qty       = risk > EquitySizingMinAtr ? (int)(equity * EquityRiskFraction / risk) : FallbackQuantity;
                        if (qty > 0)
                            EnterShort(qty, "ShortEntry");
                    }
                }
                else if (Position.MarketPosition == MarketPosition.Long)
                {
                    // REVERSED STOP/TARGET PLACEMENT
                    if (High[0] >= stopPrice)
                        ExitLong("LongStop", "LongEntry");
                    else if (Low[0] <= targetPrice)
                        ExitLong("LongTarget", "LongEntry");
                }
                else if (Position.MarketPosition == MarketPosition.Short)
                {
                    // REVERSED STOP/TARGET PLACEMENT
                    if (Low[0] <= stopPrice)
                        ExitShort("ShortStop", "ShortEntry");
                    else if (High[0] >= targetPrice)
                        ExitShort("ShortTarget", "ShortEntry");
                }
            }
        }

        protected override void OnExecutionUpdate(Execution execution, string executionId, double price, int quantity,
            MarketPosition marketPosition, string orderId, DateTime time)
        {
            if (execution.Order != null && execution.Order.Name == "LongEntry" && execution.Order.OrderState == OrderState.Filled)
            {
                // REVERSED: Stop is above entry, Target is below entry
                stopPrice   = price + atr[0];
                targetPrice = price - ProfitTargetMultiplier * atr[0];
            }
            else if (execution.Order != null && execution.Order.Name == "ShortEntry" && execution.Order.OrderState == OrderState.Filled)
            {
                // REVERSED: Stop is below entry, Target is above entry
                stopPrice   = price - atr[0];
                targetPrice = price + ProfitTargetMultiplier * atr[0];
            }
        }
    }
}