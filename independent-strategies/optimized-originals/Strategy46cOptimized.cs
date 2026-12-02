// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 100-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES: 100-minute bars, the same settings.
// Not run on MES: the figures and these settings are for NQ, MNQ, ES only.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy46c (Strategy 46; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_46c/Strategy46c.cs
// Archive: downloads/gdrive/copy-of-strategy-46c__1uFsu939wegWAR_m6ZOaRYit7WMYegKeE/src/Strategies/Strategy46c.cs
// MarchStartDay replaces 17 in the day field of its calendar boundary in each listed year.
// JulyEndDay replaces 21 in the day field of its calendar boundary in each listed year.
// OctoberStartDay replaces 1 in the day field of its calendar boundary in each listed year.
// OctoberEndDay replaces 31 in the day field of its calendar boundary in each listed year.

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
	public class Strategy46cOptimized : Strategy
	{
		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy46c (Strategy 46; not the author's settings). Long on Fridays within the listed seasonal windows.";
				Name										= "Strategy46cOptimized";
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

				MarchStartDay = 17;
				JulyEndDay = 21;
				OctoberStartDay = 1;
				OctoberEndDay = 31;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 100-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				MarchStartDay = 1; JulyEndDay = 14;
			}
			else if (State == State.Configure)
			{
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1)
				return;

			 // Set 1
			if ((Times[0][0].Date >= new DateTime(2021, 3, MarchStartDay))
				 && (Times[0][0].Date <= new DateTime(2021, 7, JulyEndDay))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Friday))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((Times[0][0].Date <= new DateTime(2021, 3, MarchStartDay))
				 && (Times[0][0].Date >= new DateTime(2021, 7, JulyEndDay))
				 && (Times[0][0].DayOfWeek != DayOfWeek.Friday))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 3
			if ((Times[0][0].Date >= new DateTime(2019, 3, MarchStartDay))
				 && (Times[0][0].Date <= new DateTime(2019, 7, JulyEndDay))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Friday))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 4
			if ((Times[0][0].Date <= new DateTime(2019, 3, MarchStartDay))
				 && (Times[0][0].Date >= new DateTime(2019, 7, JulyEndDay))
				 && (Times[0][0].DayOfWeek != DayOfWeek.Friday))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 5
			if ((Times[0][0].Date >= new DateTime(2017, 3, MarchStartDay))
				 && (Times[0][0].Date <= new DateTime(2017, 7, JulyEndDay))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Friday))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 6
			if ((Times[0][0].Date <= new DateTime(2017, 3, MarchStartDay))
				 && (Times[0][0].Date >= new DateTime(2017, 7, JulyEndDay))
				 && (Times[0][0].DayOfWeek != DayOfWeek.Friday))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 7
			if ((Times[0][0].Date >= new DateTime(2017, 10, OctoberStartDay))
				 && (Times[0][0].Date <= new DateTime(2017, 10, OctoberEndDay))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Friday))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 8
			if ((Times[0][0].Date > new DateTime(2017, 10, OctoberEndDay))
				 && (Times[0][0].DayOfWeek != DayOfWeek.Friday))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 9
			if ((Times[0][0].Date >= new DateTime(2019, 10, OctoberStartDay))
				 && (Times[0][0].Date <= new DateTime(2019, 10, OctoberEndDay))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Friday))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 10
			if ((Times[0][0].Date > new DateTime(2019, 10, OctoberEndDay))
				 && (Times[0][0].DayOfWeek != DayOfWeek.Friday))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 11
			if ((Times[0][0].Date >= new DateTime(2021, 10, OctoberStartDay))
				 && (Times[0][0].Date <= new DateTime(2021, 10, OctoberEndDay))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Friday))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 12
			if ((Times[0][0].Date > new DateTime(2021, 10, OctoberEndDay))
				 && (Times[0][0].DayOfWeek != DayOfWeek.Friday))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		[NinjaScriptProperty]
		[Range(1, 31)]
		[Display(Name = "MarchStartDay", Order = 1, GroupName = "0. Optimized version")]
		public int MarchStartDay { get; set; }

		[NinjaScriptProperty]
		[Range(1, 31)]
		[Display(Name = "JulyEndDay", Order = 2, GroupName = "0. Optimized version")]
		public int JulyEndDay { get; set; }

		[NinjaScriptProperty]
		[Range(1, 31)]
		[Display(Name = "OctoberStartDay", Order = 3, GroupName = "0. Optimized version")]
		public int OctoberStartDay { get; set; }

		[NinjaScriptProperty]
		[Range(1, 31)]
		[Display(Name = "OctoberEndDay", Order = 4, GroupName = "0. Optimized version")]
		public int OctoberEndDay { get; set; }
	}
}
