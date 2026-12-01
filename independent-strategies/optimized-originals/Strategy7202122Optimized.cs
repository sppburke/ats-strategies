// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 14-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 14-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy7202122 (Strategy 7; not the author's settings).
// Test-machine source: boxsrc/Strategies/ATS/Copy_of_Strategy_7_NT8/Strategy7202122.cs
// Archive source: downloads/gdrive/copy-of-strategy-7-nt8__1X8Ei9fbsDpghH_7NY4T2yfgL-qX74VGw/src/Strategies/Strategy7202122.cs
// New settings and the literals they replace:
//   MacdFastPeriod (the author's literal: 12)
//   MacdSlowPeriod (the author's literal: 26)
//   MacdSmoothPeriod (the author's literal: 9)
//   DoubleStochasticsPeriod (the author's literal: 10)
//   RssFastEmaPeriod (the author's literal: 10)
//   RssSlowEmaPeriod (the author's literal: 40)
//   RssLength (the author's literal: 5)
//   MacdCrossLookbackBars (the author's literal: 1)
//   OscillatorCrossLookbackBars (the author's literal: 1)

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
	public class Strategy7202122Optimized : Strategy
	{
		private MACD MACD1;
		private DoubleStochastics DoubleStochastics1;
		private RSS RSS1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy7202122 (Strategy 7; not the author's settings).";
				Name										= "Strategy7202122Optimized";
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

				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSmoothPeriod = 9;
				DoubleStochasticsPeriod = 10;
				RssFastEmaPeriod = 10;
				RssSlowEmaPeriod = 40;
				RssLength = 5;
				MacdCrossLookbackBars = 1;
				OscillatorCrossLookbackBars = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 14-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				MacdFastPeriod = 6; MacdSlowPeriod = 20; MacdSmoothPeriod = 6; DoubleStochasticsPeriod = 6; RssSlowEmaPeriod = 12;
				RssLength = 3;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSmoothPeriod);
				DoubleStochastics1				= DoubleStochastics(Close, DoubleStochasticsPeriod);
				RSS1				= RSS(Close, RssFastEmaPeriod, RssSlowEmaPeriod, RssLength);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1)
				return;

			 // Set 1
			if ((CrossAbove(MACD1.Default, MACD1.Avg, MacdCrossLookbackBars))
				 && (CrossAbove(DoubleStochastics1, RSS1, OscillatorCrossLookbackBars)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((CrossBelow(MACD1.Default, MACD1.Avg, MacdCrossLookbackBars))
				 && (CrossBelow(DoubleStochastics1, RSS1, OscillatorCrossLookbackBars)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
		}

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdFastPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int MacdFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSlowPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int MacdSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSmoothPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int MacdSmoothPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "DoubleStochasticsPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int DoubleStochasticsPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RssFastEmaPeriod", Order = 5, GroupName = "0. Optimized version")]
		public int RssFastEmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RssSlowEmaPeriod", Order = 6, GroupName = "0. Optimized version")]
		public int RssSlowEmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RssLength", Order = 7, GroupName = "0. Optimized version")]
		public int RssLength { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdCrossLookbackBars", Order = 8, GroupName = "0. Optimized version")]
		public int MacdCrossLookbackBars { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "OscillatorCrossLookbackBars", Order = 9, GroupName = "0. Optimized version")]
		public int OscillatorCrossLookbackBars { get; set; }
	}
}
