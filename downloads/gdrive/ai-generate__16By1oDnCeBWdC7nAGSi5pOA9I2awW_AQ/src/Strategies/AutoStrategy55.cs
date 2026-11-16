//
// Copyright (C) 2023, NinjaTrader LLC <www.ninjatrader.com>.
// NinjaTrader reserves the right to modify or overwrite this NinjaScript component with each release.
//
#region Using declarations
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using System.Linq;
using System.Text;
using System.Threading.Tasks;
using System.Windows;
using System.Windows.Input;
using System.Windows.Media;
using System.Xml.Serialization;
using NinjaTrader.Cbi;
using NinjaTrader.Gui;
using NinjaTrader.Gui.Chart;
using NinjaTrader.Gui.SuperDom;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.Core.FloatingPoint;
using NinjaTrader.NinjaScript.Indicators;
using NinjaTrader.NinjaScript.DrawingTools;
#endregion

// This namespace holds strategies in this folder and is required. Do not change it.
namespace NinjaTrader.NinjaScript.Strategies
{
	public class AutoStrategy55 : Strategy
	{
		private DateTime                           endTimeForLongEntries;
		private Data.SessionIterator               sessionIterator;
		private DateTime                           startTimeForLongEntries;
		
		protected override void OnStateChange()
		{
			base.OnStateChange();

			if (State == State.SetDefaults)
			{
				IncludeTradeHistoryInBacktest             = false;
				IsInstantiatedOnEachOptimizationIteration = true;
				MaximumBarsLookBack                       = MaximumBarsLookBack.TwoHundredFiftySix;
				Name                                      = "AutoStrategy55";
				SupportsOptimizationGraph                 = false;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{
				AddChartIndicator(DoubleStochastics(9));
				AddChartIndicator(DoubleStochastics(10));
				AddChartIndicator(OrderFlowMarketDepthMap(BaseVolumeRange.Percent, 80, 20, OpacityDistribution.Normal, 100, true, false));
				AddChartIndicator(OrderFlowMarketDepthMap(BaseVolumeRange.Percent, 80, 20, OpacityDistribution.Normal, 99, true, false));
			}
		}

		protected override void OnBarUpdate()
		{
			base.OnBarUpdate();

			if (CurrentBars[0] < BarsRequiredToTrade)
				return;

			if (sessionIterator == null || BarsArray[0].IsFirstBarOfSession)
			{
				if (sessionIterator == null)
				{
					sessionIterator = new Data.SessionIterator(BarsArray[0]);
					sessionIterator.GetNextSession(Times[0][0], true);
				}
				else if (BarsArray[0].IsFirstBarOfSession)
					sessionIterator.GetNextSession(Times[0][0], true);

				startTimeForLongEntries   = sessionIterator.ActualSessionBegin.AddMinutes(30);
				endTimeForLongEntries     = startTimeForLongEntries.AddMinutes(90);
			}

			if (DoubleStochastics(9)[0].ApproxCompare(24.000000000076) <= 0
				&& startTimeForLongEntries < Times[0][0] && Times[0][0] <= endTimeForLongEntries
				&& (Times[0][0].DayOfWeek == DayOfWeek.Monday || Times[0][0].DayOfWeek == DayOfWeek.Tuesday || Times[0][0].DayOfWeek == DayOfWeek.Wednesday))
				EnterLong();

			if (OrderFlowMarketDepthMap(BaseVolumeRange.Percent, 80, 20, OpacityDistribution.Normal, 100, true, false).Values[1][0].ApproxCompare(OrderFlowMarketDepthMap(BaseVolumeRange.Percent, 80, 20, OpacityDistribution.Normal, 99, true, false)[0]) > 0)
				ExitLong();
		}
	}
}
