// Run identical synthetic Analyzer signals, fills and FPX callbacks on the
// original and standalone candidate assemblies. No changes to either source.
using System;
using System.IO;
using System.Linq;
using System.Reflection;
using NinjaTrader.Cbi;
using NinjaTrader.Core;
using NinjaTrader.NinjaScript;

sealed class ChainRegression
{
    const BindingFlags Private = BindingFlags.Instance | BindingFlags.NonPublic;
    static readonly DateTime Day = new DateTime(2026, 12, 21);
    readonly Type type;
    readonly Strategy s;
    readonly string directory;
    object Get(string name) => type.GetField(name, Private).GetValue(s);
    void Call(string name, params object[] args) => type.GetMethod(name, Private).Invoke(s, args);
    void Go(State state) { s.State = state; Call("OnStateChange"); }

    ChainRegression(Type strategy, double turn)
    {
        type = strategy;
        s = (Strategy)Activator.CreateInstance(type);
        directory = Globals.UserDataDir = Guid.NewGuid().ToString("N");
        Go(State.SetDefaults);
        type.GetProperty("BacktestChain").SetValue(s, true);
        type.GetProperty("VerifiedRoundTurn").SetValue(s, turn);
        s.Bars.End = Day.AddHours(16);
        s.Time[0] = Day.AddHours(9);
        Go(State.Configure);
        Go(State.DataLoaded);
        Go(State.Historical);
        Call("NewBotDay", Day);
    }

    void Fill(Order o, double price)
    {
        o.AverageFillPrice = price;
        o.OrderState = OrderState.Filled;
        o.Filled = o.Quantity;
        Call("OnOrderUpdate", o, o.LimitPrice, o.StopPrice, o.Quantity, o.Filled, price,
             o.OrderState, s.Time[0], ErrorCode.NoError, "");
        var e = new Execution { Order = o, Price = price, Quantity = o.Quantity, ExecutionId = "ex" + ++s.Serial };
        Call("OnExecutionUpdate", e, e.ExecutionId, price, o.Quantity, MarketPosition.Flat, o.OrderId, s.Time[0]);
    }

    object[] Step(int slot, int side, double yardstick, double stop, double change)
    {
        type.GetField("yardstick", Private).SetValue(s, yardstick);
        int before = s.Enters;
        s.Time[0] = s.Time[0].AddSeconds(5);
        Call("TryEnter", slot, side, stop, 1200.0, 975, Day);
        if (s.Enters != before)
        {
            Fill(s.E, s.Market);
            Call("ExitPosition");
            Fill(s.X, s.Market + side * change);
        }
        return new object[] { s.Enters, s.Exits, s.St, s.Tg, Get("pN"), Get("x"), Get("xi"), Get("dayPnl"),
            Get("floorRel"), Get("alive"), Get("accounts"), Get("passes"), Get("pos") };
    }

    string[] AnalyzerFiles()
    {
        return Directory.GetFiles(directory, "*.csv", SearchOption.AllDirectories)
            .OrderBy(file => file.EndsWith("_payouts.csv", StringComparison.Ordinal)).ToArray();
    }

    static int Main(string[] args)
    {
        var original = Assembly.LoadFrom(args[0]);
        var candidate = Assembly.LoadFrom(args[1]);
        var type = candidate.GetExportedTypes().Single(t => t.BaseType == typeof(Strategy));
        int cases = 0, fills = 0, differences = 0, files = 0;
        foreach (double rate in new[] { -1, 0, 1.88, 2.0, 2.90 })
        {
            var a = new ChainRegression(original.GetType(type.FullName, true), rate);
            var b = new ChainRegression(type, rate);
            foreach (double yardstick in new[] { 330, 40, 88.5, 132, 200, 550, 925, 2400 })
            foreach (double stop in new[] { 1000.0, 25, 177 })
            foreach (int slot in new[] { 2, 3 })
            foreach (int side in new[] { 1, -1 })
            {
                double change = side > 0 ? 1.75 : .25;
                object[] before = a.Step(slot, side, yardstick, stop, change);
                object[] after = b.Step(slot, side, yardstick, stop, change);
                ++cases;
                if (!before.SequenceEqual(after)) ++differences;
            }
            if (a.s.Exits == 0 || b.s.Exits != b.s.Enters) throw new Exception("Incomplete Analyzer replay");
            fills += b.s.Exits;
            a.Go(State.Terminated);
            b.Go(State.Terminated);
            var oldFiles = a.AnalyzerFiles();
            var newFiles = b.AnalyzerFiles();
            if (oldFiles.Length == 0 || oldFiles.Length != newFiles.Length ||
                b.s.Log.Any(line => line.Contains("TELEMETRY_V1 "))) throw new Exception("Analyzer output changed");
            for (int i = 0; i < oldFiles.Length; ++i)
            {
                if (!File.ReadAllBytes(oldFiles[i]).SequenceEqual(File.ReadAllBytes(newFiles[i])))
                    throw new Exception("Analyzer CSV mismatch");
                ++files;
            }
        }
        Console.WriteLine("{0} BacktestChain comparisons passed={1} failed={2}, round trips={3}",
                          type.Name, cases - differences, differences, fills);
        Console.WriteLine("{0} byte-identical Analyzer CSVs={1}, telemetry lines=0", type.Name, files);
        return differences == 0 ? 0 : 1;
    }
}
