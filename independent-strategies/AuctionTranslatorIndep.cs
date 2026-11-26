using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using System.Windows.Media;
using NinjaTrader.Cbi;
using NinjaTrader.Gui.Chart;
using NinjaTrader.NinjaScript.BarsTypes;
using NinjaTrader.NinjaScript.DrawingTools;

namespace NinjaTrader.NinjaScript.Indicators
{
    public class AuctionTranslatorIndep : AuctionTranslatorIndepBase
    {
        protected override bool IsV2 { get { return false; } }
    }

    public abstract class AuctionTranslatorIndepBase : Indicator
    {
        private const int FirstObservation = 2;
        private const string Header =
            "time,barIdx,score,outcomeDir,outcomeTicks,rangeTicks,barDelta,cumDelta," +
            "buyVol,sellVol,deltaPct,closeLoc,poc,stackBuy,stackSell,absorb,diverge," +
            "vwapDist,valuePos,deltaSh,deltaSl,barString,archetype,setup,high,low,close";
        private static readonly CultureInfo Invariant = CultureInfo.InvariantCulture;

        private double argument;
        private int lastCallback = -1;
        private int? lastTop;
        private int? lastBottom;
        private StreamWriter log;
        private DateTime lastFlush;
        private bool logFaulted;

        protected abstract bool IsV2 { get; }

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = IsV2 ? "AuctionTranslatorV2Indep" : "AuctionTranslatorIndep";
                Description = "Independent Auction Translator log for Order Flow Volumetric bars.";
                Calculate = Calculate.OnEachTick;
                IsOverlay = true;
                DisplayInDataBox = false;
                BarsRequiredToPlot = 0;
                IsSuspendedWhileInactive = false;

                Window = 10;
                SignalThresholdPct = 80;
                ImbalanceRatio = 3;
                StackMin = 3;
                VerboseMode = true;
                ShowBarTags = true;
                EnableAlerts = true;
                LogToCsv = false;
                LogFilePath = string.Empty;
                LogIntervalSeconds = 5;
                ShowChangepoints = true;
                SwingBars = 5;
                LeadBars = 3;
                ShowWinners = true;
                ShowSetups = true;
                SetupLookback = 5;
                ProfileBars = 20;
                StepDelta = 300;
                StepTicks = 6;
                ArgDecay = 0.6;
                ArgScale = 1.5;
            }
            else if (State == State.DataLoaded)
            {
                argument = 0;
                lastCallback = -1;
                lastTop = lastBottom = null;
                lastFlush = DateTime.MinValue;
                logFaulted = false;
            }
            else if (State == State.Terminated)
                CloseLog();
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || CurrentBar <= FirstObservation || CurrentBar == lastCallback)
                return;
            lastCallback = CurrentBar;

            var volumetric = Bars.BarsSeries.BarsType as VolumetricBarsType;
            if (volumetric == null)
            {
                if (ChartControl != null)
                    Draw.TextFixed(this, "AT-status", "Auction Translator requires Order Flow Volumetric bars.",
                        TextPosition.TopLeft);
                return;
            }

            // The callback belongs to the following bar. The footprint and
            // timestamp belong to the completed bar at barsAgo = 1.
            var volume = volumetric.Volumes[CurrentBar - 1];
            long delta = volume.BarDelta;
            long buy = volume.TotalBuyingVolume;
            long sell = volume.TotalSellingVolume;
            double close = Close[1];
            double high = High[1];
            double low = Low[1];
            double range = high - low;
            double total = Volume[1];
            double deltaShare = total == 0 ? 0 : delta / total;
            double closeLocation = range == 0 ? 0.5 : (close - low) / range;
            double outcome = (close - Close[2]) / TickSize;
            int deltaSign = Math.Sign(delta);
            int divergence = Math.Sign(outcome) == -deltaSign ? deltaSign : 0;
            int absorption = Absorption(deltaShare, closeLocation);
            double poc;
            volume.GetMaximumVolume(null, out poc);

            int stackBuy = 0;
            int stackSell = 0;
            if (BarsPeriod.Value == 1)
            {
                CountStacks(low, high, volume.GetBidVolumeForPrice, volume.GetAskVolumeForPrice,
                    out stackBuy, out stackSell);
            }

            double score = ArgScale > 0 ? 100 * Math.Tanh(argument / ArgScale) : 0;
            string letter = Letter((close - Open[1]) / TickSize, delta);
            int vote = letter == "B" || letter == "b" ? 1 : letter == "S" || letter == "s" ? -1 : 0;
            string archetype = vote > 0 ? "DRIVE UP" : vote < 0 ? "DRIVE DOWN" :
                letter == "^" ? "BALANCE" : "—";
            argument = ArgDecay * argument + vote;
            string setup = ReadSetup(high, low, delta, absorption);

            if (CurrentBar - FirstObservation - 1 < Window)
                return;

            int valuePosition;
            double vwapDistance = ReadProfile(volumetric, close, out valuePosition);
            if (LogToCsv)
            {
                WriteRow(string.Format(Invariant,
                    "{0:yyyy-MM-dd HH:mm:ss},{1},{2:F2},{3},{4:F2},{5:F2},{6},{7},{8},{9},{10:F4},{11:F3}," +
                    "{12:F2},{13},{14},{15},{16},{17:F3},{18},{19},{20},{21},{22},{23},{24:F2},{25:F2},{26:F2}",
                    Time[1], CurrentBar, score, Math.Sign(outcome), outcome, range / TickSize, delta,
                    volume.CumulativeDelta, buy, sell, deltaShare, closeLocation, poc, stackBuy, stackSell,
                    absorption, divergence, vwapDistance, valuePosition, volume.DeltaSh, volume.DeltaSl, letter,
                    archetype, setup, high, low, close));
            }

            if (ChartControl != null)
            {
                if (VerboseMode)
                    Draw.TextFixed(this, "AT-status", string.Format(Invariant,
                        "{0}\nDelta {1} · POC {2:F2} · Score {3:F2}", archetype, delta, poc, score),
                        TextPosition.TopLeft);
                if (ShowBarTags && letter.Length != 0)
                    Draw.Text(this, "AT-bar-" + CurrentBar, letter, 1, high + TickSize,
                        vote > 0 ? Brushes.ForestGreen : vote < 0 ? Brushes.Firebrick : Brushes.Gray);
                if (ShowSetups && setup.Length != 0)
                    Draw.Text(this, "AT-setup-" + CurrentBar, setup, 1, low - TickSize, Brushes.DarkOrange);
            }

            if (EnableAlerts && State == State.Realtime && ShowSetups && setup.Length != 0)
                Alert("AT-" + CurrentBar, Priority.Medium, setup,
                    NinjaTrader.Core.Globals.InstallDir + @"\sounds\Alert1.wav", 0, Brushes.White, Brushes.Black);
        }

        private int Absorption(double deltaShare, double closeLocation)
        {
            double pressure = IsV2 ? 0.10 : 0.30;
            if (deltaShare >= pressure && closeLocation <= 0.40)
                return -1;
            if (deltaShare <= -pressure && closeLocation >= 0.60)
                return 1;
            return 0;
        }

        private string Letter(double body, long delta)
        {
            double move = Math.Abs(body);
            double flow = Math.Abs((double)delta);
            if (move < StepTicks && flow < StepDelta)
                return "";
            if (flow >= 0.6 * StepDelta && Math.Sign(body) == -Math.Sign(delta) && body != 0)
                return "^";

            int side = flow >= StepDelta / 2 ? Math.Sign(delta) : Math.Sign(body);
            bool strong = move >= 2 * StepTicks || flow >= 2 * StepDelta;
            if (side > 0)
                return strong ? "B" : "b";
            if (side < 0)
                return strong ? "S" : "s";
            return "";
        }

        private void CountStacks(double low, double high, Func<double, long> bidAt,
            Func<double, long> askAt, out int buy, out int sell)
        {
            buy = sell = 0;
            int buyRun = 0;
            int sellRun = 0;
            long lowerBid = bidAt(low);
            int levels = (int)Math.Round((high - low) / TickSize);
            for (int i = 1; i <= levels; i++)
            {
                double price = Instrument.MasterInstrument.RoundToTickSize(low + i * TickSize);
                long upperAsk = askAt(price);
                bool twoSided = lowerBid > 0 && upperAsk > 0;
                buyRun = twoSided && upperAsk >= (long)ImbalanceRatio * lowerBid ? buyRun + 1 : 0;
                sellRun = twoSided && lowerBid >= (long)ImbalanceRatio * upperAsk ? sellRun + 1 : 0;
                if (buyRun >= StackMin)
                    buy++;
                if (sellRun >= StackMin)
                    sell++;
                lowerBid = bidAt(price);
            }
        }

        private double ReadProfile(VolumetricBarsType volumetric, double close, out int valuePosition)
        {
            valuePosition = 0;
            if (ProfileBars <= 0 || CurrentBar - FirstObservation < ProfileBars)
                return 0;

            double sum = 0;
            double sumWeighted = 0;
            double total = 0;
            for (int barsAgo = ProfileBars + 1; barsAgo >= 2; barsAgo--)
            {
                double typical = (High[barsAgo] + Low[barsAgo] + Close[barsAgo]) / 3;
                double volume = Volume[barsAgo];
                sum += typical;
                sumWeighted += typical * volume;
                total += volume;
            }

            double average = sum / ProfileBars;
            double squares = 0;
            for (int barsAgo = ProfileBars + 1; barsAgo >= 2; barsAgo--)
            {
                double d = (High[barsAgo] + Low[barsAgo] + Close[barsAgo]) / 3 - average;
                squares += d * d;
            }
            if (BarsPeriod.Value == 1)
                valuePosition = ReadValueArea(volumetric, close);
            double deviation = Math.Sqrt(squares / ProfileBars);
            return total > 0 && deviation > 0 ? (close - sumWeighted / total) / deviation : 0;
        }

        private int ReadValueArea(VolumetricBarsType volumetric, double close)
        {
            var volumeByTick = new Dictionary<long, long>();
            var firstSeen = new List<long>();
            long profileVolume = 0;
            // Visit the newest profile bar first and each ladder low to high.
            // Stable ranking uses that first-seen order for equal volumes.
            for (int barsAgo = 2; barsAgo <= ProfileBars + 1; barsAgo++)
            {
                var footprint = volumetric.Volumes[CurrentBar - barsAgo];
                long low = (long)Math.Round(Low[barsAgo] / TickSize);
                long high = (long)Math.Round(High[barsAgo] / TickSize);
                for (long tick = low; tick <= high; tick++)
                {
                    double price = Instrument.MasterInstrument.RoundToTickSize(tick * TickSize);
                    long volume = footprint.GetBidVolumeForPrice(price) + footprint.GetAskVolumeForPrice(price);
                    if (volume <= 0)
                        continue;
                    long previous;
                    if (!volumeByTick.TryGetValue(tick, out previous))
                        firstSeen.Add(tick);
                    volumeByTick[tick] = previous + volume;
                    profileVolume += volume;
                }
            }
            if (profileVolume == 0)
                return 0;

            long target = (long)Math.Ceiling(profileVolume * 0.70m);
            long count = 0;
            long lower = long.MaxValue;
            long upper = long.MinValue;
            foreach (long tick in firstSeen.OrderByDescending(priceTick => volumeByTick[priceTick]))
            {
                lower = Math.Min(lower, tick);
                upper = Math.Max(upper, tick);
                count += volumeByTick[tick];
                if (count >= target)
                    break;
            }
            return close > upper * TickSize ? 1 : close < lower * TickSize ? -1 : 0;
        }

        private string ReadSetup(double high, double low, long delta, int absorption)
        {
            int depth = Math.Min(SetupLookback, CurrentBar - 2);
            if (depth < 1)
                return "";

            double priorHigh = double.NegativeInfinity;
            double priorLow = double.PositiveInfinity;
            for (int barsAgo = 2; barsAgo <= depth + 1; barsAgo++)
            {
                priorHigh = Math.Max(priorHigh, High[barsAgo]);
                priorLow = Math.Min(priorLow, Low[barsAgo]);
            }
            if (high > priorHigh && (delta <= 0 || absorption < 0)
                && (!lastTop.HasValue || CurrentBar - lastTop.Value > SetupLookback))
            {
                lastTop = CurrentBar;
                return "TOP";
            }
            if (low < priorLow && (delta >= 0 || absorption > 0)
                && (!lastBottom.HasValue || CurrentBar - lastBottom.Value > SetupLookback))
            {
                lastBottom = CurrentBar;
                return "BTM";
            }
            return "";
        }

        private void WriteRow(string row)
        {
            if (logFaulted)
                return;
            try
            {
                if (log == null)
                {
                    string path = string.IsNullOrWhiteSpace(LogFilePath)
                        ? Path.Combine(NinjaTrader.Core.Globals.UserDataDir, Name + ".csv")
                        : LogFilePath;
                    log = new StreamWriter(path, false, new UTF8Encoding(false));
                    log.NewLine = "\r\n";
                    log.WriteLine(Header);
                }
                log.WriteLine(row);
                DateTime now = DateTime.UtcNow;
                if ((now - lastFlush).TotalSeconds >= LogIntervalSeconds)
                {
                    log.Flush();
                    lastFlush = now;
                }
            }
            catch (IOException ex)
            {
                LogError(ex);
            }
            catch (UnauthorizedAccessException ex)
            {
                LogError(ex);
            }
        }

        private void LogError(Exception error)
        {
            logFaulted = true;
            Print(Name + " CSV log: " + error.Message);
            CloseLog();
        }

        private void CloseLog()
        {
            if (log == null)
                return;
            try
            {
                log.Dispose();
            }
            catch (IOException ex)
            {
                Print(Name + " CSV log: " + ex.Message);
            }
            finally
            {
                log = null;
            }
        }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Window", GroupName = "Parameters", Order = 0)]
        public int Window { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "SignalThresholdPct", GroupName = "Parameters", Order = 1)]
        public double SignalThresholdPct { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "ImbalanceRatio", GroupName = "Parameters", Order = 2)]
        public int ImbalanceRatio { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "StackMin", GroupName = "Parameters", Order = 3)]
        public int StackMin { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "VerboseMode", GroupName = "Parameters", Order = 4)]
        public bool VerboseMode { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ShowBarTags", GroupName = "Parameters", Order = 5)]
        public bool ShowBarTags { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableAlerts", GroupName = "Parameters", Order = 6)]
        public bool EnableAlerts { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "LogToCsv", GroupName = "Parameters", Order = 7)]
        public bool LogToCsv { get; set; }

        [Display(Name = "LogFilePath", GroupName = "Parameters", Order = 8)]
        public string LogFilePath { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "LogIntervalSeconds", GroupName = "Parameters", Order = 9)]
        public int LogIntervalSeconds { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ShowChangepoints", GroupName = "Parameters", Order = 10)]
        public bool ShowChangepoints { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "SwingBars", GroupName = "Parameters", Order = 11)]
        public int SwingBars { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ShowWinners", GroupName = "Parameters", Order = 12)]
        public bool ShowWinners { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ShowSetups", GroupName = "Parameters", Order = 13)]
        public bool ShowSetups { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "SetupLookback", GroupName = "Parameters", Order = 14)]
        public int SetupLookback { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "LeadBars", GroupName = "Parameters", Order = 15)]
        public int LeadBars { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "ProfileBars", GroupName = "Parameters", Order = 16)]
        public int ProfileBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, double.MaxValue)]
        [Display(Name = "StepDelta", GroupName = "Parameters", Order = 17)]
        public double StepDelta { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "StepTicks", GroupName = "Parameters", Order = 18)]
        public int StepTicks { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ArgDecay", GroupName = "Parameters", Order = 19)]
        public double ArgDecay { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ArgScale", GroupName = "Parameters", Order = 20)]
        public double ArgScale { get; set; }
    }
}

#region NinjaScript generated code. Neither change nor remove.

namespace NinjaTrader.NinjaScript.Indicators
{
	public partial class Indicator : NinjaTrader.Gui.NinjaScript.IndicatorRenderBase
	{
		private AuctionTranslatorIndep[] cacheAuctionTranslatorIndep;
		public AuctionTranslatorIndep AuctionTranslatorIndep(int window, double signalThresholdPct, int imbalanceRatio, int stackMin, bool verboseMode, bool showBarTags, bool enableAlerts, bool logToCsv, int logIntervalSeconds, bool showChangepoints, int swingBars, bool showWinners, bool showSetups, int setupLookback, int leadBars, int profileBars, double stepDelta, int stepTicks, double argDecay, double argScale)
		{
			return AuctionTranslatorIndep(Input, window, signalThresholdPct, imbalanceRatio, stackMin, verboseMode, showBarTags, enableAlerts, logToCsv, logIntervalSeconds, showChangepoints, swingBars, showWinners, showSetups, setupLookback, leadBars, profileBars, stepDelta, stepTicks, argDecay, argScale);
		}

		public AuctionTranslatorIndep AuctionTranslatorIndep(ISeries<double> input, int window, double signalThresholdPct, int imbalanceRatio, int stackMin, bool verboseMode, bool showBarTags, bool enableAlerts, bool logToCsv, int logIntervalSeconds, bool showChangepoints, int swingBars, bool showWinners, bool showSetups, int setupLookback, int leadBars, int profileBars, double stepDelta, int stepTicks, double argDecay, double argScale)
		{
			if (cacheAuctionTranslatorIndep != null)
				for (int idx = 0; idx < cacheAuctionTranslatorIndep.Length; idx++)
					if (cacheAuctionTranslatorIndep[idx] != null && cacheAuctionTranslatorIndep[idx].Window == window && cacheAuctionTranslatorIndep[idx].SignalThresholdPct == signalThresholdPct && cacheAuctionTranslatorIndep[idx].ImbalanceRatio == imbalanceRatio && cacheAuctionTranslatorIndep[idx].StackMin == stackMin && cacheAuctionTranslatorIndep[idx].VerboseMode == verboseMode && cacheAuctionTranslatorIndep[idx].ShowBarTags == showBarTags && cacheAuctionTranslatorIndep[idx].EnableAlerts == enableAlerts && cacheAuctionTranslatorIndep[idx].LogToCsv == logToCsv && cacheAuctionTranslatorIndep[idx].LogIntervalSeconds == logIntervalSeconds && cacheAuctionTranslatorIndep[idx].ShowChangepoints == showChangepoints && cacheAuctionTranslatorIndep[idx].SwingBars == swingBars && cacheAuctionTranslatorIndep[idx].ShowWinners == showWinners && cacheAuctionTranslatorIndep[idx].ShowSetups == showSetups && cacheAuctionTranslatorIndep[idx].SetupLookback == setupLookback && cacheAuctionTranslatorIndep[idx].LeadBars == leadBars && cacheAuctionTranslatorIndep[idx].ProfileBars == profileBars && cacheAuctionTranslatorIndep[idx].StepDelta == stepDelta && cacheAuctionTranslatorIndep[idx].StepTicks == stepTicks && cacheAuctionTranslatorIndep[idx].ArgDecay == argDecay && cacheAuctionTranslatorIndep[idx].ArgScale == argScale && cacheAuctionTranslatorIndep[idx].EqualsInput(input))
						return cacheAuctionTranslatorIndep[idx];
			return CacheIndicator<AuctionTranslatorIndep>(new AuctionTranslatorIndep(){ Window = window, SignalThresholdPct = signalThresholdPct, ImbalanceRatio = imbalanceRatio, StackMin = stackMin, VerboseMode = verboseMode, ShowBarTags = showBarTags, EnableAlerts = enableAlerts, LogToCsv = logToCsv, LogIntervalSeconds = logIntervalSeconds, ShowChangepoints = showChangepoints, SwingBars = swingBars, ShowWinners = showWinners, ShowSetups = showSetups, SetupLookback = setupLookback, LeadBars = leadBars, ProfileBars = profileBars, StepDelta = stepDelta, StepTicks = stepTicks, ArgDecay = argDecay, ArgScale = argScale }, input, ref cacheAuctionTranslatorIndep);
		}

		private AuctionTranslatorV2Indep[] cacheAuctionTranslatorV2Indep;
		public AuctionTranslatorV2Indep AuctionTranslatorV2Indep(int window, double signalThresholdPct, int imbalanceRatio, int stackMin, bool verboseMode, bool showBarTags, bool enableAlerts, bool logToCsv, int logIntervalSeconds, bool showChangepoints, int swingBars, bool showWinners, bool showSetups, int setupLookback, int leadBars, int profileBars, double stepDelta, int stepTicks, double argDecay, double argScale)
		{
			return AuctionTranslatorV2Indep(Input, window, signalThresholdPct, imbalanceRatio, stackMin, verboseMode, showBarTags, enableAlerts, logToCsv, logIntervalSeconds, showChangepoints, swingBars, showWinners, showSetups, setupLookback, leadBars, profileBars, stepDelta, stepTicks, argDecay, argScale);
		}

		public AuctionTranslatorV2Indep AuctionTranslatorV2Indep(ISeries<double> input, int window, double signalThresholdPct, int imbalanceRatio, int stackMin, bool verboseMode, bool showBarTags, bool enableAlerts, bool logToCsv, int logIntervalSeconds, bool showChangepoints, int swingBars, bool showWinners, bool showSetups, int setupLookback, int leadBars, int profileBars, double stepDelta, int stepTicks, double argDecay, double argScale)
		{
			if (cacheAuctionTranslatorV2Indep != null)
				for (int idx = 0; idx < cacheAuctionTranslatorV2Indep.Length; idx++)
					if (cacheAuctionTranslatorV2Indep[idx] != null && cacheAuctionTranslatorV2Indep[idx].Window == window && cacheAuctionTranslatorV2Indep[idx].SignalThresholdPct == signalThresholdPct && cacheAuctionTranslatorV2Indep[idx].ImbalanceRatio == imbalanceRatio && cacheAuctionTranslatorV2Indep[idx].StackMin == stackMin && cacheAuctionTranslatorV2Indep[idx].VerboseMode == verboseMode && cacheAuctionTranslatorV2Indep[idx].ShowBarTags == showBarTags && cacheAuctionTranslatorV2Indep[idx].EnableAlerts == enableAlerts && cacheAuctionTranslatorV2Indep[idx].LogToCsv == logToCsv && cacheAuctionTranslatorV2Indep[idx].LogIntervalSeconds == logIntervalSeconds && cacheAuctionTranslatorV2Indep[idx].ShowChangepoints == showChangepoints && cacheAuctionTranslatorV2Indep[idx].SwingBars == swingBars && cacheAuctionTranslatorV2Indep[idx].ShowWinners == showWinners && cacheAuctionTranslatorV2Indep[idx].ShowSetups == showSetups && cacheAuctionTranslatorV2Indep[idx].SetupLookback == setupLookback && cacheAuctionTranslatorV2Indep[idx].LeadBars == leadBars && cacheAuctionTranslatorV2Indep[idx].ProfileBars == profileBars && cacheAuctionTranslatorV2Indep[idx].StepDelta == stepDelta && cacheAuctionTranslatorV2Indep[idx].StepTicks == stepTicks && cacheAuctionTranslatorV2Indep[idx].ArgDecay == argDecay && cacheAuctionTranslatorV2Indep[idx].ArgScale == argScale && cacheAuctionTranslatorV2Indep[idx].EqualsInput(input))
						return cacheAuctionTranslatorV2Indep[idx];
			return CacheIndicator<AuctionTranslatorV2Indep>(new AuctionTranslatorV2Indep(){ Window = window, SignalThresholdPct = signalThresholdPct, ImbalanceRatio = imbalanceRatio, StackMin = stackMin, VerboseMode = verboseMode, ShowBarTags = showBarTags, EnableAlerts = enableAlerts, LogToCsv = logToCsv, LogIntervalSeconds = logIntervalSeconds, ShowChangepoints = showChangepoints, SwingBars = swingBars, ShowWinners = showWinners, ShowSetups = showSetups, SetupLookback = setupLookback, LeadBars = leadBars, ProfileBars = profileBars, StepDelta = stepDelta, StepTicks = stepTicks, ArgDecay = argDecay, ArgScale = argScale }, input, ref cacheAuctionTranslatorV2Indep);
		}
	}
}

namespace NinjaTrader.NinjaScript.MarketAnalyzerColumns
{
	public partial class MarketAnalyzerColumn : MarketAnalyzerColumnBase
	{
		public Indicators.AuctionTranslatorIndep AuctionTranslatorIndep(int window, double signalThresholdPct, int imbalanceRatio, int stackMin, bool verboseMode, bool showBarTags, bool enableAlerts, bool logToCsv, int logIntervalSeconds, bool showChangepoints, int swingBars, bool showWinners, bool showSetups, int setupLookback, int leadBars, int profileBars, double stepDelta, int stepTicks, double argDecay, double argScale)
		{
			return indicator.AuctionTranslatorIndep(Input, window, signalThresholdPct, imbalanceRatio, stackMin, verboseMode, showBarTags, enableAlerts, logToCsv, logIntervalSeconds, showChangepoints, swingBars, showWinners, showSetups, setupLookback, leadBars, profileBars, stepDelta, stepTicks, argDecay, argScale);
		}

		public Indicators.AuctionTranslatorIndep AuctionTranslatorIndep(ISeries<double> input , int window, double signalThresholdPct, int imbalanceRatio, int stackMin, bool verboseMode, bool showBarTags, bool enableAlerts, bool logToCsv, int logIntervalSeconds, bool showChangepoints, int swingBars, bool showWinners, bool showSetups, int setupLookback, int leadBars, int profileBars, double stepDelta, int stepTicks, double argDecay, double argScale)
		{
			return indicator.AuctionTranslatorIndep(input, window, signalThresholdPct, imbalanceRatio, stackMin, verboseMode, showBarTags, enableAlerts, logToCsv, logIntervalSeconds, showChangepoints, swingBars, showWinners, showSetups, setupLookback, leadBars, profileBars, stepDelta, stepTicks, argDecay, argScale);
		}

		public Indicators.AuctionTranslatorV2Indep AuctionTranslatorV2Indep(int window, double signalThresholdPct, int imbalanceRatio, int stackMin, bool verboseMode, bool showBarTags, bool enableAlerts, bool logToCsv, int logIntervalSeconds, bool showChangepoints, int swingBars, bool showWinners, bool showSetups, int setupLookback, int leadBars, int profileBars, double stepDelta, int stepTicks, double argDecay, double argScale)
		{
			return indicator.AuctionTranslatorV2Indep(Input, window, signalThresholdPct, imbalanceRatio, stackMin, verboseMode, showBarTags, enableAlerts, logToCsv, logIntervalSeconds, showChangepoints, swingBars, showWinners, showSetups, setupLookback, leadBars, profileBars, stepDelta, stepTicks, argDecay, argScale);
		}

		public Indicators.AuctionTranslatorV2Indep AuctionTranslatorV2Indep(ISeries<double> input , int window, double signalThresholdPct, int imbalanceRatio, int stackMin, bool verboseMode, bool showBarTags, bool enableAlerts, bool logToCsv, int logIntervalSeconds, bool showChangepoints, int swingBars, bool showWinners, bool showSetups, int setupLookback, int leadBars, int profileBars, double stepDelta, int stepTicks, double argDecay, double argScale)
		{
			return indicator.AuctionTranslatorV2Indep(input, window, signalThresholdPct, imbalanceRatio, stackMin, verboseMode, showBarTags, enableAlerts, logToCsv, logIntervalSeconds, showChangepoints, swingBars, showWinners, showSetups, setupLookback, leadBars, profileBars, stepDelta, stepTicks, argDecay, argScale);
		}
	}
}

namespace NinjaTrader.NinjaScript.Strategies
{
	public partial class Strategy : NinjaTrader.Gui.NinjaScript.StrategyRenderBase
	{
		public Indicators.AuctionTranslatorIndep AuctionTranslatorIndep(int window, double signalThresholdPct, int imbalanceRatio, int stackMin, bool verboseMode, bool showBarTags, bool enableAlerts, bool logToCsv, int logIntervalSeconds, bool showChangepoints, int swingBars, bool showWinners, bool showSetups, int setupLookback, int leadBars, int profileBars, double stepDelta, int stepTicks, double argDecay, double argScale)
		{
			return indicator.AuctionTranslatorIndep(Input, window, signalThresholdPct, imbalanceRatio, stackMin, verboseMode, showBarTags, enableAlerts, logToCsv, logIntervalSeconds, showChangepoints, swingBars, showWinners, showSetups, setupLookback, leadBars, profileBars, stepDelta, stepTicks, argDecay, argScale);
		}

		public Indicators.AuctionTranslatorIndep AuctionTranslatorIndep(ISeries<double> input , int window, double signalThresholdPct, int imbalanceRatio, int stackMin, bool verboseMode, bool showBarTags, bool enableAlerts, bool logToCsv, int logIntervalSeconds, bool showChangepoints, int swingBars, bool showWinners, bool showSetups, int setupLookback, int leadBars, int profileBars, double stepDelta, int stepTicks, double argDecay, double argScale)
		{
			return indicator.AuctionTranslatorIndep(input, window, signalThresholdPct, imbalanceRatio, stackMin, verboseMode, showBarTags, enableAlerts, logToCsv, logIntervalSeconds, showChangepoints, swingBars, showWinners, showSetups, setupLookback, leadBars, profileBars, stepDelta, stepTicks, argDecay, argScale);
		}

		public Indicators.AuctionTranslatorV2Indep AuctionTranslatorV2Indep(int window, double signalThresholdPct, int imbalanceRatio, int stackMin, bool verboseMode, bool showBarTags, bool enableAlerts, bool logToCsv, int logIntervalSeconds, bool showChangepoints, int swingBars, bool showWinners, bool showSetups, int setupLookback, int leadBars, int profileBars, double stepDelta, int stepTicks, double argDecay, double argScale)
		{
			return indicator.AuctionTranslatorV2Indep(Input, window, signalThresholdPct, imbalanceRatio, stackMin, verboseMode, showBarTags, enableAlerts, logToCsv, logIntervalSeconds, showChangepoints, swingBars, showWinners, showSetups, setupLookback, leadBars, profileBars, stepDelta, stepTicks, argDecay, argScale);
		}

		public Indicators.AuctionTranslatorV2Indep AuctionTranslatorV2Indep(ISeries<double> input , int window, double signalThresholdPct, int imbalanceRatio, int stackMin, bool verboseMode, bool showBarTags, bool enableAlerts, bool logToCsv, int logIntervalSeconds, bool showChangepoints, int swingBars, bool showWinners, bool showSetups, int setupLookback, int leadBars, int profileBars, double stepDelta, int stepTicks, double argDecay, double argScale)
		{
			return indicator.AuctionTranslatorV2Indep(input, window, signalThresholdPct, imbalanceRatio, stackMin, verboseMode, showBarTags, enableAlerts, logToCsv, logIntervalSeconds, showChangepoints, swingBars, showWinners, showSetups, setupLookback, leadBars, profileBars, stepDelta, stepTicks, argDecay, argScale);
		}
	}
}

#endregion
