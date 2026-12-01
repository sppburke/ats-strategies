// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 45-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 45-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy28 (Strategy 28; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_28_NT8/Strategy28.cs
// Archive: downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Strategies/Strategy28.cs
// EntryFastPeriod = 36 and EntrySlowPeriod = 72 replace the 15-minute VWMA lengths.
// ExitFastPeriod = 36 and ExitSlowPeriod = 72 replace the primary VWMA lengths.
// EntryCrossLookback = 1 replaces the lookback in both 15-minute crossover tests.
// ExitCrossLookback = 1 replaces the lookback in both primary crossover tests.
// The added 15-minute Last series follows the primary instrument through the unnamed overload.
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
	public class Strategy28Optimized : Strategy
	{
		private VWMA VWMA1;
		
		private VWMA VWMA2;
		private VWMA VWMA3;
		private VWMA VWMA4;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy28 (Strategy 28; not the author's settings).";
				Name										= "Strategy28Optimized";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 1;
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= true;
				ExitOnSessionCloseSeconds					= 30;
				IsFillLimitOnTouch							= false;
				MaximumBarsLookBack							= MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution							= OrderFillResolution.Standard;
				OrderFillResolutionType						= BarsPeriodType.Minute;
				OrderFillResolutionValue					= 1;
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
				VMA1period					= 45;
				VMA2period					= 180;
				SL					= 40;

				EntryFastPeriod = 36;
				EntrySlowPeriod = 72;
				ExitFastPeriod = 36;
				ExitSlowPeriod = 72;
				EntryCrossLookback = 1;
				ExitCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 45-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				EntryFastPeriod = 64; ExitFastPeriod = 31; ExitSlowPeriod = 60; ExitCrossLookback = 2;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(Data.BarsPeriodType.Minute, 15);
			}
			else if (State == State.DataLoaded)
			{				
				VWMA1				= VWMA(Closes[1], EntryFastPeriod);
				VWMA2				= VWMA(Closes[1], EntrySlowPeriod);
				VWMA3				= VWMA(Close, ExitFastPeriod);
				VWMA4				= VWMA(Close, ExitSlowPeriod);
				VWMA3.Plots[0].Brush = Brushes.DodgerBlue;
				VWMA4.Plots[0].Brush = Brushes.DodgerBlue;
				AddChartIndicator(VWMA3);
				AddChartIndicator(VWMA4);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1
			|| CurrentBars[1] < 1)
				return;

			 // Set 1
			if (CrossBelow(VWMA1, VWMA2, EntryCrossLookback))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if (CrossAbove(VWMA1, VWMA2, EntryCrossLookback))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if (CrossBelow(VWMA3, VWMA4, ExitCrossLookback))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 4
			if (CrossAbove(VWMA3, VWMA4, ExitCrossLookback))
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "EntryFastPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int EntryFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "EntrySlowPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int EntrySlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ExitFastPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int ExitFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ExitSlowPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int ExitSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "EntryCrossLookback", Order = 5, GroupName = "0. Optimized version")]
		public int EntryCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ExitCrossLookback", Order = 6, GroupName = "0. Optimized version")]
		public int ExitCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="VMA1period", Order=1, GroupName="Parameters")]
		public int VMA1period
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="VMA2period", Order=2, GroupName="Parameters")]
		public int VMA2period
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="SL", Order=3, GroupName="Parameters")]
		public int SL
		{ get; set; }
		#endregion

	}
}
