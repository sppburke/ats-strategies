// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 48-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 48-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy61b (Strategy 61; not the author's settings).
// Reference file: boxsrc/Strategies/ATS/Copy_of_Strategy_61b/Strategy61b.cs
// Archived source: downloads/gdrive/copy-of-strategy-61b__1fO0-ThYTmUAEQ_XE7EfeqtzPJmTCfXm8/src/Strategies/Strategy61b.cs
// PfePeriod replaces 14 (PFE lookback).
// PfeSmooth replaces 10 (PFE smoothing).
// PfeStochPeriod replaces 10 (double stochastic on PFE).
// PriceStochPeriod replaces 10 (price double stochastic).
// EntryStartHour replaces 6 (hour of the exclusive entry start).
// EntryStartMinute replaces 0 (minute of the exclusive entry start).
// EntryStartSecond replaces 0 (second of the exclusive entry start).
// EntryEndHour replaces 8 (hour of the exclusive entry end).
// EntryEndMinute replaces 0 (minute of the exclusive entry end).
// EntryEndSecond replaces 0 (second of the exclusive entry end).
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
	public class Strategy61bOptimized : Strategy
	{
		private PFE PFE1;
		private DoubleStochasticsinput DoubleStochasticsinput1;
		private DoubleStochastics DoubleStochastics1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy61b (Strategy 61; not the author's settings).";
				Name										= "Strategy61bOptimized";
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
				EntryStartHour = 6;
				EntryStartMinute = 0;
				EntryStartSecond = 0;
				EntryEndHour = 8;
				EntryEndMinute = 0;
				EntryEndSecond = 0;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 48-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				PfePeriod = 25; PfeSmooth = 4; PfeStochPeriod = 6; PriceStochPeriod = 14; EntryStartHour = 1; EntryEndHour = 11;
				DStop = 93; Dsbottom = 20;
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
				 && (IsRising(DoubleStochastics1.K) == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Thursday)
				 && (Times[0][0].TimeOfDay > new TimeSpan(EntryStartHour, EntryStartMinute, EntryStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(EntryEndHour, EntryEndMinute, EntryEndSecond)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((DoubleStochasticsinput1[0] <= Dsbottom)
				 && (IsRising(DoubleStochastics1.K) == false)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Thursday)
				 && (Times[0][0].TimeOfDay > new TimeSpan(EntryStartHour, EntryStartMinute, EntryStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(EntryEndHour, EntryEndMinute, EntryEndSecond)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if ((DoubleStochasticsinput1[0] >= DStop)
				 && (IsRising(DoubleStochastics1.K) == true))
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 4
			if ((DoubleStochasticsinput1[0] <= Dsbottom)
				 && (IsRising(DoubleStochastics1.K) == false))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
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
		[Range(0, 23)]
		[Display(Name = "EntryStartHour", Order = 5, GroupName = "0. Optimized version")]
		public int EntryStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryStartMinute", Order = 6, GroupName = "0. Optimized version")]
		public int EntryStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryStartSecond", Order = 7, GroupName = "0. Optimized version")]
		public int EntryStartSecond { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "EntryEndHour", Order = 8, GroupName = "0. Optimized version")]
		public int EntryEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryEndMinute", Order = 9, GroupName = "0. Optimized version")]
		public int EntryEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryEndSecond", Order = 10, GroupName = "0. Optimized version")]
		public int EntryEndSecond { get; set; }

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
