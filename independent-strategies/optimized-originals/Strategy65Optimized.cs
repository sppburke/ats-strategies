// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 69-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 69-minute bars, and set SL = 140, TP = 2.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy65 (Strategy 65; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy_65/Strategy65.cs
// Archive: downloads/gdrive/strategy-65__1MJcjIVWymGp39cDuMTX_NXey440ktuL9/src/Strategies/Strategy65.cs
// LargeVolumeStochPeriod replaces 10 on the 5,000-volume series.
// SmallVolumeStochPeriod replaces 10 on the 1,000-volume series.
// PrimaryStochPeriod replaces 10 on the primary series.
// CrossLookbackBars replaces 1 in all four crossover tests.
// SmallVolumeThresholdBarsAgo replaces 1 in the 1,000-volume threshold tests and history guard.
// Both added Last-volume series now follow the primary instrument.
// BAR-CLOSE VARIANT. The author's class acts inside the bar (Calculate.OnEachTick). This variant evaluates the same rules
// once per bar close (Calculate.OnBarClose), which is how every back-test of the study ran: the tick history starts in
// late November 2025, so an each-tick class cannot be back-tested before that. The each-tick variant is a separate,
// separately labeled class (Strategy65OptimizedEachTick), tuned on that shorter tick history (README.md lists them).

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
	public class Strategy65Optimized : Strategy
	{
		private DoubleStochastics DoubleStochastics1;
		
		private DoubleStochastics DoubleStochastics2;
		private DoubleStochastics DoubleStochastics3;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy65 (Strategy 65; not the author's settings).";
				Name										= "Strategy65Optimized";
				Calculate = Calculate.OnBarClose;   // bar-close variant; the author's class: Calculate.OnEachTick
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
				Dstop					= 90;
				Dsbottom					= 10;
				SL					= 500;
				TP					= 20;
				LargeVolumeStochPeriod = 10;
				SmallVolumeStochPeriod = 10;
				PrimaryStochPeriod = 10;
				CrossLookbackBars = 1;
				SmallVolumeThresholdBarsAgo = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 69-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				LargeVolumeStochPeriod = 6; PrimaryStochPeriod = 14; SL = 700; TP = 10;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(Data.BarsPeriodType.Volume, 5000);
				AddDataSeries(Data.BarsPeriodType.Volume, 1000);
			}
			else if (State == State.DataLoaded)
			{				
				DoubleStochastics1				= DoubleStochastics(Closes[1], LargeVolumeStochPeriod);
				DoubleStochastics2				= DoubleStochastics(Closes[2], SmallVolumeStochPeriod);
				DoubleStochastics3				= DoubleStochastics(Close, PrimaryStochPeriod);
				SetProfitTarget("", CalculationMode.Ticks, TP);
				SetStopLoss("", CalculationMode.Ticks, SL, false);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1
			|| CurrentBars[1] < 2
			|| CurrentBars[2] < SmallVolumeThresholdBarsAgo)
				return;

			 // Set 1
			if ((DoubleStochastics1[0] < DoubleStochastics1[1])
				 && (DoubleStochastics1[1] > DoubleStochastics1[2])
				 && (DoubleStochastics2[SmallVolumeThresholdBarsAgo] > Dstop)
				 && (CrossBelow(DoubleStochastics3, DoubleStochastics1, CrossLookbackBars)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((DoubleStochastics1[0] < DoubleStochastics1[1])
				 && (CrossBelow(DoubleStochastics3, DoubleStochastics1, CrossLookbackBars)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if ((DoubleStochastics1[0] > DoubleStochastics1[1])
				 && (DoubleStochastics1[1] < DoubleStochastics1[2])
				 && (DoubleStochastics2[SmallVolumeThresholdBarsAgo] < Dsbottom)
				 && (CrossAbove(DoubleStochastics3, DoubleStochastics1, CrossLookbackBars)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 4
			if ((DoubleStochastics1[0] > DoubleStochastics1[1])
				 && (CrossAbove(DoubleStochastics3, DoubleStochastics1, CrossLookbackBars)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "LargeVolumeStochPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int LargeVolumeStochPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "SmallVolumeStochPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int SmallVolumeStochPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PrimaryStochPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int PrimaryStochPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "CrossLookbackBars", Order = 4, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }

		[NinjaScriptProperty]
		[Range(0, 255)]
		[Display(Name = "SmallVolumeThresholdBarsAgo", Order = 5, GroupName = "0. Optimized version")]
		public int SmallVolumeThresholdBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Dstop", Order=1, GroupName="Parameters")]
		public int Dstop
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Dsbottom", Order=2, GroupName="Parameters")]
		public int Dsbottom
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="SL", Order=3, GroupName="Parameters")]
		public int SL
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="TP", Order=4, GroupName="Parameters")]
		public int TP
		{ get; set; }
		#endregion

	}
}
