// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 75-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 75-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy82 (Strategy 82; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy82/Strategy82.cs
// Archive: downloads/gdrive/strategy82__1Svtxi9I9tHgdGXGRSEz5rCqdFvl2mikv/src/Strategies/Strategy82.cs
// SlopePeriod = 14 replaces the LinRegSlope period literal 14.
// SlopeThreshold = 0 replaces the level for CrossAbove and CrossBelow literal 0.
// CrossLookbackBars = 1 replaces the lookback for both crosses literal 1.
// EntryStartHour = 14 replaces the start hour in both entry conditions literal 14.
// EntryStartMinute = 2 replaces the start minute in both entry conditions literal 2.
// EntryStartSecond = 0 replaces the start second in both entry conditions literal 0.
// EntryEndHour = 23 replaces the end hour in both entry conditions literal 23.
// EntryEndMinute = 2 replaces the end minute in both entry conditions literal 2.
// EntryEndSecond = 0 replaces the end second in both entry conditions literal 0.
// Platform settings of the study's runs: EntriesPerDirection = 8 (the author's file: 5).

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

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
	public class Strategy82Optimized : Strategy
	{
		private LinRegSlope LinRegSlope1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= "OPTIMIZED version of the author's open-source ATS class Strategy82 (Strategy 82; not the author's settings).";
				Name										= "Strategy82Optimized";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 8;   // the set-up of the study's runs (the author's file: 5)
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= true;
				ExitOnSessionCloseSeconds					= 30;
				IsFillLimitOnTouch							= false;
				MaximumBarsLookBack							= MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution							= OrderFillResolution.Standard;
				Slippage									= 0;
				StartBehavior								= StartBehavior.ImmediatelySubmitSynchronizeAccount;
				TimeInForce									= TimeInForce.Gtc;
				TraceOrders									= true;
				RealtimeErrorHandling						= RealtimeErrorHandling.StopCancelClose;
				StopTargetHandling							= StopTargetHandling.PerEntryExecution;
				BarsRequiredToTrade							= 1;
				// Disable this property for performance gains in Strategy Analyzer optimizations
				// See the Help Guide for additional information
				IsInstantiatedOnEachOptimizationIteration	= true;
				V1					= 0.02;
				V2					= 0.2;
				V3					= 0.02;
				FloorValue					= 100;
				SlopePeriod = 14;
				SlopeThreshold = 0;
				CrossLookbackBars = 1;
				EntryStartHour = 14;
				EntryStartMinute = 2;
				EntryStartSecond = 0;
				EntryEndHour = 23;
				EntryEndMinute = 2;
				EntryEndSecond = 0;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 75-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				SlopePeriod = 20; EntryStartHour = 13; EntryEndHour = 22; V1 = 0.365; V2 = 2.24; V3 = 1.8; FloorValue = 58;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				LinRegSlope1				= LinRegSlope(Close, SlopePeriod);
				LinRegSlope1.Plots[0].Brush = Brushes.Goldenrod;
				AddChartIndicator(LinRegSlope1);
				SetParabolicStop("", CalculationMode.Percent, FloorValue, false, V1, V2, V3);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1)
				return;

			 // Set 1
			if ((CrossAbove(LinRegSlope1, SlopeThreshold, CrossLookbackBars))
				 && (Times[0][0].DayOfWeek != DayOfWeek.Sunday)
				 && (Times[0][0].DayOfWeek != DayOfWeek.Monday)
				 && (Times[0][0].DayOfWeek != DayOfWeek.Tuesday)
				 && (Times[0][0].TimeOfDay > new TimeSpan(EntryStartHour, EntryStartMinute, EntryStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(EntryEndHour, EntryEndMinute, EntryEndSecond)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((CrossBelow(LinRegSlope1, SlopeThreshold, CrossLookbackBars))
				 && (Times[0][0].DayOfWeek != DayOfWeek.Sunday)
				 && (Times[0][0].DayOfWeek != DayOfWeek.Monday)
				 && (Times[0][0].DayOfWeek != DayOfWeek.Tuesday)
				 && (Times[0][0].TimeOfDay > new TimeSpan(EntryStartHour, EntryStartMinute, EntryStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(EntryEndHour, EntryEndMinute, EntryEndSecond)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(2, int.MaxValue)]
		[Display(Name = "SlopePeriod", Order = 1, GroupName = "0. Optimized version")]
		public int SlopePeriod { get; set; }

		[NinjaScriptProperty]
		[Range(int.MinValue, int.MaxValue)]
		[Display(Name = "SlopeThreshold", Order = 2, GroupName = "0. Optimized version")]
		public int SlopeThreshold { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossLookbackBars", Order = 3, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "EntryStartHour", Order = 4, GroupName = "0. Optimized version")]
		public int EntryStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryStartMinute", Order = 5, GroupName = "0. Optimized version")]
		public int EntryStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryStartSecond", Order = 6, GroupName = "0. Optimized version")]
		public int EntryStartSecond { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "EntryEndHour", Order = 7, GroupName = "0. Optimized version")]
		public int EntryEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryEndMinute", Order = 8, GroupName = "0. Optimized version")]
		public int EntryEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryEndSecond", Order = 9, GroupName = "0. Optimized version")]
		public int EntryEndSecond { get; set; }

		[NinjaScriptProperty]
		[Range(-100, double.MaxValue)]
		[Display(Name="V1", Order=1, GroupName="Parameters")]
		public double V1
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-100, double.MaxValue)]
		[Display(Name="V2", Order=2, GroupName="Parameters")]
		public double V2
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-100, double.MaxValue)]
		[Display(Name="V3", Order=3, GroupName="Parameters")]
		public double V3
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, double.MaxValue)]
		[Display(Name="FloorValue", Order=4, GroupName="Parameters")]
		public double FloorValue
		{ get; set; }
		#endregion

	}
}
