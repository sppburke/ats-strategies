// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 59-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 59-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy6 (Strategy 6; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_6_NT8/Strategy6.cs
// Archived download: downloads/gdrive/copy-of-strategy-6-nt8__1-ZOxwomkGavBCZdLjWSbLkE_W4zJlm47/src/Strategies/Strategy6.cs
// New settings and the literals they replace:
//   PfePeriod replaces 14, the period of PFE on Close.
//   PfeSmooth replaces 10, the smoothing length of PFE on Close.
//   PfeStochPeriod replaces 10, the period of DoubleStochasticsinput on PFE.
//   PriceStochPeriod replaces 10, the period of DoubleStochastics on Close.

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
	public class Strategy6Optimized : Strategy
	{
		private PFE PFE1;
		private DoubleStochasticsinput DoubleStochasticsinput1;
		private DoubleStochastics DoubleStochastics1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy6 (Strategy 6; not the author's settings).";
				Name										= "Strategy6Optimized";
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
				DStop					= 90;
				Dsbottom					= 10;
				Period					= 14;
				PfePeriod = 14;
				PfeSmooth = 10;
				PfeStochPeriod = 10;
				PriceStochPeriod = 10;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 59-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				PfePeriod = 8; PfeSmooth = 6; PfeStochPeriod = 14; PriceStochPeriod = 6; DStop = 85;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				PFE1				= PFE(Close, PfePeriod, PfeSmooth);
				DoubleStochasticsinput1				= DoubleStochasticsinput(PFE1, PfeStochPeriod);
				DoubleStochastics1				= DoubleStochastics(Close, PriceStochPeriod);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1)
				return;

			 // Set 1
			if ((DoubleStochasticsinput1[0] >= DStop)
				 && (IsRising(DoubleStochastics1.K) == true))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((DoubleStochasticsinput1[0] <= Dsbottom)
				 && (IsRising(DoubleStochastics1.K) == false))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PfePeriod", Order = 1, GroupName = "0. Optimized version")]
		public int PfePeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PfeSmooth", Order = 2, GroupName = "0. Optimized version")]
		public int PfeSmooth { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PfeStochPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int PfeStochPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PriceStochPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int PriceStochPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="DStop", Order=1, GroupName="Parameters")]
		public int DStop
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Dsbottom", Order=2, GroupName="Parameters")]
		public int Dsbottom
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Period", Order=3, GroupName="Parameters")]
		public int Period
		{ get; set; }
		#endregion

	}
}
