// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 37-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 37-minute bars, the same settings.
// On the micros the settings in account currency are one tenth: MNQ SL = 50000, TP = 25000; MES SL = 50000, TP = 25000 (set them: nothing is converted by itself; a whole-number setting is rounded, as in the runs on the micros).
// The contract month of the series this class adds is not written into the code any more (NQ: the chart's month); AddedSeriesMonth (empty by default) sets one by hand. With AddedSeriesMonth = 12-26 the class is the one the study ran.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy71Equities (Strategy 71; not the author's settings).
// Test-machine reference: boxsrc/Strategies/ATS/Strategy71/Strategy71Equities.cs
// Author's source: downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Strategies/Strategy71Equities.cs
// The named NQ series supply the signals on every primary equity instrument.
// Settings and the literals they replace:
//   ChannelPeriod = 35 (period of both regression channels).
//   ChannelWidth = 2 (standard deviation multiplier of both channels).
//   HighChannelBarsAgo = 1 (prior high-channel index and its required history).
//   MacdFastPeriod = 12 (fast period of both MACDs).
//   MacdSlowPeriod = 26 (slow period of both MACDs).
//   MacdSmoothPeriod = 9 (smoothing period of both MACDs).
//   MacdCrossLookback = 1 (exit crossover lookback and its required history).
// Platform settings of the study's runs: EntriesPerDirection = 5 (the author's file: 1).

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
	public class Strategy71EquitiesOptimized : Strategy
	{
		// ---- Contract month of the added series (2026-12-01): the author's class names one month in its code. ----
		[NinjaScriptProperty]
		[Display(Name = "AddedSeriesMonth", Description = "Contract month of the added series, MM-yy (for example 12-26). Empty: the chart's month (NQ).", Order = 900, GroupName = "0. Optimized version")]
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

		private Indicators.RegressionChannel RegressionChannel1;
		
		private Indicators.RegressionChannel RegressionChannel2;
		private MACD MACD1;
		private MACD MACD2;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				AddedSeriesMonth = "";
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy71Equities (Strategy 71; not the author's settings).";
				Name										= "Strategy71EquitiesOptimized";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 5;   // the set-up of the study's runs (the author's file: 1)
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
				TP					= 25;
				Limit					= -20;

				ChannelPeriod = 35;
				ChannelWidth = 2;
				HighChannelBarsAgo = 1;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSmoothPeriod = 9;
				MacdCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 37-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				SL = 500000; TP = 250000; Limit = 0; ChannelPeriod = 49; MacdSmoothPeriod = 11;
			}
			else if (State == State.Configure)
			{
				// Series that the author loads and the rules never read are left out: AddDataSeries("NQ 12-26", Data.BarsPeriodType.Volume, 1111, Data.MarketDataType.Last); AddDataSeries("NQ 12-26", Data.BarsPeriodType.Volume, 3333, Data.MarketDataType.Last); AddDataSeries("NQ 12-26", Data.BarsPeriodType.Volume, 6666, Data.MarketDataType.Last); AddDataSeries("NQ 12-26", Data.BarsPeriodType.Volume, 9999, Data.MarketDataType.Last); AddDataSeries("NQ 12-26", Data.BarsPeriodType.Day, 1, Data.MarketDataType.Last); AddDataSeries("NQ 12-26", Data.BarsPeriodType.Minute, 45, Data.MarketDataType.Last); AddDataSeries("NQ 12-26", Data.BarsPeriodType.Minute, 30, Data.MarketDataType.Last);
				AddDataSeries(AddedContract("NQ"), Data.BarsPeriodType.Minute, 60, Data.MarketDataType.Last);
				AddDataSeries(AddedContract("NQ"), Data.BarsPeriodType.Tick, 1000, Data.MarketDataType.Last);
			}
			else if (State == State.DataLoaded)
			{				
				RegressionChannel1				= RegressionChannel(Highs[1], ChannelPeriod, ChannelWidth);
				RegressionChannel2				= RegressionChannel(Lows[1], ChannelPeriod, ChannelWidth);
				MACD1				= MACD(Highs[2], MacdFastPeriod, MacdSlowPeriod, MacdSmoothPeriod);
				MACD2				= MACD(Lows[2], MacdFastPeriod, MacdSlowPeriod, MacdSmoothPeriod);
				SetProfitTarget("", CalculationMode.Currency, TP);
				SetStopLoss("", CalculationMode.Currency, SL, false);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1
			|| CurrentBars[1] < HighChannelBarsAgo
			|| CurrentBars[2] < MacdCrossLookback)
				return;

			 // Set 1
			if (RegressionChannel1.Lower[HighChannelBarsAgo] < RegressionChannel2.Lower[0])
			{
				EnterLongLimit(Convert.ToInt32(DefaultQuantity), (GetCurrentBid(0) - (Limit)) , "");
			}
			
			 // Set 2
			if (CrossAbove(MACD1.Default, MACD2.Avg, MacdCrossLookback))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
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
		[Range(-1000, int.MaxValue)]
		[Display(Name="Limit", Order=3, GroupName="Parameters")]
		public int Limit
		{ get; set; }

		[NinjaScriptProperty]
		[Range(2, int.MaxValue)]
		[Display(Name = "ChannelPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int ChannelPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, double.MaxValue)]
		[Display(Name = "ChannelWidth", Order = 2, GroupName = "0. Optimized version")]
		public double ChannelWidth { get; set; }

		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "HighChannelBarsAgo", Order = 3, GroupName = "0. Optimized version")]
		public int HighChannelBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdFastPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int MacdFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSlowPeriod", Order = 5, GroupName = "0. Optimized version")]
		public int MacdSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSmoothPeriod", Order = 6, GroupName = "0. Optimized version")]
		public int MacdSmoothPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "MacdCrossLookback", Order = 7, GroupName = "0. Optimized version")]
		public int MacdCrossLookback { get; set; }
		#endregion

	}
}
