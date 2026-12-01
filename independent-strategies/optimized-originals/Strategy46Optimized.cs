// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 30-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 30-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy46 (Strategy 46; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_46/Strategy46.cs
// Download: downloads/gdrive/copy-of-strategy-46__173BdXAPZ4E0dNhw51lrZbyA9cqr9aUbI/src/Strategies/Strategy46.cs
// SeasonStartMonth replaces 3 in the five seasonal date tests.
// SeasonStartDay replaces 17 in the five seasonal date tests.
// SeasonEndMonth replaces 7 in the five seasonal date tests.
// SeasonEndDay replaces 21 in the five seasonal date tests.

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
	public class Strategy46Optimized : Strategy
	{
		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy46 (Strategy 46; not the author's settings).";
				Name										= "Strategy46Optimized";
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
				SeasonStartMonth = 3;
				SeasonStartDay = 17;
				SeasonEndMonth = 7;
				SeasonEndDay = 21;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 30-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				SeasonStartDay = 15; SeasonEndMonth = 8; SeasonEndDay = 15;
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
			if ((Times[0][0].Date >= new DateTime(2022, SeasonStartMonth, SeasonStartDay))
				 && (Times[0][0].Date <= new DateTime(2022, SeasonEndMonth, SeasonEndDay)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((Times[0][0].Date >= new DateTime(2021, SeasonStartMonth, SeasonStartDay))
				 && (Times[0][0].Date <= new DateTime(2021, SeasonEndMonth, SeasonEndDay)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if ((Times[0][0].Date >= new DateTime(2020, SeasonStartMonth, SeasonStartDay))
				 && (Times[0][0].Date <= new DateTime(2020, SeasonEndMonth, SeasonEndDay)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 4
			if ((Times[0][0].Date >= new DateTime(2019, SeasonStartMonth, SeasonStartDay))
				 && (Times[0][0].Date <= new DateTime(2019, SeasonEndMonth, SeasonEndDay)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 5
			if ((Times[0][0].Date >= new DateTime(2018, SeasonStartMonth, SeasonStartDay))
				 && (Times[0][0].Date <= new DateTime(2018, SeasonEndMonth, SeasonEndDay)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
		}

		[NinjaScriptProperty]
		[Range(1, 12)]
		[Display(Name = "SeasonStartMonth", Order = 1, GroupName = "0. Optimized version")]
		public int SeasonStartMonth { get; set; }

		[NinjaScriptProperty]
		[Range(1, 28)]
		[Display(Name = "SeasonStartDay", Order = 2, GroupName = "0. Optimized version")]
		public int SeasonStartDay { get; set; }

		[NinjaScriptProperty]
		[Range(1, 12)]
		[Display(Name = "SeasonEndMonth", Order = 3, GroupName = "0. Optimized version")]
		public int SeasonEndMonth { get; set; }

		[NinjaScriptProperty]
		[Range(1, 28)]
		[Display(Name = "SeasonEndDay", Order = 4, GroupName = "0. Optimized version")]
		public int SeasonEndDay { get; set; }
	}
}
