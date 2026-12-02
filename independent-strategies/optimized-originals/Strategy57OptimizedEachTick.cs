// ---- OPTIMIZED EACH-TICK VARIANT (2026-11-29) ----
// The author's class acts inside the bar (Calculate.OnEachTick); this variant keeps that mode. Its settings were chosen on the tick
// history (NQ from 2025-11-21, ES to 2026-11-13) with a simulator of the class, so they rest on about twelve months.
// Chart on NQ: 115-minute bars, the defaults of this class (MNQ: the same; README.md shows what the micro's own ticks give).
// Chart on ES: 115-minute bars, and set Stoploss = 40, Takeprofit = 100 (MES: the same).
// MaxEntriesPerBar (0 = no limit, the author's behaviour) was added; nothing else of the author's rules is changed.
// The bar-close variant is Strategy57Optimized.cs; how both were made: README.md beside this file.
// Each-tick version of Strategy57Optimized: the author's calculation mode (OnEachTick) with the setting MaxEntriesPerBar.
// OPTIMIZED version of the author's open-source ATS class Strategy57 (Strategy 57; not the author's settings).
// Reference source: boxsrc/Strategies/ATS/Copy_of_Strategy_57/Strategy57.cs
// Archived source: downloads/gdrive/copy-of-strategy-57__1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/src/Strategies/Strategy57.cs
// New settings and reference defaults:
//   MacdFastPeriod (the author's literal: 12)
//   MacdSlowPeriod (the author's literal: 26)
//   MacdSmooth (the author's literal: 9)
//   MacdCrossLookback (the author's literal: 1)
// Added for the each-tick study: MaxEntriesPerBar (the author's literal: 0 = no limit, the author's behaviour): how many entries a bar may have. On some
// session opens the entry and the exit condition hold at the same time, and the class then goes in and out on every tick of the bar.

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
	public class Strategy57OptimizedEachTick : Strategy
	{
		private MACD MACD1;
		private int entriesThisBar;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= "OPTIMIZED version of the author's open-source ATS class Strategy57 (Strategy 57; not the author's settings).";
				Name										= "Strategy57OptimizedEachTick";
				Calculate									= Calculate.OnEachTick;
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
				Stoploss					= 10000;
				Takeprofit					= 10000;

				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSmooth = 9;
				MacdCrossLookback = 1;
				MaxEntriesPerBar = 0;
				// ---- OPTIMIZED DEFAULTS (each-tick variant, chosen 2026-11-29 on the tick history). The lines above are the values this class started from. ----
				Stoploss = 200; Takeprofit = 500; MaxEntriesPerBar = 1;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSmooth);
				MACD1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[1].Brush = Brushes.Crimson;
				MACD1.Plots[2].Brush = Brushes.DodgerBlue;
				AddChartIndicator(MACD1);
				SetProfitTarget("", CalculationMode.Ticks, Takeprofit);
				SetStopLoss("", CalculationMode.Ticks, Stoploss, false);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1)
				return;

			if (IsFirstTickOfBar)
				entriesThisBar = 0;
			bool mayEnter = MaxEntriesPerBar <= 0 || entriesThisBar < MaxEntriesPerBar;

			 // Set 1
			if (Low[0] > High[1] && mayEnter)
			{
				if (Position.MarketPosition != MarketPosition.Long)
					entriesThisBar++;
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if (High[0] < Low[1] && mayEnter)
			{
				if (Position.MarketPosition != MarketPosition.Short)
					entriesThisBar++;
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if (GetCurrentAsk(0) == Close[1])
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 4
			if (GetCurrentBid(0) == Close[1])
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 5
			if (CrossAbove(MACD1.Default, MACD1.Avg, MacdCrossLookback))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 6
			if (CrossBelow(MACD1.Default, MACD1.Avg, MacdCrossLookback))
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Stoploss", Order=1, GroupName="Parameters")]
		public int Stoploss
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Takeprofit", Order=2, GroupName="Parameters")]
		public int Takeprofit
		{ get; set; }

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
		[Display(Name = "MacdSmooth", Order = 3, GroupName = "0. Optimized version")]
		public int MacdSmooth { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdCrossLookback", Order = 4, GroupName = "0. Optimized version")]
		public int MacdCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(0, int.MaxValue)]
		[Display(Name = "MaxEntriesPerBar", Order = 5, GroupName = "0. Optimized version")]
		public int MaxEntriesPerBar { get; set; }
		#endregion

	}
}
