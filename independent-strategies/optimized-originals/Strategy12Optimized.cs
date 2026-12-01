// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 45-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 45-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy12 (Strategy 12; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_12_NT8/Strategy12.cs
// Download: downloads/gdrive/copy-of-strategy-12-nt8__1cPyIPfD9ac5and-BKPPguohMmTG2xJA5/src/Strategies/Strategy12.cs
// New settings and original literals:
//   VmaPeriod = 9 (VMA period)
//   VmaVolatilityPeriod = 9 (VMA volatility period)
//   FisherPeriod = 10 (Fisher transform period)
//   FisherLookbackBars = 1 (comparison lag in bars and its minimum-history check)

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
	public class Strategy12Optimized : Strategy
	{
		private VMA VMA1;
		private FisherTransform FisherTransform1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy12 (Strategy 12; not the author's settings).";
				Name										= "Strategy12Optimized";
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

				VmaPeriod = 9;
				VmaVolatilityPeriod = 9;
				FisherPeriod = 10;
				FisherLookbackBars = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 45-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				VmaPeriod = 5; FisherPeriod = 18;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				VMA1				= VMA(Close, VmaPeriod, VmaVolatilityPeriod);
				FisherTransform1				= FisherTransform(VMA1, FisherPeriod);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < FisherLookbackBars)
				return;

			 // Set 1
			if (FisherTransform1[FisherLookbackBars] >= FisherTransform1[0])
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if (FisherTransform1[FisherLookbackBars] <= FisherTransform1[0])
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
		}

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "VmaPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int VmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "VmaVolatilityPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int VmaVolatilityPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "FisherPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int FisherPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "FisherLookbackBars", Order = 4, GroupName = "0. Optimized version")]
		public int FisherLookbackBars { get; set; }
	}
}
