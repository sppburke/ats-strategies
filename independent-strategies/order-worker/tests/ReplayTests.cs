using System;
using System.Globalization;
using System.IO;
using System.Linq;
using NinjaTrader.NinjaScript.AddOns.AtsWork;

internal static class ReplayTests
{
    public static void Run()
    {
        var path = Path.Combine(AppContext.BaseDirectory, "replay_fixture.csv");
        var rows = File.ReadAllLines(path).Skip(1).Select(line => line.Split(',')).ToArray();
        Check.Equal(84, rows.Length, "reference minute count");
        foreach (var scenario in rows.GroupBy(row => row[0]))
        {
            var fields = scenario.First();
            var start = new DateTime(2026, 1, 12, 10, 0, 0);
            var end = start.AddMinutes(Integer(fields[5]));
            int horizon = Integer(fields[2]);
            var settings = BookSettings.ForRoot(fields[3] == "0.03" ? "NQ" : "ES");
            settings.Instrument = settings.Root + " 03-26";
            settings.WorkedShare = Number(fields[3]);
            settings.InstantShare = Number(fields[4]);
            int slices = Integer(fields[12]);
            settings.SliceSeconds = 60 / slices;
            var book = new Book(settings, 0);
            var route = book.Add(new RouteSettings {
                Id = "fixture", Multiplier = Integer(fields[1]), EntryMinutes = horizon, ExitMinutes = horizon,
                WorkedShare = settings.WorkedShare, InstantShare = settings.InstantShare
            });
            int ledger = 0;
            foreach (var row in scenario)
            {
                var now = start.AddMinutes(Integer(row[6]));
                var frame = new Frame {
                    Now = now, LastTick = now, SessionStart = start, SessionEnd = end,
                    Forecast = Number(row[9]), Bid = 99.75, Ask = 100.25, Connected = true
                };
                book.Market = frame;
                book.Signal("fixture", Integer(row[7]), 100, (ExitKind)Enum.Parse(typeof(ExitKind), row[8]),
                    0, now, !route.Seen);
                int child = 0;
                for (int slice = 1; slice <= slices; slice++)
                {
                    // Release each slice after its known fraction of the listed prints. Never
                    // feed the completed minute's volume to a slice earlier in the minute.
                    frame.Now = now.AddSeconds(slice * settings.SliceSeconds - 1);
                    frame.LastTick = frame.Now;
                    frame.Realized = Math.Floor(Number(row[10]) * slice / slices);
                    foreach (var command in book.Step(frame))
                    {
                        Check.Equal(ActionKind.Submit, command.Action, "unexpected cancel in synchronous-fill fixture");
                        child += command.SignedQuantity;
                        book.OrderUpdate(command.OrderId, Answer.Filled, Math.Abs(command.SignedQuantity), 100, frame.Now);
                    }
                }
                int expected = Integer(row[11]);
                Check.Equal(expected, child, scenario.Key + " minute " + row[6] + " signed child");
                ledger += expected;
                Check.Equal(ledger, route.Virtual, scenario.Key + " ledger");
                book.Reconcile(ledger, frame.Now);
                Check.True(!book.Blocked, scenario.Key + " halted " + book.Alarm);
            }
            Check.Equal(0, ledger, scenario.Key + " flat at the end of reference trace");
        }
    }

    public static void Volume()
    {
        var profile = new VolumeProfile();
        var today = new DateTime(2026, 1, 22, 17, 0, 0);
        var end = today.AddHours(23);
        for (int day = 20; day > 0; day--)
        {
            var start = today.AddDays(-day);
            for (int minute = 0; minute <= 7; minute++)
            {
                if (day == 1 && minute == 7) continue; // An outage isn't a zero.
                profile.CompleteMinute(start, start.AddHours(23), start.AddMinutes(minute),
                    minute == 6 ? 0 : day == 20 ? 100000 : 1000, 100, 100.25, 100, 100.25, .25);
            }
            if (day == 2) Check.Equal(-1d, profile.Forecast(today, end, today), "19 sessions is insufficient");
        }
        Check.Equal(-1d, profile.Forecast(today, end.AddHours(-1), today), "short day has a separate profile");
        Check.Equal(-1d, profile.Forecast(today, end, today.AddMinutes(7)), "sparse slot falls back");
        Check.Equal(0d, profile.Forecast(today, end, today.AddMinutes(6)), "supported zero remains zero");
        Check.Equal(1000d, profile.Forecast(today, end, today), "first minute median ignores outlier");
        Check.True(profile.Estimate(today, end, today.AddMinutes(4)).Fast, "five fast reopen minutes");
        for (int m = 0; m < 5; m++)
        {
            if (m != 3)
                profile.CompleteMinute(today, end, today.AddMinutes(m), 500, 100, 100.75, 100, 100.75, .25);
        }
        Check.Equal(1000d, profile.Forecast(today, end, today.AddMinutes(5)), "gap resets throttle");
        profile.CompleteMinute(today, end, today.AddMinutes(3), 500, 100, 100.75, 100, 100.75, .25);
        profile.CompleteMinute(today, end, today.AddMinutes(5), 1000000); // Future to the tested decision.
        var estimate = profile.Estimate(today, end, today.AddMinutes(5));
        Check.Equal(500d, estimate.Forecast, "five completed volumes only");
        Check.Equal(3d, estimate.SigmaTicks, "range proxy and trailing volatility increase");
        Check.True(estimate.Fast && estimate.FastVolatilityKnown, "trailing volatility fast threshold");
        for (int m = 0; m < 5; m++)
            profile.CompleteMinute(today, end, today.AddMinutes(m), 1000000, 100, 100.25, 100, 100.25, .25);
        estimate = profile.Estimate(today, end, today.AddMinutes(5));
        Check.Equal(1000d, estimate.Forecast, "volume burst cannot increase forecast");
        Check.True(!estimate.Fast, "normal after fast window");
        Check.True(profile.Estimate(today, end, today.AddMinutes(5), true).Fast, "external cash window");
    }

    private static double Number(string text) { return double.Parse(text, CultureInfo.InvariantCulture); }
    private static int Integer(string text) { return int.Parse(text, CultureInfo.InvariantCulture); }
}
