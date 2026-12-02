// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 44-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 44-minute bars, the same settings.
// On the micros the settings in account currency are one tenth: MNQ Two_Contract_Minimum = 50, Three_Contract_Minimum = 100, Four_Contract_Minimum = 150, Five_Contract_Minimum = 200; MES Two_Contract_Minimum = 50, Three_Contract_Minimum = 100, Four_Contract_Minimum = 150, Five_Contract_Minimum = 200 (set them: nothing is converted by itself; a whole-number setting is rounded, as in the runs on the micros).
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy52aRevised (Strategy 52; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy52/Strategy52aRevised.cs
// Archive: downloads/gdrive/copy-of-strategy52__1AxXHmeM5uUHbtaNPbLzrJx_E9FGAwX9w/src/Strategies/Strategy52aRevised.cs
// MiddleBandLookback = 1 replaces the prior middle-band index and its minimum-history guard.
// SecondTierQuantity = 2 replaces the order quantity assigned in profit tier 2.
// ThirdTierQuantity = 3 replaces the order quantity assigned in profit tier 3.
// FourthTierQuantity = 4 replaces the order quantity assigned in profit tier 4.
// FifthTierQuantity = 5 replaces the order quantity assigned in profit tier 5.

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
	public class Strategy52aRevisedOptimized : Strategy
	{
		private int OrderQuantity;

		private Bollinger Bollinger1;
		private Bollinger Bollinger2;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= "OPTIMIZED version of the author's open-source ATS class Strategy52aRevised (Strategy 52; not the author's settings).";
				Name										= "Strategy52aRevisedOptimized";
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
				Bolingerpar					= 140;
				Standev					= 2;
				Two_Contract_Minimum					= 500;
				Three_Contract_Minimum					= 1000;
				Four_Contract_Minimum					= 1500;
				Five_Contract_Minimum					= 2000;
				OrderQuantity					= 1;
				MiddleBandLookback = 1;
				SecondTierQuantity = 2;
				ThirdTierQuantity = 3;
				FourthTierQuantity = 4;
				FifthTierQuantity = 5;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 44-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				MiddleBandLookback = 2; SecondTierQuantity = 1; ThirdTierQuantity = 1; FourthTierQuantity = 1; FifthTierQuantity = 1;
				Bolingerpar = 90; Standev = 3;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				Bollinger1				= Bollinger(Close, Standev, Convert.ToInt32(Bolingerpar));
				Bollinger2				= Bollinger(Close, Standev, Convert.ToInt32(Bolingerpar));
				Bollinger1.Plots[0].Brush = Brushes.Goldenrod;
				Bollinger1.Plots[1].Brush = Brushes.Goldenrod;
				Bollinger1.Plots[2].Brush = Brushes.Goldenrod;
				AddChartIndicator(Bollinger1);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			 // Set 1
			if (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit <= Two_Contract_Minimum)
			{
				OrderQuantity = 1;
			}
			
			 // Set 2
			if ((SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Two_Contract_Minimum)
				 && (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit <= Three_Contract_Minimum))
			{
				OrderQuantity = SecondTierQuantity;
			}
			
			 // Set 3
			if ((SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Three_Contract_Minimum)
				 && (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit <= Four_Contract_Minimum))
			{
				OrderQuantity = ThirdTierQuantity;
			}
			
			 // Set 4
			if ((SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Four_Contract_Minimum)
				 && (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit <= Five_Contract_Minimum))
			{
				OrderQuantity = FourthTierQuantity;
			}
			
			if (CurrentBars[0] < MiddleBandLookback)
				return;

			 // Set 5
			if (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Five_Contract_Minimum)
			{
				OrderQuantity = FifthTierQuantity;
			}
			
			 // Set 6
			if ((GetCurrentBid(0) > Bollinger1.Upper[0])
				 && (Bollinger2.Middle[MiddleBandLookback] < Bollinger2.Middle[0]))
			{
				EnterLong(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 7
			if (Close[0] < Bollinger1.Upper[0])
			{
				ExitLong(Convert.ToInt32(OrderQuantity), "", "");
			}
			
			 // Set 8
			if ((GetCurrentAsk(0) < Bollinger1.Lower[0])
				 && (Bollinger2.Middle[MiddleBandLookback] > Bollinger2.Middle[0]))
			{
				EnterShort(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 9
			if (Close[0] > Bollinger1.Lower[0])
			{
				ExitShort(Convert.ToInt32(OrderQuantity), "", "");
			}
			
			Print(@"Bar  " + Convert.ToString(CurrentBars[0]) + @" Cumulative Profit:  " + Convert.ToString(SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit) + @" Order Quantity:  " + Convert.ToString(OrderQuantity) + @" Current Position Quantity:  " + Convert.ToString(Position.Quantity));
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "MiddleBandLookback", Order = 1, GroupName = "0. Optimized version")]
		public int MiddleBandLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "SecondTierQuantity", Order = 2, GroupName = "0. Optimized version")]
		public int SecondTierQuantity { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ThirdTierQuantity", Order = 3, GroupName = "0. Optimized version")]
		public int ThirdTierQuantity { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "FourthTierQuantity", Order = 4, GroupName = "0. Optimized version")]
		public int FourthTierQuantity { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "FifthTierQuantity", Order = 5, GroupName = "0. Optimized version")]
		public int FifthTierQuantity { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Bolingerpar", Order=1, GroupName="Parameters")]
		public int Bolingerpar
		{ get; set; }

		[NinjaScriptProperty]
		[Range(0, double.MaxValue)]
		[Display(Name="Standev", Order=2, GroupName="Parameters")]
		public double Standev
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Two_Contract_Minimum", Order=3, GroupName="Parameters")]
		public int Two_Contract_Minimum
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Three_Contract_Minimum", Order=4, GroupName="Parameters")]
		public int Three_Contract_Minimum
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Four_Contract_Minimum", Order=5, GroupName="Parameters")]
		public int Four_Contract_Minimum
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Five_Contract_Minimum", Order=6, GroupName="Parameters")]
		public int Five_Contract_Minimum
		{ get; set; }
		#endregion

	}
}
