// SPDX-License-Identifier: 0BSD
// Independent interpretation of the published Strategy 292 idea.
// Source: content/strategy-descriptions/2026-12-04-navier-stokes-update-is-the-singularity/index.md:139,151.
// The post specifies one-minute 210A entries confirmed by longer-timeframe flow.
// The 15-minute horizon, eight-bar displacement, session reset, and gap policy below
// are independent choices. The author's confirmation settings are unpublished.
// Compile together with independent-strategies/Strategy210AIndep.cs.
// Primary data: NQ, one-minute Last bars, Calculate.OnBarClose, with a trading-hours template.
// Time inputs retain the base class's platform-clock settings.

using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Data;

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy292ConfirmedFlow : Strategy210AIndep
    {
        private SessionIterator sessions;
        private Queue<double> confirmationCloses;
        private DateTime sessionBegin;
        private DateTime sessionEnd;
        private DateTime bucketEnd;
        private DateTime lastPrimaryTime;
        private DateTime pendingTime;
        private int minutesInBucket;
        private int confirmedDirection;
        private int pendingDirection;

        protected override void OnStateChange()
        {
            base.OnStateChange();
            if (State == State.SetDefaults)
            {
                Name = "Strategy292ConfirmedFlow";
                Description = "Independent 210A entries with completed higher-timeframe flow confirmation.";
                ConfirmationMinutes = 15;
                ConfirmationWindow = 8;
                MinimumStopPoints = 1.0;
                OrderQuantity = 1;
            }
            else if (State == State.DataLoaded)
            {
                if (BarsPeriod.BarsPeriodType != BarsPeriodType.Minute || BarsPeriod.Value != 1
                    || Calculate != Calculate.OnBarClose)
                    throw new InvalidOperationException("Strategy292ConfirmedFlow requires one-minute bars and Calculate.OnBarClose.");
                if (ConfirmationMinutes < 2 || ConfirmationMinutes > 240
                    || ConfirmationWindow < 1 || ConfirmationWindow > 256)
                    throw new InvalidOperationException("ConfirmationMinutes must be 2–240 and ConfirmationWindow must be 1–256.");

                sessions = new SessionIterator(Bars);
                confirmationCloses = new Queue<double>(ConfirmationWindow + 1);
                sessionBegin = DateTime.MinValue;
                sessionEnd = DateTime.MinValue;
                bucketEnd = DateTime.MinValue;
                lastPrimaryTime = DateTime.MinValue;
                ResetConfirmation();
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0)
                return;

            UpdateConfirmation(Time[0], Close[0]);
            base.OnBarUpdate();
        }

        protected override double MinimumStopDistance { get { return MinimumStopPoints; } }
        protected override int EntryQuantity { get { return OrderQuantity; } }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "MinimumStopPoints", GroupName = "Parameters", Order = 10)]
        public double MinimumStopPoints { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "OrderQuantity", GroupName = "Parameters", Order = 11)]
        public int OrderQuantity { get; set; }

        protected override bool AllowEntry(double displacement)
        {
            return confirmedDirection != 0 && Math.Sign(displacement) == confirmedDirection;
        }

        private void UpdateConfirmation(DateTime time, double close)
        {
            // Aggregate completed primary minutes, avoiding a dynamically configured
            // AddDataSeries period. Buckets follow the active trading-hours session.
            if (lastPrimaryTime == DateTime.MinValue || Bars.IsFirstBarOfSession || time > sessionEnd)
            {
                sessions.GetNextSession(time, true);
                sessionBegin = sessions.ActualSessionBegin;
                sessionEnd = sessions.ActualSessionEnd;
                bucketEnd = DateTime.MinValue;
                lastPrimaryTime = DateTime.MinValue;
                ResetConfirmation();
            }
            if (lastPrimaryTime != DateTime.MinValue && time != lastPrimaryTime.AddMinutes(1))
            {
                bucketEnd = DateTime.MinValue;
                ResetConfirmation();
            }

            // Publish a completed higher bar only at a strictly later primary timestamp.
            // At the boundary itself, the preceding higher-bar direction remains in force.
            if (pendingTime != DateTime.MinValue && pendingTime < time)
            {
                confirmedDirection = pendingDirection;
                pendingTime = DateTime.MinValue;
            }

            long elapsedTicks = time.Ticks - sessionBegin.Ticks;
            lastPrimaryTime = time;
            if (elapsedTicks <= 0 || elapsedTicks % TimeSpan.TicksPerMinute != 0)
            {
                ResetConfirmation();
                return;
            }

            long periodTicks = ConfirmationMinutes * TimeSpan.TicksPerMinute;
            DateTime end = sessionBegin.AddTicks(((elapsedTicks - 1) / periodTicks + 1) * periodTicks);
            if (end != bucketEnd)
            {
                bucketEnd = end;
                minutesInBucket = 0;
            }
            minutesInBucket++;
            if (time != bucketEnd || minutesInBucket != ConfirmationMinutes)
                return;

            confirmationCloses.Enqueue(close);
            if (confirmationCloses.Count > ConfirmationWindow + 1)
                confirmationCloses.Dequeue();
            if (confirmationCloses.Count == ConfirmationWindow + 1)
            {
                pendingDirection = Math.Sign(close - confirmationCloses.Peek());
                pendingTime = time;
            }
        }

        private void ResetConfirmation()
        {
            confirmationCloses.Clear();
            minutesInBucket = 0;
            confirmedDirection = 0;
            pendingDirection = 0;
            pendingTime = DateTime.MinValue;
        }

        [NinjaScriptProperty]
        [Range(2, 240)]
        [Display(Name = "Confirmation minutes", GroupName = "Confirmation", Order = 0,
            Description = "Length of each completed confirmation bar, aggregated from primary one-minute bars.")]
        public int ConfirmationMinutes { get; set; }

        [NinjaScriptProperty]
        [Range(1, 256)]
        [Display(Name = "Confirmation window", GroupName = "Confirmation", Order = 1,
            Description = "Number of completed confirmation bars over which close-to-close direction is measured.")]
        public int ConfirmationWindow { get; set; }
    }
}
