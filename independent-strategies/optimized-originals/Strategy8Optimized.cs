// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 3-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 3-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy8 (Strategy 8; not the author's settings).
// Reference: boxsrc/Strategies/ATS_CT/Strategy8CT.cs (US Central clock).
// Download: downloads/gdrive/copy-of-strategy-8-nt8__1T2YjuWyEU34UPsLx9Sf3SVZJXnd-Ghhj/src/Strategies/Strategy8.cs
// ShortStartHour = 9, ShortStartMinute = 30, ShortStartSecond = 0 replace the strict lower time bound.
// ShortEndHour = 10, ShortEndMinute = 30, ShortEndSecond = 0 replace the strict upper time bound.
// PriceStochasticsPeriod = 10 replaces the DoubleStochastics period on Close.
// RssFastPeriod = 10, RssSlowPeriod = 40 and RssLength = 5 replace the three RSS arguments on Close.
// RssStochasticsPeriod = 10 replaces the DoubleStochasticsinput period on RSS.
// PfePeriod = 14 and PfeSmooth = 10 replace the PFE arguments on Close.
// PfeStochasticsPeriod = 10 replaces the DoubleStochasticsinput period on PFE.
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
	public class Strategy8Optimized : Strategy
	{
		private DoubleStochastics DoubleStochastics1;
		private RSS RSS1;
		private DoubleStochasticsinput DoubleStochasticsinput1;
		private PFE PFE1;
		private DoubleStochasticsinput DoubleStochasticsinput2;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy8 (Strategy 8; not the author's settings).";
				Name										= "Strategy8Optimized";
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
				SL					= 400;
				ShortStartHour = 9;
				ShortStartMinute = 30;
				ShortStartSecond = 0;
				ShortEndHour = 10;
				ShortEndMinute = 30;
				ShortEndSecond = 0;
				PriceStochasticsPeriod = 10;
				RssFastPeriod = 10;
				RssSlowPeriod = 40;
				RssLength = 5;
				RssStochasticsPeriod = 10;
				PfePeriod = 14;
				PfeSmooth = 10;
				PfeStochasticsPeriod = 10;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 3-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				ShortStartMinute = 38; ShortEndMinute = 7; RssSlowPeriod = 24; PfePeriod = 8;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				DoubleStochastics1				= DoubleStochastics(Close, PriceStochasticsPeriod);
				RSS1				= RSS(Close, RssFastPeriod, RssSlowPeriod, RssLength);
				DoubleStochasticsinput1				= DoubleStochasticsinput(RSS1, RssStochasticsPeriod);
				PFE1				= PFE(Close, PfePeriod, PfeSmooth);
				DoubleStochasticsinput2				= DoubleStochasticsinput(PFE1, PfeStochasticsPeriod);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1)
				return;

			 // Set 1
			if ((IsRising(DoubleStochastics1.K) == true)
				 && (IsRising(DoubleStochasticsinput1.K) == true)
				 && (IsRising(PFE1) == true)
				 && (IsRising(RSS1) == true)
				 && (IsRising(DoubleStochasticsinput2.K) == true)
				 && (Times[0][0].TimeOfDay > new TimeSpan(ShortStartHour, ShortStartMinute, ShortStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(ShortEndHour, ShortEndMinute, ShortEndSecond)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((IsRising(DoubleStochastics1.K) == false)
				 && (IsRising(PFE1) == false)
				 && (IsRising(RSS1) == false)
				 && (IsRising(DoubleStochasticsinput1.K) == false)
				 && (IsRising(DoubleStochasticsinput2.K) == false))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="SL", Order=1, GroupName="Parameters")]
		public int SL
		{ get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "ShortStartHour", Order = 1, GroupName = "0. Optimized version")]
		public int ShortStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "ShortStartMinute", Order = 2, GroupName = "0. Optimized version")]
		public int ShortStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "ShortStartSecond", Order = 3, GroupName = "0. Optimized version")]
		public int ShortStartSecond { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "ShortEndHour", Order = 4, GroupName = "0. Optimized version")]
		public int ShortEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "ShortEndMinute", Order = 5, GroupName = "0. Optimized version")]
		public int ShortEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "ShortEndSecond", Order = 6, GroupName = "0. Optimized version")]
		public int ShortEndSecond { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PriceStochasticsPeriod", Order = 7, GroupName = "0. Optimized version")]
		public int PriceStochasticsPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RssFastPeriod", Order = 8, GroupName = "0. Optimized version")]
		public int RssFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RssSlowPeriod", Order = 9, GroupName = "0. Optimized version")]
		public int RssSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RssLength", Order = 10, GroupName = "0. Optimized version")]
		public int RssLength { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RssStochasticsPeriod", Order = 11, GroupName = "0. Optimized version")]
		public int RssStochasticsPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PfePeriod", Order = 12, GroupName = "0. Optimized version")]
		public int PfePeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PfeSmooth", Order = 13, GroupName = "0. Optimized version")]
		public int PfeSmooth { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PfeStochasticsPeriod", Order = 14, GroupName = "0. Optimized version")]
		public int PfeStochasticsPeriod { get; set; }
		#endregion

	}
}
