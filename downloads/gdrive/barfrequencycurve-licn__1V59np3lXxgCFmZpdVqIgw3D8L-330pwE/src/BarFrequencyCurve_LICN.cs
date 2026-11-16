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

#endregion



#region NinjaScript generated code. Neither change nor remove.

namespace NinjaTrader.NinjaScript.Indicators
{
	public partial class Indicator : NinjaTrader.Gui.NinjaScript.IndicatorRenderBase
	{
		
		private ATSBarFrequencyCurve[] cacheATSBarFrequencyCurve;

		
		public ATSBarFrequencyCurve ATSBarFrequencyCurve(string licenseKey, int lookbackBars, int overlayHeight)
		{
			return ATSBarFrequencyCurve(Input, licenseKey, lookbackBars, overlayHeight);
		}


		
		public ATSBarFrequencyCurve ATSBarFrequencyCurve(ISeries<double> input, string licenseKey, int lookbackBars, int overlayHeight)
		{
			if (cacheATSBarFrequencyCurve != null)
				for (int idx = 0; idx < cacheATSBarFrequencyCurve.Length; idx++)
					if (cacheATSBarFrequencyCurve[idx].LicenseKey == licenseKey && cacheATSBarFrequencyCurve[idx].LookbackBars == lookbackBars && cacheATSBarFrequencyCurve[idx].OverlayHeight == overlayHeight && cacheATSBarFrequencyCurve[idx].EqualsInput(input))
						return cacheATSBarFrequencyCurve[idx];
			return CacheIndicator<ATSBarFrequencyCurve>(new ATSBarFrequencyCurve(){ LicenseKey = licenseKey, LookbackBars = lookbackBars, OverlayHeight = overlayHeight }, input, ref cacheATSBarFrequencyCurve);
		}

	}
}

namespace NinjaTrader.NinjaScript.MarketAnalyzerColumns
{
	public partial class MarketAnalyzerColumn : MarketAnalyzerColumnBase
	{
		
		public Indicators.ATSBarFrequencyCurve ATSBarFrequencyCurve(string licenseKey, int lookbackBars, int overlayHeight)
		{
			return indicator.ATSBarFrequencyCurve(Input, licenseKey, lookbackBars, overlayHeight);
		}


		
		public Indicators.ATSBarFrequencyCurve ATSBarFrequencyCurve(ISeries<double> input , string licenseKey, int lookbackBars, int overlayHeight)
		{
			return indicator.ATSBarFrequencyCurve(input, licenseKey, lookbackBars, overlayHeight);
		}
	
	}
}

namespace NinjaTrader.NinjaScript.Strategies
{
	public partial class Strategy : NinjaTrader.Gui.NinjaScript.StrategyRenderBase
	{
		
		public Indicators.ATSBarFrequencyCurve ATSBarFrequencyCurve(string licenseKey, int lookbackBars, int overlayHeight)
		{
			return indicator.ATSBarFrequencyCurve(Input, licenseKey, lookbackBars, overlayHeight);
		}


		
		public Indicators.ATSBarFrequencyCurve ATSBarFrequencyCurve(ISeries<double> input , string licenseKey, int lookbackBars, int overlayHeight)
		{
			return indicator.ATSBarFrequencyCurve(input, licenseKey, lookbackBars, overlayHeight);
		}

	}
}

#endregion
