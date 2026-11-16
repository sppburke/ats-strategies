#region Using declarations
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Linq;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript.Strategies;
#endregion

namespace NinjaTrader.NinjaScript.OptimizationFitnesses
{
    public class MedianTradeMetric : OptimizationFitness
    {
        // This method calculates the value used to rank the strategy results
        protected override void OnCalculatePerformanceValue(StrategyBase strategy)
        {
            // Create a list to hold the profit of every single trade
            List<double> tradeProfits = new List<double>();

            // Loop through all trades in the backtest and add their profit to the list
            // FIX: Use 'SystemPerformance' instead of 'Performance'
            foreach (Trade t in strategy.SystemPerformance.AllTrades)
            {
                tradeProfits.Add(t.ProfitCurrency);
            }

            // If there are no trades, give it a terrible score so it is rejected
            if (tradeProfits.Count == 0)
            {
                Value = -99999999;
                return;
            }

            // Sort the list from lowest loss to highest win to find the middle
            tradeProfits.Sort();

            // Calculate the Median
            double medianProfit = 0;
            int count = tradeProfits.Count;
            int midIndex = count / 2;

            if (count % 2 != 0)
            {
                // Odd number of trades: take the exact middle value
                medianProfit = tradeProfits[midIndex];
            }
            else
            {
                // Even number of trades: average the two middle values
                medianProfit = (tradeProfits[midIndex] + tradeProfits[midIndex - 1]) / 2.0;
            }

            // Safety Filter: Penalize strategies with catastrophic drawdowns
            // FIX: Access Drawdown via SystemPerformance
            if (strategy.SystemPerformance.AllTrades.TradesPerformance.Currency.Drawdown > 5000)
            {
                // We use a negative value to push this result to the bottom of the list
                Value = -strategy.SystemPerformance.AllTrades.TradesPerformance.Currency.Drawdown; 
            }
            else
            {
                // Otherwise, the score is simply the Median Profit
                Value = medianProfit;
            }
        }
    }
}