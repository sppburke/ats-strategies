// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 35-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 35-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy81Long (Strategy 81; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy81_Long/Strategy81Long.cs
// Archive: downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Strategies/Strategy81Long.cs
// The added one-tick Last series follows the primary instrument using the two-argument overload.
// EntryCutoffHour replaces 11 (hour of the strict entry cutoff).
// EntryCutoffMinute replaces 30 (minute of the strict entry cutoff).
// EntryCutoffSecond replaces 0 (second of the strict entry cutoff).
// ExitCrossLookback replaces 1 (lookback in bars for all three exit crosses).
// ExitStochLevel replaces 10 (level crossed by the MACD-line stochastic on exit).
// BlockTradeMinimumSize replaces 100 (minimum transaction size passed to BlockVolume).
// MacdFastPeriod replaces 12 (MACD fast period).
// MacdSlowPeriod replaces 26 (MACD slow period).
// MacdSmoothPeriod replaces 9 (MACD average smoothing period).
// MacdDiffStochPeriod replaces 10 (double-stochastic period for the MACD difference).
// MacdLineStochPeriod replaces 10 (double-stochastic period for the MACD line).
// LinRegPeriod replaces 14 (linear regression period).
// VwmaPeriod replaces 14 (volume-weighted moving average period).
// Long0BlockBarsAgo replaces 0 (block-volume observation for Long0, in bars ago).
// Long1BlockBarsAgo replaces 1 (block-volume observation for Long1, in bars ago).
// Long2BlockBarsAgo replaces 2 (block-volume observation for Long2, in bars ago).
// Long3BlockBarsAgo replaces 3 (block-volume observation for Long3, in bars ago).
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
	public class Strategy81LongOptimized : Strategy
	{
		private BlockVolume BlockVolume1;
		private MACD MACD1;
		private DoubleStochasticsinput DoubleStochasticsinput1;
		private DoubleStochasticsinput DoubleStochasticsinput2;
		private LinReg LinReg1;
		private VWMA VWMA1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy81Long (Strategy 81; not the author's settings).";
				Name										= "Strategy81LongOptimized";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 20;
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= true;
				ExitOnSessionCloseSeconds					= 30;
				IsFillLimitOnTouch							= false;
				MaximumBarsLookBack							= MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution							= OrderFillResolution.Standard;
				Slippage									= 0;
				StartBehavior								= StartBehavior.WaitUntilFlat;
				TimeInForce									= TimeInForce.Gtc;
				TraceOrders									= true;
				RealtimeErrorHandling						= RealtimeErrorHandling.StopCancelClose;
				StopTargetHandling							= StopTargetHandling.PerEntryExecution;
				BarsRequiredToTrade							= 1;
				// Disable this property for performance gains in Strategy Analyzer optimizations
				// See the Help Guide for additional information
				IsInstantiatedOnEachOptimizationIteration	= true;
				DSLong					= 20;
				BlockVolumeLong					= 100;
				QuantityLong0					= 1;
				QuantityLong1					= 1;
				QuantityLong2					= 1;
				QuantityLong3					= 1;
				EntryCutoffHour = 11;
				EntryCutoffMinute = 30;
				EntryCutoffSecond = 0;
				ExitCrossLookback = 1;
				ExitStochLevel = 10;
				BlockTradeMinimumSize = 100;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSmoothPeriod = 9;
				MacdDiffStochPeriod = 10;
				MacdLineStochPeriod = 10;
				LinRegPeriod = 14;
				VwmaPeriod = 14;
				Long0BlockBarsAgo = 0;
				Long1BlockBarsAgo = 1;
				Long2BlockBarsAgo = 2;
				Long3BlockBarsAgo = 3;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 35-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				EntryCutoffHour = 10; ExitCrossLookback = 2; ExitStochLevel = 6; BlockTradeMinimumSize = 140; MacdLineStochPeriod = 14;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(Data.BarsPeriodType.Tick, 1);
			}
			else if (State == State.DataLoaded)
			{				
				BlockVolume1				= BlockVolume(Close, BlockTradeMinimumSize, CountType.Volume);
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSmoothPeriod);
				DoubleStochasticsinput1				= DoubleStochasticsinput(MACD1.Diff, MacdDiffStochPeriod);
				DoubleStochasticsinput2				= DoubleStochasticsinput(MACD1.Default, MacdLineStochPeriod);
				LinReg1				= LinReg(Close, LinRegPeriod);
				VWMA1				= VWMA(Close, VwmaPeriod);
				BlockVolume1.Plots[0].Brush = Brushes.DarkRed;
				MACD1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[1].Brush = Brushes.Crimson;
				MACD1.Plots[2].Brush = Brushes.DodgerBlue;
				DoubleStochasticsinput1.Plots[0].Brush = Brushes.Crimson;
				DoubleStochasticsinput2.Plots[0].Brush = Brushes.Crimson;
				LinReg1.Plots[0].Brush = Brushes.Goldenrod;
				VWMA1.Plots[0].Brush = Brushes.DodgerBlue;
				AddChartIndicator(BlockVolume1);
				AddChartIndicator(MACD1);
				AddChartIndicator(DoubleStochasticsinput1);
				AddChartIndicator(DoubleStochasticsinput2);
				AddChartIndicator(LinReg1);
				AddChartIndicator(VWMA1);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 3)
				return;

			 // Set 1
			if ((BlockVolume1[Long0BlockBarsAgo] >= BlockVolumeLong)
				 && (IsRising(DoubleStochasticsinput1.K) == true)
				 && (DoubleStochasticsinput2[0] < DSLong)
				 && (Times[0][0].TimeOfDay < new TimeSpan(EntryCutoffHour, EntryCutoffMinute, EntryCutoffSecond)))
			{
				EnterLong(Convert.ToInt32(QuantityLong0), @"Long0");
			}
			
			 // Set 2
			if ((CrossAbove(MACD1.Default, MACD1.Avg, ExitCrossLookback))
				 || (CrossAbove(LinReg1, VWMA1, ExitCrossLookback))
				 || (CrossAbove(DoubleStochasticsinput2, ExitStochLevel, ExitCrossLookback)))
			{
				ExitLong(Convert.ToInt32(QuantityLong0), "", @"Long0");
			}
			
			 // Set 3
			if ((BlockVolume1[Long1BlockBarsAgo] >= BlockVolumeLong)
				 && (IsRising(DoubleStochasticsinput2.K) == true)
				 && (DoubleStochasticsinput2[0] < DSLong)
				 && (Times[0][0].TimeOfDay < new TimeSpan(EntryCutoffHour, EntryCutoffMinute, EntryCutoffSecond)))
			{
				EnterLong(Convert.ToInt32(QuantityLong1), @"Long1");
			}
			
			 // Set 4
			if ((BlockVolume1[Long2BlockBarsAgo] >= BlockVolumeLong)
				 && (IsRising(DoubleStochasticsinput2.K) == true)
				 && (DoubleStochasticsinput2[0] < DSLong)
				 && (Times[0][0].TimeOfDay < new TimeSpan(EntryCutoffHour, EntryCutoffMinute, EntryCutoffSecond)))
			{
				EnterLong(Convert.ToInt32(QuantityLong2), @"Long2");
			}
			
			 // Set 5
			if ((BlockVolume1[Long3BlockBarsAgo] >= BlockVolumeLong)
				 && (IsRising(DoubleStochasticsinput2.K) == true)
				 && (DoubleStochasticsinput2[0] < DSLong)
				 && (Times[0][0].TimeOfDay < new TimeSpan(EntryCutoffHour, EntryCutoffMinute, EntryCutoffSecond)))
			{
				EnterLong(Convert.ToInt32(QuantityLong3), @"Long3");
			}
			
			 // Set 6
			if ((CrossAbove(MACD1.Default, MACD1.Avg, ExitCrossLookback))
				 || (CrossAbove(LinReg1, VWMA1, ExitCrossLookback))
				 || (CrossAbove(DoubleStochasticsinput2, ExitStochLevel, ExitCrossLookback)))
			{
				ExitLong(Convert.ToInt32(QuantityLong1), "", @"Long1");
			}
			
			 // Set 7
			if ((CrossAbove(MACD1.Default, MACD1.Avg, ExitCrossLookback))
				 || (CrossAbove(LinReg1, VWMA1, ExitCrossLookback))
				 || (CrossAbove(DoubleStochasticsinput2, ExitStochLevel, ExitCrossLookback)))
			{
				ExitLong(Convert.ToInt32(QuantityLong2), "", @"Long2");
			}
			
			 // Set 8
			if ((CrossAbove(MACD1.Default, MACD1.Avg, ExitCrossLookback))
				 || (CrossAbove(LinReg1, VWMA1, ExitCrossLookback))
				 || (CrossAbove(DoubleStochasticsinput2, ExitStochLevel, ExitCrossLookback)))
			{
				ExitLong(Convert.ToInt32(QuantityLong3), "", @"Long3");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "EntryCutoffHour", Order = 1, GroupName = "0. Optimized version")]
		public int EntryCutoffHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryCutoffMinute", Order = 2, GroupName = "0. Optimized version")]
		public int EntryCutoffMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryCutoffSecond", Order = 3, GroupName = "0. Optimized version")]
		public int EntryCutoffSecond { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ExitCrossLookback", Order = 4, GroupName = "0. Optimized version")]
		public int ExitCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "ExitStochLevel", Order = 5, GroupName = "0. Optimized version")]
		public int ExitStochLevel { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "BlockTradeMinimumSize", Order = 6, GroupName = "0. Optimized version")]
		public int BlockTradeMinimumSize { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdFastPeriod", Order = 7, GroupName = "0. Optimized version")]
		public int MacdFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSlowPeriod", Order = 8, GroupName = "0. Optimized version")]
		public int MacdSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSmoothPeriod", Order = 9, GroupName = "0. Optimized version")]
		public int MacdSmoothPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdDiffStochPeriod", Order = 10, GroupName = "0. Optimized version")]
		public int MacdDiffStochPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdLineStochPeriod", Order = 11, GroupName = "0. Optimized version")]
		public int MacdLineStochPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "LinRegPeriod", Order = 12, GroupName = "0. Optimized version")]
		public int LinRegPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "VwmaPeriod", Order = 13, GroupName = "0. Optimized version")]
		public int VwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(0, 3)]
		[Display(Name = "Long0BlockBarsAgo", Order = 14, GroupName = "0. Optimized version")]
		public int Long0BlockBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(0, 3)]
		[Display(Name = "Long1BlockBarsAgo", Order = 15, GroupName = "0. Optimized version")]
		public int Long1BlockBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(0, 3)]
		[Display(Name = "Long2BlockBarsAgo", Order = 16, GroupName = "0. Optimized version")]
		public int Long2BlockBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(0, 3)]
		[Display(Name = "Long3BlockBarsAgo", Order = 17, GroupName = "0. Optimized version")]
		public int Long3BlockBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="DSLong", Order=1, GroupName="Parameters")]
		public int DSLong
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="BlockVolumeLong", Order=2, GroupName="Parameters")]
		public int BlockVolumeLong
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="QuantityLong0", Order=3, GroupName="Parameters")]
		public int QuantityLong0
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="QuantityLong1", Order=4, GroupName="Parameters")]
		public int QuantityLong1
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="QuantityLong2", Order=5, GroupName="Parameters")]
		public int QuantityLong2
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="QuantityLong3", Order=6, GroupName="Parameters")]
		public int QuantityLong3
		{ get; set; }
		#endregion

	}
}
