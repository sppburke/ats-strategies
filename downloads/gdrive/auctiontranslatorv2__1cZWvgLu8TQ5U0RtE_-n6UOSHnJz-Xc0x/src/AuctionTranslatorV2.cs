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
		
		private AuctionTranslator_V2_LIC[] cacheAuctionTranslator_V2_LIC;

		
		public AuctionTranslator_V2_LIC AuctionTranslator_V2_LIC(string licenseKey, int window, double signalThresholdPct, int imbalanceRatio, int stackMin, bool verboseMode, bool showBarTags, bool enableAlerts, bool logToCsv, int logIntervalSeconds, bool showChangepoints, int swingBars, bool showWinners, bool showSetups, int setupLookback, int leadBars, int profileBars, double stepDelta, int stepTicks, double argDecay, double argScale)
		{
			return AuctionTranslator_V2_LIC(Input, licenseKey, window, signalThresholdPct, imbalanceRatio, stackMin, verboseMode, showBarTags, enableAlerts, logToCsv, logIntervalSeconds, showChangepoints, swingBars, showWinners, showSetups, setupLookback, leadBars, profileBars, stepDelta, stepTicks, argDecay, argScale);
		}


		
		public AuctionTranslator_V2_LIC AuctionTranslator_V2_LIC(ISeries<double> input, string licenseKey, int window, double signalThresholdPct, int imbalanceRatio, int stackMin, bool verboseMode, bool showBarTags, bool enableAlerts, bool logToCsv, int logIntervalSeconds, bool showChangepoints, int swingBars, bool showWinners, bool showSetups, int setupLookback, int leadBars, int profileBars, double stepDelta, int stepTicks, double argDecay, double argScale)
		{
			if (cacheAuctionTranslator_V2_LIC != null)
				for (int idx = 0; idx < cacheAuctionTranslator_V2_LIC.Length; idx++)
					if (cacheAuctionTranslator_V2_LIC[idx].LicenseKey == licenseKey && cacheAuctionTranslator_V2_LIC[idx].Window == window && cacheAuctionTranslator_V2_LIC[idx].SignalThresholdPct == signalThresholdPct && cacheAuctionTranslator_V2_LIC[idx].ImbalanceRatio == imbalanceRatio && cacheAuctionTranslator_V2_LIC[idx].StackMin == stackMin && cacheAuctionTranslator_V2_LIC[idx].VerboseMode == verboseMode && cacheAuctionTranslator_V2_LIC[idx].ShowBarTags == showBarTags && cacheAuctionTranslator_V2_LIC[idx].EnableAlerts == enableAlerts && cacheAuctionTranslator_V2_LIC[idx].LogToCsv == logToCsv && cacheAuctionTranslator_V2_LIC[idx].LogIntervalSeconds == logIntervalSeconds && cacheAuctionTranslator_V2_LIC[idx].ShowChangepoints == showChangepoints && cacheAuctionTranslator_V2_LIC[idx].SwingBars == swingBars && cacheAuctionTranslator_V2_LIC[idx].ShowWinners == showWinners && cacheAuctionTranslator_V2_LIC[idx].ShowSetups == showSetups && cacheAuctionTranslator_V2_LIC[idx].SetupLookback == setupLookback && cacheAuctionTranslator_V2_LIC[idx].LeadBars == leadBars && cacheAuctionTranslator_V2_LIC[idx].ProfileBars == profileBars && cacheAuctionTranslator_V2_LIC[idx].StepDelta == stepDelta && cacheAuctionTranslator_V2_LIC[idx].StepTicks == stepTicks && cacheAuctionTranslator_V2_LIC[idx].ArgDecay == argDecay && cacheAuctionTranslator_V2_LIC[idx].ArgScale == argScale && cacheAuctionTranslator_V2_LIC[idx].EqualsInput(input))
						return cacheAuctionTranslator_V2_LIC[idx];
			return CacheIndicator<AuctionTranslator_V2_LIC>(new AuctionTranslator_V2_LIC(){ LicenseKey = licenseKey, Window = window, SignalThresholdPct = signalThresholdPct, ImbalanceRatio = imbalanceRatio, StackMin = stackMin, VerboseMode = verboseMode, ShowBarTags = showBarTags, EnableAlerts = enableAlerts, LogToCsv = logToCsv, LogIntervalSeconds = logIntervalSeconds, ShowChangepoints = showChangepoints, SwingBars = swingBars, ShowWinners = showWinners, ShowSetups = showSetups, SetupLookback = setupLookback, LeadBars = leadBars, ProfileBars = profileBars, StepDelta = stepDelta, StepTicks = stepTicks, ArgDecay = argDecay, ArgScale = argScale }, input, ref cacheAuctionTranslator_V2_LIC);
		}

	}
}

namespace NinjaTrader.NinjaScript.MarketAnalyzerColumns
{
	public partial class MarketAnalyzerColumn : MarketAnalyzerColumnBase
	{
		
		public Indicators.AuctionTranslator_V2_LIC AuctionTranslator_V2_LIC(string licenseKey, int window, double signalThresholdPct, int imbalanceRatio, int stackMin, bool verboseMode, bool showBarTags, bool enableAlerts, bool logToCsv, int logIntervalSeconds, bool showChangepoints, int swingBars, bool showWinners, bool showSetups, int setupLookback, int leadBars, int profileBars, double stepDelta, int stepTicks, double argDecay, double argScale)
		{
			return indicator.AuctionTranslator_V2_LIC(Input, licenseKey, window, signalThresholdPct, imbalanceRatio, stackMin, verboseMode, showBarTags, enableAlerts, logToCsv, logIntervalSeconds, showChangepoints, swingBars, showWinners, showSetups, setupLookback, leadBars, profileBars, stepDelta, stepTicks, argDecay, argScale);
		}


		
		public Indicators.AuctionTranslator_V2_LIC AuctionTranslator_V2_LIC(ISeries<double> input , string licenseKey, int window, double signalThresholdPct, int imbalanceRatio, int stackMin, bool verboseMode, bool showBarTags, bool enableAlerts, bool logToCsv, int logIntervalSeconds, bool showChangepoints, int swingBars, bool showWinners, bool showSetups, int setupLookback, int leadBars, int profileBars, double stepDelta, int stepTicks, double argDecay, double argScale)
		{
			return indicator.AuctionTranslator_V2_LIC(input, licenseKey, window, signalThresholdPct, imbalanceRatio, stackMin, verboseMode, showBarTags, enableAlerts, logToCsv, logIntervalSeconds, showChangepoints, swingBars, showWinners, showSetups, setupLookback, leadBars, profileBars, stepDelta, stepTicks, argDecay, argScale);
		}
	
	}
}

namespace NinjaTrader.NinjaScript.Strategies
{
	public partial class Strategy : NinjaTrader.Gui.NinjaScript.StrategyRenderBase
	{
		
		public Indicators.AuctionTranslator_V2_LIC AuctionTranslator_V2_LIC(string licenseKey, int window, double signalThresholdPct, int imbalanceRatio, int stackMin, bool verboseMode, bool showBarTags, bool enableAlerts, bool logToCsv, int logIntervalSeconds, bool showChangepoints, int swingBars, bool showWinners, bool showSetups, int setupLookback, int leadBars, int profileBars, double stepDelta, int stepTicks, double argDecay, double argScale)
		{
			return indicator.AuctionTranslator_V2_LIC(Input, licenseKey, window, signalThresholdPct, imbalanceRatio, stackMin, verboseMode, showBarTags, enableAlerts, logToCsv, logIntervalSeconds, showChangepoints, swingBars, showWinners, showSetups, setupLookback, leadBars, profileBars, stepDelta, stepTicks, argDecay, argScale);
		}


		
		public Indicators.AuctionTranslator_V2_LIC AuctionTranslator_V2_LIC(ISeries<double> input , string licenseKey, int window, double signalThresholdPct, int imbalanceRatio, int stackMin, bool verboseMode, bool showBarTags, bool enableAlerts, bool logToCsv, int logIntervalSeconds, bool showChangepoints, int swingBars, bool showWinners, bool showSetups, int setupLookback, int leadBars, int profileBars, double stepDelta, int stepTicks, double argDecay, double argScale)
		{
			return indicator.AuctionTranslator_V2_LIC(input, licenseKey, window, signalThresholdPct, imbalanceRatio, stackMin, verboseMode, showBarTags, enableAlerts, logToCsv, logIntervalSeconds, showChangepoints, swingBars, showWinners, showSetups, setupLookback, leadBars, profileBars, stepDelta, stepTicks, argDecay, argScale);
		}

	}
}

#endregion
