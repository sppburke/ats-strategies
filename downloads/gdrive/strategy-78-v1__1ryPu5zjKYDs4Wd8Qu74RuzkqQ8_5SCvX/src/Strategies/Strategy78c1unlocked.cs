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
namespace NinjaTrader.NinjaScript.Strategies
{
	public class Strategy78c1unlocked : Strategy
	{
		private MACD MACD1;
		private DoubleStochasticsinput DoubleStochasticsinput1;
		private DoubleStochasticsinput DoubleStochasticsinput2;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"Enter the description for your new custom Strategy here.";
				Name										= "Strategy78c1unlocked";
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
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				MACD1				= MACD(Close, 12, 26, 9);
				DoubleStochasticsinput1				= DoubleStochasticsinput(MACD1.Default, 10);
				DoubleStochasticsinput2				= DoubleStochasticsinput(Close, 9);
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
			if ((CrossBelow(DoubleStochasticsinput1, 80, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 80, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			 // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 27, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 27, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 28, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 28, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 29, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 29, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 30, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 30, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 31, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 31, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 32, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 32, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 33, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 33, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 34, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 34, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 35, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 35, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 36, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 36, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 37, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 37, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 38, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 38, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 39, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 39, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 40, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 40, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 41, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 41, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 42, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 42, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 43, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 43, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 44, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 44, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 45, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 45, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 46, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 46, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 47, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 47, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 48, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 48, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 49, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 49, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 50, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 50, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 51, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 51, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 52, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 52, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 53, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 53, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 54, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 54, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 55, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 55, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			 // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 56, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 56, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 57, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 57, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 58, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 58, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1,597, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 59, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 60, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 60, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 61, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 61, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 62, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 62, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 63, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 63, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 64, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 64, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 65, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 65, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 66, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 66, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 67, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 67, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 68, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 68, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 69, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 69, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 70, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 70, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 71, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 71, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 72, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 72, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 73, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 73, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 74, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 74, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 75, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 75, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 76, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 76, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 77, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 77, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 78, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 78, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 79, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 79, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 80, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 80, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			 // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 81, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 81, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 82, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 82, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 83, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 83, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 84, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 84, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 85, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 85, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 86, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 86, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			} // Set 1
			if ((CrossBelow(DoubleStochasticsinput1, 87, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 87, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			 // Set 2
			if ((CrossBelow(DoubleStochasticsinput1, 88, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 88, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if ((CrossBelow(DoubleStochasticsinput1, 89, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 89, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 4
			if ((CrossBelow(DoubleStochasticsinput1, 90, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 90, 2)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			 // Set 5
			if ((CrossBelow(DoubleStochasticsinput1, 91, 1))
				 && (CrossAbove(DoubleStochasticsinput1, 91, 2)))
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
