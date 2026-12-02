// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 30-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 30-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy35 (Strategy 35; not the author's settings).
// Test-machine reference: boxsrc/Strategies/ATS/Copy_of_Strategy_35_NT8/Strategy35.cs
// Archived download: downloads/gdrive/copy-of-strategy-35-nt8__1cnli54VduppcRnuln-OWBOpkOrxx6UI5/src/Strategies/Strategy35.cs
// The added 36-range Last series follows the primary instrument in place of the fixed NQ 12-26 contract.
// MacdFastPeriod replaces 12 for the MACD fast EMA period.
// MacdSlowPeriod replaces 26 for the MACD slow EMA period.
// MacdSignalPeriod replaces 9 for the MACD signal smoothing period.
// DoubleStochasticsPeriod replaces 10 for the double stochastic period.
// RssFastPeriod replaces 10 for the first RSS EMA period.
// RssSlowPeriod replaces 40 for the second RSS EMA period.
// RssRsiPeriod replaces 5 for the RSS spread RSI period.
// MacdCrossLookback replaces 1 for the lookback on both MACD crosses.
// OscillatorCrossLookback replaces 1 for the lookback on both DoubleStochastics/RSS crosses.
// VolumeLookback replaces 1 for the earlier volume bar and the secondary-series availability check.
// Platform settings of the study's runs: IsExitOnSessionCloseStrategy = false (the author's file: true).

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
	public class Strategy35Optimized : Strategy
	{
		private MACD MACD1;
		
		private DoubleStochastics DoubleStochastics1;
		private RSS RSS1;
		private VOL VOL1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= "OPTIMIZED version of the author's open-source ATS class Strategy35 (Strategy 35; not the author's settings).";
				Name										= "Strategy35Optimized";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 1;
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= false;   // the set-up of the study's runs (the author's file: true)
				ExitOnSessionCloseSeconds					= 30;
				IsFillLimitOnTouch							= false;
				MaximumBarsLookBack							= MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution							= OrderFillResolution.Standard;
				OrderFillResolutionType						= BarsPeriodType.Tick;
				OrderFillResolutionValue					= 1;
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
				Vol7					= 1;

				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSignalPeriod = 9;
				DoubleStochasticsPeriod = 10;
				RssFastPeriod = 10;
				RssSlowPeriod = 40;
				RssRsiPeriod = 5;
				MacdCrossLookback = 1;
				OscillatorCrossLookback = 1;
				VolumeLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 30-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				MacdSlowPeriod = 42; DoubleStochasticsPeriod = 2; RssRsiPeriod = 3;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(Data.BarsPeriodType.Range, 36);
			}
			else if (State == State.DataLoaded)
			{				
				MACD1				= MACD(Closes[1], MacdFastPeriod, MacdSlowPeriod, MacdSignalPeriod);
				DoubleStochastics1				= DoubleStochastics(Closes[1], DoubleStochasticsPeriod);
				RSS1				= RSS(Closes[1], RssFastPeriod, RssSlowPeriod, RssRsiPeriod);
				VOL1				= VOL(Closes[1]);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1
			|| CurrentBars[1] < VolumeLookback)
				return;

			 // Set 1
			if ((CrossAbove(MACD1.Default, MACD1.Avg, MacdCrossLookback))
				 && (CrossAbove(DoubleStochastics1, RSS1, OscillatorCrossLookback))
				 && (VOL1[0] > (VOL1[VolumeLookback] * Vol7) ))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((CrossBelow(MACD1.Default, MACD1.Avg, MacdCrossLookback))
				 && (CrossBelow(DoubleStochastics1, RSS1, OscillatorCrossLookback))
				 && (VOL1[0] < (VOL1[VolumeLookback] * Vol7) ))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
		}

		#region Properties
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
		[Display(Name = "MacdSignalPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int MacdSignalPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "DoubleStochasticsPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int DoubleStochasticsPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RssFastPeriod", Order = 5, GroupName = "0. Optimized version")]
		public int RssFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RssSlowPeriod", Order = 6, GroupName = "0. Optimized version")]
		public int RssSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RssRsiPeriod", Order = 7, GroupName = "0. Optimized version")]
		public int RssRsiPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "MacdCrossLookback", Order = 8, GroupName = "0. Optimized version")]
		public int MacdCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "OscillatorCrossLookback", Order = 9, GroupName = "0. Optimized version")]
		public int OscillatorCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "VolumeLookback", Order = 10, GroupName = "0. Optimized version")]
		public int VolumeLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Vol7", Order=1, GroupName="Parameters")]
		public int Vol7
		{ get; set; }
		#endregion

	}
}
