// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 25-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 25-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy76 (Strategy 76; not the author's settings).
// Reference file: boxsrc/Strategies/ATS/Strategy_76/Strategy76.cs
// Archived download: downloads/gdrive/strategy-76__1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/src/Strategies/Strategy76.cs
// MacdFastPeriod replaces 12 in MACD.
// MacdSlowPeriod replaces 26 in MACD.
// MacdSignalPeriod replaces 9 in MACD.
// CrossLookbackBars replaces 1 in both CrossAbove calls.
// The reference adds NQ 12-26 150-tick Last bars. The unnamed overload uses Last and follows the primary contract.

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
	public class Strategy76Optimized : Strategy
	{
		private NetChangeOnBarClose NetChangeOnBarClose1;
		
		private MACD MACD1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy76 (Strategy 76; not the author's settings).";
				Name										= "Strategy76Optimized";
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
				BarsRequiredToTrade							= 1;
				// Disable this property for performance gains in Strategy Analyzer optimizations
				// See the Help Guide for additional information
				IsInstantiatedOnEachOptimizationIteration	= true;
				SL					= 0.02;
				TP					= 0.15;
				NetChangemax					= 0.05;
				Netchangemin					= 0.05;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSignalPeriod = 9;
				CrossLookbackBars = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 25-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				SL = 100; TP = 100; NetChangemax = 0.1969; Netchangemin = -2.82;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(Data.BarsPeriodType.Tick, 150);
			}
			else if (State == State.DataLoaded)
			{				
				NetChangeOnBarClose1				= NetChangeOnBarClose(Closes[1]);
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSignalPeriod);
				MACD1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[1].Brush = Brushes.Crimson;
				MACD1.Plots[2].Brush = Brushes.DodgerBlue;
				AddChartIndicator(MACD1);
				SetStopLoss("", CalculationMode.Percent, SL, false);
				SetProfitTarget("", CalculationMode.Percent, TP);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1
			|| CurrentBars[1] < 0)
				return;

			 // Set 1
			if ((NetChangeOnBarClose1[0] > NetChangemax)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((NetChangeOnBarClose1[0] <= Netchangemin)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars)))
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
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossLookbackBars", Order = 4, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }

		[NinjaScriptProperty]
		[Range(0, double.MaxValue)]
		[Display(Name="SL", Order=1, GroupName="Parameters")]
		public double SL
		{ get; set; }

		[NinjaScriptProperty]
		[Range(0, double.MaxValue)]
		[Display(Name="TP", Order=2, GroupName="Parameters")]
		public double TP
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-10, double.MaxValue)]
		[Display(Name="NetChangemax", Order=3, GroupName="Parameters")]
		public double NetChangemax
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-10, double.MaxValue)]
		[Display(Name="Netchangemin", Order=4, GroupName="Parameters")]
		public double Netchangemin
		{ get; set; }
		#endregion

	}
}
