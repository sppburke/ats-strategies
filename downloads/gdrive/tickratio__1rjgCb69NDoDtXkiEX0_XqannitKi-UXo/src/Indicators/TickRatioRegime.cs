#region Using declarations
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using System.Windows.Media;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.Gui;
using NinjaTrader.Gui.Chart;
using NinjaTrader.NinjaScript;
#endregion

//
// TickRatioRegime
// Rolling tick ratio between a "micro" futures contract and its full-size sibling.
// Reads as a real-time gauge of retail vs institutional activity, since the micro
// contract attracts more retail flow per tick and the full-size attracts more
// institutional flow.
//
// Apply to a tick chart of the MICRO contract. By default the indicator auto-detects
// the matching full-size contract and contract month from the chart symbol. To
// override, fill in "Full-size instrument" with the exact symbol (e.g. "NQ 06-26").
//
// Auto-pair table:
//   MNQ <-> NQ        (Nasdaq-100)
//   MES <-> ES        (S&P 500)
//   M2K <-> RTY       (Russell 2000)
//   MYM <-> YM        (Dow Jones)
//   MGC <-> GC        (Gold)
//   MCL <-> CL        (Crude Oil)
//
// Works with OR without Tick Replay. Accounting is bar-based on the primary
// (micro) series and tick-based on the secondary (full-size 1-tick) series.
//
// Reference bands are EDITABLE via the indicator's "Lines" dialog (right-click the
// indicator -> Indicators -> select TickRatioRegime -> Lines tab). Defaults are
// calibrated to MNQ/NQ from real-time measurement:
//   5.5+      retail frenzy         -- often precedes reversals (consider fading)
//   3.0-5.0   normal two-sided      -- baseline often near 4
//   below 2.5 institutional stealth -- often precedes directional moves
//
// For other pairs, measure the ratio in your own session for a few weeks and move
// the band lines in the Lines dialog to match what "normal," "frenzy," and "stealth"
// look like for that pair.
//

namespace NinjaTrader.NinjaScript.Indicators
{
	public class TickRatioRegime : Indicator
	{
		private static readonly Dictionary<string, string> AutoPairTable = new Dictionary<string, string>
		{
			{ "MNQ", "NQ"  },
			{ "MES", "ES"  },
			{ "M2K", "RTY" },
			{ "MYM", "YM"  },
			{ "MGC", "GC"  },
			{ "MCL", "CL"  }
		};

		private Queue<DateTime> microBarCloseTimes;
		private Queue<DateTime> fullTickTimes;
		private int  microTicksPerBar;
		private int  barsNeeded;
		private bool primaryIsValid;
		private string resolvedFullSize;

		[NinjaScriptProperty]
		[Range(50, int.MaxValue)]
		[Display(Name = "Micro window (ticks)", Order = 1, GroupName = "Parameters")]
		public int MicroWindowTicks { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "Full-size instrument (blank = auto-detect)", Order = 2, GroupName = "Parameters")]
		public string FullSizeInstrument { get; set; }

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "Rolling micro/full-size tick-ratio regime gauge. Apply to a micro tick chart (MNQ, MES, M2K, MYM, MGC, MCL). Full-size auto-detected from chart symbol; override in parameters if needed. Bands editable via the Lines dialog. Works with or without Tick Replay.";
				Name = "TickRatioRegime";
				Calculate = Calculate.OnBarClose;
				IsOverlay = false;
				DrawOnPricePanel = false;
				IsSuspendedWhileInactive = true;

				MicroWindowTicks   = 1000;
				FullSizeInstrument = "";

				AddPlot(new Stroke(Brushes.Cyan, 2), PlotStyle.Line, "Ratio");

				// Reference bands -- editable by the user via the Lines dialog.
				// Defaults calibrated to MNQ/NQ; adjust for other pairs.
				AddLine(new Stroke(Brushes.Red,       DashStyleHelper.Dash, 1), 5.5, "Frenzy (fade)");
				AddLine(new Stroke(Brushes.DimGray,   DashStyleHelper.Dot,  1), 5.0, "Normal high");
				AddLine(new Stroke(Brushes.DimGray,   DashStyleHelper.Dot,  1), 3.0, "Normal low");
				AddLine(new Stroke(Brushes.LimeGreen, DashStyleHelper.Dash, 1), 2.5, "Stealth (follow)");
			}
			else if (State == State.Configure)
			{
				resolvedFullSize = ResolveFullSize();
				if (string.IsNullOrEmpty(resolvedFullSize))
				{
					Log("TickRatioRegime: could not auto-detect a full-size pair for primary instrument '" + Instrument.FullName + "'. Set 'Full-size instrument' manually in the parameters dialog. Indicator disabled.", LogLevel.Warning);
					return;
				}
				AddDataSeries(resolvedFullSize, BarsPeriodType.Tick, 1);
			}
			else if (State == State.DataLoaded)
			{
				primaryIsValid = BarsArray[0].BarsPeriod.BarsPeriodType == BarsPeriodType.Tick
					&& !string.IsNullOrEmpty(resolvedFullSize);

				if (!primaryIsValid)
				{
					if (BarsArray[0].BarsPeriod.BarsPeriodType != BarsPeriodType.Tick)
						Log("TickRatioRegime: primary series must be a tick chart (e.g. 1000-tick on the micro contract). Indicator will plot 0.", LogLevel.Warning);
					return;
				}

				microTicksPerBar = Math.Max(1, BarsArray[0].BarsPeriod.Value);
				barsNeeded       = Math.Max(1, (int)Math.Ceiling((double)MicroWindowTicks / microTicksPerBar));

				microBarCloseTimes = new Queue<DateTime>(barsNeeded + 4);
				fullTickTimes      = new Queue<DateTime>(barsNeeded * microTicksPerBar * 2);
			}
		}

		private string ResolveFullSize()
		{
			if (!string.IsNullOrEmpty(FullSizeInstrument) && FullSizeInstrument.Trim().Length > 0)
				return FullSizeInstrument.Trim();

			if (Instrument == null || string.IsNullOrEmpty(Instrument.FullName)) return null;

			string fullName  = Instrument.FullName.Trim();
			int spaceIdx     = fullName.IndexOf(' ');
			string root      = spaceIdx > 0 ? fullName.Substring(0, spaceIdx) : fullName;
			string monthPart = spaceIdx > 0 ? fullName.Substring(spaceIdx) : "";

			string fullRoot;
			if (!AutoPairTable.TryGetValue(root.ToUpperInvariant(), out fullRoot))
				return null;

			return fullRoot + monthPart;
		}

		protected override void OnBarUpdate()
		{
			if (!primaryIsValid) return;

			if (BarsInProgress == 0)
			{
				microBarCloseTimes.Enqueue(Time[0]);
				while (microBarCloseTimes.Count > barsNeeded + 1) microBarCloseTimes.Dequeue();

				if (microBarCloseTimes.Count < barsNeeded + 1)
				{
					Values[0][0] = 0;
					return;
				}

				DateTime windowStart = microBarCloseTimes.Peek();

				while (fullTickTimes.Count > 0 && fullTickTimes.Peek() < windowStart)
					fullTickTimes.Dequeue();

				int microCount = barsNeeded * microTicksPerBar;
				int fullCount  = fullTickTimes.Count;
				Values[0][0]   = fullCount > 0 ? (double)microCount / fullCount : 0;
			}
			else if (BarsInProgress == 1)
			{
				fullTickTimes.Enqueue(Time[0]);
				int cap = barsNeeded * microTicksPerBar * 5;
				while (fullTickTimes.Count > cap) fullTickTimes.Dequeue();
			}
		}
	}
}

#region NinjaScript generated code. Neither change nor remove.

namespace NinjaTrader.NinjaScript.Indicators
{
	public partial class Indicator : NinjaTrader.Gui.NinjaScript.IndicatorRenderBase
	{
		private TickRatioRegime[] cacheTickRatioRegime;
		public TickRatioRegime TickRatioRegime(int microWindowTicks, string fullSizeInstrument)
		{
			return TickRatioRegime(Input, microWindowTicks, fullSizeInstrument);
		}

		public TickRatioRegime TickRatioRegime(ISeries<double> input, int microWindowTicks, string fullSizeInstrument)
		{
			if (cacheTickRatioRegime != null)
				for (int idx = 0; idx < cacheTickRatioRegime.Length; idx++)
					if (cacheTickRatioRegime[idx] != null && cacheTickRatioRegime[idx].MicroWindowTicks == microWindowTicks && cacheTickRatioRegime[idx].FullSizeInstrument == fullSizeInstrument && cacheTickRatioRegime[idx].EqualsInput(input))
						return cacheTickRatioRegime[idx];
			return CacheIndicator<TickRatioRegime>(new TickRatioRegime(){ MicroWindowTicks = microWindowTicks, FullSizeInstrument = fullSizeInstrument }, input, ref cacheTickRatioRegime);
		}
	}
}

namespace NinjaTrader.NinjaScript.MarketAnalyzerColumns
{
	public partial class MarketAnalyzerColumn : MarketAnalyzerColumnBase
	{
		public Indicators.TickRatioRegime TickRatioRegime(int microWindowTicks, string fullSizeInstrument)
		{
			return indicator.TickRatioRegime(Input, microWindowTicks, fullSizeInstrument);
		}

		public Indicators.TickRatioRegime TickRatioRegime(ISeries<double> input , int microWindowTicks, string fullSizeInstrument)
		{
			return indicator.TickRatioRegime(input, microWindowTicks, fullSizeInstrument);
		}
	}
}

namespace NinjaTrader.NinjaScript.Strategies
{
	public partial class Strategy : NinjaTrader.Gui.NinjaScript.StrategyRenderBase
	{
		public Indicators.TickRatioRegime TickRatioRegime(int microWindowTicks, string fullSizeInstrument)
		{
			return indicator.TickRatioRegime(Input, microWindowTicks, fullSizeInstrument);
		}

		public Indicators.TickRatioRegime TickRatioRegime(ISeries<double> input , int microWindowTicks, string fullSizeInstrument)
		{
			return indicator.TickRatioRegime(input, microWindowTicks, fullSizeInstrument);
		}
	}
}

#endregion
