// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 86-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 86-minute bars, and set TP = 50.
// On the micros the settings in account currency are one tenth: MNQ SL = 5000, TP = 25; MES SL = 5000, TP = 5 (set them: nothing is converted by itself; a whole-number setting is rounded, as in the runs on the micros).
// The contract month of the series this class adds is not written into the code any more (CL: the month NinjaTrader's rollover table calls current on the day the strategy starts); AddedSeriesMonth (empty by default) sets one by hand. With AddedSeriesMonth = 12-26 the class is the one the study ran.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy71Energy (Strategy 71; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy71/Strategy71Energy.cs
// Archived download: downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Strategies/Strategy71Energy.cs
// CL 12-26 is the fixed sector input for the documented QM setup.
// ChannelPeriod = 35 (period of both regression channels).
// ChannelDeviations = 2 (standard deviations for both channel widths).
// HighChannelBarsAgo = 1 (bars ago for the high-input channel and its history check).
// MacdFastPeriod = 12 (fast period for both MACDs).
// MacdSlowPeriod = 26 (slow period for both MACDs).
// MacdSignalPeriod = 9 (signal period for both MACDs).
// MacdCrossLookback = 1 (cross-above lookback and its tick-series history check).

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
	public class Strategy71EnergyOptimized : Strategy
	{
		// ---- Contract month of the added series (2026-12-01): the author's class names one month in its code. ----
		[NinjaScriptProperty]
		[Display(Name = "AddedSeriesMonth", Description = "Contract month of the added series, MM-yy (for example 12-26). Empty: the month NinjaTrader's rollover table calls current on the day the strategy starts (CL).", Order = 900, GroupName = "0. Optimized version")]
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
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy71Energy (Strategy 71; not the author's settings).";
				Name										= "Strategy71EnergyOptimized";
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
				SL					= 500;
				TP					= 25;
				ChannelPeriod = 35;
				ChannelDeviations = 2;
				HighChannelBarsAgo = 1;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSignalPeriod = 9;
				MacdCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 86-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				ChannelDeviations = 2.375; MacdFastPeriod = 15; MacdSignalPeriod = 6; SL = 50000; TP = 250;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(AddedContract("CL"), Data.BarsPeriodType.Minute, 60, Data.MarketDataType.Last);
				AddDataSeries(AddedContract("CL"), Data.BarsPeriodType.Tick, 1000, Data.MarketDataType.Last);
			}
			else if (State == State.DataLoaded)
			{				
				RegressionChannel1				= RegressionChannel(Highs[1], ChannelPeriod, ChannelDeviations);
				RegressionChannel2				= RegressionChannel(Lows[1], ChannelPeriod, ChannelDeviations);
				MACD1				= MACD(Highs[2], MacdFastPeriod, MacdSlowPeriod, MacdSignalPeriod);
				MACD2				= MACD(Lows[2], MacdFastPeriod, MacdSlowPeriod, MacdSignalPeriod);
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
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if (CrossAbove(MACD1.Default, MACD2.Avg, MacdCrossLookback))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(2, int.MaxValue)]
		[Display(Name = "ChannelPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int ChannelPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, double.MaxValue)]
		[Display(Name = "ChannelDeviations", Order = 2, GroupName = "0. Optimized version")]
		public double ChannelDeviations { get; set; }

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
		[Display(Name = "MacdSignalPeriod", Order = 6, GroupName = "0. Optimized version")]
		public int MacdSignalPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "MacdCrossLookback", Order = 7, GroupName = "0. Optimized version")]
		public int MacdCrossLookback { get; set; }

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
		#endregion

	}
}
