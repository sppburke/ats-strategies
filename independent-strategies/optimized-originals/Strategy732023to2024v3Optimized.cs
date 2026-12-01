// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 18-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 18-minute bars, and set SL = 160.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy732023to2024v3 (Strategy 73; not the author's settings).
// Reference source: boxsrc/Strategies/ATS/Strategy_73_v_3/Strategy732023to2024v3.cs
// Archive source: downloads/gdrive/strategy-73-v-3__1qLe3fWL-3orQ_LPgadUNfj4EulEs4avK/src/Strategies/Strategy732023to2024v3.cs
// New entry quantity settings and the integer literals they replace:
//   OctoberThursdayQuantity = 5 (October 2023 Thursday entry).
//   OctoberWednesdayQuantity = 3 (October 2023 Wednesday entry).
//   NovDecWednesdayQuantity = 3 (November-December 2023 Wednesday entry).
//   NovDecThursdayQuantity = 5 (November-December 2023 Thursday entry).
//   AprJunDailyQuantity = 1 (April-June 2024 every eligible bar entry).
//   AprJunMondayQuantity = 2 (April-June 2024 Monday entry).
//   JulAugDailyQuantity = 3 (July-August 2024 every eligible bar entry).
//   JulAugMondayQuantity = 5 (July-August 2024 Monday entry).
//   NovDecDailyQuantity = 2 (November-December 2024 every eligible bar entry).
//   NovDecMondayQuantity = 3 (November-December 2024 Monday entry).
// Platform settings of the study's runs: EntriesPerDirection = 10 (the author's file: 1).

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
	public class Strategy732023to2024v3Optimized : Strategy
	{
		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy732023to2024v3 (Strategy 73; not the author's settings).";
				Name										= "Strategy732023to2024v3Optimized";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 10;   // the set-up of the study's runs (the author's file: 1)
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
				TP = 20000000; SL = 800;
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
			if ((Times[0][0].Date >= new DateTime(2023, 10, 1))
				 && (Times[0][0].Date <= new DateTime(2023, 10, 31)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), @"Long1");
			}
			
			 // Set 2
			if ((Times[0][0].Date >= new DateTime(2023, 10, 1))
				 && (Times[0][0].Date <= new DateTime(2023, 10, 31))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Thursday))
			{
				EnterLong(OctoberThursdayQuantity, @"Long2");
			}
			
			 // Set 3
			if ((Times[0][0].Date >= new DateTime(2023, 10, 1))
				 && (Times[0][0].Date <= new DateTime(2023, 10, 31))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Wednesday))
			{
				EnterLong(OctoberWednesdayQuantity, @"Long3");
			}
			
			 // Set 4
			if ((Times[0][0].Date >= new DateTime(2023, 11, 1))
				 && (Times[0][0].Date <= new DateTime(2023, 12, 31))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Wednesday))
			{
				EnterLong(NovDecWednesdayQuantity, @"Long4");
			}
			
			 // Set 5
			if ((Times[0][0].Date >= new DateTime(2023, 11, 1))
				 && (Times[0][0].Date <= new DateTime(2023, 12, 31))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Thursday))
			{
				EnterLong(NovDecThursdayQuantity, @"Long5");
			}
			
			 // Set 6
			if ((Times[0][0].Date >= new DateTime(2024, 4, 1))
				 && (Times[0][0].Date <= new DateTime(2024, 6, 30)))
			{
				EnterLong(AprJunDailyQuantity, @"Long6");
			}
			
			 // Set 7
			if ((Times[0][0].Date >= new DateTime(2024, 4, 1))
				 && (Times[0][0].Date <= new DateTime(2024, 6, 30))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Monday))
			{
				EnterLong(AprJunMondayQuantity, @"Long7");
			}
			
			 // Set 8
			if ((Times[0][0].Date >= new DateTime(2024, 7, 1))
				 && (Times[0][0].Date <= new DateTime(2024, 8, 31)))
			{
				EnterLong(JulAugDailyQuantity, @"Long8");
			}
			
			 // Set 9
			if ((Times[0][0].Date >= new DateTime(2024, 7, 1))
				 && (Times[0][0].Date <= new DateTime(2024, 8, 31))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Monday))
			{
				EnterLong(JulAugMondayQuantity, @"Long5");
			}
			
			 // Set 10
			if ((Times[0][0].Date >= new DateTime(2024, 11, 1))
				 && (Times[0][0].Date <= new DateTime(2024, 12, 31)))
			{
				EnterLong(NovDecDailyQuantity, @"Long10");
			}
			
			 // Set 11
			if ((Times[0][0].Date >= new DateTime(2024, 11, 1))
				 && (Times[0][0].Date <= new DateTime(2024, 12, 31))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Monday))
			{
				EnterLong(NovDecMondayQuantity, @"Long11");
			}
			
			 // Set 12
			if (Times[0][0].Date >= new DateTime(2023, 10, 31))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", @"Long1");
			}
			
			 // Set 13
			if ((Times[0][0].Date >= new DateTime(2023, 10, 31))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Thursday))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", @"Long2");
			}
			
			 // Set 14
			if ((Times[0][0].Date >= new DateTime(2023, 10, 31))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Wednesday))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", @"Long3");
			}
			
			 // Set 15
			if ((Times[0][0].Date >= new DateTime(2023, 12, 31))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Wednesday))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", @"Long4");
			}
			
			 // Set 16
			if ((Times[0][0].Date >= new DateTime(2023, 12, 31))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Thursday))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", @"Long5");
			}
			
			 // Set 17
			if (Times[0][0].Date >= new DateTime(2024, 6, 30))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", @"Long6");
			}
			
			 // Set 18
			if ((Times[0][0].Date >= new DateTime(2024, 6, 30))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Monday))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", @"Long7");
			}
			
			 // Set 19
			if (Times[0][0].Date >= new DateTime(2024, 8, 31))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", @"Long8");
			}
			
			 // Set 20
			if ((Times[0][0].Date >= new DateTime(2024, 8, 31))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Monday))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", @"Long9");
			}
			
			 // Set 21
			if (Times[0][0].Date >= new DateTime(2024, 12, 31))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", @"Long10");
			}
			
			 // Set 22
			if ((Times[0][0].Date >= new DateTime(2024, 12, 31))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Monday))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", @"Long11");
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
