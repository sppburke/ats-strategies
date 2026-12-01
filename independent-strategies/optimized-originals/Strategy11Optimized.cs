// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 45-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 45-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy11 (Strategy 11; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_11_NT8/Strategy11.cs
// Archive: downloads/gdrive/copy-of-strategy-11-nt8__1n6iYC0gzEBxr1o2k62M6XdTAw7_jeALH/src/Strategies/Strategy11.cs
// New settings and the literals they replace:
//   VmaPeriod = 9 (first length in VMA).
//   VmaVolatilityPeriod = 9 (second length in VMA).
//   FisherPeriod = 10 (FisherTransform length).
//   CrossLookbackBars = 1 (CrossBelow and CrossAbove lookback).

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
	public class Strategy11Optimized : Strategy
	{
		private VMA VMA1;
		private FisherTransform FisherTransform1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy11 (Strategy 11; not the author's settings).";
				Name										= "Strategy11Optimized";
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
				Variable0					= 0;
				VmaPeriod = 9;
				VmaVolatilityPeriod = 9;
				FisherPeriod = 10;
				CrossLookbackBars = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 45-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				VmaPeriod = 5; VmaVolatilityPeriod = 13;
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

			if (CurrentBars[0] < 1)
				return;

			 // Set 1
			if (CrossBelow(FisherTransform1, Variable0, CrossLookbackBars))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if (CrossAbove(FisherTransform1, Variable0, CrossLookbackBars))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
		}

		#region Properties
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
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossLookbackBars", Order = 4, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }

		[NinjaScriptProperty]
		[Range(-10, int.MaxValue)]
		[Display(Name="Variable0", Order=1, GroupName="Parameters")]
		public int Variable0
		{ get; set; }
		#endregion

	}
}
