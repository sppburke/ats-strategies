// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 72-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 72-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy72Equities (Strategy 72; not the author's settings).
// The indicator's counter text and alerts are switched off (ShowPatternCount, ShowAlerts): they change no order, and on every bar of every pass they
// take NinjaTrader's lock on drawing objects.
// Reference: boxsrc/Strategies/ATS/Strategy72/Strategy72Equities.cs
// Archived source: downloads/gdrive/strategy72__1l8ExvdTa8O83aG8WBxzDfu-AHu1VmUBq/src/Strategies/Strategy72Equities.cs
// MacdFastPeriod = 12, MacdSlowPeriod = 26 and MacdSmoothPeriod = 9 replace the MACD arguments.
// CrossLookbackBars = 10 replaces the shared entry and exit crossover lookback and its tick-series history check.
// Both secondary series retain NQ 12-26 because the author uses NQ signals for every equity market.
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
	public class Strategy72EquitiesOptimized : Strategy
	{
		private MACD MACD1;
		
		private CandlestickPattern CandlestickPattern1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy72Equities (Strategy 72; not the author's settings).";
				Name										= "Strategy72EquitiesOptimized";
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
				Trendstregnth					= 4;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSmoothPeriod = 9;
				CrossLookbackBars = 10;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 72-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				Trendstregnth = 28; MacdSlowPeriod = 18; CrossLookbackBars = 14;
			}
			else if (State == State.Configure)
			{
				AddDataSeries("NQ 12-26", Data.BarsPeriodType.Tick, 5000, Data.MarketDataType.Last);
				AddDataSeries("NQ 12-26", Data.BarsPeriodType.Minute, 15, Data.MarketDataType.Last);
			}
			else if (State == State.DataLoaded)
			{				
				MACD1				= MACD(Closes[1], MacdFastPeriod, MacdSlowPeriod, MacdSmoothPeriod);
				CandlestickPattern1				= CandlestickPattern(Closes[2], ChartPattern.BullishEngulfing, Convert.ToInt32(Trendstregnth));
				CandlestickPattern1.ShowPatternCount = false; CandlestickPattern1.ShowAlerts = false;
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1
			|| CurrentBars[1] < CrossLookbackBars
			|| CurrentBars[2] < 0)
				return;

			 // Set 1
			if ((CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (CandlestickPattern1[0] == 1))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Trendstregnth", Order=1, GroupName="Parameters")]
		public int Trendstregnth
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdFastPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int MacdFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSlowPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int MacdSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSmoothPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int MacdSmoothPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "CrossLookbackBars", Order = 4, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }
		#endregion

	}
}
