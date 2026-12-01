// ---- DEFAULTS: THE AUTHOR'S REFERENCE SETTINGS (2026-11-29; none of the candidates compared on the four markets beat them) ----
// NQ and MNQ: 59-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 59-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy32 (Strategy 32; the author's reference settings are its defaults: none of the candidates compared on the four markets beat them).
// Reference: boxsrc/Strategies/ATS_CT/Strategy32CT.cs (US Central platform clock).
// Download: downloads/gdrive/copy-of-strategy-32-nt8__1jcHPZXp0Vprvuq9iQvNsQ4KpfmkJsIJP/src/Strategies/Strategy32.cs
// EntryStartHour = 0, EntryStartMinute = 1 and EntryStartSecond = 0 replace the components of TimeSpan(0, 1, 0).
// EntryEndHour = 10, EntryEndMinute = 0 and EntryEndSecond = 0 replace the components of TimeSpan(10, 0, 0).
// CrossLookbackBars = 1 replaces the lookback of both entry and both exit crossover calls.
// VolumeLookbackBars = 1 replaces the earlier-volume index and the matching minimum CurrentBars check.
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
	public class Strategy32Optimized : Strategy
	{
		private LinReg LinReg1;
		private VWMA VWMA1;
		private VOL VOL1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= "OPTIMIZED version of the author's open-source ATS class Strategy32 (Strategy 32; the author's reference settings are its defaults: none of the candidates compared on the four markets beat them).";
				Name										= "Strategy32Optimized";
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
				EntryStartHour = 0;
				EntryStartMinute = 1;
				EntryStartSecond = 0;
				EntryEndHour = 10;
				EntryEndMinute = 0;
				EntryEndSecond = 0;
				CrossLookbackBars = 1;
				VolumeLookbackBars = 1;
				// ---- OPTIMIZED DEFAULTS (2026-11-29: the author's reference settings; none of the candidates compared improved on them). The lines above are the values this class started from. ----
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

			if (CurrentBars[0] < VolumeLookbackBars)
				return;

			 // Set 1
			if ((CrossAbove(LinReg1, VWMA1, CrossLookbackBars))
				 && (VOL1[0] < (VOL1[VolumeLookbackBars] * Volume8) )
				 && (Times[0][0].TimeOfDay > new TimeSpan(EntryStartHour, EntryStartMinute, EntryStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(EntryEndHour, EntryEndMinute, EntryEndSecond)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((CrossBelow(LinReg1, VWMA1, CrossLookbackBars))
				 && (VOL1[0] < (VOL1[VolumeLookbackBars] * Volume8) )
				 && (Times[0][0].TimeOfDay < new TimeSpan(EntryEndHour, EntryEndMinute, EntryEndSecond))
				 && (Times[0][0].TimeOfDay > new TimeSpan(EntryStartHour, EntryStartMinute, EntryStartSecond)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if (CrossAbove(LinReg1, VWMA1, CrossLookbackBars))
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 4
			if (CrossBelow(LinReg1, VWMA1, CrossLookbackBars))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "EntryStartHour", Order = 1, GroupName = "0. Optimized version")]
		public int EntryStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryStartMinute", Order = 2, GroupName = "0. Optimized version")]
		public int EntryStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryStartSecond", Order = 3, GroupName = "0. Optimized version")]
		public int EntryStartSecond { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "EntryEndHour", Order = 4, GroupName = "0. Optimized version")]
		public int EntryEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryEndMinute", Order = 5, GroupName = "0. Optimized version")]
		public int EntryEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryEndSecond", Order = 6, GroupName = "0. Optimized version")]
		public int EntryEndSecond { get; set; }

		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "CrossLookbackBars", Order = 7, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }

		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "VolumeLookbackBars", Order = 8, GroupName = "0. Optimized version")]
		public int VolumeLookbackBars { get; set; }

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
