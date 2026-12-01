// ---- OPTIMIZED DEFAULTS (2026-11-29) ----
// NQ and MNQ: 102-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 102-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy1 (Strategy 1; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_1_NT8/Strategy1.cs
// Archive: downloads/gdrive/copy-of-strategy-1-nt8__1x2_A0mqrNZ-Ta7jbrvaR7ZgBOkkgJOBi/src/Strategies/Strategy1.cs
// CrossLookbackBars replaces the literal 1 in both CrossAbove and CrossBelow.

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
	public class Strategy1Optimized : Strategy
	{
		private LinReg LinReg1;
		private VWMA VWMA1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy1 (Strategy 1; not the author's settings).";
				Name										= "Strategy1Optimized";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 1;
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= true;
				ExitOnSessionCloseSeconds					= 30;
				IsFillLimitOnTouch							= false;
				MaximumBarsLookBack							= MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution							= OrderFillResolution.High;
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
				LinRegres					= 14;
				VMARes					= 14;
				CrossLookbackBars = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 102-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				LinRegres = 11; VMARes = 15;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				LinReg1				= LinReg(Close, Convert.ToInt32(LinRegres));
				VWMA1				= VWMA(Close, Convert.ToInt32(VMARes));
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1)
				return;

			 // Set 1
			if (CrossAbove(LinReg1, VWMA1, CrossLookbackBars))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if (CrossBelow(LinReg1, VWMA1, CrossLookbackBars))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossLookbackBars", Order = 1, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="LinRegres", Order=1, GroupName="Parameters")]
		public int LinRegres
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="VMARes", Order=2, GroupName="Parameters")]
		public int VMARes
		{ get; set; }
		#endregion

	}
}
