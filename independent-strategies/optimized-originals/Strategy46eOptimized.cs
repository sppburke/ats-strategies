// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 27-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 27-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy46e (Strategy 46; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_46e/Strategy46e.cs
// Archive: downloads/gdrive/copy-of-strategy-46e__1_zH3BYvzd-FNMYlGzUAfsZJTujtQjAx8/src/Strategies/Strategy46e.cs
// Calendar day settings replace the following day-of-month literals wherever the same seasonal boundary occurs.
//   MarchStartDay replaces 17.
//   AprilStartDay replaces 1.
//   JuneEndDay replaces 30.
//   JulyEndDay replaces 21.
//   AugustStartDay replaces 1.
//   AugustEndDay replaces 31.
//   OctoberStartDay replaces 1.
//   OctoberEndDay replaces 31.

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
	public class Strategy46eOptimized : Strategy
	{
		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy46e (Strategy 46; not the author's settings). Based on Event Studies: March 17 to July 21, 2018 - 2022, customized by election cycle";
				Name										= "Strategy46eOptimized";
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
				AprilStartDay = 1;
				JuneEndDay = 30;
				JulyEndDay = 21;
				AugustStartDay = 1;
				AugustEndDay = 31;
				OctoberStartDay = 1;
				OctoberEndDay = 31;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 27-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				MarchStartDay = 26; AprilStartDay = 3; JulyEndDay = 11; AugustStartDay = 3; OctoberStartDay = 3;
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
			if ((Times[0][0].Date >= new DateTime(2022, 4, AprilStartDay))
				 && (Times[0][0].Date <= new DateTime(2022, 6, JuneEndDay)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((Times[0][0].Date >= new DateTime(2022, 8, AugustStartDay))
				 && (Times[0][0].Date <= new DateTime(2022, 8, AugustEndDay)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if ((Times[0][0].Date >= new DateTime(2021, 3, MarchStartDay))
				 && (Times[0][0].Date <= new DateTime(2021, 7, JulyEndDay)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 4
			if ((Times[0][0].Date >= new DateTime(2021, 10, OctoberStartDay))
				 && (Times[0][0].Date <= new DateTime(2021, 10, OctoberEndDay)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 5
			if ((Times[0][0].Date >= new DateTime(2020, 3, MarchStartDay))
				 && (Times[0][0].Date <= new DateTime(2020, 8, AugustEndDay)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 6
			if ((Times[0][0].Date >= new DateTime(2019, 3, MarchStartDay))
				 && (Times[0][0].Date <= new DateTime(2019, 6, JuneEndDay)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 7
			if ((Times[0][0].Date >= new DateTime(2019, 8, AugustStartDay))
				 && (Times[0][0].Date <= new DateTime(2019, 8, AugustEndDay)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 8
			if ((Times[0][0].Date >= new DateTime(2019, 10, OctoberStartDay))
				 && (Times[0][0].Date <= new DateTime(2019, 10, OctoberEndDay)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 9
			if ((Times[0][0].Date >= new DateTime(2018, 4, AprilStartDay))
				 && (Times[0][0].Date <= new DateTime(2018, 8, AugustEndDay)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
		}

		[NinjaScriptProperty]
		[Range(1, 31)]
		[Display(Name = "MarchStartDay", Order = 1, GroupName = "0. Optimized version")]
		public int MarchStartDay { get; set; }

		[NinjaScriptProperty]
		[Range(1, 30)]
		[Display(Name = "AprilStartDay", Order = 2, GroupName = "0. Optimized version")]
		public int AprilStartDay { get; set; }

		[NinjaScriptProperty]
		[Range(1, 30)]
		[Display(Name = "JuneEndDay", Order = 3, GroupName = "0. Optimized version")]
		public int JuneEndDay { get; set; }

		[NinjaScriptProperty]
		[Range(1, 31)]
		[Display(Name = "JulyEndDay", Order = 4, GroupName = "0. Optimized version")]
		public int JulyEndDay { get; set; }

		[NinjaScriptProperty]
		[Range(1, 31)]
		[Display(Name = "AugustStartDay", Order = 5, GroupName = "0. Optimized version")]
		public int AugustStartDay { get; set; }

		[NinjaScriptProperty]
		[Range(1, 31)]
		[Display(Name = "AugustEndDay", Order = 6, GroupName = "0. Optimized version")]
		public int AugustEndDay { get; set; }

		[NinjaScriptProperty]
		[Range(1, 31)]
		[Display(Name = "OctoberStartDay", Order = 7, GroupName = "0. Optimized version")]
		public int OctoberStartDay { get; set; }

		[NinjaScriptProperty]
		[Range(1, 31)]
		[Display(Name = "OctoberEndDay", Order = 8, GroupName = "0. Optimized version")]
		public int OctoberEndDay { get; set; }
	}
}
