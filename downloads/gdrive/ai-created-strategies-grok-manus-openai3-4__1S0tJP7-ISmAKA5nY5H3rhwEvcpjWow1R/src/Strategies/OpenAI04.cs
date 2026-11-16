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

namespace NinjaTrader.NinjaScript.Strategies
{
    public class OpenAI04Reversed : Strategy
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
        #endregion

        private ATR atr;
        private VWAP vwap;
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
                Description                             = "Reversed intraday breakout strategy (OpenAI04) for NQ";
                Name                                    = "OpenAI04Reversed";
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
            }
            else if (State == State.Configure)
            {
                AddDataSeries(Data.BarsPeriodType.Minute, 5);
            }
            else if (State == State.DataLoaded)
            {
                atr   = ATR(AtrPeriod);
                vwap  = VWAP();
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
            if (now < 93000 || now > 160000)
                return;

            // Set opening range high/low once
            if (!orSet && now >= 93000 + OrWindowMinutes * 100)
            {
                orHigh = MAX(High, OrWindowMinutes)[0];
                orLow  = MIN(Low, OrWindowMinutes)[0];
                orSet  = true;
            }

            // Trade only between 9:30–11:30
            if (now >= 93000 && now <= 113000)
            {
                // Flat: check for entry
                if (Position.MarketPosition == MarketPosition.Flat)
                {
                    // REVERSED LOGIC: Short on breakout above high, Long on breakout below low
                    bool shortCond = Close[0] > orHigh && stoch.K[0] >= 50 && Close[0] > vwap[0];
                    bool longCond = Close[0] < orLow && stoch.K[0] <= 50 && Close[0] < vwap[0];

                    if (longCond)
                    {
                        double equity = Account.Get(AccountItem.CashValue, Currency.UsDollar);
                        double risk   = atr[0];
                        int qty       = risk > 0 ? (int)(equity * 0.005 / risk) : 0;
                        if (qty > 0)
                            EnterLong(qty, "LongEntry");
                    }
                    else if (shortCond)
                    {
                        double equity = Account.Get(AccountItem.CashValue, Currency.UsDollar);
                        double risk   = atr[0];
                        int qty       = risk > 0 ? (int)(equity * 0.005 / risk) : 0;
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