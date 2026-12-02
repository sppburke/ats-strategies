// ---- DEFAULTS: THE AUTHOR'S REFERENCE SETTINGS (2026-12-01; no candidate qualified for the final comparison) ----
// NQ and MNQ: 1-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 1-minute bars, the same settings.
// On the micros the settings in account currency are one tenth: MNQ MaxPnl = 100, MaxlossPnl = -100; MES MaxPnl = 100, MaxlossPnl = -100 (set them: nothing is converted by itself; a whole-number setting is rounded, as in the runs on the micros).
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy0 (Strategy 0; the author's reference settings are its defaults: no candidate qualified for the final comparison).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_0/Strategy0.cs
// Download: downloads/gdrive/copy-of-strategy-0__1bVMQfccmRv0dIcqe4V7ZVkB93MGxThLp/src/Strategies/Strategy0.cs
// MacdFastPeriod replaces 12, MacdSlowPeriod replaces 26, and MacdSignalPeriod replaces 9 in MACD(Close, 12, 26, 9).
// DiffLookbackBars replaces 1 in both prior-histogram reads and the corresponding history guard.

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
	public class Strategy0Optimized : Strategy
	{
		private bool Dailylimitreached;

		private MACD MACD1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy0 (Strategy 0; the author's reference settings are its defaults: no candidate qualified for the final comparison).";
				Name										= "Strategy0Optimized";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 1;
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= true;
				ExitOnSessionCloseSeconds					= 30;
				IsFillLimitOnTouch							= false;
				MaximumBarsLookBack							= MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution							= OrderFillResolution.High;
				OrderFillResolutionType						= BarsPeriodType.Minute;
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
				MACDtop					= 1;
				MACDbottom					= -1;
				MaxPnl					= 50;
				MaxlossPnl					= -1000;
				SL					= 60;
				TP					= 20;
				MACDDifftop					= 1;
				MACDDiffbottom					= -1;
				MacdFastPeriod					= 12;
				MacdSlowPeriod					= 26;
				MacdSignalPeriod					= 9;
				DiffLookbackBars					= 1;
				Dailylimitreached					= false;
				// ---- OPTIMIZED DEFAULTS (2026-12-01: the author's reference settings; none of the candidates compared improved on them). The lines above are the values this class started from. ----
				MaxPnl = 1000; TP = 30; MACDDifftop = 2; MACDDiffbottom = -2;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSignalPeriod);
				MACD1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[1].Brush = Brushes.Crimson;
				MACD1.Plots[2].Brush = Brushes.DodgerBlue;
				AddChartIndicator(MACD1);
				SetProfitTarget("", CalculationMode.Ticks, TP);
				SetStopLoss("", CalculationMode.Ticks, SL, false);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < DiffLookbackBars)
				return;

			 // Set 1
			if ((Dailylimitreached == false)
				 && (MACD1.Avg[0] >= MACDbottom)
				 && (MACD1.Avg[0] <= MACDtop)
				 && (MACD1.Diff[0] >= MACDDifftop)
				 && (MACD1.Diff[DiffLookbackBars] > MACD1.Diff[0]))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit >= MaxPnl)
				 || (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit <= MaxlossPnl))
			{
				Dailylimitreached = true;
			}
			
			 // Set 3
			if ((Dailylimitreached == false)
				 && (MACD1.Diff[0] <= MACDDiffbottom)
				 && (MACD1.Diff[DiffLookbackBars] < MACD1.Diff[0])
				 && (MACD1.Avg[0] >= MACDbottom)
				 && (MACD1.Avg[0] <= MACDtop))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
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
		[Range(1, 255)]
		[Display(Name = "DiffLookbackBars", Order = 4, GroupName = "0. Optimized version")]
		public int DiffLookbackBars { get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="MACDtop", Order=1, GroupName="Parameters")]
		public int MACDtop
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="MACDbottom", Order=2, GroupName="Parameters")]
		public int MACDbottom
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="MaxPnl", Order=3, GroupName="Parameters")]
		public int MaxPnl
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-2000, int.MaxValue)]
		[Display(Name="MaxlossPnl", Order=4, GroupName="Parameters")]
		public int MaxlossPnl
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="SL", Order=5, GroupName="Parameters")]
		public int SL
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="TP", Order=6, GroupName="Parameters")]
		public int TP
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-10, int.MaxValue)]
		[Display(Name="MACDDifftop", Order=7, GroupName="Parameters")]
		public int MACDDifftop
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-10, int.MaxValue)]
		[Display(Name="MACDDiffbottom", Order=8, GroupName="Parameters")]
		public int MACDDiffbottom
		{ get; set; }
		#endregion

	}
}
