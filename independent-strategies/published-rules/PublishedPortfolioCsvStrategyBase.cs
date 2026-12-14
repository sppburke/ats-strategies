// SPDX-License-Identifier: 0BSD
// Independent implementations of the published December 6, 2026 array ideas.
// Compile this helper together with its four Strategy*.cs subclasses.
// This is a fixed historical-input workflow, not the publisher's signal service.
// CSV: hour_end_utc,portfolio_pnl,cl_pnl
// Every row reports a completed UTC clock hour. A reported zero must be explicit;
// an absent hour or empty CL cell is never synthesized as zero.
using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using System.Globalization;
using System.IO;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;

namespace NinjaTrader.NinjaScript.Strategies
{
    public abstract class PublishedPortfolioCsvStrategyBase : Strategy
    {
        private const string LongEntry = "PortfolioLong";
        private const string ShortEntry = "PortfolioShort";
        private const string LongExit = "PortfolioFlatLong";
        private const string ShortExit = "PortfolioFlatShort";
        private PublishedHourlyPnl input;
        private TimeZoneInfo platformZone;
        private SessionIterator sessions;
        private bool sessionReady;
        private bool ready;
        private int desiredDirection;
        private Order pendingEntry;
        private Order pendingExit;
        private bool submittingEntry;
        private bool submittingExit;

        protected abstract string ReferenceInstrument { get; }
        private bool OnReferenceInstrument { get { return Instrument.MasterInstrument.Name == ReferenceInstrument; } }

        protected abstract void SetRuleDefaults();
        protected abstract bool RuleSettingsValid();
        protected abstract bool TryGetRuleSignal(int row, DateTime utcHourEnd,
            bool allowNewPosition, out int signal);
        protected virtual void ResetRuleState() { }

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = GetType().Name;
                Description = "Independent hourly portfolio rule using a fixed local CSV; not an exact ATS replica.";
                Calculate = Calculate.OnBarClose;
                BarsRequiredToTrade = 0;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                StartBehavior = StartBehavior.WaitUntilFlat;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                TimeInForce = TimeInForce.Gtc;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                IsInstantiatedOnEachOptimizationIteration = true;
                InputCsvPath = "";
                ContractsPerEntry = 1;
                MaxContracts = 1;
                SetRuleDefaults();
            }
            else if (State == State.Configure)
            {
                // Each hourly entry adds at most ContractsPerEntry contracts.
                EntriesPerDirection = Math.Max(1, MaxContracts);
            }
            else if (State == State.DataLoaded)
            {
                ready = false;
                sessionReady = false;
                desiredDirection = 0;
                pendingEntry = null;
                pendingExit = null;
                submittingEntry = submittingExit = false;
                ResetRuleState();
                if (Calculate != Calculate.OnBarClose || BarsPeriod.BarsPeriodType != BarsPeriodType.Minute
                    || BarsPeriod.Value != 60
                    || MaxContracts < 1 || MaxContracts > 1000
                    || ContractsPerEntry < 1 || ContractsPerEntry > 1000 || !RuleSettingsValid())
                {
                    throw new InvalidOperationException(Name + ": requires valid settings and 60-minute bars.");
                }
                try
                {
                    platformZone = NinjaTrader.Core.Globals.GeneralOptions.TimeZoneInfo;
                    sessions = new SessionIterator(Bars);
                    input = PublishedHourlyPnl.Load(InputCsvPath);
                    if (platformZone == null)
                        throw new InvalidOperationException("NinjaTrader platform time zone unavailable.");
                    ready = true;
                }
                catch (Exception error)
                {
                    // Missing/malformed inputs must fail the Analyzer job, not masquerade
                    // as a successfully screened zero-trade strategy.
                    throw new InvalidOperationException(Name + ": cannot load fixed hourly input ("
                        + error.GetType().Name + ").", error);
                }
            }
            else if (State == State.Realtime)
            {
                // Historical order handles cannot be cancelled directly once NT
                // transitions an active strategy to live processing.
                if (pendingEntry != null && !Terminal(pendingEntry.OrderState))
                    pendingEntry = GetRealtimeOrder(pendingEntry);
                if (pendingExit != null && !Terminal(pendingExit.OrderState))
                    pendingExit = GetRealtimeOrder(pendingExit);
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || CurrentBar < 0)
                return;

            DateTime utcEnd;
            int row;
            int signal;
            bool allowEntry = !Bars.IsLastBarOfSession;
            // Partial or non-UTC-aligned session bars carry no hourly observation.
            // Preserve trained rewards across session gaps, but never issue a new signal.
            if (!ready || !TryBarEndUtc(out utcEnd))
            {
                // The published reference implementation cleared adaptive state
                // on an invalid/partial hour. Keep that behavior on its market.
                if (OnReferenceInstrument)
                    ResetRuleState();
                ApplyDirection(0);
                return;
            }
            if (!input.TryFind(utcEnd, out row)
                || !TryGetRuleSignal(row, utcEnd, allowEntry, out signal))
            {
                ResetRuleState();
                ApplyDirection(0);
                return;
            }
            ApplyDirection(allowEntry ? signal : 0);
        }

        private bool TryBarEndUtc(out DateTime utcEnd)
        {
            utcEnd = DateTime.MinValue;
            try
            {
                if (!TryPlatformUtc(Time[0], out utcEnd) || !IsWholeUtcHour(utcEnd))
                    return false;
                if (!sessionReady || Bars.IsFirstBarOfSession || Time[0] > sessions.ActualSessionEnd)
                {
                    sessions.GetNextSession(Time[0], true);
                    sessionReady = true;
                }
                DateTime begin;
                DateTime end;
                if (!TryPlatformUtc(sessions.ActualSessionBegin, out begin)
                    || !TryPlatformUtc(sessions.ActualSessionEnd, out end)
                    || !IsWholeUtcHour(begin)
                    || (OnReferenceInstrument && !IsWholeUtcHour(end)))
                    return false;
                // Reject partial session bars and half-hour anchored sessions. A partial
                // terminal bar does not invalidate preceding full UTC hours.
                return utcEnd >= begin.AddHours(1) && utcEnd <= end;
            }
            catch (ArgumentException) { return false; }
        }

        private bool TryPlatformUtc(DateTime local, out DateTime utc)
        {
            utc = DateTime.MinValue;
            local = DateTime.SpecifyKind(local, DateTimeKind.Unspecified);
            // NT's chart clock follows its configured time zone, not the computer's
            // current offset. Ambiguous fall-back/invalid spring-forward labels fail
            // closed rather than choosing an offset; configuring NT in UTC avoids them.
            if (platformZone.IsInvalidTime(local) || platformZone.IsAmbiguousTime(local))
                return false;
            utc = TimeZoneInfo.ConvertTimeToUtc(local, platformZone);
            return true;
        }

        internal static bool IsWholeUtcHour(DateTime value)
        {
            return value.Ticks % TimeSpan.TicksPerHour == 0;
        }

        protected bool TrySum(int row, int hours, bool crudeOnly, out double sum)
        {
            return input.TrySum(row, hours, crudeOnly, out sum);
        }

        protected bool TrySampleDeviation(int row, int hours, bool crudeOnly, out double deviation)
        {
            return input.TrySampleDeviation(row, hours, crudeOnly, out deviation);
        }

        protected static bool Finite(double value)
        {
            return !double.IsNaN(value) && !double.IsInfinity(value);
        }

        protected static int MomentumDirection(double sum, double deviation, int hours, double multiplier)
        {
            double threshold = multiplier * deviation * Math.Sqrt(hours);
            if (!Finite(threshold))
                return 0;
            return sum > threshold ? 1 : sum < -threshold ? -1 : 0;
        }

        private static bool Terminal(OrderState state)
        {
            return state == OrderState.Filled || state == OrderState.Cancelled || state == OrderState.Rejected;
        }

        private void ApplyDirection(int direction)
        {
            desiredDirection = direction;
            if (pendingEntry != null && !Terminal(pendingEntry.OrderState))
            {
                bool pendingLong = pendingEntry.Name == LongEntry;
                if (direction == 0 || (direction > 0) != pendingLong)
                    CancelOrder(pendingEntry);
                if (direction == 0)
                    Flatten();
                return;
            }
            if (direction == 0)
            {
                Flatten();
                return;
            }
            if (submittingEntry || submittingExit || pendingExit != null)
                return;

            bool sameSide = (direction > 0 && Position.MarketPosition == MarketPosition.Long)
                || (direction < 0 && Position.MarketPosition == MarketPosition.Short);
            int room = MaxContracts - (sameSide ? Position.Quantity : 0);
            int quantity = Math.Min(ContractsPerEntry, room);
            if (quantity <= 0)
                return;
            submittingEntry = true;
            try
            {
                // Managed opposite-side entry reverses the existing position. It is
                // deliberately not combined with a separate exit on the same bar.
                if (direction > 0)
                    EnterLong(quantity, LongEntry);
                else
                    EnterShort(quantity, ShortEntry);
            }
            finally { submittingEntry = false; }
        }

        private void Flatten()
        {
            if (pendingExit != null && Terminal(pendingExit.OrderState))
                pendingExit = null;
            if (submittingExit || pendingExit != null || Position.MarketPosition == MarketPosition.Flat)
                return;
            submittingExit = true;
            try
            {
                if (Position.MarketPosition == MarketPosition.Long)
                    ExitLong(LongExit, "");
                else if (Position.MarketPosition == MarketPosition.Short)
                    ExitShort(ShortExit, "");
            }
            finally { submittingExit = false; }
        }

        protected override void OnOrderUpdate(Order order, double limitPrice, double stopPrice,
            int quantity, int filled, double averageFillPrice, OrderState orderState,
            DateTime time, ErrorCode error, string nativeError)
        {
            if (order.Name == LongEntry || order.Name == ShortEntry)
                pendingEntry = Terminal(orderState) ? null : order;
            else if (order.Name == LongExit || order.Name == ShortExit)
                pendingExit = Terminal(orderState) ? null : order;
        }

        protected override void OnExecutionUpdate(Execution execution, string executionId, double price,
            int quantity, MarketPosition marketPosition, string orderId, DateTime time)
        {
            // An entry may fill while its cancellation is in flight. Once input has
            // failed, or direction changed, do not leave that late fill exposed.
            if (execution.Order == null)
                return;
            bool wrongPosition = (Position.MarketPosition == MarketPosition.Long && desiredDirection < 0)
                || (Position.MarketPosition == MarketPosition.Short && desiredDirection > 0);
            if (execution.Order.Name == LongExit || execution.Order.Name == ShortExit)
            {
                // Another entry execution can arrive after an exit was sized but
                // before it filled. Close any residual immediately, not next hour.
                if (Terminal(execution.Order.OrderState))
                    submittingExit = false;
                if (desiredDirection == 0 || wrongPosition)
                    Flatten();
                return;
            }
            if (execution.Order.Name != LongEntry && execution.Order.Name != ShortEntry)
                return;
            int entryDirection = execution.Order.Name == LongEntry ? 1 : -1;
            // A correct managed reversal can partially fill while the old-side
            // position still exists. Do not send a second exit into that reversal.
            if (desiredDirection == 0 || (entryDirection != desiredDirection && wrongPosition))
                Flatten();
        }

        [NinjaScriptProperty]
        [Display(Name = "InputCsvPath", GroupName = "Input", Order = 0)]
        public string InputCsvPath { get; set; }

        [NinjaScriptProperty]
        [Range(1, 1000)]
        [Display(Name = "ContractsPerEntry", GroupName = "Position", Order = 0)]
        public int ContractsPerEntry { get; set; }

        [NinjaScriptProperty]
        [Range(1, 1000)]
        [Display(Name = "MaxContracts", GroupName = "Position", Order = 1)]
        public int MaxContracts { get; set; }
    }

    // Read once per strategy instance/optimization iteration; never refresh a file
    // during a run. Window computations are bounded by the requested lookback;
    // the adaptive strategy never replays all prior candidate trades per bar.
    internal sealed class PublishedHourlyPnl
    {
        private sealed class Row
        {
            internal DateTime End;
            internal double Portfolio;
            internal double Crude;
            internal int PortfolioRun;
            internal int CrudeRun;
        }
        private readonly List<Row> rows = new List<Row>();
        private readonly Dictionary<DateTime, int> index = new Dictionary<DateTime, int>();

        internal static PublishedHourlyPnl Load(string path)
        {
            if (string.IsNullOrWhiteSpace(path))
                throw new FormatException("An input path is required.");
            PublishedHourlyPnl result = new PublishedHourlyPnl();
            using (FileStream stream = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.Read))
            using (StreamReader reader = new StreamReader(stream))
            {
                if (reader.ReadLine() != "hour_end_utc,portfolio_pnl,cl_pnl")
                    throw new FormatException("Wrong CSV header.");
                string line;
                while ((line = reader.ReadLine()) != null)
                {
                    string[] cells = line.Split(',');
                    DateTimeOffset stamp;
                    double portfolio;
                    double crude = 0;
                    string[] formats = { "yyyy-MM-dd'T'HH:mm:ss'Z'", "yyyy-MM-dd'T'HH:mm:ss.FFFFFFF'Z'",
                        "yyyy-MM-dd'T'HH:mm:sszzz", "yyyy-MM-dd'T'HH:mm:ss.FFFFFFFzzz" };
                    if (cells.Length != 3 || !DateTimeOffset.TryParseExact(cells[0].Trim(), formats,
                        CultureInfo.InvariantCulture, DateTimeStyles.AssumeUniversal, out stamp)
                        || stamp.Offset != TimeSpan.Zero
                        || !PublishedPortfolioCsvStrategyBase.IsWholeUtcHour(stamp.UtcDateTime)
                        || !TryNumber(cells[1], out portfolio))
                        throw new FormatException("Invalid hourly row.");
                    bool hasCrude = !string.IsNullOrWhiteSpace(cells[2]);
                    if (hasCrude && !TryNumber(cells[2], out crude))
                        throw new FormatException("Invalid CL value.");
                    Row previous = result.rows.Count == 0 ? null : result.rows[result.rows.Count - 1];
                    if (previous != null && stamp.UtcDateTime <= previous.End)
                        throw new FormatException("Rows must be strictly increasing and unique.");
                    bool consecutive = previous != null && stamp.UtcDateTime - previous.End == TimeSpan.FromHours(1);
                    Row row = new Row { End = stamp.UtcDateTime, Portfolio = portfolio, Crude = crude,
                        PortfolioRun = consecutive ? previous.PortfolioRun + 1 : 1,
                        CrudeRun = hasCrude ? (consecutive ? previous.CrudeRun + 1 : 1) : 0 };
                    result.index.Add(row.End, result.rows.Count);
                    result.rows.Add(row);
                }
            }
            if (result.rows.Count == 0)
                throw new FormatException("The input contains no observations.");
            return result;
        }

        private static bool TryNumber(string text, out double value)
        {
            return double.TryParse(text.Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out value)
                && !double.IsNaN(value) && !double.IsInfinity(value);
        }

        internal bool TryFind(DateTime utc, out int row) { return index.TryGetValue(utc, out row); }

        private bool HasWindow(int row, int hours, bool crudeOnly)
        {
            return row >= 0 && row < rows.Count && hours > 0
                && (crudeOnly ? rows[row].CrudeRun : rows[row].PortfolioRun) >= hours;
        }

        internal bool TrySum(int row, int hours, bool crudeOnly, out double sum)
        {
            sum = 0;
            if (!HasWindow(row, hours, crudeOnly))
                return false;
            for (int i = row - hours + 1; i <= row; ++i)
                sum += crudeOnly ? rows[i].Crude : rows[i].Portfolio;
            return !double.IsNaN(sum) && !double.IsInfinity(sum);
        }

        internal bool TrySampleDeviation(int row, int hours, bool crudeOnly, out double deviation)
        {
            deviation = 0;
            if (hours < 2 || !HasWindow(row, hours, crudeOnly))
                return false;
            // Welford avoids subtracting large, nearly equal prefix sums of squares.
            double mean = 0;
            double m2 = 0;
            int count = 0;
            for (int i = row - hours + 1; i <= row; ++i)
            {
                double value = crudeOnly ? rows[i].Crude : rows[i].Portfolio;
                double delta = value - mean;
                mean += delta / ++count;
                m2 += delta * (value - mean);
            }
            deviation = Math.Sqrt(Math.Max(0, m2 / (hours - 1)));
            return !double.IsNaN(deviation) && !double.IsInfinity(deviation);
        }
    }
}
