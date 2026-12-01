// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 21-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 21-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy56c (Strategy 56; not the author's settings).
// Reference source: boxsrc/Strategies/ATS/Copy_of_Strategy_56c/Strategy56c.cs
// Archive source: downloads/gdrive/copy-of-strategy-56c__1Jw3ya0gU_-Fmoy8dmwZ4NCO5-vLRK-1F/src/Strategies/Strategy56c.cs
// New settings and reference literals:
//   LongVwmaPeriod (the author's literal: 90)
//   LongFisherPeriod (the author's literal: 10)
//   ShortVwmaPeriod (the author's literal: 180)
//   ShortFisherPeriod (the author's literal: 10)
//   CrossLookbackBars (the author's literal: 1)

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
	public class Strategy56cOptimized : Strategy
	{
		private VWMA VWMA1;
		private FisherTransform FisherTransform1;
		private VWMA VWMA2;
		private FisherTransform FisherTransform2;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy56c (Strategy 56; not the author's settings).";
				Name										= "Strategy56cOptimized";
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
				EnterLongFischer2					= 0;
				EnterShortFischer2					= 0;
				ExitrLongFischer2					= 0;
				ExitShortFischer2					= 0;
				LongVwmaPeriod = 90;
				LongFisherPeriod = 10;
				ShortVwmaPeriod = 180;
				ShortFisherPeriod = 10;
				CrossLookbackBars = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 21-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				ExitLongFischer = 4; ExitShortFischer = -4; EnterLongFischer2 = -3; EnterShortFischer2 = 3; ShortVwmaPeriod = 252;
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
			
			 // Set 5
			if (CrossAbove(FisherTransform1, EnterLongFischer2, CrossLookbackBars))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 6
			if (CrossAbove(FisherTransform1, ExitrLongFischer2, CrossLookbackBars))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 7
			if (CrossBelow(FisherTransform2, EnterShortFischer2, CrossLookbackBars))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 8
			if (CrossBelow(FisherTransform2, ExitShortFischer2, CrossLookbackBars))
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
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

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="EnterLongFischer2", Order=7, GroupName="Parameters")]
		public int EnterLongFischer2
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="EnterShortFischer2", Order=8, GroupName="Parameters")]
		public int EnterShortFischer2
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="ExitrLongFischer2", Order=9, GroupName="Parameters")]
		public int ExitrLongFischer2
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="ExitShortFischer2", Order=10, GroupName="Parameters")]
		public int ExitShortFischer2
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "LongVwmaPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int LongVwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "LongFisherPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int LongFisherPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ShortVwmaPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int ShortVwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ShortFisherPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int ShortFisherPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossLookbackBars", Order = 5, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }
		#endregion

	}
}
