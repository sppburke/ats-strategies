// ---- DEFAULTS: THE AUTHOR'S REFERENCE SETTINGS (2026-12-01; no candidate that keeps the study's holding rule beat them on the four markets) ----
// NQ and MNQ: 52-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 52-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy10 (Strategy 10; the author's reference settings are its defaults: no candidate that keeps the study's holding rule beat them on the four markets).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_10_NT8/Strategy10.cs
// Download: downloads/gdrive/copy-of-strategy-10-nt8__1ty1TNOcaaNBl2f8KNwort0RbcMBL2NO6/src/Strategies/Strategy10.cs
// FisherPeriod replaces 10 in FisherTransform(Close, 10).
// PreTurnBarsAgo replaces 2 in the history check and in both pre-turn readings.
// TurnBarsAgo replaces 1 in the intermediate Fisher readings for both directions.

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
	public class Strategy10Optimized : Strategy
	{
		private FisherTransform FisherTransform1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy10 (Strategy 10; the author's reference settings are its defaults: no candidate that keeps the study's holding rule beat them on the four markets).";
				Name										= "Strategy10Optimized";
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
				Variable					= 0;
				FisherPeriod = 10;
				PreTurnBarsAgo = 2;
				TurnBarsAgo = 1;
				// ---- OPTIMIZED DEFAULTS (2026-12-01: the author's reference settings; none of the candidates compared improved on them). The lines above are the values this class started from. ----
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				FisherTransform1				= FisherTransform(Close, FisherPeriod);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < PreTurnBarsAgo)
				return;

			 // Set 1
			if ((FisherTransform1[PreTurnBarsAgo] > FisherTransform1[TurnBarsAgo])
				 && (FisherTransform1[TurnBarsAgo] <= FisherTransform1[0])
				 && (FisherTransform1[0] > Variable))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if (IsFalling(FisherTransform1) == true)
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 3
			if ((FisherTransform1[PreTurnBarsAgo] < FisherTransform1[TurnBarsAgo])
				 && (FisherTransform1[TurnBarsAgo] >= FisherTransform1[0])
				 && (FisherTransform1[0] < Variable))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 4
			if (IsFalling(FisherTransform1) == false)
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "FisherPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int FisherPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(2, 255)]
		[Display(Name = "PreTurnBarsAgo", Order = 2, GroupName = "0. Optimized version")]
		public int PreTurnBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(1, 2)]
		[Display(Name = "TurnBarsAgo", Order = 3, GroupName = "0. Optimized version")]
		public int TurnBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(-10, int.MaxValue)]
		[Display(Name="Variable", Order=1, GroupName="Parameters")]
		public int Variable
		{ get; set; }
		#endregion

	}
}
