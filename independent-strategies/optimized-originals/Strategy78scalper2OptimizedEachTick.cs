// ---- OPTIMIZED EACH-TICK VARIANT (2026-11-29) ----
// The author's class acts inside the bar (Calculate.OnEachTick); this variant keeps that mode. Its settings were chosen on the tick
// history (NQ from 2025-11-21, ES to 2026-11-13) with a simulator of the class, so they rest on about twelve months.
// Chart on NQ: 13-minute bars, the defaults of this class (MNQ: the same; the micros were not simulated).
// Chart on ES: 13-minute bars, and set TP = 4, TP2 = 3 (MES: the same).
// MaxEntriesPerBar (0 = no limit, the author's behaviour) was added; nothing else of the author's rules is changed.
// The bar-close variant (Strategy78scalper2Optimized.cs) follows when the class's turn in the study comes; how both were made: README.md beside this file.
// Each-tick study of Strategy78scalper2 with an optional per-primary-bar entry limit.
// OPTIMIZED version of the author's open-source ATS class Strategy78scalper2 (Strategy 78; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy_78v2/Strategy78scalper2.cs
// Archive: downloads/gdrive/strategy-78v2__11Vr6698nOcpMNCYt68gLCg8nMrdo_Ktf/src/Strategies/Strategy78scalper2.cs
// The 43 added minute series follow the primary instrument. The same-instrument overload uses Last data.
// MacdFastPeriod replaces 12, MacdSlowPeriod replaces 26, and MacdSmoothPeriod replaces 9 in MACD.
// DoubleStochasticPeriod replaces 10 in DoubleStochasticsinput.
// EntryCrossLookback replaces 2 in both entry cross tests.
// ExitCrossLevel replaces 90 and ExitCrossLookback replaces 1 in the exit cross test.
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
	public class Strategy78scalper2OptimizedEachTick : Strategy
	{
		private MACD MACD1;
		private DoubleStochasticsinput DoubleStochasticsinput1;
		private int entriesThisBar;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy78scalper2 (Strategy 78; not the author's settings).";
				Name										= "Strategy78scalper2OptimizedEachTick";
				Calculate									= Calculate.OnEachTick;
				EntriesPerDirection							= 50;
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
				DSTop					= 90;
				TP					= 5;
				SL					= 20;
				SL2					= 1000;
				TP2					= 250;
				Dstop1					= 90;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSmoothPeriod = 9;
				DoubleStochasticPeriod = 10;
				EntryCrossLookback = 2;
				ExitCrossLevel = 90;
				ExitCrossLookback = 1;
				MaxEntriesPerBar = 0;
				// ---- OPTIMIZED DEFAULTS (each-tick variant, chosen 2026-11-29 on the tick history). The lines above are the values this class started from. ----
				DoubleStochasticPeriod = 14; ExitCrossLevel = 80; MaxEntriesPerBar = 2; DSTop = 96; TP = 20; TP2 = 15;
				Dstop1 = 86;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(Data.BarsPeriodType.Minute, 80);
				AddDataSeries(Data.BarsPeriodType.Minute, 79);
				AddDataSeries(Data.BarsPeriodType.Minute, 78);
				AddDataSeries(Data.BarsPeriodType.Minute, 77);
				AddDataSeries(Data.BarsPeriodType.Minute, 76);
				AddDataSeries(Data.BarsPeriodType.Minute, 75);
				AddDataSeries(Data.BarsPeriodType.Minute, 74);
				AddDataSeries(Data.BarsPeriodType.Minute, 73);
				AddDataSeries(Data.BarsPeriodType.Minute, 72);
				AddDataSeries(Data.BarsPeriodType.Minute, 71);
				AddDataSeries(Data.BarsPeriodType.Minute, 17);
				AddDataSeries(Data.BarsPeriodType.Minute, 22);
				AddDataSeries(Data.BarsPeriodType.Minute, 28);
				AddDataSeries(Data.BarsPeriodType.Minute, 30);
				AddDataSeries(Data.BarsPeriodType.Minute, 33);
				AddDataSeries(Data.BarsPeriodType.Minute, 34);
				AddDataSeries(Data.BarsPeriodType.Minute, 35);
				AddDataSeries(Data.BarsPeriodType.Minute, 38);
				AddDataSeries(Data.BarsPeriodType.Minute, 41);
				AddDataSeries(Data.BarsPeriodType.Minute, 40);
				AddDataSeries(Data.BarsPeriodType.Minute, 44);
				AddDataSeries(Data.BarsPeriodType.Minute, 45);
				AddDataSeries(Data.BarsPeriodType.Minute, 46);
				AddDataSeries(Data.BarsPeriodType.Minute, 49);
				AddDataSeries(Data.BarsPeriodType.Minute, 50);
				AddDataSeries(Data.BarsPeriodType.Minute, 51);
				AddDataSeries(Data.BarsPeriodType.Minute, 52);
				AddDataSeries(Data.BarsPeriodType.Minute, 55);
				AddDataSeries(Data.BarsPeriodType.Minute, 56);
				AddDataSeries(Data.BarsPeriodType.Minute, 57);
				AddDataSeries(Data.BarsPeriodType.Minute, 58);
				AddDataSeries(Data.BarsPeriodType.Minute, 59);
				AddDataSeries(Data.BarsPeriodType.Minute, 60);
				AddDataSeries(Data.BarsPeriodType.Minute, 62);
				AddDataSeries(Data.BarsPeriodType.Minute, 68);
				AddDataSeries(Data.BarsPeriodType.Minute, 69);
				AddDataSeries(Data.BarsPeriodType.Minute, 70);
				AddDataSeries(Data.BarsPeriodType.Minute, 82);
				AddDataSeries(Data.BarsPeriodType.Minute, 83);
				AddDataSeries(Data.BarsPeriodType.Minute, 84);
				AddDataSeries(Data.BarsPeriodType.Minute, 86);
				AddDataSeries(Data.BarsPeriodType.Minute, 87);
				AddDataSeries(Data.BarsPeriodType.Minute, 9);
			}
			else if (State == State.DataLoaded)
			{				
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSmoothPeriod);
				DoubleStochasticsinput1				= DoubleStochasticsinput(MACD1.Default, DoubleStochasticPeriod);
				MACD1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[1].Brush = Brushes.Crimson;
				MACD1.Plots[2].Brush = Brushes.DodgerBlue;
				DoubleStochasticsinput1.Plots[0].Brush = Brushes.Crimson;
				AddChartIndicator(MACD1);
				AddChartIndicator(DoubleStochasticsinput1);
				SetProfitTarget(@"Short1", CalculationMode.Ticks, TP);
				SetProfitTarget(@"Long1", CalculationMode.Ticks, TP2);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 2)
				return;

			if (IsFirstTickOfBar)
				entriesThisBar = 0;
			bool mayEnter = MaxEntriesPerBar <= 0 || entriesThisBar < MaxEntriesPerBar;

			 // Set 1
			if ((CrossAbove(DoubleStochasticsinput1, DSTop, EntryCrossLookback))
				 && (CrossBelow(DoubleStochasticsinput1, Dstop1, EntryCrossLookback)) && mayEnter)
			{
				if (Position.MarketPosition != MarketPosition.Long)
					entriesThisBar++;
				EnterLong(Convert.ToInt32(DefaultQuantity), @"Long1");
			}
			
			 // Set 2
			if (CrossBelow(DoubleStochasticsinput1, ExitCrossLevel, ExitCrossLookback))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", @"Long1");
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
		[Display(Name = "MacdSmoothPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int MacdSmoothPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "DoubleStochasticPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int DoubleStochasticPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "EntryCrossLookback", Order = 5, GroupName = "0. Optimized version")]
		public int EntryCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "ExitCrossLevel", Order = 6, GroupName = "0. Optimized version")]
		public int ExitCrossLevel { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ExitCrossLookback", Order = 7, GroupName = "0. Optimized version")]
		public int ExitCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(0, int.MaxValue)]
		[Display(Name = "MaxEntriesPerBar", Order = 8, GroupName = "0. Optimized version")]
		public int MaxEntriesPerBar { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="DSTop", Order=1, GroupName="Parameters")]
		public int DSTop
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="TP", Order=2, GroupName="Parameters")]
		public int TP
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="SL", Order=3, GroupName="Parameters")]
		public int SL
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="SL2", Order=4, GroupName="Parameters")]
		public int SL2
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="TP2", Order=5, GroupName="Parameters")]
		public int TP2
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Dstop1", Order=6, GroupName="Parameters")]
		public int Dstop1
		{ get; set; }
		#endregion

	}
}
