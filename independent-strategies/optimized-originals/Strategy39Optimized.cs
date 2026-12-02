// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 8-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 8-minute bars, and set MACDMaximum = 12, MACDMinimum = -18, LongMACDexit = 2, ShortMACDexit = 4.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy39 (Strategy 39; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_39/Strategy39.cs
// Download: downloads/gdrive/copy-of-strategy-39__14EIVT3aj3aZ5i3beChpNBR1GVDLAGYxr/src/Strategies/Strategy39.cs
// MacdFastPeriod replaces 12 in the MACD fast EMA.
// MacdSlowPeriod replaces 26 in the MACD slow EMA.
// MacdSmoothPeriod replaces 9 in the MACD signal smoothing.
// ShortEntryCrossLookback replaces 1 in the short entry CrossAbove.
// ShortExitCrossLookback replaces 1 in the short exit CrossBelow.
// LongEntryCrossLookback replaces 1 in the long entry CrossBelow.
// LongExitCrossLookback replaces 1 in the long exit CrossAbove.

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
	public class Strategy39Optimized : Strategy
	{
		private MACD MACD1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= "OPTIMIZED version of the author's open-source ATS class Strategy39 (Strategy 39; not the author's settings).";
				Name										= "Strategy39Optimized";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 1;
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= false;
				ExitOnSessionCloseSeconds					= 30;
				IsFillLimitOnTouch							= false;
				MaximumBarsLookBack							= MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution							= OrderFillResolution.High;
				OrderFillResolutionType						= BarsPeriodType.Tick;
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
				MACDMaximum					= 12;
				MACDMinimum					= -18;
				LongMACDexit					= 0;
				ShortMACDexit					= 0;

				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSmoothPeriod = 9;
				ShortEntryCrossLookback = 1;
				ShortExitCrossLookback = 1;
				LongEntryCrossLookback = 1;
				LongExitCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 8-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				MacdSmoothPeriod = 6; MACDMaximum = 60; MACDMinimum = -90; LongMACDexit = 10; ShortMACDexit = 20;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSmoothPeriod);
				MACD1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[1].Brush = Brushes.Crimson;
				MACD1.Plots[2].Brush = Brushes.DodgerBlue;
				AddChartIndicator(MACD1);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1)
				return;

			 // Set 1
			if ((MACD1.Avg[0] < MACDMinimum)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, ShortEntryCrossLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if (CrossBelow(MACD1.Default, ShortMACDexit, ShortExitCrossLookback))
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 3
			if ((MACD1.Avg[0] > MACDMaximum)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, LongEntryCrossLookback)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 4
			if (CrossAbove(MACD1.Default, LongMACDexit, LongExitCrossLookback))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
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
		[Range(1, int.MaxValue)]
		[Display(Name = "ShortEntryCrossLookback", Order = 4, GroupName = "0. Optimized version")]
		public int ShortEntryCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ShortExitCrossLookback", Order = 5, GroupName = "0. Optimized version")]
		public int ShortExitCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "LongEntryCrossLookback", Order = 6, GroupName = "0. Optimized version")]
		public int LongEntryCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "LongExitCrossLookback", Order = 7, GroupName = "0. Optimized version")]
		public int LongExitCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="MACDMaximum", Order=1, GroupName="Parameters")]
		public int MACDMaximum
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="MACDMinimum", Order=2, GroupName="Parameters")]
		public int MACDMinimum
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-10, int.MaxValue)]
		[Display(Name="LongMACDexit", Order=3, GroupName="Parameters")]
		public int LongMACDexit
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-10, int.MaxValue)]
		[Display(Name="ShortMACDexit", Order=4, GroupName="Parameters")]
		public int ShortMACDexit
		{ get; set; }
		#endregion

	}
}
