// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 77-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 77-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy30 (Strategy 30; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_30_NT8/Strategy30.cs
// Archive: downloads/gdrive/copy-of-strategy-30-nt8__16-_R1_v9oGIz7GEfpcwlyh4nQVnnxksW/src/Strategies/Strategy30.cs
// The added 15-minute Last series follows the primary instrument instead of naming NQ 12-26.
// Each new setting replaces the final integer argument of the indicated call:
//   PrimarySlowEmaPeriod = 365 in EMA(Close, 365)
//   PrimaryFastEmaPeriod = 180 in EMA(Close, 180)
//   PrimaryFastVwmaPeriod = 45 in VWMA(Close, 45)
//   PrimarySlowVwmaPeriod = 90 in VWMA(Close, 90)
//   SecondarySlowEmaPeriod = 365 in EMA(Closes[1], 365)
//   SecondaryFastEmaPeriod = 180 in EMA(Closes[1], 180)
//   SecondaryFastVwmaPeriod = 40 in VWMA(Closes[1], 40)
//   SecondarySlowVwmaPeriod = 90 in VWMA(Closes[1], 90)
//   PrimaryCrossLookback = 1 in CrossAbove(VWMA1, VWMA2, 1) (both order conditions)
//   SecondaryCrossLookback = 1 in CrossBelow(VWMA3, VWMA4, 1) (both order conditions)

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
	public class Strategy30Optimized : Strategy
	{
		private EMA EMA1;
		private EMA EMA2;
		private VWMA VWMA1;
		private VWMA VWMA2;
		private EMA EMA3;
		
		private EMA EMA4;
		private VWMA VWMA3;
		private VWMA VWMA4;
		private EMA EMA5;
		private EMA EMA6;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy30 (Strategy 30; not the author's settings). Uses EMA and VWMA signals on the primary and added 15-minute series.";
				Name										= "Strategy30Optimized";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 1;
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= true;
				ExitOnSessionCloseSeconds					= 30;
				IsFillLimitOnTouch							= false;
				MaximumBarsLookBack							= MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution							= OrderFillResolution.Standard;
				OrderFillResolutionType						= BarsPeriodType.Minute;
				OrderFillResolutionValue					= 1;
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
				VMA1period					= 45;
				VMA2period					= 180;
				EMA365					= 365;
				EMA180					= 180;

				PrimarySlowEmaPeriod = 365;
				PrimaryFastEmaPeriod = 180;
				PrimaryFastVwmaPeriod = 45;
				PrimarySlowVwmaPeriod = 90;
				SecondarySlowEmaPeriod = 365;
				SecondaryFastEmaPeriod = 180;
				SecondaryFastVwmaPeriod = 40;
				SecondarySlowVwmaPeriod = 90;
				PrimaryCrossLookback = 1;
				SecondaryCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 77-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				PrimaryFastVwmaPeriod = 30; PrimarySlowVwmaPeriod = 33;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(Data.BarsPeriodType.Minute, 15);
			}
			else if (State == State.DataLoaded)
			{				
				EMA1				= EMA(Close, PrimarySlowEmaPeriod);
				EMA2				= EMA(Close, PrimaryFastEmaPeriod);
				VWMA1				= VWMA(Close, PrimaryFastVwmaPeriod);
				VWMA2				= VWMA(Close, PrimarySlowVwmaPeriod);
				EMA3				= EMA(Closes[1], SecondarySlowEmaPeriod);
				EMA4				= EMA(Closes[1], SecondaryFastEmaPeriod);
				VWMA3				= VWMA(Closes[1], SecondaryFastVwmaPeriod);
				VWMA4				= VWMA(Closes[1], SecondarySlowVwmaPeriod);
				EMA5				= EMA(Close, Convert.ToInt32(EMA365));
				EMA6				= EMA(Close, Convert.ToInt32(EMA180));
				VWMA1.Plots[0].Brush = Brushes.DodgerBlue;
				VWMA2.Plots[0].Brush = Brushes.DodgerBlue;
				EMA5.Plots[0].Brush = Brushes.Goldenrod;
				EMA6.Plots[0].Brush = Brushes.Goldenrod;
				AddChartIndicator(VWMA1);
				AddChartIndicator(VWMA2);
				AddChartIndicator(EMA5);
				AddChartIndicator(EMA6);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1
			|| CurrentBars[1] < 1)
				return;

			 // Set 1
			if ((EMA1[0] < EMA2[0])
				 && (CrossAbove(VWMA1, VWMA2, PrimaryCrossLookback)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((EMA3[0] < EMA4[0])
				 && (CrossBelow(VWMA3, VWMA4, SecondaryCrossLookback)))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 3
			if ((EMA3[0] > EMA4[0])
				 && (CrossBelow(VWMA3, VWMA4, SecondaryCrossLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 4
			if ((EMA1[0] > EMA2[0])
				 && (CrossAbove(VWMA1, VWMA2, PrimaryCrossLookback)))
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 5
			if (EMA5[0] > EMA6[0])
			{
				BackBrush = Brushes.Blue;
			}
			
			 // Set 6
			if (EMA5[0] < EMA6[0])
			{
				BackBrush = Brushes.CornflowerBlue;
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PrimarySlowEmaPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int PrimarySlowEmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PrimaryFastEmaPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int PrimaryFastEmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PrimaryFastVwmaPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int PrimaryFastVwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PrimarySlowVwmaPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int PrimarySlowVwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "SecondarySlowEmaPeriod", Order = 5, GroupName = "0. Optimized version")]
		public int SecondarySlowEmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "SecondaryFastEmaPeriod", Order = 6, GroupName = "0. Optimized version")]
		public int SecondaryFastEmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "SecondaryFastVwmaPeriod", Order = 7, GroupName = "0. Optimized version")]
		public int SecondaryFastVwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "SecondarySlowVwmaPeriod", Order = 8, GroupName = "0. Optimized version")]
		public int SecondarySlowVwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PrimaryCrossLookback", Order = 9, GroupName = "0. Optimized version")]
		public int PrimaryCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "SecondaryCrossLookback", Order = 10, GroupName = "0. Optimized version")]
		public int SecondaryCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="VMA1period", Order=1, GroupName="Parameters")]
		public int VMA1period
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="VMA2period", Order=2, GroupName="Parameters")]
		public int VMA2period
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="EMA365", Order=3, GroupName="Parameters")]
		public int EMA365
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="EMA180", Order=4, GroupName="Parameters")]
		public int EMA180
		{ get; set; }
		#endregion

	}
}
