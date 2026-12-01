// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 37-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 37-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy84filter (Strategy 84; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy84filter/Strategy84filter.cs
// Archive: downloads/gdrive/strategy84filter__1IHDEPFXM-oDhu8YMBkeIcJz97VtfTPjf/src/Strategies/Strategy84filter.cs
// New settings and reference literals:
//   FastPeriod = 12, SlowPeriod = 26 and SignalPeriod = 9 in MACD(Close, 12, 26, 9).
//   EntryCrossLookback = 1 in CrossAbove and ExitCrossLookback = 1 in CrossBelow.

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
	public class Strategy84filterOptimized : Strategy
	{
		private bool TimeFilter;

		private MACD MACD1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= "OPTIMIZED version of the author's open-source ATS class Strategy84filter (Strategy 84; not the author's settings).";
				Name										= "Strategy84filterOptimized";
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
				TimePeriod1					= false;
				TimePeriod2					= false;
				TimePeriod3					= false;
				TimePeriod4					= false;
				TimePeriod1Start						= DateTime.Parse("07:00", System.Globalization.CultureInfo.InvariantCulture);
				TimePeriod1End						= DateTime.Parse("08:30", System.Globalization.CultureInfo.InvariantCulture);
				TimePeriod2Start						= DateTime.Parse("09:00", System.Globalization.CultureInfo.InvariantCulture);
				TimePeriod2End						= DateTime.Parse("10:45", System.Globalization.CultureInfo.InvariantCulture);
				Timeperiod3Start						= DateTime.Parse("12:30", System.Globalization.CultureInfo.InvariantCulture);
				TimePeriod3End						= DateTime.Parse("13:00", System.Globalization.CultureInfo.InvariantCulture);
				TimePeriod4Start						= DateTime.Parse("13:30", System.Globalization.CultureInfo.InvariantCulture);
				TimePeriod4end						= DateTime.Parse("14:00", System.Globalization.CultureInfo.InvariantCulture);
				TimeFilter					= false;
				FastPeriod = 12;
				SlowPeriod = 26;
				SignalPeriod = 9;
				EntryCrossLookback = 1;
				ExitCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 37-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				SlowPeriod = 34; SignalPeriod = 6; EntryCrossLookback = 4; ExitCrossLookback = 2; TimePeriod1 = true;
				TimePeriod1Start = DateTime.MinValue.Add(new TimeSpan(17, 0, 0)); TimePeriod1End = DateTime.MinValue.Add(new TimeSpan(22, 30, 0)); TimePeriod2Start = DateTime.MinValue.Add(new TimeSpan(3, 10, 0)); TimePeriod2End = DateTime.MinValue.Add(new TimeSpan(6, 59, 0)); Timeperiod3Start = DateTime.MinValue.Add(new TimeSpan(8, 45, 0)); TimePeriod3End = DateTime.MinValue.Add(new TimeSpan(10, 35, 0)); TimePeriod4Start = DateTime.MinValue.Add(new TimeSpan(12, 30, 0)); TimePeriod4end = DateTime.MinValue.Add(new TimeSpan(15, 45, 0));
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				MACD1				= MACD(Close, FastPeriod, SlowPeriod, SignalPeriod);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			TimeFilter = false;
			if (CurrentBars[0] < 1)
				return;

			 // Set 2
			if (
				 // Condition group 1
				((TimePeriod1 == true)
				 && (Times[0][0].TimeOfDay >= TimePeriod1Start.TimeOfDay)
				 && (Times[0][0].TimeOfDay < TimePeriod1End.TimeOfDay))
				 // Condition group 2
				 || ((TimePeriod2 == true)
				 && (Times[0][0].TimeOfDay >= TimePeriod2Start.TimeOfDay)
				 && (Times[0][0].TimeOfDay < TimePeriod2End.TimeOfDay))
				 // Condition group 3
				 || ((TimePeriod3 == true)
				 && (Times[0][0].TimeOfDay > Timeperiod3Start.TimeOfDay)
				 && (Times[0][0].TimeOfDay < TimePeriod3End.TimeOfDay))
				 // Condition group 4
				 || ((TimePeriod4 == true)
				 && (Times[0][0].TimeOfDay >= TimePeriod4Start.TimeOfDay)
				 && (Times[0][0].TimeOfDay < TimePeriod4end.TimeOfDay)))
			{
				TimeFilter = true;
			}
			
			 // Set 3
			if ((CrossAbove(MACD1.Default, MACD1.Avg, EntryCrossLookback))
				 && (TimeFilter == TimePeriod1))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 4
			if (CrossBelow(MACD1.Default, MACD1.Avg, ExitCrossLookback))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "FastPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int FastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "SlowPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int SlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "SignalPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int SignalPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "EntryCrossLookback", Order = 4, GroupName = "0. Optimized version")]
		public int EntryCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ExitCrossLookback", Order = 5, GroupName = "0. Optimized version")]
		public int ExitCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Display(Name="TimePeriod1", Order=1, GroupName="Parameters")]
		public bool TimePeriod1
		{ get; set; }

		[NinjaScriptProperty]
		[Display(Name="TimePeriod2", Order=2, GroupName="Parameters")]
		public bool TimePeriod2
		{ get; set; }

		[NinjaScriptProperty]
		[Display(Name="TimePeriod3", Order=3, GroupName="Parameters")]
		public bool TimePeriod3
		{ get; set; }

		[NinjaScriptProperty]
		[Display(Name="TimePeriod4", Order=4, GroupName="Parameters")]
		public bool TimePeriod4
		{ get; set; }

		[NinjaScriptProperty]
		[PropertyEditor("NinjaTrader.Gui.Tools.TimeEditorKey")]
		[Display(Name="TimePeriod1Start", Order=5, GroupName="Parameters")]
		public DateTime TimePeriod1Start
		{ get; set; }

		[NinjaScriptProperty]
		[PropertyEditor("NinjaTrader.Gui.Tools.TimeEditorKey")]
		[Display(Name="TimePeriod1End", Order=6, GroupName="Parameters")]
		public DateTime TimePeriod1End
		{ get; set; }

		[NinjaScriptProperty]
		[PropertyEditor("NinjaTrader.Gui.Tools.TimeEditorKey")]
		[Display(Name="TimePeriod2Start", Order=7, GroupName="Parameters")]
		public DateTime TimePeriod2Start
		{ get; set; }

		[NinjaScriptProperty]
		[PropertyEditor("NinjaTrader.Gui.Tools.TimeEditorKey")]
		[Display(Name="TimePeriod2End", Order=8, GroupName="Parameters")]
		public DateTime TimePeriod2End
		{ get; set; }

		[NinjaScriptProperty]
		[PropertyEditor("NinjaTrader.Gui.Tools.TimeEditorKey")]
		[Display(Name="Timeperiod3Start", Order=9, GroupName="Parameters")]
		public DateTime Timeperiod3Start
		{ get; set; }

		[NinjaScriptProperty]
		[PropertyEditor("NinjaTrader.Gui.Tools.TimeEditorKey")]
		[Display(Name="TimePeriod3End", Order=10, GroupName="Parameters")]
		public DateTime TimePeriod3End
		{ get; set; }

		[NinjaScriptProperty]
		[PropertyEditor("NinjaTrader.Gui.Tools.TimeEditorKey")]
		[Display(Name="TimePeriod4Start", Order=11, GroupName="Parameters")]
		public DateTime TimePeriod4Start
		{ get; set; }

		[NinjaScriptProperty]
		[PropertyEditor("NinjaTrader.Gui.Tools.TimeEditorKey")]
		[Display(Name="TimePeriod4end", Order=12, GroupName="Parameters")]
		public DateTime TimePeriod4end
		{ get; set; }
		#endregion

	}
}
