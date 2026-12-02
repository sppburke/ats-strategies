// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 9-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 9-minute bars, and set LongStopTicks = 6, ShortStopTicks = 5, LongLimitOffsetTicks = 2, ShortLimitOffsetTicks = 1, DipNearLowPts = 1, DipLimitOffset = 2, DipStopTicks = 8, DipTargetTicks = 2.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy108v2_A_Enhanced (Strategy 108; not the author's settings).
// Reference source: boxsrc/Strategies/ATS/W4_ForwardTest_Package_v4/Strategy108v2_A_Enhanced.cs
// Archive download: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy108v2_A_Enhanced.cs
// ZeroRangeCompressionRatio replaces the literal 1.0 used when the mean range is non-positive on either side.
// DipBreakevenMinutes replaces the literal 0 minutes for the dip scalp in the timed breakeven check.
// Deployment #4 uses NQ 5-minute bars, 08:30-11:00 US Central, and 20-tick stops on both sides.
// The inherited notes below also describe an evening window and older order settings.
// Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.

#region Using declarations
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using System.Linq;
using System.Text;
using System.Windows;
using System.Windows.Media;
using System.Xml.Serialization;
using NinjaTrader.Cbi;
using NinjaTrader.Gui;
using NinjaTrader.Gui.Chart;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.Core.FloatingPoint;
using NinjaTrader.NinjaScript.Indicators;
using NinjaTrader.NinjaScript.DrawingTools;
#endregion

// ================================================================================================
// ENHANCED build of Strategy108v2  (Core; DB/local Eastern)
//
// Base logic UNCHANGED — the full v2 Computronium 4-gate engine (MinGates 3/4, stops
// L20/S20 (matched to the recorded instance, W4 v4), no ReverseSignals, long-only dip scalp default OFF), buffers, time-based exits, and
// visuals are copied verbatim. ONLY addition = a TIME GATE (trade inside the window; flatten +
// cancel pendings on exit). SIZE and DIRECTION are native: Contracts = size; EnableLongs/EnableShorts
// = direction (both default true = Both). Buffer continuity preserved: UpdateBuffers()/signal/exit
// run every bar; only the ENTRY blocks are gated.
//
//   DEPLOYMENT  : #4, NQ Minute 5, 08:30-11:00 CT.
//   WINDOW       : native 18:00-19:15 ET (local/Eastern machine) == 17:00-18:15 CT.
//   INSTRUMENT   : NQ            DATA SERIES: (per chart; DB-sourced)
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
	/// <summary>
	/// Strategy108: Computronium 4-gate architecture (locked-down)
	///
	/// Four INDEPENDENT gates each measure a fundamentally different market property.
	/// When 3 of 4 agree, convergent evidence confirms a real pricing error worth exploiting.
	///
	/// GATE 1 — ERROR DETECTION: Range compression (coiled spring)
	/// GATE 2 — THERMODYNAMIC: Rolling vol stdev, percentile ranked (calm regime)
	/// GATE 3 — MOMENTUM: ROC for longs, RSI for shorts (asymmetric)
	/// GATE 4 — CONFIRMATION: OBV above SMA (institutional backing)
	///
	/// TRIPLE COMBO (loss-shrinking):
	///   1. LIMIT ORDERS: Enter at better price (close ± 12 ticks), cancel after 8 bars
	///   2. TIGHT STOPS: 40-tick stop ($200 loss vs $300 with 60-tick)
	///   3. TIME-BASED BREAKEVEN: After 20 min, if losing, exit at market
	///
	/// DIP SCALP: Independent mean-reversion near session low (limit buy, quick scalp)
	///
	/// Exit: 40-tick stop, 20-min breakeven check, 960-min max hold.
	/// </summary>
	public class Strategy108v2_A_EnhancedOptimized : Strategy
	{
		// Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.
		private new void Print(object value) { }
		private static class Draw
		{
		    internal static void ArrowDown(params object[] a) { }
		    internal static void ArrowUp(params object[] a) { }
		    internal static void Diamond(params object[] a) { }
		    internal static void Text(params object[] a) { }
		    internal static void TextFixed(params object[] a) { }
		}

		#region Private Variables

		// ---- Core data structures ----
		private double[] closeBuffer;
		private double[] rangeBuffer;
		private double[] returnBuffer;
		private double[] volumeBuffer;
		private int bufferSize;
		private int bufferIndex = 0;
		private bool bufferFilled = false;

		// ---- Gate 1: Error Detection (range compression) ----
		private double compressionLong = 1.0;
		private double compressionShort = 1.0;

		// ---- Gate 2: Thermodynamic (rolling vol stdev, percentile ranked) ----
		private double volStdev = 0;
		private double volPctile = 50;
		private double[] volStdevBuffer;
		private int volStdevIndex = 0;

		// ---- Gate 3: Momentum Context ----
		private double roc20 = 0;
		private double rsi14 = 50;

		// ---- Gate 4: Confirmation (OBV) ----
		private double obv = 0;
		private double obvSma100 = 0;
		private double[] obvBuffer;

		// ---- Position state ----
		private int consecutiveWins = 0;
		private int consecutiveLosses = 0;
		private DateTime lastSessionDate = DateTime.MinValue;
		private int signalsThisSession = 0;
		private DateTime entryTime = DateTime.MinValue;
		private bool inPosition = false;
		private MarketPosition currentDirection = MarketPosition.Flat;
		private double entryPrice = 0;

		// ---- Limit order tracking ----
		private Order pendingOrder = null;
		private int pendingOrderBar = 0;
		private bool pendingOrderIsLong = false;

		// ---- Dip Scalp ----
		private bool isDipScalpPosition = false;
		private bool dipSignalLong = false;
		private Order dipPendingOrder = null;
		private int dipPendingOrderBar = 0;
		private double dipSessionLow = double.MaxValue;
		private DateTime dipSessionDate = DateTime.MinValue;

		// ---- Signal state (computed per bar, used by execution + visuals) ----
		private int lastGatesLong;
		private int lastGatesShort;
		private bool lastLongOk;
		private bool lastShortOk;
		private bool lastGate1Long;
		private bool lastGate1Short;
		private bool lastGate2;
		private bool lastGate3Long;
		private bool lastGate3Short;
		private bool lastGate4;

		// ---- Brushes ----
		private Brush bullishBarBrush;
		private Brush bearishBarBrush;
		private Brush priceGateBrush;
		private Brush volumeGateBrush;
		private Brush strongSignalBrush;
		private Brush longEntryBrush;
		private Brush shortEntryBrush;
		private Brush exitDotBrush;
		private Brush overlayBgBrush;
		private Brush bgWarmup;
		private Brush bgNeutral;
		private Brush bgStrongLong;
		private Brush bgStrongShort;

		private Brush FreezeBrush(byte a, byte r, byte g, byte b)
		{
			var brush = new SolidColorBrush(Color.FromArgb(a, r, g, b));
			brush.Freeze();
			return brush;
		}

		#endregion

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "OPTIMIZED version of the author's open-source ATS class Strategy108v2_A_Enhanced (Strategy 108; not the author's settings). Strategy 108 — Q3/Q4 forward-test Enhanced build";
				Name = "Strategy108v2_A_EnhancedOptimized";
				Calculate = Calculate.OnBarClose;
				EntriesPerDirection = 1;
				EntryHandling = EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy = true;
				ExitOnSessionCloseSeconds = 30;
				IsFillLimitOnTouch = false;
				MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution = OrderFillResolution.Standard;
				Slippage = 2;
				StartBehavior = StartBehavior.WaitUntilFlatSynchronizeAccount;
				TimeInForce = TimeInForce.Gtc;
				TraceOrders = false;
				RealtimeErrorHandling = RealtimeErrorHandling.IgnoreAllErrors;
				StopTargetHandling = StopTargetHandling.PerEntryExecution;
				DisconnectDelaySeconds		= 8000;		// 5 min — survive data feed blips without orphaning positions
				BarsRequiredToTrade = 20;

				// ===== GATE 1: Error Detection (range compression) =====
				G1LongLookback = 500;
				G1ShortLookback = 50;
				G1Threshold = 0.15;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)

				// ===== GATE 2: Thermodynamic Filter (vol percentile) =====
				G2VolLookback = 200;
				G2MaxPctile = 50;

				// ===== GATE 3: Momentum Context (asymmetric) =====
				G3LongRocPeriod = 20;
				G3LongRocThreshold = 0.2;
				G3ShortRsiPeriod = 14;
				G3ShortRsiThreshold = 40;

				// ===== GATE 4: Confirmation (OBV) =====
				G4ObvSmaPeriod = 100;

				// ===== CONFIRMATION GATES REQUIRED =====
				MinGatesRequired = 3;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)

				// ===== DIRECTION & ENTRY =====
				EnableLongs = true;
				EnableShorts = true;
				LongStopTicks = 20;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
				ShortStopTicks = 20;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
				LongLimitOffsetTicks = 12;      // v2: wider for longs — buy cheaper
				ShortLimitOffsetTicks = 6;      // v2: tighter for shorts — get in faster
				LongCancelBars = 10;            // v2: more patience for wider long limits
				ShortCancelBars = 3;            // v2: less patience for tight short limits

				// ===== EXIT MANAGEMENT =====
				MaxHoldMinutes = 960;
				BreakevenMinutes = 20;
				Contracts = 1;

				// ===== DIP SCALP =====
				EnableDipScalp = false;          // v2: OFF (was true) — pure 4-gate entries only
				DipNearLowPts = 5.0;
				DipLimitOffset = 8;
				DipCancelBars = 3;
				DipStopTicks = 40;
				DipTargetTicks = 8;
				DipMaxHoldMinutes = 5;

				// ===== VISUALS =====
				ShowEntryArrows = true;
				ShowGateOnBars = true;
				ShowStatusOverlay = true;
				ShowColorLegend = true;
				ShowHourBackground = true;
				ShowGateLabels = true;
				ConnectionLossHandling = ConnectionLossHandling.Recalculate;

				// ---- Enhanced: TIME GATE (size=Contracts, direction=EnableLongs/EnableShorts native) ----
				EnableTimeFilter   = true;
				StartTime = 83000;   // 08:30 CT  (09:30 ET)
				EndTime = 110000;   // 11:00 CT  (12:00 ET)
				FlattenAtWindowEnd = true;

				ZeroRangeCompressionRatio = 1.0;
				DipBreakevenMinutes = 0;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 9-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				StartTime = 93000; EndTime = 100000; FlattenAtWindowEnd = false; LongStopTicks = 30; ShortStopTicks = 25;
				MaxHoldMinutes = 46; BreakevenMinutes = 15;
			}
			else if (State == State.DataLoaded)
			{
				bufferSize = Math.Max(G1LongLookback, Math.Max(G2VolLookback, G4ObvSmaPeriod));
				closeBuffer = new double[bufferSize];
				rangeBuffer = new double[bufferSize];
				returnBuffer = new double[bufferSize];
				volumeBuffer = new double[bufferSize];
				obvBuffer = new double[G4ObvSmaPeriod];
				volStdevBuffer = new double[G2VolLookback];

				// Brushes
				bullishBarBrush  = FreezeBrush(220,  50, 200,  80);
				bearishBarBrush  = FreezeBrush(220, 220,  60,  60);
				priceGateBrush   = FreezeBrush(200,   0, 200, 255);
				volumeGateBrush  = FreezeBrush(200, 255, 140,   0);
				strongSignalBrush= FreezeBrush(180, 180,  80, 240);
				longEntryBrush   = FreezeBrush(255,  30, 144, 255);
				shortEntryBrush  = FreezeBrush(255, 220,  50,  50);
				exitDotBrush     = FreezeBrush(255, 255, 165,   0);
				overlayBgBrush   = FreezeBrush(210, 240, 240, 240);
				bgWarmup         = FreezeBrush(30,   80,  80, 180);
				bgNeutral        = null;
				bgStrongLong     = FreezeBrush(120,   0, 220,   0);
				bgStrongShort    = FreezeBrush(120, 220,  40,  40);

				if (Instrument != null && Instrument.MasterInstrument.Name != "NQ")
					Print($"[{Name}] WARNING: intended instrument is NQ but applied to {Instrument.MasterInstrument.Name}.");
			}
		}

		// Central-clock session gate; handles overnight windows where StartTime > EndTime.
		private bool InSession()
		{
			if (!EnableTimeFilter) return true;
			int now = ToTime(Time[0]);
			return StartTime <= EndTime
				? (now >= StartTime && now < EndTime)
				: (now >= StartTime || now < EndTime);
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) return;
			if (CurrentBar < BarsRequiredToTrade) return;

			// ==================================================================
			// SIGNAL COMPUTATION
			// ==================================================================
			UpdateBuffers();

			if (!bufferFilled)
			{
				if (ShowHourBackground)
					BackBrushAll = bgWarmup;
				return;
			}

			int gatesLong = 0;
			int gatesShort = 0;

			// GATE 1: Error Detection (range compression)
			lastGate1Long = compressionLong < G1Threshold;
			lastGate1Short = compressionShort < G1Threshold;
			if (lastGate1Long) gatesLong++;
			if (lastGate1Short) gatesShort++;

			// GATE 2: Thermodynamic Filter (vol percentile)
			lastGate2 = volPctile < G2MaxPctile;
			if (lastGate2) { gatesLong++; gatesShort++; }

			// GATE 3: Momentum Context (asymmetric)
			lastGate3Long = roc20 > G3LongRocThreshold;
			lastGate3Short = rsi14 < G3ShortRsiThreshold;
			if (lastGate3Long) gatesLong++;
			if (lastGate3Short) gatesShort++;

			// GATE 4: Confirmation (OBV above its SMA)
			lastGate4 = obv > obvSma100;
			if (lastGate4) { gatesLong++; gatesShort++; }

			lastGatesLong = gatesLong;
			lastGatesShort = gatesShort;
			lastLongOk = gatesLong >= MinGatesRequired;
			lastShortOk = gatesShort >= MinGatesRequired;

			// ==================================================================
			// DIP SCALP: Mean-reversion near session low
			// ==================================================================
			dipSignalLong = false;
			if (EnableDipScalp)
			{
				DateTime dipToday = Time[0].Date;
				if (dipToday != dipSessionDate)
				{
					dipSessionDate = dipToday;
					dipSessionLow = Low[0];
				}
				else
				{
					dipSessionLow = Math.Min(dipSessionLow, Low[0]);
				}

				if (DipNearLowPts > 0)
				{
					double distFromLow = Close[0] - dipSessionLow;
					dipSignalLong = distFromLow <= DipNearLowPts;
				}
				else
				{
					dipSignalLong = true;
				}
			}

			// ==================================================================
			// EXECUTION & EXITS
			// ==================================================================

			// Session tracking
			DateTime today = Time[0].Date;
			if (today != lastSessionDate)
			{
				lastSessionDate = today;
				signalsThisSession = 0;
			}

			// Time-based breakeven: if losing after BreakevenMinutes, exit at market
			int activeBE = isDipScalpPosition ? DipBreakevenMinutes : BreakevenMinutes;
			if (inPosition && activeBE > 0)
			{
				double minutesHeld = (Time[0] - entryTime).TotalMinutes;
				if (minutesHeld >= activeBE)
				{
					bool isLosing = false;
					if (currentDirection == MarketPosition.Long)
						isLosing = Close[0] <= entryPrice;
					else if (currentDirection == MarketPosition.Short)
						isLosing = Close[0] >= entryPrice;

					if (isLosing)
					{
						if (currentDirection == MarketPosition.Long)
							ExitLong("BEExit");
						else if (currentDirection == MarketPosition.Short)
							ExitShort("BEExit");
						return;
					}
				}
			}

			// Max hold: force exit
			int activeMH = isDipScalpPosition ? DipMaxHoldMinutes : MaxHoldMinutes;
			if (inPosition && activeMH > 0)
			{
				double minutesHeld = (Time[0] - entryTime).TotalMinutes;
				if (minutesHeld >= activeMH)
				{
					if (currentDirection == MarketPosition.Long)
						ExitLong("DurExit");
					else if (currentDirection == MarketPosition.Short)
						ExitShort("DurExit");
					return;
				}
			}

			// Visuals
			ApplyVisuals();

			// Cancel stale limit orders (asymmetric cancel bars)
			if (pendingOrder != null && !inPosition)
			{
				int cancelBars = (pendingOrderIsLong ? LongCancelBars : ShortCancelBars);
				if (CurrentBar - pendingOrderBar >= cancelBars)
				{
					CancelOrder(pendingOrder);
					pendingOrder = null;
				}
			}

			if (dipPendingOrder != null && !inPosition)
			{
				if (CurrentBar - dipPendingOrderBar >= DipCancelBars)
				{
					CancelOrder(dipPendingOrder);
					dipPendingOrder = null;
				}
			}

			// TIME GATE: outside the window, flatten + cancel pending orders, take no new entries.
			if (!InSession())
			{
				if (FlattenAtWindowEnd && Position.MarketPosition != MarketPosition.Flat)
				{
					if (Position.MarketPosition == MarketPosition.Long) ExitLong("WinExit");
					else                                                ExitShort("WinExit");
				}
				if (pendingOrder != null)    { CancelOrder(pendingOrder);    pendingOrder = null; }
				if (dipPendingOrder != null) { CancelOrder(dipPendingOrder); dipPendingOrder = null; }
				return;
			}

			// ---- 4-Gate Entry ----
			if (!inPosition && pendingOrder == null && dipPendingOrder == null)
			{
				if (EnableLongs && lastLongOk)
				{
					SetStopLoss("BSLong", CalculationMode.Ticks, LongStopTicks, false);

					if (LongLimitOffsetTicks > 0)
					{
						double limitPrice = Close[0] - LongLimitOffsetTicks * TickSize;
						EnterLongLimit(Contracts, limitPrice, "BSLong");
						pendingOrderBar = CurrentBar;
						pendingOrderIsLong = true;
					}
					else
					{
						EnterLong(Contracts, "BSLong");
					}

					if (ShowEntryArrows)
						Draw.ArrowUp(this, "L" + CurrentBar, false, 0, Low[0] - 2 * TickSize, longEntryBrush);
				}
				else if (EnableShorts && lastShortOk)
				{
					SetStopLoss("BSShort", CalculationMode.Ticks, ShortStopTicks, false);

					if (ShortLimitOffsetTicks > 0)
					{
						double limitPrice = Close[0] + ShortLimitOffsetTicks * TickSize;
						EnterShortLimit(Contracts, limitPrice, "BSShort");
						pendingOrderBar = CurrentBar;
						pendingOrderIsLong = false;
					}
					else
					{
						EnterShort(Contracts, "BSShort");
					}

					if (ShowEntryArrows)
						Draw.ArrowDown(this, "S" + CurrentBar, false, 0, High[0] + 2 * TickSize, shortEntryBrush);
				}
			}

			// ---- Dip Scalp Entry ----
			if (EnableDipScalp && dipSignalLong
				&& !inPosition && pendingOrder == null && dipPendingOrder == null)
			{
				SetStopLoss("DIPLong", CalculationMode.Ticks, DipStopTicks, false);
				SetProfitTarget("DIPLong", CalculationMode.Ticks, DipTargetTicks);

				if (DipLimitOffset > 0)
				{
					double dipLimitPrice = Close[0] - DipLimitOffset * TickSize;
					EnterLongLimit(Contracts, dipLimitPrice, "DIPLong");
					dipPendingOrderBar = CurrentBar;
				}
				else
				{
					EnterLong(Contracts, "DIPLong");
				}

				if (ShowEntryArrows)
					Draw.ArrowUp(this, "DIP" + CurrentBar, false, 0, Low[0] - 4 * TickSize, longEntryBrush);
			}
		}

		#region Statistical Engine

		private void UpdateBuffers()
		{
			int ci = bufferIndex % bufferSize;
			double currentRange = High[0] - Low[0];
			closeBuffer[ci] = Close[0];
			rangeBuffer[ci] = currentRange;
			volumeBuffer[ci] = Volume[0];

			double currentReturn = 0;
			if (CurrentBar > 0 && Close[1] != 0)
				currentReturn = (Close[0] - Close[1]) / Close[1];
			returnBuffer[ci] = currentReturn;

			// OBV: cumulative on-balance volume
			if (CurrentBar > 0)
				obv += (Close[0] > Close[1]) ? Volume[0] : (Close[0] < Close[1]) ? -Volume[0] : 0;
			int obvIdx = bufferIndex % G4ObvSmaPeriod;
			obvBuffer[obvIdx] = obv;

			bufferIndex++;
			if (bufferIndex >= bufferSize)
				bufferFilled = true;

			if (!bufferFilled)
				return;

			// ---- GATE 1: Range compression ----
			int longLen = Math.Min(G1LongLookback, bufferSize);
			double rangeSumLong = 0;
			for (int i = 0; i < longLen; i++)
			{
				int idx = ((bufferIndex - 1 - i) % bufferSize + bufferSize) % bufferSize;
				rangeSumLong += rangeBuffer[idx];
			}
			double avgRangeLong = rangeSumLong / longLen;
			compressionLong = avgRangeLong > 0 ? currentRange / avgRangeLong : ZeroRangeCompressionRatio;

			int shortLen = Math.Min(G1ShortLookback, bufferSize);
			double rangeSumShort = 0;
			for (int i = 0; i < shortLen; i++)
			{
				int idx = ((bufferIndex - 1 - i) % bufferSize + bufferSize) % bufferSize;
				rangeSumShort += rangeBuffer[idx];
			}
			double avgRangeShort = rangeSumShort / shortLen;
			compressionShort = avgRangeShort > 0 ? currentRange / avgRangeShort : ZeroRangeCompressionRatio;

			// ---- GATE 2: Rolling stdev of returns, percentile ranked ----
			int volLen = Math.Min(G2VolLookback, bufferSize);
			double retSum = 0, retSumSq = 0;
			for (int i = 0; i < volLen; i++)
			{
				int idx = ((bufferIndex - 1 - i) % bufferSize + bufferSize) % bufferSize;
				retSum += returnBuffer[idx];
				retSumSq += returnBuffer[idx] * returnBuffer[idx];
			}
			double retMean = retSum / volLen;
			double retVar = (retSumSq / volLen) - (retMean * retMean);
			volStdev = retVar > 0 ? Math.Sqrt(retVar) * 100 : 0;

			int vsIdx = volStdevIndex % G2VolLookback;
			volStdevBuffer[vsIdx] = volStdev;
			volStdevIndex++;

			int vsLen = Math.Min(volStdevIndex, G2VolLookback);
			int belowCount = 0;
			for (int i = 0; i < vsLen; i++)
				if (volStdevBuffer[i] <= volStdev)
					belowCount++;
			volPctile = (double)belowCount / vsLen * 100.0;

			// ---- GATE 3: Momentum ----
			int rocLen = Math.Min(G3LongRocPeriod, bufferSize);
			int rocIdx = ((bufferIndex - 1 - rocLen) % bufferSize + bufferSize) % bufferSize;
			double closeN = closeBuffer[rocIdx];
			roc20 = closeN > 0 ? (Close[0] - closeN) / closeN * 100.0 : 0;

			int rsiLen = G3ShortRsiPeriod;
			if (bufferIndex >= rsiLen + 1)
			{
				double gainSum = 0, lossSum = 0;
				for (int i = 0; i < rsiLen; i++)
				{
					int cur = ((bufferIndex - 1 - i) % bufferSize + bufferSize) % bufferSize;
					int prev = ((bufferIndex - 2 - i) % bufferSize + bufferSize) % bufferSize;
					double diff = closeBuffer[cur] - closeBuffer[prev];
					if (diff > 0) gainSum += diff;
					else lossSum -= diff;
				}
				double avgGain = gainSum / rsiLen;
				double avgLoss = lossSum / rsiLen;
				rsi14 = avgLoss == 0 ? 100 : 100 - (100 / (1 + avgGain / avgLoss));
			}

			// ---- GATE 4: OBV above SMA ----
			int obvLen = Math.Min(G4ObvSmaPeriod, bufferIndex);
			double obvSum = 0;
			for (int i = 0; i < obvLen; i++)
			{
				int idx = ((bufferIndex - 1 - i) % G4ObvSmaPeriod + G4ObvSmaPeriod) % G4ObvSmaPeriod;
				obvSum += obvBuffer[idx];
			}
			obvSma100 = obvSum / obvLen;
		}

		#endregion

		#region Position Tracking

		protected override void OnExecutionUpdate(Execution execution, string executionId,
			double price, int quantity, MarketPosition marketPosition,
			string orderId, DateTime time)
		{
			if (execution.Order.Name == "BSLong" && marketPosition == MarketPosition.Long)
			{
				inPosition = true;
				currentDirection = MarketPosition.Long;
				entryTime = time;
				entryPrice = price;
				signalsThisSession++;
			}
			else if (execution.Order.Name == "BSShort" && marketPosition == MarketPosition.Short)
			{
				inPosition = true;
				currentDirection = MarketPosition.Short;
				entryTime = time;
				entryPrice = price;
				signalsThisSession++;
			}
			else if (execution.Order.Name == "DIPLong" && marketPosition == MarketPosition.Long)
			{
				inPosition = true;
				isDipScalpPosition = true;
				currentDirection = MarketPosition.Long;
				entryTime = time;
				entryPrice = price;
			}
		}

		protected override void OnOrderUpdate(Order order, double limitPrice, double stopPrice,
			int quantity, int filled, double averageFillPrice,
			OrderState orderState, DateTime time, ErrorCode error, string nativeError)
		{
			if (order.Name == "BSLong" || order.Name == "BSShort")
			{
				if (orderState == OrderState.Working)
					pendingOrder = order;
				else if (orderState == OrderState.Filled || orderState == OrderState.Cancelled
					|| orderState == OrderState.Rejected)
					pendingOrder = null;
			}
			else if (order.Name == "DIPLong")
			{
				if (orderState == OrderState.Working)
					dipPendingOrder = order;
				else if (orderState == OrderState.Filled || orderState == OrderState.Cancelled
					|| orderState == OrderState.Rejected)
					dipPendingOrder = null;
			}
		}

		protected override void OnPositionUpdate(Position position, double averagePrice,
			int quantity, MarketPosition marketPosition)
		{
			if (marketPosition == MarketPosition.Flat && inPosition)
			{
				MarketPosition exitedDirection = currentDirection;

				inPosition = false;
				isDipScalpPosition = false;
				currentDirection = MarketPosition.Flat;

				bool wasWin = false;
				if (SystemPerformance.AllTrades.Count > 0)
				{
					Trade lastTrade = SystemPerformance.AllTrades[SystemPerformance.AllTrades.Count - 1];
					wasWin = lastTrade.ProfitCurrency >= 0;
					if (wasWin)
					{
						consecutiveWins++;
						consecutiveLosses = 0;
					}
					else
					{
						consecutiveLosses++;
						consecutiveWins = 0;
					}
				}

				if (ShowEntryArrows)
				{
					Draw.Diamond(this, "X" + CurrentBar, false, 0, Close[0], exitDotBrush);
					string exitLabel = wasWin ? "EXIT \u2713" : "EXIT \u2717";
					Brush exitTextColor = wasWin ? Brushes.Lime : Brushes.OrangeRed;
					double offset = (exitedDirection == MarketPosition.Long ? -8 : 8) * TickSize;
					Draw.Text(this, "XT" + CurrentBar, true, exitLabel,
						0, Close[0] + offset,
						0, exitTextColor,
						new Gui.Tools.SimpleFont("Arial", 9) { Bold = true },
						TextAlignment.Center, Brushes.Transparent, Brushes.Transparent, 0);
				}
			}
		}

		#endregion

		#region Visuals

		private void ApplyVisuals()
		{
			// Background: 3+ gates = bright color, otherwise clear
			if (ShowHourBackground)
			{
				if (lastGatesLong >= 3)
					BackBrushAll = bgStrongLong;
				else if (lastGatesShort >= 3)
					BackBrushAll = bgStrongShort;
				else
					BackBrushAll = bgNeutral;
			}

			// Bar coloring
			if (ShowGateOnBars)
			{
				BarBrush = Close[0] >= Open[0] ? bullishBarBrush : bearishBarBrush;

				int maxGates = Math.Max(lastGatesLong, lastGatesShort);
				if (maxGates >= 3)
					CandleOutlineBrush = strongSignalBrush;
				else if (lastGate1Long || lastGate1Short)
					CandleOutlineBrush = priceGateBrush;
				else if (lastGate4)
					CandleOutlineBrush = volumeGateBrush;
				else
					CandleOutlineBrush = Close[0] >= Open[0] ? bullishBarBrush : bearishBarBrush;
			}

			// Gate labels on trade signals
			if (ShowGateLabels)
			{
				if (lastLongOk)
				{
					Draw.Text(this, "GL" + CurrentBar, true, lastGatesLong + "G\u2191",
						0, Low[0] - 4 * TickSize,
						0, Brushes.Black,
						new Gui.Tools.SimpleFont("Arial", 8),
						TextAlignment.Center, Brushes.Transparent, Brushes.Transparent, 0);
				}
				else if (lastShortOk)
				{
					Draw.Text(this, "GL" + CurrentBar, true, lastGatesShort + "G\u2193",
						0, High[0] + 4 * TickSize,
						0, Brushes.Black,
						new Gui.Tools.SimpleFont("Arial", 8),
						TextAlignment.Center, Brushes.Transparent, Brushes.Transparent, 0);
				}
			}

			// Status overlay
			if (ShowStatusOverlay)
			{
				string instrName = Instrument.MasterInstrument.Name;

				string signalLine;
				if (lastLongOk)
					signalLine = "\u25b2 LONG SIGNAL (" + lastGatesLong + "/4 gates)";
				else if (lastShortOk)
					signalLine = "\u25bc SHORT SIGNAL (" + lastGatesShort + "/4 gates)";
				else
					signalLine = "\u25cf NO SIGNAL (" + lastGatesLong + " long, " + lastGatesShort + " short)";

				string ck = "\u2713";
				string ex = "\u2717";

				string g1L = lastGate1Long ? ck : ex;
				string g2L = lastGate2 ? ck : ex;
				string g3L = lastGate3Long ? ck : ex;
				string g4L = lastGate4 ? ck : ex;

				string g1S = lastGate1Short ? ck : ex;
				string g2S = lastGate2 ? ck : ex;
				string g3S = lastGate3Short ? ck : ex;
				string g4S = lastGate4 ? ck : ex;

				string posLine;
				if (Position.MarketPosition == MarketPosition.Long)
					posLine = "LONG \u2014 in position";
				else if (Position.MarketPosition == MarketPosition.Short)
					posLine = "SHORT \u2014 in position";
				else
					posLine = "FLAT \u2014 waiting";

				string dipLine = "";
				if (EnableDipScalp)
				{
					string dipPos = isDipScalpPosition ? "DIP LONG" : (dipPendingOrder != null ? "DIP PENDING" : "DIP FLAT");
					dipLine = "\nDIP SCALP: " + (dipSignalLong ? "SIGNAL" : "---") + " | " + dipPos;
				}

				string overlay =
					"Strategy108 - " + instrName + "\n" +
					signalLine + "\n" +
					"GATE".PadRight(18) + "LONG  SHORT\n" +
					"  1.Error Detect".PadRight(18) + g1L + "     " + g1S + "\n" +
					"  2.Thermodynamic".PadRight(18) + g2L + "     " + g2S + "\n" +
					"  3.Momentum".PadRight(18) + g3L + "     " + g3S + "\n" +
					"  4.Confirmation".PadRight(18) + g4L + "     " + g4S + "\n" +
					"GATES".PadRight(18) + lastGatesLong + "/4   " + lastGatesShort + "/4\n" +
					posLine + dipLine + "\n" +
					"Streak: " + consecutiveWins + "W " + consecutiveLosses + "L | Trades: " + signalsThisSession;

				Draw.TextFixed(this, "StatusOverlay", overlay, TextPosition.TopRight,
					Brushes.Black,
					new Gui.Tools.SimpleFont("Consolas", 11),
					Brushes.Transparent, overlayBgBrush, 80);
			}

			// Color legend
			if (ShowColorLegend)
			{
				string legend =
					"BACKGROUND\n" +
					"Green = 3+ gates long\n" +
					"Red   = 3+ gates short\n" +
					"Clear = Gates not aligned\n" +
					"Blue  = Warmup\n\n" +
					"BARS\n" +
					"Green = Up candle (close >= open)\n" +
					"Red   = Down candle (close < open)\n\n" +
					"MARKERS\n" +
					"Up arrow   = Long entry\n" +
					"Down arrow = Short entry\n" +
					"Diamond    = Exit (green=win, red=loss)\n" +
					"Label      = Gate count + direction";

				Draw.TextFixed(this, "Legend", legend, TextPosition.BottomLeft,
					Brushes.Black,
					new Gui.Tools.SimpleFont("Arial", 11),
					Brushes.Transparent, overlayBgBrush, 5);
			}
		}

		#endregion

		#region Properties

		[NinjaScriptProperty]
		[Range(0.0, double.MaxValue)]
		[Display(Name = "ZeroRangeCompressionRatio", Order = 1, GroupName = "0. Optimized version")]
		public double ZeroRangeCompressionRatio { get; set; }

		[NinjaScriptProperty]
		[Range(0, 1440)]
		[Display(Name = "DipBreakevenMinutes", Order = 2, GroupName = "0. Optimized version")]
		public int DipBreakevenMinutes { get; set; }

		// ===== 0. Time Gate (Enhanced) =====
		[NinjaScriptProperty]
		[Display(Name = "Enable Time Filter", Order = 1, GroupName = "0. Time Gate")]
		public bool EnableTimeFilter { get; set; }

		[NinjaScriptProperty][Range(0, 235959)]
		[Display(Name = "Start Time (HHMMSS, CT)", Order = 2, GroupName = "0. Time Gate")]
		public int StartTime { get; set; }

		[NinjaScriptProperty][Range(0, 235959)]
		[Display(Name = "End Time (HHMMSS, CT)", Order = 3, GroupName = "0. Time Gate")]
		public int EndTime { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "Flatten At Window End", Order = 4, GroupName = "0. Time Gate")]
		public bool FlattenAtWindowEnd { get; set; }


		// ===== GATE 1: Error Detection =====

		[NinjaScriptProperty]
		[Display(Name = "G1 Long Lookback", Description = "Bars for long-side avg range (500 = slow coil detection)", Order = 1, GroupName = "1. Gate: Error Detection")]
		public int G1LongLookback { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "G1 Short Lookback", Description = "Bars for short-side avg range (50 = fast coil detection)", Order = 2, GroupName = "1. Gate: Error Detection")]
		public int G1ShortLookback { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "G1 Threshold", Description = "Max compression ratio (current/avg range). < 0.3 = very compressed.", Order = 3, GroupName = "1. Gate: Error Detection")]
		public double G1Threshold { get; set; }

		// ===== GATE 2: Thermodynamic =====

		[NinjaScriptProperty]
		[Display(Name = "G2 Vol Lookback", Description = "Window for rolling stdev of returns + percentile rank", Order = 1, GroupName = "2. Gate: Thermodynamic")]
		public int G2VolLookback { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "G2 Max Percentile", Description = "Max stdev percentile to pass (50 = bottom half = calm)", Order = 2, GroupName = "2. Gate: Thermodynamic")]
		public int G2MaxPctile { get; set; }

		// ===== GATE 3: Momentum =====

		[NinjaScriptProperty]
		[Display(Name = "G3 Long ROC Period", Description = "Rate of change lookback for longs", Order = 1, GroupName = "3. Gate: Momentum")]
		public int G3LongRocPeriod { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "G3 Long ROC Threshold", Description = "Min ROC % for long entry (0.2 = upward momentum)", Order = 2, GroupName = "3. Gate: Momentum")]
		public double G3LongRocThreshold { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "G3 Short RSI Period", Description = "RSI lookback for shorts", Order = 3, GroupName = "3. Gate: Momentum")]
		public int G3ShortRsiPeriod { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "G3 Short RSI Threshold", Description = "Max RSI for short entry (40 = weakness)", Order = 4, GroupName = "3. Gate: Momentum")]
		public double G3ShortRsiThreshold { get; set; }

		// ===== GATE 4: Confirmation =====

		[NinjaScriptProperty]
		[Display(Name = "G4 OBV SMA Period", Description = "SMA period for OBV", Order = 1, GroupName = "4. Gate: Confirmation")]
		public int G4ObvSmaPeriod { get; set; }

		// ===== CONFIRMATION =====

		[NinjaScriptProperty]
		[Range(2, 4)]
		[Display(Name = "Min Gates Required", Description = "How many of 4 gates must agree (2-4)", Order = 1, GroupName = "5. Confirmation")]
		public int MinGatesRequired { get; set; }

		// ===== DIRECTION & ENTRY =====

		[NinjaScriptProperty]
		[Display(Name = "Enable Longs", Order = 1, GroupName = "6. Direction & Entry")]
		public bool EnableLongs { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "Enable Shorts", Order = 2, GroupName = "6. Direction & Entry")]
		public bool EnableShorts { get; set; }

		[NinjaScriptProperty]
		[Range(1, 200)]
		[Display(Name = "Long Stop (ticks)", Order = 3, GroupName = "6. Direction & Entry")]
		public int LongStopTicks { get; set; }

		[NinjaScriptProperty]
		[Range(1, 200)]
		[Display(Name = "Short Stop (ticks)", Order = 4, GroupName = "6. Direction & Entry")]
		public int ShortStopTicks { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "Long Limit Offset (ticks)", Description = "Limit order offset for longs. Wider = buy cheaper but miss more. 0=market.", Order = 5, GroupName = "6. Direction & Entry")]
		public int LongLimitOffsetTicks { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "Short Limit Offset (ticks)", Description = "Limit order offset for shorts. Tighter = get in faster. 0=market.", Order = 6, GroupName = "6. Direction & Entry")]
		public int ShortLimitOffsetTicks { get; set; }

		[NinjaScriptProperty]
		[Range(1, 100)]
		[Display(Name = "Long Cancel Bars", Description = "Cancel unfilled long limit after N bars. More patience for wider offsets.", Order = 7, GroupName = "6. Direction & Entry")]
		public int LongCancelBars { get; set; }

		[NinjaScriptProperty]
		[Range(1, 100)]
		[Display(Name = "Short Cancel Bars", Description = "Cancel unfilled short limit after N bars. Less patience for tight offsets.", Order = 8, GroupName = "6. Direction & Entry")]
		public int ShortCancelBars { get; set; }

		// ===== EXIT MANAGEMENT =====

		[NinjaScriptProperty]
		[Range(0, 1440)]
		[Display(Name = "Max Hold Minutes", Description = "Force exit after N minutes (0=disabled)", Order = 1, GroupName = "7. Exit Management")]
		public int MaxHoldMinutes { get; set; }

		[NinjaScriptProperty]
		[Range(0, 1440)]
		[Display(Name = "Breakeven Minutes", Description = "Exit at market if losing after N minutes. 0=disabled.", Order = 2, GroupName = "7. Exit Management")]
		public int BreakevenMinutes { get; set; }

		[NinjaScriptProperty]
		[Range(1, 100)]
		[Display(Name = "Contracts", Order = 3, GroupName = "7. Exit Management")]
		public int Contracts { get; set; }

		// ===== DIP SCALP =====

		[NinjaScriptProperty]
		[Display(Name = "Enable Dip Scalp", Description = "LONG near session low. Limit buy below close.", Order = 1, GroupName = "8. Dip Scalp")]
		public bool EnableDipScalp { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100.0)]
		[Display(Name = "Near Session Low (pts)", Description = "Close must be within N pts of session low. 0=disabled.", Order = 2, GroupName = "8. Dip Scalp")]
		public double DipNearLowPts { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "Limit Offset (ticks)", Description = "Limit buy N ticks below close. 0=market order.", Order = 3, GroupName = "8. Dip Scalp")]
		public int DipLimitOffset { get; set; }

		[NinjaScriptProperty]
		[Range(1, 100)]
		[Display(Name = "Cancel After Bars", Order = 4, GroupName = "8. Dip Scalp")]
		public int DipCancelBars { get; set; }

		[NinjaScriptProperty]
		[Range(1, 200)]
		[Display(Name = "Dip Stop (ticks)", Order = 5, GroupName = "8. Dip Scalp")]
		public int DipStopTicks { get; set; }

		[NinjaScriptProperty]
		[Range(1, 200)]
		[Display(Name = "Dip Target (ticks)", Order = 6, GroupName = "8. Dip Scalp")]
		public int DipTargetTicks { get; set; }

		[NinjaScriptProperty]
		[Range(1, 1440)]
		[Display(Name = "Dip Max Hold Min", Order = 7, GroupName = "8. Dip Scalp")]
		public int DipMaxHoldMinutes { get; set; }

		// ===== VISUALS =====

		[NinjaScriptProperty]
		[Display(Name = "Show Entry Arrows", GroupName = "9. Visuals", Order = 0)]
		public bool ShowEntryArrows { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "Show Gate Colors on Bars", GroupName = "9. Visuals", Order = 1)]
		public bool ShowGateOnBars { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "Show Status Overlay", GroupName = "9. Visuals", Order = 2)]
		public bool ShowStatusOverlay { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "Show Color Legend", GroupName = "9. Visuals", Order = 3)]
		public bool ShowColorLegend { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "Show Hour Background", GroupName = "9. Visuals", Order = 4)]
		public bool ShowHourBackground { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "Show Gate Labels", GroupName = "9. Visuals", Order = 5)]
		public bool ShowGateLabels { get; set; }

		#endregion
	}
}
