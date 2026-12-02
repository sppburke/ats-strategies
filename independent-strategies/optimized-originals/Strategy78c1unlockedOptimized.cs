// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 221-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 221-minute bars, and set TP = 5.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy78c1unlocked (Strategy 78; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy_78_v1/Strategy78c1unlocked.cs
// Archive: downloads/gdrive/strategy-78-v1__1ryPu5zjKYDs4Wd8Qu74RuzkqQ8_5SCvX/src/Strategies/Strategy78c1unlocked.cs
// New settings and the literals they replace:
// MacdFastPeriod = 12, MacdSlowPeriod = 26, MacdSignalPeriod = 9.
// EntryStochasticsPeriod = 10, ExitStochasticsPeriod = 9, CrossBelowLookback = 1.
// CrossAboveLookback = 2, EntryLevel27 = 27, EntryLevel28 = 28.
// EntryLevel29 = 29, EntryLevel30 = 30, EntryLevel31 = 31.
// EntryLevel32 = 32, EntryLevel33 = 33, EntryLevel34 = 34.
// EntryLevel35 = 35, EntryLevel36 = 36, EntryLevel37 = 37.
// EntryLevel38 = 38, EntryLevel39 = 39, EntryLevel40 = 40.
// EntryLevel41 = 41, EntryLevel42 = 42, EntryLevel43 = 43.
// EntryLevel44 = 44, EntryLevel45 = 45, EntryLevel46 = 46.
// EntryLevel47 = 47, EntryLevel48 = 48, EntryLevel49 = 49.
// EntryLevel50 = 50, EntryLevel51 = 51, EntryLevel52 = 52.
// EntryLevel53 = 53, EntryLevel54 = 54, EntryLevel55 = 55.
// EntryLevel56 = 56, EntryLevel57 = 57, EntryLevel58 = 58.
// EntryLevel59 = 59, EntryLevel60 = 60, EntryLevel61 = 61.
// EntryLevel62 = 62, EntryLevel63 = 63, EntryLevel64 = 64.
// EntryLevel65 = 65, EntryLevel66 = 66, EntryLevel67 = 67.
// EntryLevel68 = 68, EntryLevel69 = 69, EntryLevel70 = 70.
// EntryLevel71 = 71, EntryLevel72 = 72, EntryLevel73 = 73.
// EntryLevel74 = 74, EntryLevel75 = 75, EntryLevel76 = 76.
// EntryLevel77 = 77, EntryLevel78 = 78, EntryLevel79 = 79.
// EntryLevel80 = 80, EntryLevel81 = 81, EntryLevel82 = 82.
// EntryLevel83 = 83, EntryLevel84 = 84, EntryLevel85 = 85.
// EntryLevel86 = 86, EntryLevel87 = 87, EntryLevel88 = 88.
// EntryLevel89 = 89, EntryLevel90 = 90, EntryLevel91 = 91.
// EntryCrossBelowLevel597 = 597.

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
	public class Strategy78c1unlockedOptimized : Strategy
	{
		private MACD MACD1;
		private DoubleStochasticsinput DoubleStochasticsinput1;
		private DoubleStochasticsinput DoubleStochasticsinput2;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy78c1unlocked (Strategy 78; not the author's settings).";
				Name										= "Strategy78c1unlockedOptimized";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 50;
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
				DSTop					= 90;
				TP					= 5;
				SL					= 20;
				DStop1					= 91;
				TP2					= 250;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSignalPeriod = 9;
				EntryStochasticsPeriod = 10;
				ExitStochasticsPeriod = 9;
				CrossBelowLookback = 1;
				CrossAboveLookback = 2;
				EntryLevel27 = 27;
				EntryLevel28 = 28;
				EntryLevel29 = 29;
				EntryLevel30 = 30;
				EntryLevel31 = 31;
				EntryLevel32 = 32;
				EntryLevel33 = 33;
				EntryLevel34 = 34;
				EntryLevel35 = 35;
				EntryLevel36 = 36;
				EntryLevel37 = 37;
				EntryLevel38 = 38;
				EntryLevel39 = 39;
				EntryLevel40 = 40;
				EntryLevel41 = 41;
				EntryLevel42 = 42;
				EntryLevel43 = 43;
				EntryLevel44 = 44;
				EntryLevel45 = 45;
				EntryLevel46 = 46;
				EntryLevel47 = 47;
				EntryLevel48 = 48;
				EntryLevel49 = 49;
				EntryLevel50 = 50;
				EntryLevel51 = 51;
				EntryLevel52 = 52;
				EntryLevel53 = 53;
				EntryLevel54 = 54;
				EntryLevel55 = 55;
				EntryLevel56 = 56;
				EntryLevel57 = 57;
				EntryLevel58 = 58;
				EntryLevel59 = 59;
				EntryLevel60 = 60;
				EntryLevel61 = 61;
				EntryLevel62 = 62;
				EntryLevel63 = 63;
				EntryLevel64 = 64;
				EntryLevel65 = 65;
				EntryLevel66 = 66;
				EntryLevel67 = 67;
				EntryLevel68 = 68;
				EntryLevel69 = 69;
				EntryLevel70 = 70;
				EntryLevel71 = 71;
				EntryLevel72 = 72;
				EntryLevel73 = 73;
				EntryLevel74 = 74;
				EntryLevel75 = 75;
				EntryLevel76 = 76;
				EntryLevel77 = 77;
				EntryLevel78 = 78;
				EntryLevel79 = 79;
				EntryLevel80 = 80;
				EntryLevel81 = 81;
				EntryLevel82 = 82;
				EntryLevel83 = 83;
				EntryLevel84 = 84;
				EntryLevel85 = 85;
				EntryLevel86 = 86;
				EntryLevel87 = 87;
				EntryLevel88 = 88;
				EntryLevel89 = 89;
				EntryLevel90 = 90;
				EntryLevel91 = 91;
				EntryCrossBelowLevel597 = 597;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 221-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				MacdFastPeriod = 8; MacdSlowPeriod = 10; EntryStochasticsPeriod = 22; ExitStochasticsPeriod = 11; DSTop = 27;
				TP = 22; SL = 1000; TP2 = 10;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSignalPeriod);
				DoubleStochasticsinput1				= DoubleStochasticsinput(MACD1.Default, EntryStochasticsPeriod);
				DoubleStochasticsinput2				= DoubleStochasticsinput(Close, ExitStochasticsPeriod);
				SetProfitTarget(@"Short1", CalculationMode.Ticks, TP);
				SetProfitTarget(@"Long1", CalculationMode.Ticks, TP2);
				SetProfitTarget("", CalculationMode.Ticks, TP);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 2)
				return;

			 // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel80, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel80, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			 // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel27, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel27, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel28, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel28, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel29, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel29, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel30, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel30, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel31, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel31, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel32, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel32, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel33, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel33, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel34, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel34, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel35, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel35, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel36, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel36, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel37, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel37, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel38, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel38, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel39, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel39, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel40, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel40, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel41, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel41, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel42, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel42, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel43, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel43, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel44, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel44, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel45, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel45, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel46, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel46, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel47, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel47, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel48, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel48, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel49, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel49, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel50, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel50, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel51, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel51, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel52, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel52, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel53, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel53, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel54, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel54, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel55, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel55, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			 // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel56, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel56, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel57, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel57, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel58, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel58, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1,EntryCrossBelowLevel597, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel59, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel60, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel60, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel61, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel61, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel62, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel62, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel63, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel63, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel64, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel64, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel65, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel65, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel66, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel66, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel67, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel67, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel68, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel68, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel69, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel69, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel70, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel70, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel71, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel71, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel72, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel72, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel73, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel73, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel74, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel74, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel75, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel75, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel76, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel76, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel77, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel77, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel78, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel78, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel79, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel79, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel80, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel80, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			 // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel81, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel81, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel82, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel82, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel83, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel83, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel84, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel84, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel85, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel85, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel86, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel86, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel87, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel87, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			 // Set 2
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel88, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel88, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel89, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel89, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 4
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel90, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel90, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			 // Set 5
			if ((CrossBelow(DoubleStochasticsinput1, EntryLevel91, CrossBelowLookback))
				 && (CrossAbove(DoubleStochasticsinput1, EntryLevel91, CrossAboveLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 6
			if (IsRising(DoubleStochasticsinput2.K) == true)
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdFastPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int MacdFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSlowPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int MacdSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSignalPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int MacdSignalPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "EntryStochasticsPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int EntryStochasticsPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ExitStochasticsPeriod", Order = 5, GroupName = "0. Optimized version")]
		public int ExitStochasticsPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossBelowLookback", Order = 6, GroupName = "0. Optimized version")]
		public int CrossBelowLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossAboveLookback", Order = 7, GroupName = "0. Optimized version")]
		public int CrossAboveLookback { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel27", Order = 8, GroupName = "0. Optimized version")]
		public int EntryLevel27 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel28", Order = 9, GroupName = "0. Optimized version")]
		public int EntryLevel28 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel29", Order = 10, GroupName = "0. Optimized version")]
		public int EntryLevel29 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel30", Order = 11, GroupName = "0. Optimized version")]
		public int EntryLevel30 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel31", Order = 12, GroupName = "0. Optimized version")]
		public int EntryLevel31 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel32", Order = 13, GroupName = "0. Optimized version")]
		public int EntryLevel32 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel33", Order = 14, GroupName = "0. Optimized version")]
		public int EntryLevel33 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel34", Order = 15, GroupName = "0. Optimized version")]
		public int EntryLevel34 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel35", Order = 16, GroupName = "0. Optimized version")]
		public int EntryLevel35 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel36", Order = 17, GroupName = "0. Optimized version")]
		public int EntryLevel36 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel37", Order = 18, GroupName = "0. Optimized version")]
		public int EntryLevel37 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel38", Order = 19, GroupName = "0. Optimized version")]
		public int EntryLevel38 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel39", Order = 20, GroupName = "0. Optimized version")]
		public int EntryLevel39 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel40", Order = 21, GroupName = "0. Optimized version")]
		public int EntryLevel40 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel41", Order = 22, GroupName = "0. Optimized version")]
		public int EntryLevel41 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel42", Order = 23, GroupName = "0. Optimized version")]
		public int EntryLevel42 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel43", Order = 24, GroupName = "0. Optimized version")]
		public int EntryLevel43 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel44", Order = 25, GroupName = "0. Optimized version")]
		public int EntryLevel44 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel45", Order = 26, GroupName = "0. Optimized version")]
		public int EntryLevel45 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel46", Order = 27, GroupName = "0. Optimized version")]
		public int EntryLevel46 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel47", Order = 28, GroupName = "0. Optimized version")]
		public int EntryLevel47 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel48", Order = 29, GroupName = "0. Optimized version")]
		public int EntryLevel48 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel49", Order = 30, GroupName = "0. Optimized version")]
		public int EntryLevel49 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel50", Order = 31, GroupName = "0. Optimized version")]
		public int EntryLevel50 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel51", Order = 32, GroupName = "0. Optimized version")]
		public int EntryLevel51 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel52", Order = 33, GroupName = "0. Optimized version")]
		public int EntryLevel52 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel53", Order = 34, GroupName = "0. Optimized version")]
		public int EntryLevel53 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel54", Order = 35, GroupName = "0. Optimized version")]
		public int EntryLevel54 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel55", Order = 36, GroupName = "0. Optimized version")]
		public int EntryLevel55 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel56", Order = 37, GroupName = "0. Optimized version")]
		public int EntryLevel56 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel57", Order = 38, GroupName = "0. Optimized version")]
		public int EntryLevel57 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel58", Order = 39, GroupName = "0. Optimized version")]
		public int EntryLevel58 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel59", Order = 40, GroupName = "0. Optimized version")]
		public int EntryLevel59 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel60", Order = 41, GroupName = "0. Optimized version")]
		public int EntryLevel60 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel61", Order = 42, GroupName = "0. Optimized version")]
		public int EntryLevel61 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel62", Order = 43, GroupName = "0. Optimized version")]
		public int EntryLevel62 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel63", Order = 44, GroupName = "0. Optimized version")]
		public int EntryLevel63 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel64", Order = 45, GroupName = "0. Optimized version")]
		public int EntryLevel64 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel65", Order = 46, GroupName = "0. Optimized version")]
		public int EntryLevel65 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel66", Order = 47, GroupName = "0. Optimized version")]
		public int EntryLevel66 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel67", Order = 48, GroupName = "0. Optimized version")]
		public int EntryLevel67 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel68", Order = 49, GroupName = "0. Optimized version")]
		public int EntryLevel68 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel69", Order = 50, GroupName = "0. Optimized version")]
		public int EntryLevel69 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel70", Order = 51, GroupName = "0. Optimized version")]
		public int EntryLevel70 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel71", Order = 52, GroupName = "0. Optimized version")]
		public int EntryLevel71 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel72", Order = 53, GroupName = "0. Optimized version")]
		public int EntryLevel72 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel73", Order = 54, GroupName = "0. Optimized version")]
		public int EntryLevel73 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel74", Order = 55, GroupName = "0. Optimized version")]
		public int EntryLevel74 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel75", Order = 56, GroupName = "0. Optimized version")]
		public int EntryLevel75 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel76", Order = 57, GroupName = "0. Optimized version")]
		public int EntryLevel76 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel77", Order = 58, GroupName = "0. Optimized version")]
		public int EntryLevel77 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel78", Order = 59, GroupName = "0. Optimized version")]
		public int EntryLevel78 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel79", Order = 60, GroupName = "0. Optimized version")]
		public int EntryLevel79 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel80", Order = 61, GroupName = "0. Optimized version")]
		public int EntryLevel80 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel81", Order = 62, GroupName = "0. Optimized version")]
		public int EntryLevel81 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel82", Order = 63, GroupName = "0. Optimized version")]
		public int EntryLevel82 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel83", Order = 64, GroupName = "0. Optimized version")]
		public int EntryLevel83 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel84", Order = 65, GroupName = "0. Optimized version")]
		public int EntryLevel84 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel85", Order = 66, GroupName = "0. Optimized version")]
		public int EntryLevel85 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel86", Order = 67, GroupName = "0. Optimized version")]
		public int EntryLevel86 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel87", Order = 68, GroupName = "0. Optimized version")]
		public int EntryLevel87 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel88", Order = 69, GroupName = "0. Optimized version")]
		public int EntryLevel88 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel89", Order = 70, GroupName = "0. Optimized version")]
		public int EntryLevel89 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel90", Order = 71, GroupName = "0. Optimized version")]
		public int EntryLevel90 { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "EntryLevel91", Order = 72, GroupName = "0. Optimized version")]
		public int EntryLevel91 { get; set; }

		[NinjaScriptProperty]
		[Range(0, int.MaxValue)]
		[Display(Name = "EntryCrossBelowLevel597", Order = 73, GroupName = "0. Optimized version")]
		public int EntryCrossBelowLevel597 { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="DSTop", Order=1, GroupName="Parameters")]
		public int DSTop
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="TP", Order=2, GroupName="Parameters")]
		public int TP
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="SL", Order=3, GroupName="Parameters")]
		public int SL
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="DStop1", Order=4, GroupName="Parameters")]
		public int DStop1
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="TP2", Order=5, GroupName="Parameters")]
		public int TP2
		{ get; set; }
		#endregion

	}
}
