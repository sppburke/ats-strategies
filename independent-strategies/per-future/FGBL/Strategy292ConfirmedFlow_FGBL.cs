// Generated per-future strategy: Strategy292ConfirmedFlow_FGBL
// EUREX DST WARNING. Fixed Central-clock hours shift relative to the exchange in mismatch weeks. No matched exchange-clock replay is available on the same sessions.
// not recommended, not in the basket
// Future: FGBL (Eurex)
// Study: "Six published rules addendum" (2026-12-13)
// Source: Strategy292ConfirmedFlow (independent-strategies/published-rules/Strategy292ConfirmedFlow.cs)
// Source SHA-256: 429405fc16d5b2d3b173fcf56e8f915f988bab191bb0de49787848d5d2abd0e5
// Source set SHA-256: 21995e29c7a7a544f71d1a78563b3800b70527f652160b2439bc3c4d9c7be08a
// Bar series: "1 Minute (<Use instrument settings>)"
// Statistics are from the verified full-history screening grid.
// NinjaTrader's continuous futures prices are back-adjusted for every market. Absolute price levels are shifted, which can affect percentage-of-price filters. The study excludes any session with a minute low at or below zero and any trade entered in one. On CL this removes 218 sessions from 2020-03-06 through 2021-01-08, when NinjaTrader could refuse stops or targets at non-positive prices.
// The author published these rules. This study screened settings on data through December 2026.
// Fill resolution Standard
// Tick Replay off
// Analyzer slippage 0 ticks
// Limit fills require trade-through
// Analyzer commissions off
// Trading hours <Use instrument settings>
// Instrument FGBL 03-27
// Installed DLL SHA-256: 95d82e680ce5c4c8af7b6ed5a651a64f92167210640076a7d19b67cf8e40e59e
// Finalist or screening score: -22.98250900748751
// Sessions: 1935
// Trades: 8791
// Net P&L (USD): -248341.91499999998
// Net USD/day: -128.34207493540052
// Annual return on 3× initial margin (%): -495.9258781418143
// Full-history in-sample Sharpe: -17.16450059434074
// 2024 onward in-sample Sharpe: -26.466064923379566
// 2025–2026 in-sample Sharpe (full-history run slice): -28.60005371926801
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): n/a
// Max drawdown USD: 248341.91500000053
// Calmar: -0.1302325581395346
// Gross win rate (%): 29.4278239108178800
// Net win rate (%): 17.8364236150608600
// Trades/year: 1144.874418604651
// Average holding time (min): 5.5433966556705725
// Worst day USD: -318.86499999999995
// Worst day date: 2023-03-16
// Capacity contracts: 6

// SPDX-License-Identifier: 0BSD
// Independent interpretation of the published Strategy 292 idea.
// Source: content/strategy-descriptions/2026-12-04-navier-stokes-update-is-the-singularity/index.md:139,151.
// The post specifies one-minute 210A entries confirmed by longer-timeframe flow.
// This file uses the confirmation interval and window selected for its future.
// Session resets and gap handling are independent choices. The author's confirmation settings are unpublished.
// Compile together with independent-strategies/Strategy210AIndep.cs.
// Use one-minute Last bars on this file's future, with Calculate.OnBarClose and a trading-hours template.
// The entry window uses the NinjaTrader platform clock.

using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Data;

using NinjaTrader.NinjaScript.Strategies;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy292ConfirmedFlow_FGBL : Strategy210AIndep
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
                Name = "Strategy292ConfirmedFlow_FGBL";
                Description = "Independent 210A entries with completed higher-timeframe flow confirmation.";
                ConfirmationMinutes = 10;
                ConfirmationWindow = 6;
                MinimumStopPoints = 0.01d;
                OrderQuantity = 1;
                Window = 8;
                LaminarRe = 99;
                TurbulentRe = 199;
                MinFlowAtr = 0.55d;
                MaxFlowAtr = 1.5d;
                StopAtrMult = 1.5d;
                TargetAtrMult = 4d;
                DailyLossLimit = 61.61d;
                MaxTradesPerDay = 6;
                StartTime = 20500;
                EndTime = 82500;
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
