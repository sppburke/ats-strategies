// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 80-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 80-minute bars, and set TP = 200, SL = 180.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy732023to2024 (Strategy 73; not the author's settings).
// Reference: boxsrc/Strategies/ATS_CT/Strategy732023to2024CT.cs
// Archived download: downloads/gdrive/strategy73__1Xqtdd3kVmR9qALasHOFtOPtigJOiK5hF/src/Strategies/Strategy732023to2024.cs
// Calendar and weekday tests use the reference copy's one-hour conversion from Central to Eastern time.
// OctDecThursdayContracts replaces 5 for Thursday entries in October through December 2023.
// OctDecWednesdayContracts replaces 3 for Wednesday entries in October through December 2023.
// AprJunContracts replaces 1 for all qualifying bars in April through June 2024.
// AprJunMondayContracts replaces 2 for Monday entries in April through June 2024.
// JulAugContracts replaces 3 for all qualifying bars in July and August 2024.
// JulAugMondayContracts replaces 5 for Monday entries in July and August 2024.
// NovDecContracts replaces 2 for all qualifying bars in November and December 2024.
// NovDecMondayContracts replaces 3 for Monday entries in November and December 2024.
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
	public class Strategy732023to2024Optimized : Strategy
	{
		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy732023to2024 (Strategy 73; not the author's settings). Based on Event Studies_Starts in October of 2023, and ends in December 2024.";
				Name										= "Strategy732023to2024Optimized";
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
				OctDecThursdayContracts = 5;
				OctDecWednesdayContracts = 3;
				AprJunContracts = 1;
				AprJunMondayContracts = 2;
				JulAugContracts = 3;
				JulAugMondayContracts = 5;
				NovDecContracts = 2;
				NovDecMondayContracts = 3;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 80-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				OctDecThursdayContracts = 1; OctDecWednesdayContracts = 1; AprJunMondayContracts = 1; JulAugContracts = 1;
				JulAugMondayContracts = 1; NovDecContracts = 1; NovDecMondayContracts = 1; SL = 900;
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
			if ((Times[0][0].AddHours(1).Date >= new DateTime(2023, 10, 1))
				 && (Times[0][0].AddHours(1).Date <= new DateTime(2023, 10, 31)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((Times[0][0].AddHours(1).Date >= new DateTime(2023, 10, 1))
				 && (Times[0][0].AddHours(1).Date <= new DateTime(2023, 10, 31))
				 && (Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Thursday))
			{
				EnterLong(OctDecThursdayContracts, "");
			}
			
			 // Set 3
			if ((Times[0][0].AddHours(1).Date >= new DateTime(2023, 10, 1))
				 && (Times[0][0].AddHours(1).Date <= new DateTime(2023, 10, 31))
				 && (Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Wednesday))
			{
				EnterLong(OctDecWednesdayContracts, "");
			}
			
			 // Set 4
			if ((Times[0][0].AddHours(1).Date >= new DateTime(2023, 11, 1))
				 && (Times[0][0].AddHours(1).Date <= new DateTime(2023, 12, 31))
				 && (Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Wednesday))
			{
				EnterLong(OctDecWednesdayContracts, "");
			}
			
			 // Set 5
			if ((Times[0][0].AddHours(1).Date >= new DateTime(2023, 11, 1))
				 && (Times[0][0].AddHours(1).Date <= new DateTime(2023, 12, 31))
				 && (Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Thursday))
			{
				EnterLong(OctDecThursdayContracts, "");
			}
			
			 // Set 6
			if ((Times[0][0].AddHours(1).Date >= new DateTime(2024, 4, 1))
				 && (Times[0][0].AddHours(1).Date <= new DateTime(2024, 6, 30)))
			{
				EnterLong(AprJunContracts, "");
			}
			
			 // Set 7
			if ((Times[0][0].AddHours(1).Date >= new DateTime(2024, 4, 1))
				 && (Times[0][0].AddHours(1).Date <= new DateTime(2024, 6, 30))
				 && (Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Monday))
			{
				EnterLong(AprJunMondayContracts, "");
			}
			
			 // Set 8
			if ((Times[0][0].AddHours(1).Date >= new DateTime(2024, 7, 1))
				 && (Times[0][0].AddHours(1).Date <= new DateTime(2024, 8, 31)))
			{
				EnterLong(JulAugContracts, "");
			}
			
			 // Set 9
			if ((Times[0][0].AddHours(1).Date >= new DateTime(2024, 7, 1))
				 && (Times[0][0].AddHours(1).Date <= new DateTime(2024, 8, 31))
				 && (Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Monday))
			{
				EnterLong(JulAugMondayContracts, "");
			}
			
			 // Set 10
			if ((Times[0][0].AddHours(1).Date >= new DateTime(2024, 11, 1))
				 && (Times[0][0].AddHours(1).Date <= new DateTime(2024, 12, 31)))
			{
				EnterLong(NovDecContracts, "");
			}
			
			 // Set 11
			if ((Times[0][0].AddHours(1).Date >= new DateTime(2024, 11, 1))
				 && (Times[0][0].AddHours(1).Date <= new DateTime(2024, 12, 31))
				 && (Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Monday))
			{
				EnterLong(NovDecMondayContracts, "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "OctDecThursdayContracts", Order = 1, GroupName = "0. Optimized version")]
		public int OctDecThursdayContracts { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "OctDecWednesdayContracts", Order = 2, GroupName = "0. Optimized version")]
		public int OctDecWednesdayContracts { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AprJunContracts", Order = 3, GroupName = "0. Optimized version")]
		public int AprJunContracts { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AprJunMondayContracts", Order = 4, GroupName = "0. Optimized version")]
		public int AprJunMondayContracts { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "JulAugContracts", Order = 5, GroupName = "0. Optimized version")]
		public int JulAugContracts { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "JulAugMondayContracts", Order = 6, GroupName = "0. Optimized version")]
		public int JulAugMondayContracts { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "NovDecContracts", Order = 7, GroupName = "0. Optimized version")]
		public int NovDecContracts { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "NovDecMondayContracts", Order = 8, GroupName = "0. Optimized version")]
		public int NovDecMondayContracts { get; set; }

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
