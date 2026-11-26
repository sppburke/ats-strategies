using System;
using System.ComponentModel.DataAnnotations;
using System.Globalization;
using System.IO;
using System.Text;
using NinjaTrader.Data;
using NinjaTrader.Gui.Chart;
using SharpDX.Direct2D1;
using SharpDX.DirectWrite;

namespace NinjaTrader.NinjaScript.Indicators
{
    public class ATSBarFrequencyCurveIndep : Indicator
    {
        private const int DefaultLookback = 100;
        private const int ScaleCount = 8;
        // The post illustrates three mean-reverting scales below the crossover.
        private const double WeakBand = 3.0 / DefaultLookback;
        private const string TimeFormat = "yyyy-MM-dd HH:mm:ss.fff";
        private static readonly CultureInfo Invariant = CultureInfo.InvariantCulture;
        private static readonly double[] GridLevels = { -0.25, -0.10, 0.0, 0.10, 0.25 };

        private enum Regime { Missing, MeanRev, Momentum, Weak, Crossover }

        private sealed class Snapshot
        {
            public readonly double[] Scores;
            public readonly DateTime[] TickTimes;
            public readonly Regime[] Regimes;
            public readonly int MeanRev;
            public readonly int Momentum;
            public readonly int Weak;
            public readonly int Crossover;
            public readonly string Banner;
            public readonly string Footer;

            public Snapshot(double[] scores, DateTime[] times, int[] ticks, int lookback)
            {
                Scores = scores;
                TickTimes = times;
                Regimes = new Regime[ScaleCount];
                for (int i = 0; i < ScaleCount; i++)
                {
                    double score = scores[i];
                    if (double.IsNaN(score))
                        continue;
                    if (Math.Abs(score) < WeakBand)
                    {
                        Regimes[i] = Regime.Weak;
                        Weak++;
                    }
                    else if (score > 0)
                    {
                        Regimes[i] = Regime.Momentum;
                        Momentum++;
                    }
                    else
                    {
                        Regimes[i] = Regime.MeanRev;
                        MeanRev++;
                    }
                }

                Crossover = -1;
                if (MeanRev + Momentum + Weak < ScaleCount)
                    Banner = "WAITING FOR SCORES";
                else
                {
                    // The first row of a terminal momentum run must have a
                    // mean-reverting predecessor and at least one continuation.
                    int firstMomentum = ScaleCount;
                    while (firstMomentum > 0 && Regimes[firstMomentum - 1] == Regime.Momentum)
                        firstMomentum--;
                    if (firstMomentum > 0 && firstMomentum < ScaleCount - 1
                        && Regimes[firstMomentum - 1] == Regime.MeanRev)
                    {
                        Crossover = firstMomentum;
                        Regimes[Crossover] = Regime.Crossover;
                        Banner = "CROSSOVER AT " + ScaleLabel(ticks[Crossover])
                            + " | mean rev below, momentum above";
                    }
                    else if (MeanRev * 2 > ScaleCount)
                        Banner = string.Format(Invariant, "MEAN REVERSION DOMINATES | {0} of {1} scales",
                            MeanRev, ScaleCount);
                    else if (Momentum * 2 > ScaleCount)
                        Banner = string.Format(Invariant, "MOMENTUM DOMINATES | {0} of {1} scales",
                            Momentum, ScaleCount);
                    else
                        Banner = string.Format(Invariant, "MIXED - PROCEED WITH CAUTION | MR:{0} MOM:{1} WEAK:{2}",
                            MeanRev, Momentum, Weak);
                }

                Footer = string.Format(Invariant, "chart: {0} tick | lookback: {1} | MR:{2} MOM:{3} weak:{4}",
                    ticks[0], lookback, MeanRev, Momentum, Weak);
            }
        }

        private readonly object barsGate = new object();
        private int[] tickSizes;
        private int[] closedBars;
        private StreamWriter csv;
        private bool wroteHistoryEnd;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "ATS Bar Frequency Curve Independent";
                Description = "Lag-one autocorrelation of tick-bar price changes at eight scales.";
                Calculate = Calculate.OnBarClose;
                IsOverlay = true;
                DrawOnPricePanel = true;
                IsAutoScale = false;
                DisplayInDataBox = false;
                PaintPriceMarkers = false;
                IsSuspendedWhileInactive = false;
                BarsRequiredToPlot = 0;

                LookbackBars = DefaultLookback;
                OverlayHeight = 760;
                TickSize1 = 50;
                TickSize2 = 100;
                TickSize3 = 200;
                TickSize4 = 300;
                TickSize5 = 500;
                TickSize6 = 750;
                TickSize7 = 1000;
                TickSize8 = 1500;
                CsvLogPath = string.Empty;
            }
            else if (State == State.Configure)
            {
                tickSizes = new[] { TickSize1, TickSize2, TickSize3, TickSize4,
                    TickSize5, TickSize6, TickSize7, TickSize8 };
                foreach (int tickSize in tickSizes)
                    AddDataSeries(BarsPeriodType.Tick, tickSize);
            }
            else if (State == State.DataLoaded)
            {
                closedBars = new int[ScaleCount];
                for (int i = 0; i < closedBars.Length; i++)
                    closedBars[i] = -1;
                wroteHistoryEnd = false;
            }
            else if (State == State.Historical)
            {
                OpenCsv();
            }
            else if (State == State.Transition)
            {
                WriteHistoryEnd();
            }
            else if (State == State.Terminated && csv != null)
            {
                WriteHistoryEnd();
                CloseCsv();
            }
        }

        protected override void OnBarUpdate()
        {
            int series = BarsInProgress;
            if (series > 0)
            {
                lock (barsGate)
                    closedBars[series - 1] = CurrentBars[series];
            }
            else if (csv != null)
                WriteCsv("primary", Times[0][0], Capture());
        }

        private Snapshot Capture()
        {
            int[] endpoints;
            lock (barsGate)
                endpoints = (int[]) closedBars.Clone();

            var scores = new double[ScaleCount];
            var times = new DateTime[ScaleCount];
            for (int i = 0; i < ScaleCount; i++)
            {
                Bars bars = BarsArray[i + 1];
                int last = endpoints[i];
                scores[i] = Estimate(bars, last, LookbackBars);
                if (last >= 0)
                    times[i] = bars.GetTime(last);
            }
            return new Snapshot(scores, times, tickSizes, LookbackBars);
        }

        private static double Estimate(Bars bars, int last, int pairs)
        {
            if (last <= pairs)
                return double.NaN;

            // L adjacent pairs use L+1 close changes and L+2 closes.
            int first = last - pairs - 1;
            double sumOlder = 0, sumNewer = 0;
            double firstClose = bars.GetClose(first);
            double middleClose = bars.GetClose(first + 1);
            for (int i = first + 2; i <= last; i++)
            {
                double close = bars.GetClose(i);
                sumOlder += middleClose - firstClose;
                sumNewer += close - middleClose;
                firstClose = middleClose;
                middleClose = close;
            }

            double meanOlder = sumOlder / pairs, meanNewer = sumNewer / pairs;
            double cross = 0, squaresOlder = 0, squaresNewer = 0;
            firstClose = bars.GetClose(first);
            middleClose = bars.GetClose(first + 1);
            for (int i = first + 2; i <= last; i++)
            {
                double close = bars.GetClose(i);
                double older = middleClose - firstClose - meanOlder;
                double newer = close - middleClose - meanNewer;
                cross += older * newer;
                squaresOlder += older * older;
                squaresNewer += newer * newer;
                firstClose = middleClose;
                middleClose = close;
            }
            double norm = Math.Sqrt(squaresOlder * squaresNewer);
            return norm == 0 ? double.NaN : cross / norm;
        }

        private static string FormatScore(double score)
        {
            if (double.IsNaN(score))
                return "—";
            double rounded = Math.Round(score, 3, MidpointRounding.AwayFromZero);
            return rounded.ToString("+0.000;-0.000;0.000", Invariant);
        }

        private static string ScaleLabel(int ticks)
        {
            return ticks < 1000 ? ticks.ToString(Invariant) + " tick"
                : (ticks / 1000.0).ToString("0.###", Invariant) + "k tick";
        }

        private static string RegimeText(Regime regime)
        {
            switch (regime)
            {
                case Regime.MeanRev: return "Mean Rev";
                case Regime.Momentum: return "Momentum";
                case Regime.Weak: return "Weak / Flat";
                case Regime.Crossover: return "CROSSOVER";
                default: return "—";
            }
        }

        private void OpenCsv()
        {
            if (string.IsNullOrWhiteSpace(CsvLogPath))
                return;

            try
            {
                csv = new StreamWriter(new FileStream(CsvLogPath, FileMode.CreateNew, FileAccess.Write,
                    FileShare.Read), Encoding.UTF8);
                var columns = new StringBuilder("event,primary_time,lookback,banner,footer");
                for (int i = 1; i <= ScaleCount; i++)
                    columns.AppendFormat(Invariant, ",ticks_{0},tick_time_{0},score_{0},display_{0},regime_{0}", i);
                csv.WriteLine(columns.ToString());
            }
            catch (Exception ex) when (ex is IOException || ex is UnauthorizedAccessException
                || ex is ArgumentException || ex is NotSupportedException || ex is System.Security.SecurityException)
            {
                Print(Name + " CSV open failed: " + ex.Message);
                CloseCsv();
            }
        }

        private void WriteHistoryEnd()
        {
            if (csv == null || wroteHistoryEnd || BarsArray == null || BarsArray[0].Count == 0)
                return;

            // A historical chart can have a terminal primary bar that did
            // not deliver OnBarClose. Keep its visible timestamp as the anchor.
            Bars primary = BarsArray[0];
            WriteCsv("historical_end", primary.GetTime(primary.Count - 1), Capture());
            wroteHistoryEnd = true;
        }

        private void WriteCsv(string eventName, DateTime primaryTime, Snapshot snapshot)
        {
            var row = new StringBuilder(eventName);
            row.Append(',').Append(primaryTime.ToString(TimeFormat, Invariant))
                .Append(',').Append(LookbackBars.ToString(Invariant));
            AppendCsvText(row, snapshot.Banner);
            AppendCsvText(row, snapshot.Footer);
            for (int i = 0; i < ScaleCount; i++)
            {
                row.Append(',').Append(tickSizes[i].ToString(Invariant)).Append(',');
                if (snapshot.TickTimes[i] != default(DateTime))
                    row.Append(snapshot.TickTimes[i].ToString(TimeFormat, Invariant));
                row.Append(',');
                if (!double.IsNaN(snapshot.Scores[i]))
                    row.Append(snapshot.Scores[i].ToString("G17", Invariant));
                AppendCsvText(row, FormatScore(snapshot.Scores[i]));
                AppendCsvText(row, RegimeText(snapshot.Regimes[i]));
            }
            try
            {
                csv.WriteLine(row.ToString());
                if (eventName == "historical_end")
                    csv.Flush();
            }
            catch (IOException ex)
            {
                Print(Name + " CSV write failed: " + ex.Message);
                CloseCsv();
            }
        }

        private static void AppendCsvText(StringBuilder row, string text)
        {
            row.Append(',').Append('"').Append(text.Replace("\"", "\"\"")).Append('"');
        }

        private void CloseCsv()
        {
            StreamWriter writer = csv;
            csv = null;
            if (writer == null)
                return;

            try
            {
                writer.Dispose();
            }
            catch (IOException ex)
            {
                Print(Name + " CSV close failed: " + ex.Message);
            }
        }

        protected override void OnRender(ChartControl chartControl, ChartScale chartScale)
        {
            if (closedBars == null || BarsArray == null || RenderTarget == null || ChartPanel == null)
                return;
            Snapshot snapshot = Capture();

            float x = ChartPanel.X;
            float y = ChartPanel.Y;
            float width = ChartPanel.W;
            float height = OverlayHeight == 0 ? ChartPanel.H : Math.Min(OverlayHeight, ChartPanel.H);
            if (width <= 0 || height <= 0)
                return;

            float unit = Math.Min(width / 100f, height / 42f);
            float header = height * 0.085f;
            float gutter = unit;
            float contentTop = y + header + gutter;
            float contentHeight = height - header - 2 * gutter;
            float tableWidth = width * 0.40f;
            float curveX = x + tableWidth + 2 * gutter;
            float curveWidth = x + width - gutter - curveX;

            using (var backdrop = Brush(0x131B26))
            using (var panel = Brush(0x1B2634))
            using (var text = Brush(0xF3EDDF))
            using (var muted = Brush(0xB9C7D0))
            using (var gold = Brush(0xE9B762))
            using (var grid = Brush(0x3B4857))
            using (var green = Brush(0x54CEA0))
            using (var red = Brush(0xF0877C))
            using (var greenFill = Brush(0x203B36))
            using (var redFill = Brush(0x412F38))
            using (var crossFill = Brush(0x574528))
            using (var title = Font(unit * 1.55f, FontWeight.SemiBold))
            using (var body = Font(unit * 1.35f, FontWeight.Normal))
            using (var small = Font(unit * 1.05f, FontWeight.Normal))
            {
                SolidColorBrush bannerFill = panel;
                if (snapshot.Crossover >= 0)
                    bannerFill = crossFill;
                else if (snapshot.Momentum * 2 > ScaleCount)
                    bannerFill = greenFill;
                else if (snapshot.MeanRev * 2 > ScaleCount)
                    bannerFill = redFill;

                Fill(backdrop, x, y, width, height);
                Fill(bannerFill, x, y, width, header);
                Write("ATS BAR FREQUENCY CURVE  |  " + snapshot.Banner, title, text,
                    x + gutter, y, width - 2 * gutter, header, TextAlignment.Center);
                Fill(panel, x + gutter, contentTop, tableWidth, contentHeight);
                Fill(panel, curveX, contentTop, curveWidth, contentHeight);

                DrawTable(snapshot, x + gutter, contentTop, tableWidth, contentHeight,
                    title, body, small, text, muted, green, red, gold, grid,
                    greenFill, redFill, crossFill);
                DrawCurve(snapshot, curveX, contentTop, curveWidth, contentHeight,
                    title, small, text, muted, green, red, gold, grid, greenFill, redFill);
            }
        }

        private void DrawTable(Snapshot snapshot, float x, float y, float width, float height,
            TextFormat title, TextFormat body, TextFormat small, SolidColorBrush text,
            SolidColorBrush muted, SolidColorBrush green, SolidColorBrush red,
            SolidColorBrush gold, SolidColorBrush grid, SolidColorBrush greenFill,
            SolidColorBrush redFill, SolidColorBrush crossFill)
        {
            float left = x + width * 0.05f;
            float scoreX = x + width * 0.33f;
            float labelX = x + width * 0.62f;
            float rowHeight = height * 0.087f;

            Write("REGIME TABLE", title, text, left, y, width * 0.9f, height * 0.12f);
            float rowY = y + height * 0.12f;
            Write("TICK BAR", small, muted, left, rowY, width * 0.28f, rowHeight);
            Write("SCORE", small, muted, scoreX, rowY, width * 0.27f, rowHeight);
            Write("STRUCTURE", small, muted, labelX, rowY, width * 0.34f, rowHeight);

            for (int i = 0; i < snapshot.Scores.Length; i++)
            {
                rowY += rowHeight;
                Regime regime = snapshot.Regimes[i];
                var accent = muted;
                if (regime == Regime.Momentum)
                {
                    Fill(greenFill, x, rowY, width, rowHeight);
                    accent = green;
                }
                else if (regime == Regime.MeanRev)
                {
                    Fill(redFill, x, rowY, width, rowHeight);
                    accent = red;
                }
                else if (regime == Regime.Crossover)
                {
                    Fill(crossFill, x, rowY, width, rowHeight);
                    accent = gold;
                }
                Line(grid, x, rowY, x + width, rowY, 1);
                string scale = ScaleLabel(tickSizes[i]);
                if (regime == Regime.Crossover)
                    scale = ">> " + scale;
                Write(scale, body, accent, left, rowY, width * 0.28f, rowHeight);
                Write(FormatScore(snapshot.Scores[i]), body, text, scoreX, rowY, width * 0.27f, rowHeight);
                Write(RegimeText(regime), body, accent, labelX, rowY, width * 0.34f, rowHeight);
            }

            Write(snapshot.Footer, small, muted, left, y + height * 0.91f,
                width * 0.93f, height * 0.09f);
        }

        private void DrawCurve(Snapshot snapshot, float x, float y, float width, float height,
            TextFormat title, TextFormat small, SolidColorBrush text, SolidColorBrush muted,
            SolidColorBrush green, SolidColorBrush red, SolidColorBrush gold, SolidColorBrush grid,
            SolidColorBrush greenFill, SolidColorBrush redFill)
        {
            Write("BAR FREQUENCY CURVE", title, text, x + width * 0.05f, y, width * 0.9f, height * 0.12f);
            float left = x + width * 0.13f;
            float right = x + width * 0.82f;
            float top = y + height * 0.18f;
            float bottom = y + height * 0.84f;
            float zero = (top + bottom) / 2;
            double bound = GridLevels[GridLevels.Length - 1];
            foreach (double score in snapshot.Scores)
                if (!double.IsNaN(score))
                    bound = Math.Max(bound, Math.Abs(score));
            bound += GridLevels[GridLevels.Length - 2];
            double pixelsPerScore = (bottom - zero) / bound;
            float step = (right - left) / (snapshot.Scores.Length - 1);
            float labelHeight = height * 0.06f;
            float dotRadius = labelHeight * 0.15f;

            Fill(greenFill, left, top, right - left, zero - top);
            Fill(redFill, left, zero, right - left, bottom - zero);
            foreach (double level in GridLevels)
            {
                float gridY = zero - (float)(level * pixelsPerScore);
                Line(level == 0 ? gold : grid, left, gridY, right, gridY, level == 0 ? 2 : 1);
                Write(level.ToString("+0.00;-0.00;0", Invariant), small, level == 0 ? gold : muted,
                    x, gridY - labelHeight / 2, width * 0.11f, labelHeight, TextAlignment.Trailing);
            }
            Write("MOMENTUM", small, green, right + width * 0.025f, (top + zero) / 2 - labelHeight,
                width * 0.15f, labelHeight);
            Write("MEAN REV", small, red, right + width * 0.025f, (bottom + zero) / 2,
                width * 0.15f, labelHeight);
            Write("random walk", small, gold, right + width * 0.025f, zero - labelHeight / 2,
                width * 0.15f, labelHeight);

            for (int i = 1; i < snapshot.Scores.Length; i++)
            {
                double earlier = snapshot.Scores[i - 1];
                double later = snapshot.Scores[i];
                if (double.IsNaN(earlier) || double.IsNaN(later))
                    continue;

                float a = left + step * (i - 1);
                float b = left + step * i;
                float ay = zero - (float)(earlier * pixelsPerScore);
                float by = zero - (float)(later * pixelsPerScore);
                if ((earlier < 0 && later > 0) || (earlier > 0 && later < 0))
                {
                    float crossing = a + (float)(earlier / (earlier - later)) * step;
                    Line(earlier > 0 ? green : red, a, ay, crossing, zero, 2);
                    Line(later > 0 ? green : red, crossing, zero, b, by, 2);
                }
                else
                    Line(earlier < 0 || later < 0 ? red : green, a, ay, b, by, 2);
            }

            for (int i = 0; i < snapshot.Scores.Length; i++)
            {
                float px = left + step * i;
                Write(ScaleLabel(tickSizes[i]), small, muted, px - step / 2, bottom, step, height * 0.10f,
                    TextAlignment.Center);
                double score = snapshot.Scores[i];
                if (double.IsNaN(score))
                    continue;
                float py = zero - (float)(score * pixelsPerScore);
                bool crossover = i == snapshot.Crossover;
                SolidColorBrush accent = snapshot.Regimes[i] == Regime.Weak ? muted
                    : crossover ? gold : score > 0 ? green : red;
                float radius = crossover ? dotRadius * 1.5f : dotRadius;
                RenderTarget.FillEllipse(new Ellipse(new SharpDX.Vector2(px, py), radius, radius), accent);
                float numberTop = score < 0 ? py + radius : py - labelHeight - radius;
                Write(FormatScore(score), small, accent, px - step / 2, numberTop, step, labelHeight,
                    TextAlignment.Center);
                if (crossover)
                    Write("CROSSOVER", small, gold, px - step, numberTop - labelHeight,
                        2 * step, labelHeight, TextAlignment.Center);
            }
        }

        private SolidColorBrush Brush(int rgb)
        {
            return new SolidColorBrush(RenderTarget, new SharpDX.Color4(
                ((rgb >> 16) & 255) / 255f, ((rgb >> 8) & 255) / 255f, (rgb & 255) / 255f, 1));
        }

        private static TextFormat Font(float size, FontWeight weight)
        {
            return new TextFormat(NinjaTrader.Core.Globals.DirectWriteFactory, "Segoe UI",
                weight, FontStyle.Normal, size)
            {
                ParagraphAlignment = ParagraphAlignment.Center,
                WordWrapping = WordWrapping.NoWrap
            };
        }

        private void Fill(SolidColorBrush brush, float x, float y, float width, float height)
        {
            RenderTarget.FillRectangle(new SharpDX.RectangleF(x, y, width, height), brush);
        }

        private void Line(SolidColorBrush brush, float x1, float y1, float x2, float y2, float width)
        {
            RenderTarget.DrawLine(new SharpDX.Vector2(x1, y1), new SharpDX.Vector2(x2, y2), brush, width);
        }

        private void Write(string value, TextFormat format, SolidColorBrush brush,
            float x, float y, float width, float height, TextAlignment alignment = TextAlignment.Leading)
        {
            format.TextAlignment = alignment;
            RenderTarget.DrawText(value, format, new SharpDX.RectangleF(x, y, width, height),
                brush, DrawTextOptions.Clip);
        }

        [NinjaScriptProperty]
        [Range(2, int.MaxValue - 1)]
        [Display(Name = "LookbackBars", GroupName = "Parameters", Order = 0)]
        public int LookbackBars { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "OverlayHeight", GroupName = "Parameters", Order = 1)]
        public int OverlayHeight { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TickSize1", GroupName = "Parameters", Order = 2)]
        public int TickSize1 { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TickSize2", GroupName = "Parameters", Order = 3)]
        public int TickSize2 { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TickSize3", GroupName = "Parameters", Order = 4)]
        public int TickSize3 { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TickSize4", GroupName = "Parameters", Order = 5)]
        public int TickSize4 { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TickSize5", GroupName = "Parameters", Order = 6)]
        public int TickSize5 { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TickSize6", GroupName = "Parameters", Order = 7)]
        public int TickSize6 { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TickSize7", GroupName = "Parameters", Order = 8)]
        public int TickSize7 { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TickSize8", GroupName = "Parameters", Order = 9)]
        public int TickSize8 { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "CsvLogPath", GroupName = "Diagnostics", Order = 0)]
        public string CsvLogPath { get; set; }
    }
}

#region NinjaScript generated code. Neither change nor remove.

namespace NinjaTrader.NinjaScript.Indicators
{
	public partial class Indicator : NinjaTrader.Gui.NinjaScript.IndicatorRenderBase
	{
		private ATSBarFrequencyCurveIndep[] cacheATSBarFrequencyCurveIndep;
		public ATSBarFrequencyCurveIndep ATSBarFrequencyCurveIndep(int lookbackBars, int overlayHeight, int tickSize1, int tickSize2, int tickSize3, int tickSize4, int tickSize5, int tickSize6, int tickSize7, int tickSize8, string csvLogPath)
		{
			return ATSBarFrequencyCurveIndep(Input, lookbackBars, overlayHeight, tickSize1, tickSize2, tickSize3, tickSize4, tickSize5, tickSize6, tickSize7, tickSize8, csvLogPath);
		}

		public ATSBarFrequencyCurveIndep ATSBarFrequencyCurveIndep(ISeries<double> input, int lookbackBars, int overlayHeight, int tickSize1, int tickSize2, int tickSize3, int tickSize4, int tickSize5, int tickSize6, int tickSize7, int tickSize8, string csvLogPath)
		{
			if (cacheATSBarFrequencyCurveIndep != null)
				for (int idx = 0; idx < cacheATSBarFrequencyCurveIndep.Length; idx++)
					if (cacheATSBarFrequencyCurveIndep[idx] != null && cacheATSBarFrequencyCurveIndep[idx].LookbackBars == lookbackBars && cacheATSBarFrequencyCurveIndep[idx].OverlayHeight == overlayHeight && cacheATSBarFrequencyCurveIndep[idx].TickSize1 == tickSize1 && cacheATSBarFrequencyCurveIndep[idx].TickSize2 == tickSize2 && cacheATSBarFrequencyCurveIndep[idx].TickSize3 == tickSize3 && cacheATSBarFrequencyCurveIndep[idx].TickSize4 == tickSize4 && cacheATSBarFrequencyCurveIndep[idx].TickSize5 == tickSize5 && cacheATSBarFrequencyCurveIndep[idx].TickSize6 == tickSize6 && cacheATSBarFrequencyCurveIndep[idx].TickSize7 == tickSize7 && cacheATSBarFrequencyCurveIndep[idx].TickSize8 == tickSize8 && cacheATSBarFrequencyCurveIndep[idx].CsvLogPath == csvLogPath && cacheATSBarFrequencyCurveIndep[idx].EqualsInput(input))
						return cacheATSBarFrequencyCurveIndep[idx];
			return CacheIndicator<ATSBarFrequencyCurveIndep>(new ATSBarFrequencyCurveIndep(){ LookbackBars = lookbackBars, OverlayHeight = overlayHeight, TickSize1 = tickSize1, TickSize2 = tickSize2, TickSize3 = tickSize3, TickSize4 = tickSize4, TickSize5 = tickSize5, TickSize6 = tickSize6, TickSize7 = tickSize7, TickSize8 = tickSize8, CsvLogPath = csvLogPath }, input, ref cacheATSBarFrequencyCurveIndep);
		}
	}
}

namespace NinjaTrader.NinjaScript.MarketAnalyzerColumns
{
	public partial class MarketAnalyzerColumn : MarketAnalyzerColumnBase
	{
		public Indicators.ATSBarFrequencyCurveIndep ATSBarFrequencyCurveIndep(int lookbackBars, int overlayHeight, int tickSize1, int tickSize2, int tickSize3, int tickSize4, int tickSize5, int tickSize6, int tickSize7, int tickSize8, string csvLogPath)
		{
			return indicator.ATSBarFrequencyCurveIndep(Input, lookbackBars, overlayHeight, tickSize1, tickSize2, tickSize3, tickSize4, tickSize5, tickSize6, tickSize7, tickSize8, csvLogPath);
		}

		public Indicators.ATSBarFrequencyCurveIndep ATSBarFrequencyCurveIndep(ISeries<double> input , int lookbackBars, int overlayHeight, int tickSize1, int tickSize2, int tickSize3, int tickSize4, int tickSize5, int tickSize6, int tickSize7, int tickSize8, string csvLogPath)
		{
			return indicator.ATSBarFrequencyCurveIndep(input, lookbackBars, overlayHeight, tickSize1, tickSize2, tickSize3, tickSize4, tickSize5, tickSize6, tickSize7, tickSize8, csvLogPath);
		}
	}
}

namespace NinjaTrader.NinjaScript.Strategies
{
	public partial class Strategy : NinjaTrader.Gui.NinjaScript.StrategyRenderBase
	{
		public Indicators.ATSBarFrequencyCurveIndep ATSBarFrequencyCurveIndep(int lookbackBars, int overlayHeight, int tickSize1, int tickSize2, int tickSize3, int tickSize4, int tickSize5, int tickSize6, int tickSize7, int tickSize8, string csvLogPath)
		{
			return indicator.ATSBarFrequencyCurveIndep(Input, lookbackBars, overlayHeight, tickSize1, tickSize2, tickSize3, tickSize4, tickSize5, tickSize6, tickSize7, tickSize8, csvLogPath);
		}

		public Indicators.ATSBarFrequencyCurveIndep ATSBarFrequencyCurveIndep(ISeries<double> input , int lookbackBars, int overlayHeight, int tickSize1, int tickSize2, int tickSize3, int tickSize4, int tickSize5, int tickSize6, int tickSize7, int tickSize8, string csvLogPath)
		{
			return indicator.ATSBarFrequencyCurveIndep(input, lookbackBars, overlayHeight, tickSize1, tickSize2, tickSize3, tickSize4, tickSize5, tickSize6, tickSize7, tickSize8, csvLogPath);
		}
	}
}

#endregion
