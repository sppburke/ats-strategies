// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 30-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 30-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy31 (Strategy 31; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_31_NT8/Strategy31.cs
// Archive: downloads/gdrive/copy-of-strategy-31-nt8__1akgVV76iUk7qadbcuC3hmIKfPhfpXkWT/src/Strategies/Strategy31.cs
// EntryCrossLookback = 1 replaces the crossover lookback in both entry conditions.
// ExitCrossLookback = 1 replaces the crossover lookback in both exit conditions.
// VolumeLookback = 1 replaces the historical volume index in both entries and its minimum-history guard.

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
	public class Strategy31Optimized : Strategy
	{
		private LinReg LinReg1;
		private VWMA VWMA1;
		private VOL VOL1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy31 (Strategy 31; not the author's settings). Minute 30, volume8 = 1";
				Name										= "Strategy31Optimized";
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
				Volume8					= 1;
				EntryCrossLookback = 1;
				ExitCrossLookback = 1;
				VolumeLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 30-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				ExitCrossLookback = 2; VolumeLookback = 2; VMARes = 10;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				LinReg1				= LinReg(Close, Convert.ToInt32(LinRegres));
				VWMA1				= VWMA(Close, Convert.ToInt32(VMARes));
				VOL1				= VOL(Close);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < VolumeLookback)
				return;

			 // Set 1
			if ((CrossAbove(LinReg1, VWMA1, EntryCrossLookback))
				 && (VOL1[0] < (VOL1[VolumeLookback] * Volume8) ))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((CrossBelow(LinReg1, VWMA1, EntryCrossLookback))
				 && (VOL1[0] < (VOL1[VolumeLookback] * Volume8) ))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if (CrossAbove(LinReg1, VWMA1, ExitCrossLookback))
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 4
			if (CrossBelow(LinReg1, VWMA1, ExitCrossLookback))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "EntryCrossLookback", Order = 1, GroupName = "0. Optimized version")]
		public int EntryCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "ExitCrossLookback", Order = 2, GroupName = "0. Optimized version")]
		public int ExitCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "VolumeLookback", Order = 3, GroupName = "0. Optimized version")]
		public int VolumeLookback { get; set; }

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

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Volume8", Order=3, GroupName="Parameters")]
		public int Volume8
		{ get; set; }
		#endregion

	}
}
