// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 53-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 53-minute bars, and set StopLoss = 50, TakeProfit = 1000.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy56 (Strategy 56; not the author's settings).
// Reference file: boxsrc/Strategies/ATS/Copy_of_Strategy_56/Strategy56.cs
// Archive source: downloads/gdrive/copy-of-strategy-56__1v1PDIWbA_kyVp6fRZ35V4TXptYZHI_Pi/src/Strategies/Strategy56.cs
// New settings and the literals they replace:
//   LongVwmaPeriod (the author's literal: 90): VWMA of Close for long orders.
//   ShortVwmaPeriod (the author's literal: 180): VWMA of Close for short orders.
//   LongFisherPeriod (the author's literal: 10): Fisher transform of the long VWMA.
//   ShortFisherPeriod (the author's literal: 10): Fisher transform of the short VWMA.
//   CrossLookbackBars (the author's literal: 1): lookback for each of the four CrossAbove/CrossBelow tests.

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
	public class Strategy56Optimized : Strategy
	{
		private VWMA VWMA1;
		private FisherTransform FisherTransform1;
		private VWMA VWMA2;
		private FisherTransform FisherTransform2;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy56 (Strategy 56; not the author's settings).";
				Name										= "Strategy56Optimized";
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
				EnterLongFischer					= 0;
				EnterShortFischer					= 0;
				ExitLongFischer					= 0;
				ExitShortFischer					= 0;
				StopLoss					= 10000;
				TakeProfit					= 10000;
				LongVwmaPeriod = 90;
				ShortVwmaPeriod = 180;
				LongFisherPeriod = 10;
				ShortFisherPeriod = 10;
				CrossLookbackBars = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 53-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				LongVwmaPeriod = 45; EnterShortFischer = -3; ExitLongFischer = 6; ExitShortFischer = -3; StopLoss = 250;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				VWMA1				= VWMA(Close, LongVwmaPeriod);
				FisherTransform1				= FisherTransform(VWMA1, LongFisherPeriod);
				VWMA2				= VWMA(Close, ShortVwmaPeriod);
				FisherTransform2				= FisherTransform(VWMA2, ShortFisherPeriod);
				VWMA1.Plots[0].Brush = Brushes.DodgerBlue;
				FisherTransform1.Plots[0].Brush = Brushes.DodgerBlue;
				VWMA2.Plots[0].Brush = Brushes.DodgerBlue;
				FisherTransform2.Plots[0].Brush = Brushes.DodgerBlue;
				AddChartIndicator(VWMA1);
				AddChartIndicator(FisherTransform1);
				AddChartIndicator(VWMA2);
				AddChartIndicator(FisherTransform2);
				SetStopLoss("", CalculationMode.Ticks, StopLoss, false);
				SetProfitTarget("", CalculationMode.Ticks, TakeProfit);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1)
				return;

			 // Set 1
			if (CrossAbove(FisherTransform1, EnterLongFischer, CrossLookbackBars))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if (CrossAbove(FisherTransform1, ExitLongFischer, CrossLookbackBars))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 3
			if (CrossBelow(FisherTransform2, EnterShortFischer, CrossLookbackBars))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 4
			if (CrossBelow(FisherTransform2, ExitShortFischer, CrossLookbackBars))
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "LongVwmaPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int LongVwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ShortVwmaPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int ShortVwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "LongFisherPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int LongFisherPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ShortFisherPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int ShortFisherPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossLookbackBars", Order = 5, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="EnterLongFischer", Order=1, GroupName="Parameters")]
		public int EnterLongFischer
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="EnterShortFischer", Order=2, GroupName="Parameters")]
		public int EnterShortFischer
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="ExitLongFischer", Order=3, GroupName="Parameters")]
		public int ExitLongFischer
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="ExitShortFischer", Order=4, GroupName="Parameters")]
		public int ExitShortFischer
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="StopLoss", Order=5, GroupName="Parameters")]
		public int StopLoss
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="TakeProfit", Order=6, GroupName="Parameters")]
		public int TakeProfit
		{ get; set; }
		#endregion

	}
}
