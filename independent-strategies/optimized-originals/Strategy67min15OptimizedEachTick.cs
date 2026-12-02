// ---- OPTIMIZED EACH-TICK VARIANT (2026-11-29) ----
// The author's class acts inside the bar (Calculate.OnPriceChange); this variant keeps that mode. Its settings were chosen on the tick
// history (NQ from 2025-11-21, ES to 2026-11-13) with a simulator of the class, so they rest on about twelve months.
// Chart on NQ: 17-minute bars, the defaults of this class (MNQ: the same; README.md shows what the micro's own ticks give).
// Chart on ES: 17-minute bars, and set SL = 50, TP = 6 (MES: the same).
// MaxEntriesPerBar (0 = no limit, the author's behaviour) was added; nothing else of the author's rules is changed.
// The bar-close variant is Strategy67min15Optimized.cs; how both were made: README.md beside this file.
// Each-tick variant of Strategy67min15 using the author's OnPriceChange mode with an optional per-bar entry limit.
// OPTIMIZED version of the author's open-source ATS class Strategy67min15 (Strategy 67; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy67/Strategy67min15.cs
// Download: downloads/gdrive/strategy67__1kqWoCjwwaOkr_M41zGlpJc1I_WVgM8UX/src/Strategies/Strategy67min15.cs
// CorrelationPeriod replaces 10 in the primary-to-ES correlation.
// MacdFastPeriod, MacdSlowPeriod and MacdSmoothPeriod replace 12, 26 and 9 in both MACDs.
// ES 12-26 is the fixed comparison instrument in the test-machine reference.
// The contract month of the series this class adds is not written into the code any more (ES: the chart's month); AddedSeriesMonth (empty by default) sets one by hand. With AddedSeriesMonth = 12-26 the class is the one the study ran.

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
	public class Strategy67min15OptimizedEachTick : Strategy
	{
		// ---- Contract month of the added series (2026-12-01): the author's class names one month in its code. ----
		[NinjaScriptProperty]
		[Display(Name = "AddedSeriesMonth", Description = "Contract month of the added series, MM-yy (for example 12-26). Empty: the chart's month (ES).", Order = 900, GroupName = "0. Optimized version")]
		public string AddedSeriesMonth { get; set; }

		private string AddedContract(string root)
		{
			string month = (AddedSeriesMonth ?? "").Trim();
			if (month.Length == 0 && ",ZN,GC,CL,".IndexOf("," + root + ",", StringComparison.Ordinal) < 0 && Instrument != null && Instrument.MasterInstrument.InstrumentType == NinjaTrader.Cbi.InstrumentType.Future)
				month = Instrument.Expiry.ToString("MM-yy", System.Globalization.CultureInfo.InvariantCulture);
			if (month.Length == 0)
			{
				NinjaTrader.Cbi.Instrument any = NinjaTrader.Cbi.Instrument.GetInstrument(root + " 12-26");
				DateTime since = DateTime.MinValue, contract = DateTime.MinValue;
				if (any != null)
					foreach (NinjaTrader.Cbi.Rollover r in any.MasterInstrument.RolloverCollection)
						if (r.Date <= NinjaTrader.Core.Globals.Now.Date && r.Date > since)
						{
							since = r.Date;
							contract = r.ContractMonth;
						}
				month = contract == DateTime.MinValue ? "12-26" : contract.ToString("MM-yy", System.Globalization.CultureInfo.InvariantCulture);
			}
			return root + " " + month;
		}

		private int entriesThisBar;
		private Correlation Correlation1;
		private MACD MACD1;
		private MACD MACD2;
		

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				AddedSeriesMonth = "";
				Description									= "OPTIMIZED version of the author's open-source ATS class Strategy67min15 (Strategy 67; not the author's settings).";
				Name										= "Strategy67min15OptimizedEachTick";
				Calculate									= Calculate.OnPriceChange;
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
				SL					= 500;
				TP					= 20;
				Coretop					= 1;
				ExitCor					= 1;
				MaxEntriesPerBar = 0;
				CorrelationPeriod = 10;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSmoothPeriod = 9;
				// ---- OPTIMIZED DEFAULTS (each-tick variant, chosen 2026-11-29 on the tick history). The lines above are the values this class started from. ----
				SL = 250; TP = 30; Coretop = -0.4; ExitCor = 0.75; CorrelationPeriod = 14; MacdFastPeriod = 8;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(AddedContract("ES"), Data.BarsPeriodType.Minute, 5, Data.MarketDataType.Last);
				AddDataSeries(AddedContract("ES"), Data.BarsPeriodType.Minute, 1, Data.MarketDataType.Last);
				AddDataSeries(AddedContract("ES"), Data.BarsPeriodType.Minute, 15, Data.MarketDataType.Last);
				AddDataSeries(AddedContract("ES"), Data.BarsPeriodType.Minute, 30, Data.MarketDataType.Last);
				AddDataSeries(AddedContract("ES"), Data.BarsPeriodType.Minute, 60, Data.MarketDataType.Last);
				AddDataSeries(AddedContract("ES"), Data.BarsPeriodType.Minute, 45, Data.MarketDataType.Last);
				AddDataSeries(AddedContract("ES"), Data.BarsPeriodType.Minute, 12, Data.MarketDataType.Last);
				AddDataSeries(AddedContract("ES"), Data.BarsPeriodType.Minute, 13, Data.MarketDataType.Last);
				AddDataSeries(AddedContract("ES"), Data.BarsPeriodType.Minute, 14, Data.MarketDataType.Last);
				AddDataSeries(AddedContract("ES"), Data.BarsPeriodType.Minute, 16, Data.MarketDataType.Last);
				AddDataSeries(AddedContract("ES"), Data.BarsPeriodType.Minute, 17, Data.MarketDataType.Last);
				AddDataSeries(AddedContract("ES"), Data.BarsPeriodType.Minute, 18, Data.MarketDataType.Last);
			}
			else if (State == State.DataLoaded)
			{				
				Correlation1				= Correlation(Close, CorrelationPeriod, AddedContract("ES"));
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSmoothPeriod);
				MACD2				= MACD(Closes[3], MacdFastPeriod, MacdSlowPeriod, MacdSmoothPeriod);
				Correlation1.Plots[0].Brush = Brushes.Goldenrod;
				MACD1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[1].Brush = Brushes.Crimson;
				MACD1.Plots[2].Brush = Brushes.DodgerBlue;
				AddChartIndicator(Correlation1);
				AddChartIndicator(MACD1);
				SetStopLoss("", CalculationMode.Ticks, SL, false);
				SetProfitTarget("", CalculationMode.Ticks, TP);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (IsFirstTickOfBar)
				entriesThisBar = 0;

			if (CurrentBars[0] < 1
			|| CurrentBars[3] < 0)
				return;

			 // Set 1
			if ((Correlation1[0] < Coretop)
				 && (MACD1.Default[0] < MACD2.Default[0])
				 && (MaxEntriesPerBar == 0 || entriesThisBar < MaxEntriesPerBar || Position.MarketPosition == MarketPosition.Short))
			{
				if (MaxEntriesPerBar > 0 && Position.MarketPosition != MarketPosition.Short)
					entriesThisBar++;
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((Correlation1[0] < Coretop)
				 && (MACD1.Default[0] > MACD2.Default[0])
				 && (MaxEntriesPerBar == 0 || entriesThisBar < MaxEntriesPerBar || Position.MarketPosition == MarketPosition.Long))
			{
				if (MaxEntriesPerBar > 0 && Position.MarketPosition != MarketPosition.Long)
					entriesThisBar++;
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if (Correlation1[0] >= ExitCor)
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(0, int.MaxValue)]
		[Display(Name = "MaxEntriesPerBar", Order = 5, GroupName = "0. Optimized version")]
		public int MaxEntriesPerBar { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="SL", Order=1, GroupName="Parameters")]
		public int SL
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="TP", Order=2, GroupName="Parameters")]
		public int TP
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-10, double.MaxValue)]
		[Display(Name="Coretop", Order=3, GroupName="Parameters")]
		public double Coretop
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-10, double.MaxValue)]
		[Display(Name="ExitCor", Order=4, GroupName="Parameters")]
		public double ExitCor
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CorrelationPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int CorrelationPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdFastPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int MacdFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSlowPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int MacdSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSmoothPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int MacdSmoothPeriod { get; set; }
		#endregion

	}
}
