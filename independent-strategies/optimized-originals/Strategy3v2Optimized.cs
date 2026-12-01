// ---- DEFAULTS: THE AUTHOR'S REFERENCE SETTINGS (2026-12-01; none of the candidates compared on the four markets beat them) ----
// NQ and MNQ: 58-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 58-minute bars, the same settings.
// On the micros the settings in account currency are one tenth: MNQ Two_Contract_Minimum = 150, Three_Contract_Minimum = 200, Four_Contract_Minimum = 400, Five_Contract_Minimum = 800; MES Two_Contract_Minimum = 150, Three_Contract_Minimum = 200, Four_Contract_Minimum = 400, Five_Contract_Minimum = 800 (set them: nothing is converted by itself).
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy3v2 (Strategy 00; the author's reference settings are its defaults: none of the candidates compared on the four markets beat them).
// Compiled reference: boxsrc/Strategies/ATS/Strategy_3v2/Strategy3v2.cs
// Archived source: downloads/gdrive/strategy-3v2__1OUOeu_YuOd8g8dyRORWu4RZe1mS0aeXQ/src/Strategies/Strategy3v2.cs
// PfePeriod and PfeSmooth replace 14 and 10 in PFE(Close, 14, 10).
// QuantityAboveTwoContractMinimum replaces 2 in the first sizing branch.
// QuantityAboveThreeContractMinimum replaces 3 in the second sizing branch.
// QuantityAboveFourContractMinimum replaces 4 in the third sizing branch.
// QuantityAboveFiveContractMinimum replaces 5 in the fourth sizing branch.
// Set all four quantities to one to keep the initial one-contract size at every threshold.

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
	public class Strategy3v2Optimized : Strategy
	{
		private int OrderQuantity;

		private PFE PFE1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy3v2 (Strategy 00; the author's reference settings are its defaults: none of the candidates compared on the four markets beat them). Day of week, time of day, with risk management.";
				Name										= "Strategy3v2Optimized";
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
				Two_Contract_Minimum					= 1500;
				Three_Contract_Minimum					= 2000;
				Four_Contract_Minimum					= 4000;
				Five_Contract_Minimum					= 8000;
				TradeonSunday					= false;
				TradeonMonday					= false;
				TradeonTuesday					= false;
				TradeonWednesday					= false;
				TradeonThursday					= false;
				TradeonFriday					= false;
				SL					= 500;
				TP					= 20;
				Start_Time						= DateTime.Parse("18:15", System.Globalization.CultureInfo.InvariantCulture);
				End_Time						= DateTime.Parse("16:10", System.Globalization.CultureInfo.InvariantCulture);
				OrderQuantity					= 1;

				PfePeriod = 14;
				PfeSmooth = 10;
				QuantityAboveTwoContractMinimum = 2;
				QuantityAboveThreeContractMinimum = 3;
				QuantityAboveFourContractMinimum = 4;
				QuantityAboveFiveContractMinimum = 5;
				// ---- OPTIMIZED DEFAULTS (2026-12-01: the author's reference settings; none of the candidates compared improved on them). The lines above are the values this class started from. ----
				TradeonMonday = true; TradeonTuesday = true; TradeonWednesday = true; TradeonThursday = true; TradeonFriday = true;
				SL = 2; TP = 52; Start_Time = DateTime.MinValue.Add(new TimeSpan(5, 15, 0)); End_Time = DateTime.MinValue.Add(new TimeSpan(12, 10, 0)); QuantityAboveTwoContractMinimum = 1;
				QuantityAboveThreeContractMinimum = 1; QuantityAboveFourContractMinimum = 1; QuantityAboveFiveContractMinimum = 1;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				PFE1				= PFE(Close, PfePeriod, PfeSmooth);
				SetStopLoss("", CalculationMode.Ticks, SL, false);
				SetProfitTarget("", CalculationMode.Ticks, TP);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			 // Set 1
			if (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Two_Contract_Minimum)
			{
				OrderQuantity = QuantityAboveTwoContractMinimum;
			}
			
			 // Set 2
			if (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Three_Contract_Minimum)
			{
				OrderQuantity = QuantityAboveThreeContractMinimum;
			}
			
			 // Set 3
			if (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Four_Contract_Minimum)
			{
				OrderQuantity = QuantityAboveFourContractMinimum;
			}
			
			 // Set 4
			if (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Five_Contract_Minimum)
			{
				OrderQuantity = QuantityAboveFiveContractMinimum;
			}
			
			if (CurrentBars[0] < 1)
				return;

			 // Set 5
			if ((TradeonSunday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Sunday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (IsRising(PFE1) == true))
			{
				EnterLong(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 6
			if ((TradeonMonday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Monday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (IsRising(PFE1) == true))
			{
				EnterLong(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 7
			if ((TradeonTuesday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Tuesday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (IsRising(PFE1) == true))
			{
				EnterLong(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 8
			if ((TradeonWednesday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Wednesday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (IsRising(PFE1) == true))
			{
				EnterLong(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 9
			if ((TradeonThursday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Thursday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (IsRising(PFE1) == true))
			{
				EnterLong(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 10
			if ((TradeonFriday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Friday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (IsRising(PFE1) == true))
			{
				EnterLong(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 11
			if ((TradeonSunday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Sunday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (IsRising(PFE1) == false))
			{
				EnterShort(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 12
			if ((TradeonMonday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Monday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (IsRising(PFE1) == false))
			{
				EnterShort(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 13
			if ((TradeonTuesday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Tuesday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (IsRising(PFE1) == false))
			{
				EnterShort(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 14
			if ((TradeonWednesday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Wednesday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (IsRising(PFE1) == false))
			{
				EnterShort(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 15
			if ((TradeonThursday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Thursday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (IsRising(PFE1) == false))
			{
				EnterShort(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 16
			if ((TradeonFriday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Friday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (IsRising(PFE1) == false))
			{
				EnterShort(Convert.ToInt32(OrderQuantity), "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Two_Contract_Minimum", Order=1, GroupName="Parameters")]
		public int Two_Contract_Minimum
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Three_Contract_Minimum", Order=2, GroupName="Parameters")]
		public int Three_Contract_Minimum
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Four_Contract_Minimum", Order=3, GroupName="Parameters")]
		public int Four_Contract_Minimum
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Five_Contract_Minimum", Order=4, GroupName="Parameters")]
		public int Five_Contract_Minimum
		{ get; set; }

		[NinjaScriptProperty]
		[Display(Name="TradeonSunday", Order=5, GroupName="Parameters")]
		public bool TradeonSunday
		{ get; set; }

		[NinjaScriptProperty]
		[Display(Name="TradeonMonday", Order=6, GroupName="Parameters")]
		public bool TradeonMonday
		{ get; set; }

		[NinjaScriptProperty]
		[Display(Name="TradeonTuesday", Order=7, GroupName="Parameters")]
		public bool TradeonTuesday
		{ get; set; }

		[NinjaScriptProperty]
		[Display(Name="TradeonWednesday", Order=8, GroupName="Parameters")]
		public bool TradeonWednesday
		{ get; set; }

		[NinjaScriptProperty]
		[Display(Name="TradeonThursday", Order=9, GroupName="Parameters")]
		public bool TradeonThursday
		{ get; set; }

		[NinjaScriptProperty]
		[Display(Name="TradeonFriday", Order=10, GroupName="Parameters")]
		public bool TradeonFriday
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="SL", Order=11, GroupName="Parameters")]
		public int SL
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="TP", Order=12, GroupName="Parameters")]
		public int TP
		{ get; set; }

		[NinjaScriptProperty]
		[PropertyEditor("NinjaTrader.Gui.Tools.TimeEditorKey")]
		[Display(Name="Start_Time", Order=13, GroupName="Parameters")]
		public DateTime Start_Time
		{ get; set; }

		[NinjaScriptProperty]
		[PropertyEditor("NinjaTrader.Gui.Tools.TimeEditorKey")]
		[Display(Name="End_Time", Order=14, GroupName="Parameters")]
		public DateTime End_Time
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PfePeriod", Order = 1, GroupName = "0. Optimized version")]
		public int PfePeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PfeSmooth", Order = 2, GroupName = "0. Optimized version")]
		public int PfeSmooth { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "QuantityAboveTwoContractMinimum", Order = 3, GroupName = "0. Optimized version")]
		public int QuantityAboveTwoContractMinimum { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "QuantityAboveThreeContractMinimum", Order = 4, GroupName = "0. Optimized version")]
		public int QuantityAboveThreeContractMinimum { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "QuantityAboveFourContractMinimum", Order = 5, GroupName = "0. Optimized version")]
		public int QuantityAboveFourContractMinimum { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "QuantityAboveFiveContractMinimum", Order = 6, GroupName = "0. Optimized version")]
		public int QuantityAboveFiveContractMinimum { get; set; }
		#endregion

	}
}
