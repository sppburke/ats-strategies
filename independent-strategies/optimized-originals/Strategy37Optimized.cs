// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 1-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 1-minute bars, and set Stoploss = 22, Takeprofit = 166.
// The contract month of the series this class adds is not written into the code any more (GC: the month NinjaTrader's rollover table calls current on the day the strategy starts); AddedSeriesMonth (empty by default) sets one by hand. With AddedSeriesMonth = 12-26 the class is the one the study ran.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy37 (Strategy 37; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_37/Strategy37.cs
// Archive: downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Strategies/Strategy37.cs
// The 27- and 81-range added series follow the primary instrument and use the default Last price.
//   LongEntryRequiresUpBar replaces true in the Barsuplong indicator.
//   LongEntryRequiresHigherHigh replaces true in the Barsuplong indicator.
//   LongEntryRequiresHigherLow replaces true in the Barsuplong indicator.
//   LongExitRequiresUpBar replaces true in the BarsupexitGC indicator.
//   LongExitRequiresHigherHigh replaces true in the BarsupexitGC indicator.
//   LongExitRequiresHigherLow replaces true in the BarsupexitGC indicator.
//   ShortEntryRequiresDownBar replaces true in the Barsdownshort indicator.
//   ShortEntryRequiresLowerHigh replaces true in the Barsdownshort indicator.
//   ShortEntryRequiresLowerLow replaces true in the Barsdownshort indicator.
//   ShortExitRequiresDownBar replaces true in the BarsdownexitGC indicator.
//   ShortExitRequiresLowerHigh replaces true in the BarsdownexitGC indicator.
//   ShortExitRequiresLowerLow replaces true in the BarsdownexitGC indicator.
// Platform settings of the study's runs: IsExitOnSessionCloseStrategy = false (the author's file: true).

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
	public class Strategy37Optimized : Strategy
	{
		// ---- Contract month of the added series (2026-12-01): the author's class names one month in its code. ----
		[NinjaScriptProperty]
		[Display(Name = "AddedSeriesMonth", Description = "Contract month of the added series, MM-yy (for example 12-26). Empty: the month NinjaTrader's rollover table calls current on the day the strategy starts (GC).", Order = 900, GroupName = "0. Optimized version")]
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

		private NBarsUp NBarsUp1;
		private NBarsUp NBarsUp2;
		
		private NBarsDown NBarsDown1;
		private NBarsDown NBarsDown2;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				AddedSeriesMonth = "";
				Description									= "OPTIMIZED version of the author's open-source ATS class Strategy37 (Strategy 37; not the author's settings).";
				Name										= "Strategy37Optimized";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 1;
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= false;   // the set-up of the study's runs (the author's file: true)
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
				Barsuplong					= 7;
				BarsupexitGC					= 8;
				Barsdownshort					= 9;
				BarsdownexitGC					= 7;
				Stoploss					= 50;
				Takeprofit					= 550;

				LongEntryRequiresUpBar = true;
				LongEntryRequiresHigherHigh = true;
				LongEntryRequiresHigherLow = true;
				LongExitRequiresUpBar = true;
				LongExitRequiresHigherHigh = true;
				LongExitRequiresHigherLow = true;
				ShortEntryRequiresDownBar = true;
				ShortEntryRequiresLowerHigh = true;
				ShortEntryRequiresLowerLow = true;
				ShortExitRequiresDownBar = true;
				ShortExitRequiresLowerHigh = true;
				ShortExitRequiresLowerLow = true;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 1-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				LongEntryRequiresUpBar = false; BarsupexitGC = 3; BarsdownexitGC = 9; Stoploss = 106; Takeprofit = 826;
			}
			else if (State == State.Configure)
			{
				// Series that the author loads and the rules never read are left out: AddDataSeries(Data.BarsPeriodType.Range, 27); AddDataSeries(Data.BarsPeriodType.Range, 81); AddDataSeries("6B 12-26", Data.BarsPeriodType.Range, 9, Data.MarketDataType.Last);
				AddDataSeries(AddedContract("GC"), Data.BarsPeriodType.Range, 9, Data.MarketDataType.Last);
			}
			else if (State == State.DataLoaded)
			{				
				NBarsUp1				= NBarsUp(Close, Convert.ToInt32(Barsuplong), LongEntryRequiresUpBar, LongEntryRequiresHigherHigh, LongEntryRequiresHigherLow);
				NBarsUp2				= NBarsUp(Closes[1], Convert.ToInt32(BarsupexitGC), LongExitRequiresUpBar, LongExitRequiresHigherHigh, LongExitRequiresHigherLow);
				NBarsDown1				= NBarsDown(Close, Convert.ToInt32(Barsdownshort), ShortEntryRequiresDownBar, ShortEntryRequiresLowerHigh, ShortEntryRequiresLowerLow);
				NBarsDown2				= NBarsDown(Closes[1], Convert.ToInt32(BarsdownexitGC), ShortExitRequiresDownBar, ShortExitRequiresLowerHigh, ShortExitRequiresLowerLow);
				SetStopLoss("", CalculationMode.Ticks, Stoploss, false);
				SetProfitTarget("", CalculationMode.Ticks, Takeprofit);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1
			|| CurrentBars[1] < 0)
				return;

			 // Set 1
			if (NBarsUp1[0] == 1)
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if (NBarsDown1[0] == 1)
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if (NBarsUp2[0] == 1)
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 4
			if (NBarsDown2[0] == 1)
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Display(Name = "LongEntryRequiresUpBar", Order = 1, GroupName = "0. Optimized version")]
		public bool LongEntryRequiresUpBar { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "LongEntryRequiresHigherHigh", Order = 2, GroupName = "0. Optimized version")]
		public bool LongEntryRequiresHigherHigh { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "LongEntryRequiresHigherLow", Order = 3, GroupName = "0. Optimized version")]
		public bool LongEntryRequiresHigherLow { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "LongExitRequiresUpBar", Order = 4, GroupName = "0. Optimized version")]
		public bool LongExitRequiresUpBar { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "LongExitRequiresHigherHigh", Order = 5, GroupName = "0. Optimized version")]
		public bool LongExitRequiresHigherHigh { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "LongExitRequiresHigherLow", Order = 6, GroupName = "0. Optimized version")]
		public bool LongExitRequiresHigherLow { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "ShortEntryRequiresDownBar", Order = 7, GroupName = "0. Optimized version")]
		public bool ShortEntryRequiresDownBar { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "ShortEntryRequiresLowerHigh", Order = 8, GroupName = "0. Optimized version")]
		public bool ShortEntryRequiresLowerHigh { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "ShortEntryRequiresLowerLow", Order = 9, GroupName = "0. Optimized version")]
		public bool ShortEntryRequiresLowerLow { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "ShortExitRequiresDownBar", Order = 10, GroupName = "0. Optimized version")]
		public bool ShortExitRequiresDownBar { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "ShortExitRequiresLowerHigh", Order = 11, GroupName = "0. Optimized version")]
		public bool ShortExitRequiresLowerHigh { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "ShortExitRequiresLowerLow", Order = 12, GroupName = "0. Optimized version")]
		public bool ShortExitRequiresLowerLow { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Barsuplong", Order=1, GroupName="Parameters")]
		public int Barsuplong
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="BarsupexitGC", Order=2, GroupName="Parameters")]
		public int BarsupexitGC
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Barsdownshort", Order=3, GroupName="Parameters")]
		public int Barsdownshort
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="BarsdownexitGC", Order=4, GroupName="Parameters")]
		public int BarsdownexitGC
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Stoploss", Order=5, GroupName="Parameters")]
		public int Stoploss
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Takeprofit", Order=6, GroupName="Parameters")]
		public int Takeprofit
		{ get; set; }
		#endregion

	}
}
