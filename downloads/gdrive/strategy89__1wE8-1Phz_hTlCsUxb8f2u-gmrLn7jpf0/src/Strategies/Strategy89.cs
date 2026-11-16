#region Using declarations
using System;
using NinjaTrader.Cbi;
using NinjaTrader.Gui.Tools;
using NinjaTrader.NinjaScript;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript.Strategies;
using NinjaTrader.NinjaScript.Indicators;
using NinjaTrader.NinjaScript.DrawingTools;
using System.Windows.Media;
using System.ComponentModel.DataAnnotations;
#endregion

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy89 : Strategy
    {
        // Input parameters
        private double atrMultiplier = 1.0; // Stop distance based on ATR
        private int emaPeriod = 21; // EMA period
        private int tickChartInterval = 100; // Tick interval for entries

        private EMA emaTrend;
        private ATR atrVolatility;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = "Tick-based scalping strategy for NQ futures with limit orders.";
                Name = "Strategy89";
                Calculate = Calculate.OnEachTick;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
            }
            else if (State == State.Configure)
            {
                AddDataSeries(Data.BarsPeriodType.Tick, tickChartInterval); // Add tick-based data series
                AddDataSeries(Data.BarsPeriodType.Minute, 5); // Add 5-minute data series for trend confirmation
            }
            else if (State == State.DataLoaded)
            {
                emaTrend = EMA(BarsArray[1], emaPeriod); // EMA on 5-minute chart
                atrVolatility = ATR(BarsArray[0], 14); // ATR on tick chart
            }
        }

        protected override void OnBarUpdate()
        {
            // Ensure there is enough data for calculations
            if (CurrentBars[0] < 20 || CurrentBars[1] < emaPeriod) return;

            // Check trend bias on the 5-minute chart
            bool isUptrend = Close[0] > emaTrend[0];
            bool isDowntrend = Close[0] < emaTrend[0];

            // Define stop-loss and take-profit levels
            double stopLoss = atrVolatility[0] * atrMultiplier;
            double takeProfit = atrVolatility[0] * (atrMultiplier * 2);

            // Entry conditions (executed on the tick chart)
            if (BarsInProgress == 0)
            {
                if (isUptrend && Low[0] > emaTrend[0])
                {
                    EnterShortLimit(0, GetCurrentBid() - 2 * TickSize, "ShortEntry");
                }
                else if (isDowntrend && High[0] < emaTrend[0])
                {
                    EnterLongLimit(0, GetCurrentAsk() + 2 * TickSize, "LongEntry");
                }
            }

            // Exit conditions (executed on the tick chart)
            if (Position.MarketPosition == MarketPosition.Long)
            {
                ExitShortLimit(0, Position.AveragePrice + takeProfit, "TakeProfit", "ShortEntry");
                ExitShortStopMarket(0, Position.AveragePrice - stopLoss, "StopLoss", "ShortEntry");
            }
            else if (Position.MarketPosition == MarketPosition.Short)
            {
                ExitLongLimit(0, Position.AveragePrice - takeProfit, "TakeProfit", "LongEntry");
                ExitLongStopMarket(0, Position.AveragePrice + stopLoss, "StopLoss", "LongEntry");
            }
        }
    }
}
