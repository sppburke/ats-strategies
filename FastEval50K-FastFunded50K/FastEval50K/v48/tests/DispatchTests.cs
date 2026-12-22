// Entry dispatch: deferred log lines, the shared bracket gate, trimmed rescans, the submission
// clock and stage timing. All four suites compile this file against their own standalone DLL.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text.RegularExpressions;
using System.Threading;
using NinjaTrader.Cbi;
using NinjaTrader.Core;
using NinjaTrader.NinjaScript;
using A = NinjaTrader.Cbi.OrderAction;
using M = NinjaTrader.Cbi.MarketPosition;
using S = NinjaTrader.Cbi.OrderState;
#if MFFU_EVAL
using Bot = NinjaTrader.NinjaScript.Strategies.FastEvalMffu.FastEval50K_MFFU;
#elif MFFU_FUNDED
using Bot = NinjaTrader.NinjaScript.Strategies.FastFundedMffu.FastFunded50K_MFFU;
#elif FUNDED
using Bot = NinjaTrader.NinjaScript.Strategies.FastFunded.FastFunded50K;
#else
using Bot = NinjaTrader.NinjaScript.Strategies.FastEval.FastEval50K;
#endif

sealed partial class DispatchTests : Bot
{
    const BindingFlags Private = BindingFlags.NonPublic | BindingFlags.Instance;
    const string Marker = "recovery marker installed for ", Submit = "submitting ", Return = "entry return ",
        Timing = "waiting: dispatch timing ms ", Session = "session 2026-12-21, ";
    static readonly DateTime Day = new DateTime(2026, 12, 21);
    static readonly List<DispatchTests> Active = new List<DispatchTests>();
    static Action<bool, string> Check;

    int reads;
    T Get<T>(string field) => (T)typeof(Bot).GetField(field, Private).GetValue(this);
    void Set(string field, object value) => typeof(Bot).GetField(field, Private).SetValue(this, value);
    object Call(string name, params object[] args) => typeof(Bot).GetMethod(name, Private).Invoke(this, args);
    void Go(State state) { State = state; OnStateChange(); }
    void Clock(DateTime at) => Account.Connection.Now = Times[0][0] = at;
    void Tick() => Call("WatchTick", Get<object>("run"));
    bool Held => Get<bool>("held");
    string LogPath => Get<string>("liveLogPath");
    string Switch => Get<string>("manualPath");
    bool Marked => File.ReadAllLines(Get<string>("statePath")).Contains("recoveryRequired=1");
    FileStream OperatorGate() => new FileStream(Switch + ".gate", FileMode.OpenOrCreate, FileAccess.ReadWrite, FileShare.None);

    static DispatchTests Start(bool analyzer = false, Action<DispatchTests> configure = null, string folder = null)
    {
        var d = new DispatchTests();
        Active.Add(d);
        d.Go(State.SetDefaults);
        d.BacktestChain = analyzer;
        d.MaxMicros = 1;
        d.VerifiedRoundTurn = 1;
        d.Clock(Day.AddHours(9.25));
        d.Bars.End = Day.AddHours(16);
        Globals.UserDataDir = folder ?? Guid.NewGuid().ToString("N");
        Connection.PlaybackConnection = d.Account.Connection;
        configure?.Invoke(d);
        foreach (var state in new[] { State.Configure, State.DataLoaded, State.Historical }) d.Go(state);
        d.Call("NewBotDay", Day);
        d.Set("sessionEnd", d.Bars.End);
        d.Set("yardstick", 100.0);
        if (analyzer) return d;
        d.Go(State.Realtime);
        d.Get<Timer>("watchTimer")?.Dispose();
        d.Tick();
        Check(!d.Held && d.Get<bool>("validated"), "live startup");
        return d;
    }

    void Signal(int slot = 2)
    {
        Clock(Day.AddHours(slot == 3 ? 12 : 9.25));
        Call("TryEnter", slot, 1, 40.0, 80.0, slot == 3 ? 1140 : 975, Day);
    }

    void Report(Order o, S state, int filled = 0)
    {
        o.OrderState = state;
        o.Filled = filled;
        OnOrderUpdate(o, o.LimitPrice, o.StopPrice, o.Quantity, filled, o.AverageFillPrice, state,
                      Times[0][0], ErrorCode.NoError, "");
    }

    void Fill(Order o, double price, int position)
    {
        o.AverageFillPrice = price;
        Report(o, S.Filled, 1);
        Position.Instrument = PositionAccount.Instrument = Instrument;
        Position.Quantity = PositionAccount.Quantity = Math.Abs(position);
        Position.MarketPosition = PositionAccount.MarketPosition = position == 0 ? M.Flat : position > 0 ? M.Long : M.Short;
        Account.Positions.Clear();
        if (position != 0) Account.Positions.Add(PositionAccount);
        OnPositionUpdate(Position, 0, Math.Abs(position), Position.MarketPosition);
        var e = new Execution { Order = o, Quantity = 1, Price = price, ExecutionId = "fill" + ++Serial, Fee = .5 };
        Account.Executions.Add(e);
        OnExecutionUpdate(e, e.ExecutionId, price, 1, Position.MarketPosition, o.OrderId, Times[0][0]);
    }

    // One settled trade, so the next entry has prior orders, executions and fees to rescan.
    static DispatchTests AfterTrade()
    {
        var d = Start();
        d.Signal();
        Check(d.Enters == 1, "first entry");
        d.Account.Orders.Add(d.E);
        d.Report(d.E, S.Working);
        d.Fill(d.E, d.Market, 1);
        d.Account.Send(49999.50);
        var stop = d.Make("Stop loss", 1, A.Sell, d.E.Name);
        var target = d.Make("Profit target", 1, A.Sell, d.E.Name);
        stop.OrderType = OrderType.StopMarket;
        stop.StopPrice = d.Market - d.St * d.TickSize;
        target.OrderType = OrderType.Limit;
        target.LimitPrice = d.Market + d.Tg * d.TickSize;
        stop.Oco = target.Oco = "pair";
        foreach (var leg in new[] { stop, target }) { d.Account.Orders.Add(leg); d.Report(leg, S.Working); }
        d.Clock(Day.AddHours(10));
        d.Report(stop, S.Cancelled);
        d.Fill(target, target.LimitPrice, 0);
        d.Account.Send(49999 + d.Tg * d.TickSize * 2);
        d.Tick();
        Check(!d.Held && !d.Get<bool>("recoveryRequired") && !d.Get<bool>("entryActive"), "first trade settled");
        d.Set("yardstick", 100.0);
        d.Enters = d.Calls = 0;
        d.Log.Clear();
        return d;
    }

    // ---- adverse changes, each made inside one particular platform read before the order ----
    static readonly string[] Points = { "cash", "orders up", "prices up", "clock", "prior fee", "stop", "target" };
    static readonly string[] Faults = { "silent cash", "cash event", "fee", "position", "order", "loss", "late", "latch", "switch" };

    void Inject(string point, int index, Action fault)
    {
        reads = 0;
        Action at = () => { if (Enters == 0 && ++reads == index) fault(); };
        switch (point)
        {
            case "cash": Account.OnRead = at; break;
            case "orders up": Account.Connection.ReadStatus = at; break;
            case "prices up": Account.Connection.ReadPrices = at; break;
            case "clock": Account.Connection.OnNow = at; break;
            case "prior fee": Account.Executions[0].ReadFee = at; break;
            case "stop": OnStop = at; break;
            case "target": OnTarget = at; break;
        }
    }

    void Fault(string kind)
    {
        switch (kind)
        {
            case "silent cash": Account.Cash += 1; break;
            case "cash event": Account.Send(Account.Cash + 1); break;
            case "fee": Account.Executions[0].Fee = 9; break;
            case "position": Account.Positions.Add(new Position { Instrument = Instrument, MarketPosition = M.Long, Quantity = 1 }); break;
            case "order": Account.Orders.Add(Make("foreign", 1, A.Buy)); break;
            case "loss": Account.Connection.Status = ConnectionStatus.ConnectionLost; break;
            case "late": Account.Connection.Now = Day.AddHours(15.5); break;
            case "latch": Call("LatchFromWorker", "injected"); break;
            case "switch": File.WriteAllText(Switch, ""); break;
        }
    }

    // Reads that follow the last check of each kind, measured on v47, v8 and both v1 builds. A lasting
    // fault at any earlier read must stop the order. Rows not listed here veto at every read.
    static int Unvetoed(string point, string fault)
    {
        switch (point + "/" + fault)
        {
            case "clock/fee": case "cash/loss": case "prices up/loss": return 1;
            case "cash/fee": case "cash/late": case "orders up/fee": case "orders up/late":
            case "prices up/fee": case "prices up/late": return 2;
            case "clock/switch": return 4;
            case "cash/switch": return 5;
            case "orders up/switch": case "prices up/switch": return 6;
            case "prior fee/switch": return 8;
            default: return 0;
        }
    }

    // A settlement always forces the next clean record to disk. One reconciliation later it is retained.
    static DispatchTests BeforeSecond(bool retained)
    {
        var d = AfterTrade();
        if (retained) Check(Rewrites(d.Record, () => d.Reconcile()) && !Rewrites(d.Record, () => d.Reconcile()), "clean record retained");
        return d;
    }

    // By default only the first and the last vetoed read. DISPATCH_MATRIX=full replays them all.
    static void Matrix(string point, bool retained)
    {
        bool full = Environment.GetEnvironmentVariable("DISPATCH_MATRIX") == "full";
        var clean = BeforeSecond(retained);
        using (var record = new Original(clean.Record))
        {
            bool rewritten = false;
            clean.Printing = l => { if (l.Contains(Session)) rewritten = record.Replaced; };
            clean.Inject(point, 0, null);
            clean.Signal(3);
            Check(clean.Enters == 1 && !clean.Held && rewritten == !retained, "clean second entry");
        }
        int count = clean.reads;
        Release();
        foreach (string fault in Faults)
        {
            int last = count - Unvetoed(point, fault);
            Check(last >= 1, "reads " + point);
            for (int k = 1; k <= last; k += full ? 1 : Math.Max(1, last - 1))
            {
                var d = BeforeSecond(retained);
                d.Inject(point, k, () => d.Fault(fault));
                d.Signal(3);
                Check(d.reads >= k && d.Enters == 0, fault + " at " + point + " read " + k + " of " + count);
                Release();
            }
        }
    }

    static void Release()
    {
        foreach (var d in Active)
        {
            d.Account.OnRead = d.Account.Connection.ReadStatus = d.Account.Connection.ReadPrices = d.Account.Connection.OnNow = null;
            d.OnStop = d.OnTarget = d.PriceRead = null;
            d.OnEntry = d.OnExit = null;
            d.Printing = null;
            foreach (var e in d.Account.Executions) e.ReadFee = null;
            if (d.State != State.Terminated) d.Go(State.Terminated);
        }
        Active.Clear();
    }

    // ---- log lines ----
    string[] Lines() => File.ReadAllLines(LogPath);
    static DateTime Stamp(string line) => DateTime.ParseExact(line.Substring(0, 23), "yyyy-MM-dd HH:mm:ss.fff", CultureInfo.InvariantCulture);

    static int One(string[] lines, string text)
    {
        Check(lines.Count(l => l.Substring(24).StartsWith(text, StringComparison.Ordinal)) == 1, "exactly one: " + text);
        return Array.FindIndex(lines, l => l.Substring(24).StartsWith(text, StringComparison.Ordinal));
    }

    static void Ordered(string[] lines)
    {
        for (int i = 1; i < lines.Length; ++i) Check(Stamp(lines[i - 1]) <= Stamp(lines[i]), "log clock moves forward");
    }

    static void Deferred()
    {
        var d = Start();
        int printed = -1;
        bool marked = false;
        string[] disk = null;
        DateTime called = DateTime.MinValue;
        d.OnEntry = o =>
        {
            called = DateTime.Now;
            printed = d.Log.Count(l => l.Contains(Marker) || l.Contains(Submit));
            disk = d.Lines();
            marked = d.Marked;
            Thread.Sleep(30);
        };
        d.Signal();
        Check(d.Enters == 1 && !d.Held, "ordinary entry");
        Check(printed == 0 && !disk.Any(l => l.Contains(Marker) || l.Contains(Submit)), "no Print or write before the order call");
        Check(marked && disk.Last().Substring(24).StartsWith(Session, StringComparison.Ordinal), "durable marker, then session line, then order");
        var lines = d.Lines();
        int m = One(lines, Marker), s = One(lines, Submit), r = One(lines, Return), t = One(lines, Timing);
        Check(m < s && s < r && r < t, "marker, submitting, return, timing");
        Check(Stamp(lines[m]) <= called && Stamp(lines[s]) <= called && Stamp(lines[r]) >= called.AddMilliseconds(29), "pre-submit clock kept");
        Ordered(lines);
        foreach (int i in new[] { m, s, r, t })
            Check(d.Log.Count(l => l == typeof(Bot).Name + " " + lines[i]) == 1, "Print and file agree");
        File.WriteAllLines("dispatch.log", lines.Skip(m));
    }

    static void Nested()
    {
        var d = Start();
        d.OnEntry = o => { d.Account.Orders.Add(o); d.Report(o, S.Working); Thread.Sleep(5); };
        d.Signal();
        var lines = d.Lines();
        int m = One(lines, Marker), s = One(lines, Submit), o1 = One(lines, "order "), r = One(lines, Return);
        Check(m < s && s < o1 && o1 < r && !d.Held && d.Enters == 1, "a callback inside the call follows the submission");
        Ordered(lines);
    }

    static void Refusal(string mode)
    {
        var d = Start();
        d.Inject("cash", 0, null);
        d.Signal();
        int last = d.reads;
        Release();
        d = Start();
        if (mode == "aborted") d.Inject("cash", last, () => d.Fault("silent cash"));
        if (mode == "unlogged return") d.Inject("cash", last, () => d.Set("publishing", 1));
        if (mode == "throwing order call") d.OnEntry = o => throw new InvalidOperationException("injected");
        d.NullEntry = mode == "null order";
        d.Signal();
        var lines = d.Lines();
        int m = One(lines, Marker), s = One(lines, Submit);
        Check(m < s && d.Marked, "pre-submit lines survive a refusal");
        bool called = mode == "null order" || mode == "throwing order call";
        Check(d.Enters == (called ? 1 : 0) && d.Held == (mode != "unlogged return"), mode);
        if (d.Held)
            Check(s < One(lines, mode == "aborted" ? "HOLD: entry aborted before submission" :
                mode == "null order" ? "HOLD: entry FPL" : "HOLD: entry submission uncertain"), "reason follows the submission");
        Check(lines.Count(l => l.Contains(Timing)) == (mode == "null order" ? 1 : 0), "timing only when the call returned");
        Ordered(lines);
    }

    static void LogFailure()
    {
        var d = Start();
        string path = d.LogPath, folder = Path.GetDirectoryName(path);
        d.Set("liveLogPath", folder);
        d.Signal();
        d.Set("liveLogPath", path);
        Check(d.Calls == 0 && d.Enters == 0 && d.Held && !d.Marked, "an unwritable log still blocks the entry");
        Release();
        d = Start();
        path = d.LogPath;
        d.OnStop = () => d.Set("liveLogPath", folder);
        d.Signal();
        d.Set("liveLogPath", path);
        Check(d.Enters == 1 && d.Held && d.Log.Any(l => l.Contains(Submit)) && d.Log.Any(l => l.Contains("live log unavailable")),
              "a log lost during submission latches HOLD after it");
    }

    static void BracketGate()
    {
        var d = Start();
        bool stop = true, target = true, entry = true, cash = false;
        Func<bool> free = () => { try { d.OperatorGate().Dispose(); return true; } catch (IOException) { return false; } };
        d.OnStop = () => stop = free();
        d.OnTarget = () => target = free();
        d.Account.OnRead = () => { if (d.Calls == 2 && !d.Get<bool>("pen")) cash = free(); };
        d.OnEntry = o => entry = free();
        d.Signal();
        Check(!stop && !target && !entry, "gate held through every authored call");
        Check(cash && d.Enters == 1 && !d.Held, "gate released for the cash read");
        Release();
        // Unlink the held gate during the stop call. Only a second open would create it again.
        d = Start();
        bool reopened = true;
        d.OnStop = () => File.Delete(d.Switch + ".gate");
        d.OnTarget = () => reopened = File.Exists(d.Switch + ".gate");
        d.Signal();
        Check(!reopened && d.Enters == 1 && !d.Held, "one gate spans both bracket calls");
    }

    static void Switches()
    {
        foreach (string point in new[] { "before", "stop", "target", "cash" })
        {
            var d = Start();
            Action on = () => File.WriteAllText(d.Switch, "");
            if (point == "before") on();
            if (point == "stop") d.OnStop = on;
            if (point == "target") d.OnTarget = on;
            // The owner's own protocol, in the window between the two gates.
            if (point == "cash") d.Account.OnRead = () =>
            {
                if (d.Calls != 2 || File.Exists(d.Switch)) return;
                using (d.OperatorGate()) on();
            };
            d.Signal();
            Check(d.Enters == 0 && d.Calls == (point == "before" ? 0 : point == "stop" ? 1 : 2), "no authored call after the switch: " + point);
            Check(d.Held && d.Get<bool>("manualHold") && d.Marked == (point != "before"), "held with its marker: " + point);
            var lines = d.Lines();
            if (d.Calls == 2) Check(One(lines, Marker) < One(lines, Submit) && One(lines, Submit) < One(lines, "HOLD: manual recovery"), "log order");
            Release();
        }
        var busy = Start();
        using (busy.OperatorGate()) busy.Signal();
        Check(busy.Calls == 0 && busy.Held && busy.Lines().Any(l => l.Contains("HOLD: manual gate unavailable")), "an owner holding the gate wins");
    }

    static void SubmissionClock()
    {
        var d = Start();
        DateTime from = DateTime.UtcNow;
        d.Signal();
        DateTime sent = d.Get<DateTime>("telSubmitUtc");
#if MFFU_EVAL || MFFU_FUNDED
        Check(sent >= from && sent <= DateTime.UtcNow && sent.Kind == DateTimeKind.Utc, "wall clock at the order call");
#else
        Check(sent == Day.AddHours(15.25) && sent.Kind == DateTimeKind.Utc, "ordinary trade, playback clock");
        d.Set("drillSent", DateTime.MinValue);
        Connection.PlaybackConnection = null;
        d.Call("TelSent", 2);
        sent = d.Get<DateTime>("telSubmitUtc");
        Check(sent >= from && sent <= DateTime.UtcNow, "ordinary trade, live clock, independent of drillSent");
        d.Set("drillSent", Day.AddHours(13));
        d.Call("TelSent", 4);
        Check(d.Get<DateTime>("telSubmitUtc") == Day.AddHours(19), "drill keeps its deadline clock");
#endif
    }

    static void StageTiming()
    {
        var d = Start();
        bool read = false;
        d.OnStop = () => Thread.Sleep(40);
        d.OnEntry = o => Thread.Sleep(60);
        d.Account.OnRead = () => { if (d.Calls == 2 && !read) { read = true; Thread.Sleep(50); } };
        d.Clock(Day.AddHours(9.25));
        d.Account.Connection.Now = Day.AddHours(9.25).AddSeconds(1.5);
        d.Call("TryEnter", 2, 1, 40.0, 80.0, 975, Day);
        var lines = d.Lines();
        var match = Regex.Match(lines[One(lines, Timing)].Substring(24), @"\Awaiting: dispatch timing ms recon=\d+\.\d total=(\d+\.\d) save=(\d+\.\d) " +
            @"brackets=(\d+\.\d) check=(\d+\.\d) enter=(\d+\.\d) barLag=1500\.0\z");
        Check(match.Success, "numeric fields only");
        double[] ms = Enumerable.Range(1, 5).Select(i => double.Parse(match.Groups[i].Value, CultureInfo.InvariantCulture)).ToArray();
        Check(ms[2] >= 39 && ms[3] >= 49 && ms[4] >= 59, "each stage owns its delay");
        Check(Math.Abs(ms[0] - ms.Skip(1).Sum()) <= .3, "stages add up to the total");
        d.Times[0][0] = DateTime.MinValue;
        Check(double.IsNaN((double)d.Call("BarLag")), "no lag without a current bar stamp");
        Release();
        d = Start(analyzer: true);
        d.Signal();
        Check(d.Enters == 1 && !d.Log.Any(l => l.Contains(Timing) || l.Contains(Submit)), "nothing in the Analyzer");
    }

    internal static void Run(Action<string, Action> test, Action<bool, string> check)
    {
        Check = check;
        void Case(string name, Action body) => test("dispatch " + name, () => { try { body(); } finally { Release(); } });
        Case("pre-submit lines wait for the order call", Deferred);
        Case("callback inside the order call keeps time order", Nested);
        foreach (string mode in new[] { "aborted", "unlogged return", "null order", "throwing order call" })
            Case("refusal keeps its lines: " + mode, () => Refusal(mode));
        Case("log failure before and during submission", LogFailure);
        Case("one gate spans both brackets, free at the cash read", BracketGate);
        Case("manual switch at every authored step", Switches);
        Case("submission clock", SubmissionClock);
        Case("stage timing line", StageTiming);
        foreach (string point in Points)
        {
            Case("lasting faults at every " + point + " read", () => Matrix(point, false));
            Case("lasting faults at every " + point + " read, record retained", () => Matrix(point, true));
        }
        SpeedTests(Case);
        CashTrailTests(Case);
    }
}
