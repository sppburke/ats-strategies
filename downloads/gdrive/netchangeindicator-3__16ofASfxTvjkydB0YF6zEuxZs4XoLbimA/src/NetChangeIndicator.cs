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
		
		private NetChangeOnBarClose[] cacheNetChangeOnBarClose;

		
		public NetChangeOnBarClose NetChangeOnBarClose()
		{
			return NetChangeOnBarClose(Input);
		}


		
		public NetChangeOnBarClose NetChangeOnBarClose(ISeries<double> input)
		{
			if (cacheNetChangeOnBarClose != null)
				for (int idx = 0; idx < cacheNetChangeOnBarClose.Length; idx++)
					if ( cacheNetChangeOnBarClose[idx].EqualsInput(input))
						return cacheNetChangeOnBarClose[idx];
			return CacheIndicator<NetChangeOnBarClose>(new NetChangeOnBarClose(), input, ref cacheNetChangeOnBarClose);
		}

	}
}

namespace NinjaTrader.NinjaScript.MarketAnalyzerColumns
{
	public partial class MarketAnalyzerColumn : MarketAnalyzerColumnBase
	{
		
		public Indicators.NetChangeOnBarClose NetChangeOnBarClose()
		{
			return indicator.NetChangeOnBarClose(Input);
		}


		
		public Indicators.NetChangeOnBarClose NetChangeOnBarClose(ISeries<double> input )
		{
			return indicator.NetChangeOnBarClose(input);
		}
	
	}
}

namespace NinjaTrader.NinjaScript.Strategies
{
	public partial class Strategy : NinjaTrader.Gui.NinjaScript.StrategyRenderBase
	{
		
		public Indicators.NetChangeOnBarClose NetChangeOnBarClose()
		{
			return indicator.NetChangeOnBarClose(Input);
		}


		
		public Indicators.NetChangeOnBarClose NetChangeOnBarClose(ISeries<double> input )
		{
			return indicator.NetChangeOnBarClose(input);
		}

	}
}

#endregion
