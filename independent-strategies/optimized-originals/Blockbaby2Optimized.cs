// ---- DEFAULTS: THE AUTHOR'S REFERENCE SETTINGS (2026-12-01; no candidate that keeps the study's holding rule beat them on the four markets) ----
// NQ and MNQ: 1-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 1-minute bars, and set TP = 180, SL = 120, Support1 = 4687, Support2 = 4616, Resistance1 = 4723, Resistance2 = 4741.
// On the micros the settings in account currency are one tenth: MNQ TP = 90, SL = 60; MES TP = 18, SL = 12 (set them: nothing is converted by itself).
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Blockbaby2 (Strategy 58; the author's reference settings are its defaults: no candidate that keeps the study's holding rule beat them on the four markets).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_58/Blockbaby2.cs
// Archive download source: downloads/gdrive/copy-of-strategy-58__1ckqPbEeq_qfHv1D985rVWVukiUVY0yyD/src/Strategies/Blockbaby2.cs
// CrossLookbackBars replaces 1 in both CrossAbove and both CrossBelow calls.
// BAR-CLOSE VARIANT. The author's class acts inside the bar (Calculate.OnEachTick). This variant evaluates the same rules
// once per bar close (Calculate.OnBarClose), which is how every back-test of the study ran: the tick history starts in
// late November 2025, so an each-tick class cannot be back-tested before that. No each-tick variant is delivered:
// its fixed price levels lie far below every price of the twelve months of ticks, so it cannot trade in them.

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
	public class Blockbaby2Optimized : Strategy
	{
		private ConstantLines ConstantLines1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Blockbaby2 (Strategy 58; the author's reference settings are its defaults: no candidate that keeps the study's holding rule beat them on the four markets).";
				Name										= "Blockbaby2Optimized";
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
				TP					= 200;
				SL					= 200;
				Support1					= 1000;
				Support2					= 1000;
				Resistance1					= 1000;
				Resistance2					= 1000;
				CrossLookbackBars = 1;
				// ---- OPTIMIZED DEFAULTS (2026-12-01: the author's reference settings; none of the candidates compared improved on them). The lines above are the values this class started from. ----
				TP = 900; SL = 600; Support1 = 14553; Support2 = 14201; Resistance1 = 14737; Resistance2 = 14825;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				ConstantLines1				= ConstantLines(Close, Support1, Resistance1, Support2, Resistance2);
				ConstantLines1.Plots[0].Brush = Brushes.DodgerBlue;
				ConstantLines1.Plots[1].Brush = Brushes.DarkCyan;
				ConstantLines1.Plots[2].Brush = Brushes.SlateBlue;
				ConstantLines1.Plots[3].Brush = Brushes.DodgerBlue;
				AddChartIndicator(ConstantLines1);
				SetProfitTarget("", CalculationMode.Currency, TP);
				SetStopLoss("", CalculationMode.Currency, SL, false);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1)
				return;

			 // Set 1
			if (CrossAbove(Close, ConstantLines1.Line2, CrossLookbackBars))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if (CrossBelow(Close, ConstantLines1.Line1, CrossLookbackBars))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if (CrossAbove(Close, ConstantLines1.Line4, CrossLookbackBars))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 4
			if (CrossBelow(Close, ConstantLines1.Line3, CrossLookbackBars))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="TP", Order=1, GroupName="Parameters")]
		public int TP
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="SL", Order=2, GroupName="Parameters")]
		public int SL
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Support1", Order=3, GroupName="Parameters")]
		public int Support1
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Support2", Order=4, GroupName="Parameters")]
		public int Support2
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Resistance1", Order=5, GroupName="Parameters")]
		public int Resistance1
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Resistance2", Order=6, GroupName="Parameters")]
		public int Resistance2
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossLookbackBars", Order = 1, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }
		#endregion

	}
}
