// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 18-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES: 18-minute bars, and set TP = 120, SL = 180.
// Not run on MES: the figures and these settings are for NQ, MNQ, ES only.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy732019to2020 (Strategy 73; not the author's settings).
// Reference source: boxsrc/Strategies/ATS/Strategy73/Strategy732019to2020.cs
// Archive source: downloads/gdrive/strategy73__1Xqtdd3kVmR9qALasHOFtOPtigJOiK5hF/src/Strategies/Strategy732019to2020.cs
// New entry quantity settings and the integer literals they replace:
//   OctoberThursdayQuantity = 5 (October 2019 Thursday entry).
//   OctoberWednesdayQuantity = 3 (October 2019 Wednesday entry).
//   NovDecWednesdayQuantity = 3 (November-December 2019 Wednesday entry).
//   NovDecThursdayQuantity = 5 (November-December 2019 Thursday entry).
//   AprJunDailyQuantity = 1 (April-June 2020 every eligible bar entry).
//   AprJunMondayQuantity = 2 (April-June 2020 Monday entry).
//   JulAugDailyQuantity = 3 (July-August 2020 every eligible bar entry).
//   JulAugMondayQuantity = 5 (July-August 2020 Monday entry).
//   NovDecDailyQuantity = 2 (November-December 2020 every eligible bar entry).
//   NovDecMondayQuantity = 3 (November-December 2020 Monday entry).
// Platform settings of the study's runs: trading hours "US Equities ETH" (choose them in the Analyzer or chart: a class cannot set them).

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
	public class Strategy732019to2020Optimized : Strategy
	{
		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy732019to2020 (Strategy 73; not the author's settings).";
				Name										= "Strategy732019to2020Optimized";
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
				BarsRequiredToTrade							= 1;
				// Disable this property for performance gains in Strategy Analyzer optimizations
				// See the Help Guide for additional information
				IsInstantiatedOnEachOptimizationIteration	= true;
				TP					= 1000;
				SL					= 1000;
				OctoberThursdayQuantity = 5;
				OctoberWednesdayQuantity = 3;
				NovDecWednesdayQuantity = 3;
				NovDecThursdayQuantity = 5;
				AprJunDailyQuantity = 1;
				AprJunMondayQuantity = 2;
				JulAugDailyQuantity = 3;
				JulAugMondayQuantity = 5;
				NovDecDailyQuantity = 2;
				NovDecMondayQuantity = 3;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 18-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				OctoberThursdayQuantity = 1; OctoberWednesdayQuantity = 1; NovDecWednesdayQuantity = 1; NovDecThursdayQuantity = 1;
				AprJunMondayQuantity = 1; JulAugDailyQuantity = 1; JulAugMondayQuantity = 1; NovDecDailyQuantity = 1;
				NovDecMondayQuantity = 1; TP = 600; SL = 900;
			}
			else if (State == State.Configure)
			{
				SetStopLoss("", CalculationMode.Ticks, SL, false);
				SetProfitTarget("", CalculationMode.Ticks, TP);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1)
				return;

			 // Set 1
			if ((Times[0][0].Date >= new DateTime(2019, 10, 1))
				 && (Times[0][0].Date <= new DateTime(2019, 10, 31)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((Times[0][0].Date >= new DateTime(2019, 10, 1))
				 && (Times[0][0].Date <= new DateTime(2019, 10, 31))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Thursday))
			{
				EnterLong(OctoberThursdayQuantity, "");
			}
			
			 // Set 3
			if ((Times[0][0].Date >= new DateTime(2019, 10, 1))
				 && (Times[0][0].Date <= new DateTime(2019, 10, 31))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Wednesday))
			{
				EnterLong(OctoberWednesdayQuantity, "");
			}
			
			 // Set 4
			if ((Times[0][0].Date >= new DateTime(2019, 11, 1))
				 && (Times[0][0].Date <= new DateTime(2019, 12, 31))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Wednesday))
			{
				EnterLong(NovDecWednesdayQuantity, "");
			}
			
			 // Set 5
			if ((Times[0][0].Date >= new DateTime(2019, 11, 1))
				 && (Times[0][0].Date <= new DateTime(2019, 12, 31))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Thursday))
			{
				EnterLong(NovDecThursdayQuantity, "");
			}
			
			 // Set 6
			if ((Times[0][0].Date >= new DateTime(2020, 4, 1))
				 && (Times[0][0].Date <= new DateTime(2020, 6, 30)))
			{
				EnterLong(AprJunDailyQuantity, "");
			}
			
			 // Set 7
			if ((Times[0][0].Date >= new DateTime(2020, 4, 1))
				 && (Times[0][0].Date <= new DateTime(2020, 6, 30))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Monday))
			{
				EnterLong(AprJunMondayQuantity, "");
			}
			
			 // Set 8
			if ((Times[0][0].Date >= new DateTime(2020, 7, 1))
				 && (Times[0][0].Date <= new DateTime(2020, 8, 31)))
			{
				EnterLong(JulAugDailyQuantity, "");
			}
			
			 // Set 9
			if ((Times[0][0].Date >= new DateTime(2020, 7, 1))
				 && (Times[0][0].Date <= new DateTime(2020, 8, 31))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Monday))
			{
				EnterLong(JulAugMondayQuantity, "");
			}
			
			 // Set 10
			if ((Times[0][0].Date >= new DateTime(2020, 11, 1))
				 && (Times[0][0].Date <= new DateTime(2020, 12, 31)))
			{
				EnterLong(NovDecDailyQuantity, "");
			}
			
			 // Set 11
			if ((Times[0][0].Date >= new DateTime(2020, 11, 1))
				 && (Times[0][0].Date <= new DateTime(2020, 12, 31))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Monday))
			{
				EnterLong(NovDecMondayQuantity, "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "OctoberThursdayQuantity", Order = 1, GroupName = "0. Optimized version")]
		public int OctoberThursdayQuantity { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "OctoberWednesdayQuantity", Order = 2, GroupName = "0. Optimized version")]
		public int OctoberWednesdayQuantity { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "NovDecWednesdayQuantity", Order = 3, GroupName = "0. Optimized version")]
		public int NovDecWednesdayQuantity { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "NovDecThursdayQuantity", Order = 4, GroupName = "0. Optimized version")]
		public int NovDecThursdayQuantity { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AprJunDailyQuantity", Order = 5, GroupName = "0. Optimized version")]
		public int AprJunDailyQuantity { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AprJunMondayQuantity", Order = 6, GroupName = "0. Optimized version")]
		public int AprJunMondayQuantity { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "JulAugDailyQuantity", Order = 7, GroupName = "0. Optimized version")]
		public int JulAugDailyQuantity { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "JulAugMondayQuantity", Order = 8, GroupName = "0. Optimized version")]
		public int JulAugMondayQuantity { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "NovDecDailyQuantity", Order = 9, GroupName = "0. Optimized version")]
		public int NovDecDailyQuantity { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "NovDecMondayQuantity", Order = 10, GroupName = "0. Optimized version")]
		public int NovDecMondayQuantity { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="TP", Order=1, GroupName="Parameters")]
		public int TP
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="SL", Order=2, GroupName="Parameters")]
		public int SL
		{ get; set; }
		#endregion

	}
}
