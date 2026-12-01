// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 34-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 34-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy59 (Strategy 59; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_59/Strategy59.cs
// Download: downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Strategies/Strategy59.cs
// Both added Last series follow the primary instrument at their original 120- and 35-minute periods.
// New settings and the literals they replace:
// PrimaryPfePeriod = 14 and PrimaryPfeSmooth = 10 in the primary PFE.
// PfeStochPeriod = 10 on PFE and PriceStochPeriod = 10 on primary prices.
// TrendPfePeriod = 14 and TrendPfeSmooth = 10 in the 120-minute PFE.
// MacdFastPeriod = 12, MacdSlowPeriod = 26 and MacdSignalPeriod = 9 on 35-minute bars.
// AdxPeriod = 14, AdxrInterval = 10 and AdxrPeriod = 14 on 35-minute bars.
// AdxCrossLookback = 1 in both crossover tests.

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
	public class Strategy59Optimized : Strategy
	{
		private PFE PFE1;
		private DoubleStochasticsinput DoubleStochasticsinput1;
		private DoubleStochastics DoubleStochastics1;
		private PFE PFE2;
		
		private MACD MACD1;
		private ADX ADX1;
		private ADXR ADXR1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= "OPTIMIZED version of the author's open-source ATS class Strategy59 (Strategy 59; not the author's settings).";
				Name										= "Strategy59Optimized";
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
				DStop					= 90;
				Dsbottom					= 10;
				Period					= 14;
				PrimaryPfePeriod = 14;
				PrimaryPfeSmooth = 10;
				PfeStochPeriod = 10;
				PriceStochPeriod = 10;
				TrendPfePeriod = 14;
				TrendPfeSmooth = 10;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSignalPeriod = 9;
				AdxPeriod = 14;
				AdxrInterval = 10;
				AdxrPeriod = 14;
				AdxCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 34-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				DStop = 85; Dsbottom = 5; PfeStochPeriod = 14; TrendPfePeriod = 20; MacdFastPeriod = 16; AdxCrossLookback = 2;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(Data.BarsPeriodType.Minute, 120);
				AddDataSeries(Data.BarsPeriodType.Minute, 35);
			}
			else if (State == State.DataLoaded)
			{				
				PFE1				= PFE(Close, PrimaryPfePeriod, PrimaryPfeSmooth);
				DoubleStochasticsinput1				= DoubleStochasticsinput(PFE1, PfeStochPeriod);
				DoubleStochastics1				= DoubleStochastics(Close, PriceStochPeriod);
				PFE2				= PFE(Closes[1], TrendPfePeriod, TrendPfeSmooth);
				MACD1				= MACD(Closes[2], MacdFastPeriod, MacdSlowPeriod, MacdSignalPeriod);
				ADX1				= ADX(Closes[2], AdxPeriod);
				ADXR1				= ADXR(Closes[2], AdxrInterval, AdxrPeriod);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1
			|| CurrentBars[1] < 1
			|| CurrentBars[2] < 1)
				return;

			 // Set 1
			if ((DoubleStochasticsinput1[0] >= DStop)
				 && (IsRising(DoubleStochastics1.K) == true)
				 && (IsRising(PFE2) == true)
				 && (MACD1.Default[0] >= MACD1.Avg[0])
				 && (CrossAbove(ADX1, ADXR1, AdxCrossLookback)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((DoubleStochasticsinput1[0] <= Dsbottom)
				 && (IsRising(DoubleStochastics1.K) == false)
				 && (IsRising(PFE2) == false)
				 && (MACD1.Default[0] <= MACD1.Avg[0])
				 && (CrossBelow(ADX1, ADXR1, AdxCrossLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="DStop", Order=1, GroupName="Parameters")]
		public int DStop
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Dsbottom", Order=2, GroupName="Parameters")]
		public int Dsbottom
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Period", Order=3, GroupName="Parameters")]
		public int Period
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PrimaryPfePeriod", Order = 1, GroupName = "0. Optimized version")]
		public int PrimaryPfePeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PrimaryPfeSmooth", Order = 2, GroupName = "0. Optimized version")]
		public int PrimaryPfeSmooth { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PfeStochPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int PfeStochPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PriceStochPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int PriceStochPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "TrendPfePeriod", Order = 5, GroupName = "0. Optimized version")]
		public int TrendPfePeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "TrendPfeSmooth", Order = 6, GroupName = "0. Optimized version")]
		public int TrendPfeSmooth { get; set; }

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
		[Display(Name = "MacdSignalPeriod", Order = 9, GroupName = "0. Optimized version")]
		public int MacdSignalPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AdxPeriod", Order = 10, GroupName = "0. Optimized version")]
		public int AdxPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AdxrInterval", Order = 11, GroupName = "0. Optimized version")]
		public int AdxrInterval { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AdxrPeriod", Order = 12, GroupName = "0. Optimized version")]
		public int AdxrPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AdxCrossLookback", Order = 13, GroupName = "0. Optimized version")]
		public int AdxCrossLookback { get; set; }
		#endregion

	}
}
