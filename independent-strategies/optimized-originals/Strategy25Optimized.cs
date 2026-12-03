// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 88-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 88-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy25 (Strategy 25; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_25_NT8/Strategy25.cs
// Download: downloads/gdrive/copy-of-strategy-25-nt8__1u1iK4laV28KcmeMuEOY5s6CaRBEhBTdQ/src/Strategies/Strategy25.cs
// ShortFastPeriod and ShortSlowPeriod replace 90 and 180 in the 15-minute VWMAs.
// LongFastPeriod and LongSlowPeriod replace 90 and 180 in the 5-minute VWMAs.
// ShortCrossLookback replaces 1 in CrossBelow. LongCrossLookback replaces 1 in CrossAbove.
// Both added Last-price minute series follow the primary instrument. The reference names NQ 12-26.
// Platform settings of the study's runs: IsExitOnSessionCloseStrategy = false (the author's file: true); EntriesPerDirection = 5 (the author's file: 1).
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
	public class Strategy25Optimized : Strategy
	{
		private VWMA VWMA1;
		
		private VWMA VWMA2;
		private VWMA VWMA3;
		private VWMA VWMA4;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy25 (Strategy 25; not the author's settings). NQ and ES use 88-minute primary bars. Session-close exit is off.";
				Name										= "Strategy25Optimized";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 5;   // the set-up of the study's runs (the author's file: 1)
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= false;   // the set-up of the study's runs (the author's file: true)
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
				ShortFastPeriod = 90;
				ShortSlowPeriod = 180;
				LongFastPeriod = 90;
				LongSlowPeriod = 180;
				ShortCrossLookback = 1;
				LongCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 88-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				ShortSlowPeriod = 292; LongFastPeriod = 122; LongSlowPeriod = 126; LongCrossLookback = 4;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(Data.BarsPeriodType.Minute, 5);
				AddDataSeries(Data.BarsPeriodType.Minute, 15);
			}
			else if (State == State.DataLoaded)
			{				
				VWMA1				= VWMA(Closes[2], ShortFastPeriod);
				VWMA2				= VWMA(Closes[2], ShortSlowPeriod);
				VWMA3				= VWMA(Closes[1], LongFastPeriod);
				VWMA4				= VWMA(Closes[1], LongSlowPeriod);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1
			|| CurrentBars[1] < 1
			|| CurrentBars[2] < 1)
				return;

			 // Set 1
			if (CrossBelow(VWMA1, VWMA2, ShortCrossLookback))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if (CrossAbove(VWMA3, VWMA4, LongCrossLookback))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ShortFastPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int ShortFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ShortSlowPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int ShortSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "LongFastPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int LongFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "LongSlowPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int LongSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ShortCrossLookback", Order = 5, GroupName = "0. Optimized version")]
		public int ShortCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "LongCrossLookback", Order = 6, GroupName = "0. Optimized version")]
		public int LongCrossLookback { get; set; }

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
		#endregion

	}
}
