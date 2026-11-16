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
using NinjaTrader.NinjaScript.DrawingTools;
#endregion

//This namespace holds Indicators in this folder and is required. Do not change it. 
namespace NinjaTrader.NinjaScript.Indicators
{
	public class SmoothedRsiInverseFisherTransform : Indicator
	{
		private Series<double> rainbow;
		private Series<double> ema1;
		private Series<double> ema2;
		private Series<double> x;
		private double rainbow_value, difference, zero_lag_ema, inv_fish_value = 0;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"This is the Smoothed RSI Inverse Fisher Transform indicator as described in the October 2010 issue of Stocks & Commodities.";
				Name										= "SmoothedRsiInverseFisherTransform";
				Calculate									= Calculate.OnBarClose;
				IsOverlay									= false;
				DisplayInDataBox							= true;
				DrawOnPricePanel							= true;
				DrawHorizontalGridLines						= true;
				DrawVerticalGridLines						= true;
				PaintPriceMarkers							= true;
				ScaleJustification							= NinjaTrader.Gui.Chart.ScaleJustification.Right;
				//Disable this property if your indicator requires custom values that cumulate with each new market data event. 
				//See Help Guide for additional information.
				IsSuspendedWhileInactive					= true;
				RSI_Period					= 4;
				EMA_Period					= 4;
				AddPlot(Brushes.RoyalBlue, "InverseFish");
				AddLine(Brushes.DarkGray, 1, "Eighty");
				AddLine(Brushes.DarkGray, 1, "Twenty");
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				rainbow = new Series<double>(this);
				ema1 = new Series<double>(this);
				ema2 = new Series<double>(this);
				x = new Series<double>(this);
			}
		}

		protected override void OnBarUpdate()
		{
			rainbow_value = 
				(5 * WMA(2)[0] +
				4 * WMA(WMA(2), 2)[0] +
				3 * WMA(WMA(WMA(2), 2), 2)[0] +
				2 * WMA(WMA(WMA(WMA(2), 2), 2), 2)[0] +
				WMA(WMA(WMA(WMA(WMA(2), 2), 2), 2), 2)[0] +
				WMA(WMA(WMA(WMA(WMA(WMA(2), 2), 2), 2), 2), 2)[0] +
				WMA(WMA(WMA(WMA(WMA(WMA(WMA(2), 2), 2), 2), 2), 2), 2)[0] +
				WMA(WMA(WMA(WMA(WMA(WMA(WMA(WMA(2), 2), 2), 2), 2), 2), 2), 2)[0] +
				WMA(WMA(WMA(WMA(WMA(WMA(WMA(WMA(WMA(2), 2), 2), 2), 2), 2), 2), 2), 2)[0] +
				WMA(WMA(WMA(WMA(WMA(WMA(WMA(WMA(WMA(WMA(2), 2), 2), 2), 2), 2), 2), 2), 2), 2)[0]) / 20;
			
			rainbow[0] = (rainbow_value);
			
			x[0] = (0.1 * (RSI(rainbow, RSI_Period, 1)[0] - 50));

			ema1[0] = (EMA(x, EMA_Period)[0]);
			ema2[0] = (EMA(ema1, EMA_Period)[0]);

			difference = ema1[0] - ema2[0];

			zero_lag_ema = ema1[0] + difference;

			inv_fish_value = ((Math.Exp(2 * zero_lag_ema) - 1) / (Math.Exp(2 * zero_lag_ema) + 1) + 1) * 50;

            Values[0][0] = (inv_fish_value);
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="RSI_Period", Order=1, GroupName="Parameters")]
		public int RSI_Period
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="EMA_Period", Order=2, GroupName="Parameters")]
		public int EMA_Period
		{ get; set; }

		[Browsable(false)]
		[XmlIgnore]
		public Series<double> InverseFish
		{
			get { return Values[0]; }
		}


		#endregion

	}
}

#region NinjaScript generated code. Neither change nor remove.

namespace NinjaTrader.NinjaScript.Indicators
{
	public partial class Indicator : NinjaTrader.Gui.NinjaScript.IndicatorRenderBase
	{
		private SmoothedRsiInverseFisherTransform[] cacheSmoothedRsiInverseFisherTransform;
		public SmoothedRsiInverseFisherTransform SmoothedRsiInverseFisherTransform(int rSI_Period, int eMA_Period)
		{
			return SmoothedRsiInverseFisherTransform(Input, rSI_Period, eMA_Period);
		}

		public SmoothedRsiInverseFisherTransform SmoothedRsiInverseFisherTransform(ISeries<double> input, int rSI_Period, int eMA_Period)
		{
			if (cacheSmoothedRsiInverseFisherTransform != null)
				for (int idx = 0; idx < cacheSmoothedRsiInverseFisherTransform.Length; idx++)
					if (cacheSmoothedRsiInverseFisherTransform[idx] != null && cacheSmoothedRsiInverseFisherTransform[idx].RSI_Period == rSI_Period && cacheSmoothedRsiInverseFisherTransform[idx].EMA_Period == eMA_Period && cacheSmoothedRsiInverseFisherTransform[idx].EqualsInput(input))
						return cacheSmoothedRsiInverseFisherTransform[idx];
			return CacheIndicator<SmoothedRsiInverseFisherTransform>(new SmoothedRsiInverseFisherTransform(){ RSI_Period = rSI_Period, EMA_Period = eMA_Period }, input, ref cacheSmoothedRsiInverseFisherTransform);
		}
	}
}

namespace NinjaTrader.NinjaScript.MarketAnalyzerColumns
{
	public partial class MarketAnalyzerColumn : MarketAnalyzerColumnBase
	{
		public Indicators.SmoothedRsiInverseFisherTransform SmoothedRsiInverseFisherTransform(int rSI_Period, int eMA_Period)
		{
			return indicator.SmoothedRsiInverseFisherTransform(Input, rSI_Period, eMA_Period);
		}

		public Indicators.SmoothedRsiInverseFisherTransform SmoothedRsiInverseFisherTransform(ISeries<double> input , int rSI_Period, int eMA_Period)
		{
			return indicator.SmoothedRsiInverseFisherTransform(input, rSI_Period, eMA_Period);
		}
	}
}

namespace NinjaTrader.NinjaScript.Strategies
{
	public partial class Strategy : NinjaTrader.Gui.NinjaScript.StrategyRenderBase
	{
		public Indicators.SmoothedRsiInverseFisherTransform SmoothedRsiInverseFisherTransform(int rSI_Period, int eMA_Period)
		{
			return indicator.SmoothedRsiInverseFisherTransform(Input, rSI_Period, eMA_Period);
		}

		public Indicators.SmoothedRsiInverseFisherTransform SmoothedRsiInverseFisherTransform(ISeries<double> input , int rSI_Period, int eMA_Period)
		{
			return indicator.SmoothedRsiInverseFisherTransform(input, rSI_Period, eMA_Period);
		}
	}
}

#endregion
