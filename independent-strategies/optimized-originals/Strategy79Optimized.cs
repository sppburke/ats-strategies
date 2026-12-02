// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 50-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 50-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy79 (Strategy 79; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy79/Strategy79.cs
// Archive: downloads/gdrive/strategy79__1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/src/Strategies/Strategy79.cs
// MacdFastPeriod replaces the fast MACD length 12.
// MacdSlowPeriod replaces the slow MACD length 26.
// MacdSmoothPeriod replaces the MACD signal-line smoothing length 9.
// Platform settings of the study's runs: BarsRequiredToTrade = 20 (the author's file: 0); IsExitOnSessionCloseStrategy = false (the author's file: true).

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
	public class Strategy79Optimized : Strategy
	{
		private MACD MACD1;
		private DoubleStochasticsinput DoubleStochasticsinput1;
		private DoubleStochasticsinput DoubleStochasticsinput2;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= "OPTIMIZED version of the author's open-source ATS class Strategy79 (Strategy 79; not the author's settings).";
				Name										= "Strategy79Optimized";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 1;
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= false;   // the set-up of the study's runs (the author's file: true)
				ExitOnSessionCloseSeconds					= 30;
				IsFillLimitOnTouch							= false;
				MaximumBarsLookBack							= MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution							= OrderFillResolution.Standard;
				Slippage									= 0;
				StartBehavior								= StartBehavior.ImmediatelySubmit;
				TimeInForce									= TimeInForce.Gtc;
				TraceOrders									= true;
				RealtimeErrorHandling						= RealtimeErrorHandling.StopCancelClose;
				StopTargetHandling							= StopTargetHandling.PerEntryExecution;
				BarsRequiredToTrade							= 20;   // the set-up of the study's runs (the author's file: 0)
				// Disable this property for performance gains in Strategy Analyzer optimizations
				// See the Help Guide for additional information
				IsInstantiatedOnEachOptimizationIteration	= true;
				Parameterlong					= 12;
				Parametershort					= 12;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSmoothPeriod = 9;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 50-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				MacdFastPeriod = 25; MacdSlowPeriod = 30; Parameterlong = 6; Parametershort = 52;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSmoothPeriod);
				DoubleStochasticsinput1				= DoubleStochasticsinput(MACD1.Default, Convert.ToInt32(Parameterlong));
				DoubleStochasticsinput2				= DoubleStochasticsinput(MACD1.Default, Convert.ToInt32(Parametershort));
				MACD1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[1].Brush = Brushes.Crimson;
				MACD1.Plots[2].Brush = Brushes.DodgerBlue;
				DoubleStochasticsinput1.Plots[0].Brush = Brushes.Crimson;
				DoubleStochasticsinput2.Plots[0].Brush = Brushes.Crimson;
				AddChartIndicator(MACD1);
				AddChartIndicator(DoubleStochasticsinput1);
				AddChartIndicator(DoubleStochasticsinput2);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1)
				return;

			 // Set 1
			if (IsRising(DoubleStochasticsinput1.K) == true)
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
				BackBrushAll = Brushes.Green;
			}
			
			 // Set 2
			if (IsRising(DoubleStochasticsinput2.K) == false)
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
				BackBrushAll = Brushes.Red;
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
		[Display(Name="Parameterlong", Order=1, GroupName="Parameters")]
		public int Parameterlong
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Parametershort", Order=2, GroupName="Parameters")]
		public int Parametershort
		{ get; set; }
		#endregion

	}
}
