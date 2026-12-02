using System;
using System.Collections.Generic;

namespace NinjaTrader.NinjaScript.AddOns.AtsWork
{
    public struct VolumeEstimate
    {
        public double Forecast, SigmaTicks;
        public bool Fast;
        public bool FastVolatilityKnown { get { return SigmaTicks >= 1; } }
    }

    // A separate instance belongs to each outright expiry. Never mix sessions from
    // different templates or clocks. Synchronize externally if callbacks can overlap.
    public sealed class VolumeProfile
    {
        private const int Lookback = 20;
        private sealed class Session : Dictionary<int, (long Volume, double Variance)> { }
        // Equal scheduled start time and duration distinguish shortened sessions.
        private readonly Dictionary<Tuple<TimeSpan, TimeSpan>, SortedList<DateTime, Session>> history =
            new Dictionary<Tuple<TimeSpan, TimeSpan>, SortedList<DateTime, Session>>();

        public void CompleteMinute(DateTime start, DateTime end, DateTime minute, long volume) =>
            CompleteMinute(start, end, minute, volume, double.NaN, double.NaN, double.NaN, double.NaN, double.NaN);

        public void CompleteMinute(DateTime start, DateTime end, DateTime minute, long volume,
            double open, double high, double low, double close, double tickSize)
        {
            int slot = Slot(start, end, minute);
            if (slot < 0 || volume < 0) return;
            var key = Tuple.Create(start.TimeOfDay, end - start);
            if (!history.TryGetValue(key, out var sessions))
            {
                sessions = new SortedList<DateTime, Session>();
                history.Add(key, sessions);
            }
            if (!sessions.TryGetValue(start, out var session))
            {
                if (sessions.Count >= Lookback + 1 && start < sessions.Keys[0]) return;
                session = new Session();
                sessions.Add(start, session);
                if (sessions.Count > Lookback + 1) sessions.RemoveAt(0);
            }
            double range = double.NaN;
            if (tickSize > 0 && high >= Math.Max(open, close) && low <= Math.Min(open, close))
            {
                range = Math.Max((high - low) / (1.6651092223153954 * tickSize), Math.Abs(close - open) / tickSize);
                if (double.IsInfinity(range)) range = double.NaN;
            }
            session[slot] = (volume, range * range);
        }

        public double Forecast(DateTime start, DateTime end, DateTime minute) =>
            Estimate(start, end, minute).Forecast;

        // cashBoundaryFast represents the five-minute open/close windows of the
        // actual cash calendar in this clock. Session reopen is known independently.
        public VolumeEstimate Estimate(DateTime start, DateTime end, DateTime minute, bool cashBoundaryFast = false)
        {
            int slot = Slot(start, end, minute);
            var result = new VolumeEstimate {
                Forecast = -1, SigmaTicks = double.NaN,
                Fast = cashBoundaryFast || (slot >= 0 && slot < 5)
            };
            if (slot < 0) return result;
            if (!history.TryGetValue(Tuple.Create(start.TimeOfDay, end - start), out var sessions)) return result;
            int cursor = sessions.Count;
            while (cursor > 0 && sessions.Keys[cursor - 1] >= start) cursor--;
            if (cursor < Lookback) return result;
            var volumes = new double[Lookback];

            bool Profile(int index, out double median, out double variance)
            {
                median = -1;
                variance = 0;
                for (int i = 0; i < Lookback; i++)
                {
                    if (!sessions.Values[cursor - Lookback + i].TryGetValue(index, out var bar)) return false;
                    volumes[i] = bar.Volume;
                    variance += bar.Variance;
                }
                Array.Sort(volumes);
                median = (volumes[Lookback / 2 - 1] + volumes[Lookback / 2]) / 2;
                variance /= Lookback;
                return true;
            }

            if (!Profile(slot, out result.Forecast, out double baseline)) return result;
            result.SigmaTicks = Math.Max(1, Math.Sqrt(baseline));
            if (slot < 5 || !sessions.TryGetValue(start, out var current)) return result;
            double volume = 0, normalVolume = 0, varianceSum = 0, normalVariance = 0;
            for (int j = slot - 5; j < slot; j++)
            {
                if (!current.TryGetValue(j, out var bar) || !Profile(j, out var usual, out var variance)) return result;
                volume += bar.Volume;
                normalVolume += usual;
                varianceSum += bar.Variance;
                normalVariance += variance;
            }
            if (normalVolume > 0) result.Forecast *= Math.Min(1, volume / normalVolume);
            if (normalVariance > 0 && !double.IsNaN(varianceSum))
            {
                double ratio = Math.Max(1, Math.Sqrt(varianceSum / normalVariance));
                result.SigmaTicks *= ratio;
                result.Fast |= ratio >= 2;
            }
            return result;
        }

        private static int Slot(DateTime start, DateTime end, DateTime minute) =>
            minute >= start && minute < end && start.Ticks % TimeSpan.TicksPerMinute == 0
            ? (int)((minute.Ticks - start.Ticks) / TimeSpan.TicksPerMinute) : -1;
    }
}
