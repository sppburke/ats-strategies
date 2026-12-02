// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 95-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 95-minute bars, and set Stoploss = 2000.
// On the micros the settings in account currency are one tenth: MNQ Stoploss = 1000, Takeprofit = 1000; MES Stoploss = 200, Takeprofit = 1000 (set them: nothing is converted by itself; a whole-number setting is rounded, as in the runs on the micros).
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy62 (Strategy 62; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_62/Strategy62.cs
// Download: downloads/gdrive/copy-of-strategy-62__1KN-z09k_PPw-aRd0leug1qUJZ1oANWa_/src/Strategies/Strategy62.cs
// StdDevPeriod = 14 sets the standard deviation period.
// MacdFastPeriod = 12, MacdSlowPeriod = 26, MacdSignalPeriod = 9 set the MACD lengths.
// MacdCrossLookback = 3 sets the lookback in both crossover tests.
// The reference adds one-tick Last data for NQ 12-26, including on the documented EMD primary.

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
using NinjaTrader.Gui.Tools;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.Core.FloatingPoint;
using NinjaTrader.NinjaScript.Indicators;
using NinjaTrader.NinjaScript.DrawingTools;
#endregion

//This namespace holds Strategies in this folder and is required. Do not change it. 
namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
	public class Strategy62Optimized : Strategy
	{
		private StdDev StdDev1;
		private MACD MACD1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy62 (Strategy 62; not the author's settings).";
				Name										= "Strategy62Optimized";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 1;
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= true;
				ExitOnSessionCloseSeconds					= 30;
				IsFillLimitOnTouch							= false;
				MaximumBarsLookBack							= MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution							= OrderFillResolution.Standard;
				Slippage									= 0;
				StartBehavior								= StartBehavior.WaitUntilFlat;
				TimeInForce									= TimeInForce.Gtc;
				TraceOrders									= false;
				RealtimeErrorHandling						= RealtimeErrorHandling.StopCancelClose;
				StopTargetHandling							= StopTargetHandling.PerEntryExecution;
				BarsRequiredToTrade							= 20;
				// Disable this property for performance gains in Strategy Analyzer optimizations
				// See the Help Guide for additional information
				IsInstantiatedOnEachOptimizationIteration	= true;
				Stoploss					= 10000;
				Takeprofit					= 10000;
				StdDevPeriod = 14;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSignalPeriod = 9;
				MacdCrossLookback = 3;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 95-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				StdDevPeriod = 30; MacdFastPeriod = 17; MacdSlowPeriod = 18; MacdSignalPeriod = 13; MacdCrossLookback = 1;
			}
			else if (State == State.Configure)
			{
				// Series that the author loads and the rules never read are left out: AddDataSeries("NQ 12-26", Data.BarsPeriodType.Tick, 1, Data.MarketDataType.Last);
			}
			else if (State == State.DataLoaded)
			{				
				StdDev1				= StdDev(Close, StdDevPeriod);
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSignalPeriod);
				StdDev1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[1].Brush = Brushes.Crimson;
				MACD1.Plots[2].Brush = Brushes.DodgerBlue;
				AddChartIndicator(StdDev1);
				AddChartIndicator(MACD1);
				SetProfitTarget("", CalculationMode.Currency, Stoploss);
				SetProfitTarget("", CalculationMode.Currency, Takeprofit);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 3)
				return;

			 // Set 1
			if ((StdDev1[3] < StdDev1[2])
				 && (StdDev1[2] > StdDev1[1])
				 && (CrossAbove(MACD1.Default, MACD1.Avg, MacdCrossLookback)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((StdDev1[3] < StdDev1[2])
				 && (StdDev1[2] > StdDev1[1])
				 && (CrossBelow(MACD1.Default, MACD1.Avg, MacdCrossLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if ((StdDev1[3] < StdDev1[2])
				 && (StdDev1[2] > StdDev1[1]))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "StdDevPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int StdDevPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdFastPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int MacdFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSlowPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int MacdSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSignalPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int MacdSignalPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdCrossLookback", Order = 5, GroupName = "0. Optimized version")]
		public int MacdCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Stoploss", Order=1, GroupName="Parameters")]
		public int Stoploss
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Takeprofit", Order=2, GroupName="Parameters")]
		public int Takeprofit
		{ get; set; }
		#endregion

	}
}
