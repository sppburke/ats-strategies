// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 24-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 24-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy74 (Strategy 74; not the author's settings).
// The indicator's counter text and alerts are switched off (ShowPatternCount, ShowAlerts): they change no order, and on every bar of every pass they
// take NinjaTrader's lock on drawing objects.
// Reference: boxsrc/Strategies/ATS/Strategy74/Strategy74.cs
// Archive: downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Strategies/Strategy74.cs
// Both added tick series follow the primary instrument. The two-argument overload defaults to Last.
// DojiTrendStrength replaces the literal 4 in the Doji indicator call.
// BullishEngulfingTrendStrength replaces the literal 4 in the BullishEngulfing indicator call.
// ThreeWhiteSoldiersTrendStrength replaces the literal 4 in the ThreeWhiteSoldiers indicator call.
// BearishEngulfingTrendStrength replaces the literal 4 in the BearishEngulfing indicator call.
// ThreeBlackCrowsTrendStrength replaces the literal 4 in the ThreeBlackCrows indicator call.
// Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.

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
	public class Strategy74Optimized : Strategy
	{
		// Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.
		private static class Draw
		{
		    internal static void VerticalLine(params object[] a) { }
		}

		private CandlestickPattern CandlestickPattern1;
		
		private CandlestickPattern CandlestickPattern2;
		private CandlestickPattern CandlestickPattern3;
		private CandlestickPattern CandlestickPattern4;
		private CandlestickPattern CandlestickPattern5;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= "OPTIMIZED version of the author's open-source ATS class Strategy74 (Strategy 74; not the author's settings).";
				Name										= "Strategy74Optimized";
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

				DojiTrendStrength = 4;
				BullishEngulfingTrendStrength = 4;
				ThreeWhiteSoldiersTrendStrength = 4;
				BearishEngulfingTrendStrength = 4;
				ThreeBlackCrowsTrendStrength = 4;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 24-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				BullishEngulfingTrendStrength = 3; ThreeWhiteSoldiersTrendStrength = 6; BearishEngulfingTrendStrength = 6;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(Data.BarsPeriodType.Tick, 1111);
				AddDataSeries(Data.BarsPeriodType.Tick, 9999);
			}
			else if (State == State.DataLoaded)
			{				
				CandlestickPattern1				= CandlestickPattern(Closes[2], ChartPattern.Doji, DojiTrendStrength);
				CandlestickPattern1.ShowPatternCount = false; CandlestickPattern1.ShowAlerts = false;
				CandlestickPattern2				= CandlestickPattern(Closes[1], ChartPattern.BullishEngulfing, BullishEngulfingTrendStrength);
				CandlestickPattern2.ShowPatternCount = false; CandlestickPattern2.ShowAlerts = false;
				CandlestickPattern3				= CandlestickPattern(Closes[1], ChartPattern.ThreeWhiteSoldiers, ThreeWhiteSoldiersTrendStrength);
				CandlestickPattern3.ShowPatternCount = false; CandlestickPattern3.ShowAlerts = false;
				CandlestickPattern4				= CandlestickPattern(Closes[1], ChartPattern.BearishEngulfing, BearishEngulfingTrendStrength);
				CandlestickPattern4.ShowPatternCount = false; CandlestickPattern4.ShowAlerts = false;
				CandlestickPattern5				= CandlestickPattern(Closes[1], ChartPattern.ThreeBlackCrows, ThreeBlackCrowsTrendStrength);
				CandlestickPattern5.ShowPatternCount = false; CandlestickPattern5.ShowAlerts = false;
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1
			|| CurrentBars[1] < 0
			|| CurrentBars[2] < 0)
				return;

			 // Set 1
			if ((CandlestickPattern1[0] == 1)
				 && (CandlestickPattern2[0] == 1))
			{
				Draw.VerticalLine(this, @"Candlesticks20 Vertical line_1", 0, Brushes.Lime, DashStyleHelper.Solid, 2);
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((CandlestickPattern1[0] == 1)
				 && (CandlestickPattern3[0] == 1))
			{
				Draw.VerticalLine(this, @"Candlesticks20 Vertical line_1", 0, Brushes.MediumBlue, DashStyleHelper.Solid, 2);
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if ((CandlestickPattern1[0] == 1)
				 && (CandlestickPattern4[0] == 1))
			{
				Draw.VerticalLine(this, @"Candlesticks20 Vertical line_1", 0, Brushes.Lime, DashStyleHelper.Solid, 2);
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 4
			if ((CandlestickPattern1[0] == 1)
				 && (CandlestickPattern5[0] == 1))
			{
				Draw.VerticalLine(this, @"Candlesticks20 Vertical line_1", 0, Brushes.MediumBlue, DashStyleHelper.Solid, 2);
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
		}

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "DojiTrendStrength", Order = 1, GroupName = "0. Optimized version")]
		public int DojiTrendStrength { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "BullishEngulfingTrendStrength", Order = 2, GroupName = "0. Optimized version")]
		public int BullishEngulfingTrendStrength { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ThreeWhiteSoldiersTrendStrength", Order = 3, GroupName = "0. Optimized version")]
		public int ThreeWhiteSoldiersTrendStrength { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "BearishEngulfingTrendStrength", Order = 4, GroupName = "0. Optimized version")]
		public int BearishEngulfingTrendStrength { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ThreeBlackCrowsTrendStrength", Order = 5, GroupName = "0. Optimized version")]
		public int ThreeBlackCrowsTrendStrength { get; set; }
	}
}
