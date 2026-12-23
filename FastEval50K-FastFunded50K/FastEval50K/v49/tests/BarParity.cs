// Offline replay against both *unmodified* strategy assemblies and the same NT stub.
// OnBarUpdate drives VorbBar, VBreak2Bar, sizing and slot exits. No signal injection.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text.Json;
using NinjaTrader.Cbi;
using NinjaTrader.Core;
using NinjaTrader.NinjaScript;

sealed class BarParity
{
    const BindingFlags Private = BindingFlags.Instance | BindingFlags.NonPublic;
    const string Marker = "TELEMETRY_V1 ";
    static readonly DateTime Day = new DateTime(2026, 12, 22);
    static readonly Dictionary<string, (string prior, string current)> Builds =
        new Dictionary<string, (string, string)> {
            ["FastEval50K"] = ("v48", "v49"),
            ["FastFunded50K"] = ("v9", "v10"),
            ["FastEval50K_MFFU"] = ("v2", "v3"),
            ["FastFunded50K_MFFU"] = ("v2", "v3")
        };

    // Minutes relative to trading-date midnight CT. -419 is the previous 17:01.
    sealed class Scenario
    {
        public readonly string Name;
        public readonly int Missing, Through, End, OpenEntry, MidEntry;
        public readonly string[] Gaps;
        public Scenario(string name, int missing = -999, int through = -999, string gaps = "",
                        int open = 540, int mid = 690, int end = 960)
        {
            Name = name;
            Missing = missing;
            Through = Math.Max(through, missing);
            Gaps = gaps.Split(' ', StringSplitOptions.RemoveEmptyEntries);
            OpenEntry = open;
            MidEntry = mid;
            End = end;
        }

        public IEnumerable<int> Minutes()
        {
            for (int m = -419; m <= End; ++m)
            {
                if (m >= Missing && m <= Through) continue;
                yield return m;
                if (this == Duplicate && m == 530) yield return m;
            }
        }
    }

    static readonly Scenario Pending = new Scenario("pending breakout", 541, gaps: "VORB:541", open: 0);
    static readonly Scenario Duplicate = new Scenario("duplicate", open: 0);
    static readonly Scenario Incomplete = new Scenario("incomplete at close", 685, gaps: "VORB:685 VBreak2:690", mid: 720);
    static readonly Scenario Skipped = new Scenario("boundary and two skipped buckets", 690, 750,
                                                     "VORB:690 VBreak2:690 VBreak2:720 VBreak2:750", mid: 780);
    static readonly Scenario[] Cases = {
        new Scenario("complete long"),
        new Scenario("complete short"),
        new Scenario("missing reference and invalid start", -419, gaps: "VORB:511 VBreak2:0", open: 0, mid: 0),
        new Scenario("missing first cash bar", 511, gaps: "VORB:511", open: 0),
        new Scenario("during opening range", 518, gaps: "VORB:518", open: 0),
        new Scenario("after opening range", 534, gaps: "VORB:534", open: 0),
        Pending,
        Duplicate,
        new Scenario("missing cash close", 900, gaps: "VORB:900"),
        new Scenario("before bucket window", 570, gaps: "VORB:570"),
        new Scenario("first eligible bucket", 590, gaps: "VORB:590 VBreak2:600"),
        Incomplete,
        new Scenario("missing boundary", 690, gaps: "VORB:690 VBreak2:690", mid: 720),
        Skipped,
        new Scenario("last eligible bucket", 840, gaps: "VORB:840 VBreak2:840"),
        new Scenario("past bucket window", 841, gaps: "VORB:841"),
        new Scenario("shortened", open: 0, mid: 0, end: 735),
        new Scenario("shortened gap", 690, open: 0, mid: 0, end: 735)
    };

    readonly Type type;
    readonly Strategy s;
    readonly Action update;
    readonly string directory;
    readonly List<string> orders = new List<string>();
    readonly List<(int slot, int side, int minute)> signals = new List<(int, int, int)>();
    readonly FieldInfo[] observed;
    int bars;
    T Get<T>(string name) => (T)type.GetField(name, Private).GetValue(s);
    void Call(string name, params object[] args) => type.GetMethod(name, Private).Invoke(s, args);
    void Go(State state) { s.State = state; Call("OnStateChange"); }
    static void Check(bool ok, string why) { if (!ok) throw new Exception(why); }

    BarParity(Type strategy, bool analyzer, DateTime first, DateTime last)
    {
        type = strategy;
        s = (Strategy)Activator.CreateInstance(type);
        update = (Action)type.GetMethod("OnBarUpdate", Private).CreateDelegate(typeof(Action), s);
        observed = ("blocked consumed pendingMinute pendingSide pendingCandle lastCashMinute shortened " +
                    "vbValid vbBucket vbBucketCount vbComplete vbAtr yardstick pos pen pex pType pSide pN pSt pTg x dayPnl")
            .Split(' ').Select(n => type.GetField(n, Private)).ToArray();
        directory = Globals.UserDataDir = Guid.NewGuid().ToString("N");
        Connection.PlaybackConnection = s.Account.Connection;
        Go(State.SetDefaults);
        type.GetProperty("BacktestChain").SetValue(s, analyzer);
        type.GetProperty("ChainStart").SetValue(s, first);
        if (analyzer && type.Name.StartsWith("FastFunded"))
            type.GetProperty("FundedEndDate").SetValue(s, last.ToString("yyyy-MM-dd"));
        Go(State.Configure);
        Go(State.DataLoaded);
        Go(State.Historical);
        s.OnStop = () => orders.Add($"stop {s.Time[0]:O} {s.St:R}");
        s.OnTarget = () => orders.Add($"target {s.Time[0]:O} {s.Tg:R}");
        s.OnEntry = order => {
            int slot = Get<int>("pType"), side = Get<int>("pSide");
            signals.Add((slot, side, (int)s.Time[0].TimeOfDay.TotalMinutes));
            Check(order.OrderAction == (side > 0 ? OrderAction.Buy : OrderAction.SellShort) &&
                  order.Quantity > 0 && order.Quantity == Get<int>("pN") && s.St > 0 && s.Tg > 0 &&
                  s.St == Get<double>("pSt") && s.Tg == Get<double>("pTg"), "invalid bracket or quantity");
            Record("entry", order);
        };
        s.OnExit = order => Record("exit", order);
        s.OnCancel = order => Record("cancel", order);
    }

    void Record(string action, Order order)
    {
        orders.Add($"{s.Time[0]:O} {action} {order.OrderAction} {order.OrderType} {order.Quantity} " +
                   $"{order.Name} {order.FromEntrySignal} {order.OrderId} {order.LimitPrice:R} {order.StopPrice:R}");
    }

    void Fill(Order o, MarketPosition position)
    {
        o.OrderState = OrderState.Filled;
        o.Filled = o.Quantity;
        o.AverageFillPrice = s.Market;
        Call("OnOrderUpdate", o, o.LimitPrice, o.StopPrice, o.Quantity, o.Filled, s.Market,
             o.OrderState, s.Time[0], ErrorCode.NoError, "");
        var e = new Execution { Order = o, Price = s.Market, Quantity = o.Quantity, ExecutionId = "ex" + ++s.Serial };
        Call("OnExecutionUpdate", e, e.ExecutionId, e.Price, e.Quantity, position, o.OrderId, s.Time[0]);
        s.Position.Instrument = s.Instrument;
        s.Position.MarketPosition = position;
        s.Position.Quantity = position == MarketPosition.Flat ? 0 : o.Quantity;
        Call("OnPositionUpdate", s.Position, s.Market, s.Position.Quantity, position);
    }

    void Bar(DateTime date, Scenario scenario, int minute, int side)
    {
        bool weak = scenario == Pending;
        double move = side * (weak ? 60 : 80);
        double width = minute >= 511 && minute <= 525 ? (weak ? 50 : 18) : 1;
        s.Time[0] = s.Account.Connection.Now = date.AddMinutes(minute);
        s.Bars.IsFirstBarOfSession = s.Bars.End.Date != date;
        s.Bars.End = date.AddMinutes(scenario.End);
        s.CurrentBar = bars++;
        s.Bars.Count = bars;
        s.Open[0] = 20000 + (minute > 540 ? move : 0);
        s.Close[0] = s.Market = 20000 + (minute >= 540 ? move : 0);
        s.High[0] = Math.Max(s.Open[0], s.Close[0]) + width;
        s.Low[0] = Math.Min(s.Open[0], s.Close[0]) - width;
        s.Volume[0] = 100;
        int entries = s.Enters, exits = s.Exits;
        update();
        if (s.Enters != entries) Fill(s.E, s.E.OrderAction == OrderAction.Buy ? MarketPosition.Long : MarketPosition.Short);
        if (s.Exits != exits) Fill(s.X, MarketPosition.Flat);
    }

    void Compare(BarParity old, string name)
    {
        for (int i = 0; i < observed.Length; ++i)
        {
            object a = old.observed[i].GetValue(old.s), b = observed[i].GetValue(s);
            bool same = a is double value ? BitConverter.DoubleToInt64Bits(value) == BitConverter.DoubleToInt64Bits((double)b)
                                          : Equals(a, b);
            if (!same) throw new Exception($"{type.Name} {name} {s.Time[0]:O} {observed[i].Name} {a} -> {b}");
        }
    }

    void Finish()
    {
        // The funded Analyzer requires proof the secondary series reached the requested end date.
        s.BarsInProgress = 1;
        s.Time[0] = s.Times[0][0];
        s.High[0] = s.Low[0] = s.Close[0] = s.Market;
        update();
        s.BarsInProgress = 0;
        Go(State.Terminated);
        Check(!Get<bool>("fundedRunFailed") && !s.Log.Any(line => line.Contains(Marker)), "Analyzer settlement or telemetry");
        Check(s.Exits > 0 && s.Exits == s.Enters && s.Calls == orders.Count, "incomplete round trips");
    }

    static DateTime Next(DateTime date, int step)
    {
        do { date = date.AddDays(step); }
        while (date.DayOfWeek == DayOfWeek.Saturday || date.DayOfWeek == DayOfWeek.Sunday ||
               date == new DateTime(2026, 12, 9)); // keep the midday example outside the FOMC blackout
        return date;
    }

    static void Analyzer(Type previous, Type current)
    {
        DateTime first = new DateTime(2026, 11, 30), last = first, date = first;
        for (int i = 1; i < Cases.Length; ++i) last = Next(last, 1);
        var old = new BarParity(previous, true, first, last);
        var now = new BarParity(current, true, first, last);
        var versions = Builds[current.Name];
        Check(old.s.Log.First().StartsWith(current.Name + " " + versions.prior + ", module ") &&
              now.s.Log.First().StartsWith(current.Name + " " + versions.current + ", module "),
              "wrong baseline or candidate for " + current.Name);
        // Warm all 120 VORB sessions, prior VBreak2 range and median yardstick with actual bars.
        // The first reference can be ignored while the platform's CurrentBar is below 15.
        for (int i = 0; i < 121; ++i) date = Next(date, -1);
        for (; date < first; date = Next(date, 1))
        foreach (int minute in Cases[0].Minutes())
        {
            old.Bar(date, Cases[0], minute, 0);
            now.Bar(date, Cases[0], minute, 0);
        }
        int side = 1;
        foreach (Scenario run in Cases)
        {
            old.signals.Clear();
            now.signals.Clear();
            foreach (int minute in run.Minutes())
            {
                old.Bar(date, run, minute, side);
                now.Bar(date, run, minute, side);
                now.Compare(old, run.Name);
                if (run == Pending && minute == 540)
                    Check(now.Get<int>("pendingMinute") == 541, "expected delayed VORB");
            }
            var expected = new List<(int slot, int side, int minute)>();
            if (run.OpenEntry > 0) expected.Add((2, side, run.OpenEntry));
            if (run.MidEntry > 0) expected.Add((3, side, run.MidEntry));
            Check(old.signals.SequenceEqual(expected) && now.signals.SequenceEqual(expected),
                  $"{current.Name} {run.Name} expected {string.Join(",", expected)} signals, " +
                  $"got {string.Join(",", old.signals)} -> {string.Join(",", now.signals)}");
            Check(now.orders.SequenceEqual(old.orders), current.Name + " order difference in " + run.Name);
            side = -side;
            date = Next(date, 1);
        }
        old.Finish();
        now.Finish();
        var files = Directory.GetFiles(now.directory, "*.csv", SearchOption.AllDirectories).OrderBy(f => f).ToArray();
        var baseline = Directory.GetFiles(old.directory, "*.csv", SearchOption.AllDirectories).OrderBy(f => f).ToArray();
        Check(files.Length > 0 && files.Length == baseline.Length, "missing Analyzer output");
        for (int i = 0; i < files.Length; ++i)
            Check(File.ReadAllBytes(files[i]).SequenceEqual(File.ReadAllBytes(baseline[i])), "Analyzer CSV mismatch");
        Console.WriteLine($"{current.Name} {versions.prior}->{versions.current} bars={now.bars} scenarios={Cases.Length} round trips={now.s.Exits} " +
                          $"identical CSVs={files.Length} signal/side/stop/target/quantity/order diffs=0");
    }

    static string[] GapRows(IEnumerable<string> lines, string bot)
    {
        var rows = new List<string>();
        foreach (string line in lines)
        {
            Check(!line.Contains("signal skipped,"), "companion legacy signal on a flat-price stream");
            int index = line.IndexOf(Marker, StringComparison.Ordinal);
            if (index < 0)
            {
                Check(!line.Contains("BarGap"), "unstructured BarGap");
                continue;
            }
            using (var json = JsonDocument.Parse(line.Substring(index + Marker.Length)))
            {
                var row = json.RootElement;
                if (row.GetProperty("event").GetString() != "signal_blocked")
                {
                    Check(!line.Contains("BarGap"), "unexpected BarGap event " + line);
                    continue;
                }
                Check(row.GetProperty("v").GetInt32() == 1 &&
                      row.GetProperty("reason").GetString() == "BarGap" &&
                      row.GetProperty("bot").GetString() == bot &&
                      row.GetProperty("build").GetString() == Builds[bot].current &&
                      row.GetProperty("tradingDate").GetString() == Day.ToString("yyyy-MM-dd") &&
                      row.GetProperty("cappedQty").GetInt32() == 0 &&
                      row.GetProperty("intendedQty").ValueKind == JsonValueKind.Null &&
                      row.GetProperty("signalPrice").ValueKind == JsonValueKind.Null, "invalid gap " + line);
                rows.Add(row.GetProperty("slot").GetString() + ":" + row.GetProperty("barMinute").GetInt32());
            }
        }
        return rows.OrderBy(r => r).ToArray();
    }

    static void Live(Type current, Scenario run, bool preload, bool failWrite = false)
    {
        var test = new BarParity(current, false, Day, Day);
        var strategy = test.s;
        string label = $"{current.Name} {run.Name} preload={preload} failWrite={failWrite}";
        // A stale historical gap from yesterday must not be attributed to today's session.
        for (int m = 690; m <= 710; ++m) test.Bar(Day.AddDays(-1), Cases[0], m, 0);
        int start = preload ? Math.Min(910, run.End - 1) : 500;
        // Detect at 11:30 in Historical, then re-observe on the 11:31 live bucket advance.
        if (preload && run == Incomplete) start = 690;
        string path = null;
        var printed = new List<int>();
        strategy.Printing = line => {
            if (line.Contains("BarGap")) printed.Add((int)(strategy.Time[0] - Day).TotalMinutes);
        };
        foreach (int m in run.Minutes())
        {
            // Append to a directory only on the discovery bar to isolate telemetry I/O failure.
            bool broken = failWrite && m == run.Through + 1;
            if (broken) current.GetField("liveLogPath", Private).SetValue(strategy, test.directory);
            // Use flat prices for the telemetry pass. No ordinary signal should be attempted.
            test.Bar(Day, run, m, 0);
            if (broken) current.GetField("liveLogPath", Private).SetValue(strategy, path);
            if (m == start)
            {
                Check(printed.Count == 0, "historical telemetry " + label);
                test.Go(State.Realtime);
                test.Get<System.Threading.Timer>("watchTimer")?.Dispose();
                Check(test.Get<bool>("validated") && !test.Get<bool>("held"), "startup " + label);
                path = test.Get<string>("liveLogPath");
            }
        }
        Check(!test.Get<bool>("held") && strategy.Calls == 0, "unexpected HOLD or order " + label);
        // Reconciliation at startup must preserve the preload observations in the day's total.
        string counter = current.Name.EndsWith("_MFFU", StringComparison.Ordinal) ? "telBlocked" : "telBlocks";
        Check(test.Get<int>(counter) == run.Gaps.Length, "session block count " + label);
        test.Go(State.Terminated);
        var expected = run.Gaps.OrderBy(x => x).ToArray();
        var actual = GapRows(strategy.Log, current.Name);
        Check(expected.SequenceEqual(actual), $"{label} expected {string.Join(",", expected)}, got {string.Join(",", actual)}");
        // Each discovery is published on that bar, or at the historical-to-live transition.
        var times = expected.Select(gap => Math.Max(start, Math.Max(run.Through + 1, int.Parse(gap.Split(':')[1]))));
        Check(printed.OrderBy(x => x).SequenceEqual(times.OrderBy(x => x)), "delayed BarGap " + label);
        var disk = GapRows(File.ReadLines(path), current.Name);
        Check(failWrite ? disk.Length == 0 : disk.SequenceEqual(expected), "durable gap count " + label);
    }

    static void Main(string[] args)
    {
        var baseline = Assembly.LoadFrom(args[0]);
        var candidate = Assembly.LoadFrom(args[1]);
        var bots = candidate.GetExportedTypes().Where(t => t.BaseType == typeof(Strategy)).OrderBy(t => t.Name).ToArray();
        Check(bots.Length == 4 && candidate != baseline, "expected two distinct four-strategy assemblies");
        foreach (Type type in bots)
        {
            Analyzer(baseline.GetType(type.FullName, true), type);
            foreach (Scenario run in Cases)
            {
                Live(type, run, false);
                Live(type, run, true);
            }
            Live(type, Skipped, false, true);
            Console.WriteLine($"{type.Name} BarGap live/preload scenarios={Cases.Length * 2}, fail-open write passed");
        }
    }
}
