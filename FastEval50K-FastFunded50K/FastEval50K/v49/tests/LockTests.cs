// SPD-072. Run against each unmodified strategy DLL using the common NT8 dispatch fixture.
using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using NinjaTrader.Cbi;
using NinjaTrader.Core;
using NinjaTrader.NinjaScript;
using A = NinjaTrader.Cbi.OrderAction;
using M = NinjaTrader.Cbi.MarketPosition;
using S = NinjaTrader.Cbi.OrderState;

sealed partial class DispatchTests
{
    const string Contention = "account evidence lock contention";
    static readonly string[] Gates = { "Positions", "Orders", "Executions", "cashLock", "holdLock" };

    object Gate(string name)
    {
        switch (name)
        {
            case "Positions": return Account.Positions;
            case "Orders": return Account.Orders;
            case "Executions": return Account.Executions;
            default: return Get<object>(name);
        }
    }

    // The action cannot start until the other thread owns the real account monitor.
    static Thread Own(object gate, int ms, Action beforeRelease = null)
    {
        using (var taken = new ManualResetEventSlim())
        {
            var owner = new Thread(() =>
            {
                lock (gate)
                {
                    taken.Set();
                    Thread.Sleep(ms);
                    beforeRelease?.Invoke();
                }
            });
            owner.Start();
            Check(taken.Wait(5000), "monitor was never acquired");
            return owner;
        }
    }

    void ExpectContention()
    {
        Check(Held && Get<string>("holdReason") == Contention, "wrong HOLD reason " + Get<string>("holdReason"));
        var faults = Get<HashSet<string>>("faults");
        Check(faults.SetEquals(new[] { Contention }), "extra faults " + string.Join(", ", faults));
        var lines = Lines();
        var holds = lines.Where(l => l.Contains("TELEMETRY_V1 ") && l.Contains("\"event\":\"safety_event\"")
            && l.Contains("\"kind\":\"HOLD\"")).ToArray();
        Check(lines.Count(l => l.Contains("HOLD: " + Contention)) == 1 &&
              holds.Length == 1 && holds[0].Contains("\"detail\":\"EvidenceContention\"") &&
              !lines.Any(l => l.Contains("SafetyFault") || l.Contains("unexplained account history")),
              "expected one EvidenceContention event, got " + string.Join(", ", holds));
    }

    // Repeat BusyChecks at the same last read in CommitClean, including the durable
    // failure path where SaveState catches an exception and logs the final HOLD.
    static void CommitContention(string name)
    {
        var d = Start();
        d.Inject("cash", 0, null);
        Check(d.Reconcile() && d.reads > 0, "clean reconciliation");
        Thread owner = null;
        d.Inject("cash", d.reads, () => owner = Own(d.Gate(name), 120));
        try { Check(!d.Reconcile() && d.Held && !d.Get<bool>("stateOk"), "busy commit succeeded"); }
        finally { owner?.Join(); }
        Check(owner != null && d.Get<string>(Retained) == null, "busy commit retained clean record");
        d.ExpectContention();
    }

    static void SnapshotContention(string name)
    {
        var d = Start();
        var owner = Own(d.Gate(name), 40);
        try { d.Call("SubmitLive", 2, 1, 1, 40.0, 80.0, Day); }
        finally { owner.Join(); }
        Check(d.Get<bool>("invalidHistory") && d.Calls == 0 && d.Marked, "snapshot veto and recovery marker");
        d.ExpectContention();
    }

    static void ReviewContention(bool authorized)
    {
        var d = Position1();
        // Isolate the two branches on the same real execution. A funded account cannot run a drill.
        d.Set("authorizedOnly", authorized);
        var owner = Own(d.Account.Executions, 40);
        try { d.Call("CheckCommissions", true, null); }
        finally { owner.Join(); }
        if (!authorized) d.ExpectContention();
        else Check(d.Held && !d.Get<bool>("evidenceGap") && d.Get<string>("holdReason") == "execution review busy"
            && !d.Lines().Any(l => l.Contains("EvidenceContention")), "drill execution review classification");
    }

    static void NonLockFaults()
    {
        var d = Start();
        d.Set("evidenceGap", true);
        d.Account.Cash += 1;
        Check(!(bool)d.Call("SaveState", null, 0.0, null) &&
            d.Get<string>("holdReason") == "state write failed: incomplete account evidence",
            "stale contention misclassified a cash mismatch in CommitClean");
        Release();
        d = Start();
        d.Set("evidenceGap", true);
        d.Account.Executions.Add(new Execution());
        d.Signal();
        Check(d.Enters == 0 && d.Get<string>("holdReason") == "unexplained account history" &&
            !d.Lines().Any(l => l.Contains("EvidenceContention")), "stale contention hid an invalid execution");
    }

    // Stage the NT8 views before the execution callback. The only operation under test is
    // OnExecutionUpdate, with no earlier order or position callback to consume a short wait.
    Action PrepareFill(int side)
    {
        Reserve(side, 1, Market, 9.25);
        E.AverageFillPrice = Market;
        Report(E, S.Filled, 1);
        Position.Instrument = PositionAccount.Instrument = Instrument;
        Position.Quantity = PositionAccount.Quantity = opened = 1;
        Position.MarketPosition = PositionAccount.MarketPosition = side > 0 ? M.Long : M.Short;
        Account.Positions.Add(PositionAccount);
        OnPositionUpdate(Position, Market, 1, Position.MarketPosition);
        var e = new Execution { Order = E, Quantity = 1, Price = Market, ExecutionId = "entry" + ++Serial };
        Account.Executions.Add(e);
        Check(!Held && Get<int>("filledQty") == 0, "waiting for entry fill");
        return () => OnExecutionUpdate(e, e.ExecutionId, Market, 1, Position.MarketPosition, E.OrderId, Time[0]);
    }

    static void Forced(string phase, string name, int ms)
    {
        var d = phase == "fill" ? Rates() : phase == "open" || phase == "scheduled" ? Position1() : Start();
        // Enter the same guarded audit that the timer dispatches, after its manual-switch probe
        // (the probe takes an unconditional writer lock and would mask holdLock contention).
        Action run = () => d.Call("SafeWatch");
        if (phase == "admission") run = () => d.Signal();
        if (phase == "fill") run = d.PrepareFill(1);
        if (phase == "scheduled") d.Clock(d.Due);

        var owner = ms == 0 ? null : Own(d.Gate(name), ms);
        try { run(); }
        finally { owner?.Join(); }
        if (ms <= 8)
        {
            Check(!d.Held && !d.Get<bool>("evidenceGap"), "spurious HOLD " + d.Get<string>("holdReason"));
            if (phase == "admission") Check(d.Enters == 1, "entry missing");
            if (phase == "fill") Check(d.Get<int>("filledQty") == 1, "fill dropped");
            Check(d.Exits == (phase == "scheduled" ? 1 : 0), "wrong FPX count");
            return;
        }
        Check(d.Get<bool>("evidenceGap"), "missing contention veto");
        if (phase == "admission") Check(d.Enters == 0, "order sent despite contention");
        Check(d.Exits == 0 && d.Cancels == 0, "exit sent despite contention");
        // A busy holdLock prevents the immediate latch. Later audits must publish it once.
        d.Tick();
        d.Tick();
        d.ExpectContention();
        Check(d.Exits == 0, "late FPX after evidence loss");
    }

    static void StartupContention(string name)
    {
        var d = new DispatchTests();
        Active.Add(d);
        d.Go(State.SetDefaults);
        d.BacktestChain = false;
        d.MaxMicros = 1;
        d.VerifiedRoundTurn = 1;
        d.Clock(Day.AddHours(9.25));
        d.Bars.End = Day.AddHours(16);
        Globals.UserDataDir = Guid.NewGuid().ToString("N");
        Connection.PlaybackConnection = d.Account.Connection;
        foreach (var state in new[] { State.Configure, State.DataLoaded, State.Historical }) d.Go(state);
        d.Call("NewBotDay", Day);
        d.Set("sessionEnd", d.Bars.End);
        // Orders is read before telemetry becomes ready. Force a drain at that point so
        // the test would also catch discarding queued pre-readiness safety observations.
        bool early = false;
        d.Printing = line =>
        {
            if (!early && line.Contains("startup ") && !d.Get<bool>("telReady") && d.Get<bool>("evidenceGap"))
            {
                early = true;
                d.Call("FlushHold");
            }
        };
        var owner = Own(d.Gate(name), 120);
        try { d.Go(State.Realtime); }
        finally { owner.Join(); }
        Check(early == (name == "Orders") && !d.Get<bool>("validated"), "startup contention path");
        d.ExpectContention(); // no Tick to rescue a missed startup flush
    }

    // Find the last cash read *before* the managed call in a clean control. Repeat with
    // the same 8 ms wait on both sides of the boundary, advancing playback while locked.
    static int DispatchWindow(string action, int at = 0, bool expire = false, int ms = 8)
    {
        var d = action == "FPX" ? Position1() : Start();
        if (action == "cancel")
        {
            d.Signal();
            d.Account.Orders.Add(d.E);
            d.Report(d.E, S.Working);
        }
        var boundary = action == "entry" ? (DateTime)d.Call("EntryCutoff", 2, Day) :
            d.Get<DateTime>("liveSessionEnd").AddSeconds(-d.ExitOnSessionCloseSeconds);
        d.Clock(boundary.AddMilliseconds(-4));
        int count = 0, last = 0;
        Thread owner = null;
        d.OnAction = kind => { if (kind == action) last = count; };
        d.Account.OnRead = () =>
        {
            if (++count != at) return;
            owner = Own(d.Gate("cashLock"), ms, () =>
                d.Account.Connection.Now = expire ? boundary : boundary.AddMilliseconds(-1));
        };
        try
        {
            if (action == "entry") d.Call("TryEnter", 2, 1, 40.0, 80.0, 1049, Day);
            else d.Tick();
        }
        finally { owner?.Join(); }
        int calls = action == "entry" ? d.Enters : action == "cancel" ? d.Cancels : d.Exits;
        Check(at == 0 || owner != null, "last cash read never reached");
        if (ms > 15)
        {
            Check(calls == 0 && d.Marked, "final cash sequence check admitted an order");
            d.ExpectContention();
            return last;
        }
        Check(!d.Get<bool>("evidenceGap"), "contention veto masked deadline check");
        Check(expire ? calls == 0 : calls == 1 && last > 0, "dispatches " + calls + ", expired=" + expire);
        return last;
    }

    // Arm the last WorkerClear from the clean FPX's final cash read. Change the quote
    // only once TryRead has missed the monitor, while the owner still holds it.
    static void DispatchProtection(int last, bool touch, int waits = 1)
    {
        var d = Position1(); // short, so one tick below the stop is still safe
        int reads = 0, updates = 0, initial = d.Get<int>("tryReadWaits");
        Thread owner = null;
        d.Account.OnRead = () =>
        {
            if (++reads < last || reads >= last + waits) return;
            owner?.Join();
            int before = d.Get<int>("tryReadWaits");
            owner = Own(d.Gate("holdLock"), 0, () =>
            {
                if (!SpinWait.SpinUntil(() => d.Get<int>("tryReadWaits") != before, 1000)) return;
                d.Market = touch ? d.stopLeg.StopPrice : d.stopLeg.StopPrice - d.TickSize;
                ++updates;
            });
        };
        try { d.Deadline(); }
        finally { owner?.Join(); }
        Check(updates == waits && d.Get<int>("tryReadWaits") == initial + waits &&
              !d.Held && !d.Get<bool>("evidenceGap"), "expected successful final monitor retries");
        Check(d.Exits == (touch || waits == 2 ? 0 : 1), "unexpected FPX after final wait: " + d.Exits);
        if (touch) Check(d.Get<string>("lastCoverage").Contains("unsafe or closing"), "stop touch missed");
        if (waits == 2)
        {
            d.Account.OnRead = null;
            d.Tick();
            Check(d.Exits == 1 && !d.Held, "clean tick after two waits must dispatch once");
        }
    }

    // No imposed monitor holds. Start the real cash publisher and fill callback together,
    // then require a protected open position, scheduled FPX and a committed settlement.
    static void NaturalRace(int side)
    {
        var d = Rates();
        var fill = d.PrepareFill(side);
        double pre = d.Get<double>("preCash");
        using (var start = new Barrier(2))
        {
            var publisher = new Thread(() =>
            {
                start.SignalAndWait();
                d.Post(pre - .10, pre - .25, pre - .50);
            });
            publisher.Start();
            start.SignalAndWait();
            try { fill(); }
            finally { publisher.Join(); }
        }
        Check(!d.Held && !d.Get<bool>("evidenceGap") && d.Get<int>("filledQty") == 1,
            "cash vs fill " + d.Get<string>("holdReason"));
        var stop = d.Make("Stop loss", 1, side > 0 ? A.Sell : A.BuyToCover, d.E.Name);
        var target = d.Make("Profit target", 1, stop.OrderAction, d.E.Name);
        stop.OrderType = OrderType.StopMarket;
        stop.StopPrice = d.Market - side * d.St * d.TickSize;
        target.OrderType = OrderType.Limit;
        target.LimitPrice = d.Market + side * d.Tg * d.TickSize;
        stop.Oco = target.Oco = "pair";
        foreach (var leg in new[] { stop, target })
        {
            d.legs.Add(leg);
            d.Account.Orders.Add(leg);
            d.Report(leg, S.Working);
        }
        d.Tick();
        d.Flatten(d.Market + side * 2);
        Check(d.Exits == 1 && d.X.Name == "FPX1_" + d.E.Name, "one scheduled FPX");
        d.Part(d.X, 1, d.Market);
        d.Post(pre - 1, pre + 3);
        d.Commits(pre + 3);
    }

    static int Main(string[] args)
    {
        Check = (ok, message) => { if (!ok) throw new Exception(message); };
        string label = typeof(DispatchTests).BaseType.Name + " " + args.Single();
        string current = "affinity";
        try
        {
            bool single = args.Single() == "single";
            Check(single == (Environment.ProcessorCount == 1), "expected " + args[0] + " CPU affinity");
            if (!single)
            {
                int cases = 0;
                foreach (var phase in new[] { "idle", "admission", "fill", "open", "scheduled" })
                foreach (var gate in Gates)
                foreach (var ms in new[] { 0, 1, 8, 40, 120 })
                {
                    current = phase + " " + gate + " " + ms + " ms";
                    Forced(phase, gate, ms);
                    Release();
                    ++cases;
                }
                foreach (var gate in new[] { "Orders", "Executions" })
                {
                    current = "startup " + gate;
                    StartupContention(gate);
                    Release();
                    current = "history snapshot " + gate;
                    SnapshotContention(gate);
                    Release();
                }
                foreach (var gate in Gates)
                {
                    current = "commit " + gate;
                    CommitContention(gate);
                    Release();
                }
                foreach (bool authorized in new[] { false, true })
                {
                    current = "execution review authorizedOnly=" + authorized;
                    ReviewContention(authorized);
                    Release();
                }
                current = "non-lock attribution";
                NonLockFaults();
                Release();
                foreach (var action in new[] { "entry", "cancel", "FPX" })
                {
                    current = "deadline " + action;
                    int last = DispatchWindow(action);
                    Release();
                    DispatchWindow(action, last);
                    Release();
                    DispatchWindow(action, last, true);
                    Release();
                    if (action == "entry")
                    {
                        current = "cash sequence recheck";
                        DispatchWindow(action, last, ms: 40);
                        Release();
                    }
                    if (action == "FPX")
                    {
                        current = "stop touched during final wait";
                        DispatchProtection(last, true);
                        Release();
                        current = "one tick inside stop during final wait";
                        DispatchProtection(last, false);
                        Release();
                        current = "both final passes waited";
                        DispatchProtection(last, false, 2);
                        Release();
                    }
                }
                current = "120 ms BusyChecks";
                BusyChecks();
                Console.WriteLine("PASS {0} {1} forced holds, startup, attribution, 3 dispatch deadlines, 3 FPX protection cases, BusyChecks", label, cases);
            }
            const int races = 100;
            for (int i = 0; i < races; ++i)
            {
                current = "cash vs fill " + i;
                NaturalRace(i % 2 == 0 ? -1 : 1);
                Release();
            }
            Console.WriteLine("PASS {0} (logical CPUs={1}) {2} cash vs fill races, 0 latches, 100% FPX",
                label, Environment.ProcessorCount, races);
            return 0;
        }
        catch (Exception error)
        {
            Console.Error.WriteLine("FAIL {0} {1} {2}", label, current, error);
            if (Active.Count != 0) Console.Error.WriteLine(string.Join("\n", Active.Last().Log.TakeLast(12)));
            return 1;
        }
        finally { Release(); }
    }
}
