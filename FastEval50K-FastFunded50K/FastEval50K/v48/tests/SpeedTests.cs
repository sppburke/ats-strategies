// The retained clean record, startup compilation, both timing lines, deferred exit lines and the
// trimmed hot-path work. A second part of DispatchTests, so all four suites run it on their own DLL.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Runtime;
using System.Text.RegularExpressions;
using System.Threading;
using NinjaTrader.Cbi;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.DrawingTools;
using A = NinjaTrader.Cbi.OrderAction;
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

sealed partial class DispatchTests
{
    const string Compiled = " live path prepared, methods=", ExitTiming = "waiting: exit timing ms ",
        Wanted = "exit wanted: ", Checking = "exit (", Retained = "lastInstalledCleanRecord";
    static readonly List<string> timing = new List<string>();
    static FieldInfo Once => typeof(Bot).GetField("livePathPrepared", BindingFlags.Static | BindingFlags.NonPublic);
    Order stopLeg, targetLeg;
    string Record => Get<string>("statePath");
    bool Reconcile() => (bool)Call("Reconcile", Day);
    bool Dispatching => (Get<string>("lastDecision") ?? "").Contains("checking FPX");

    // An open handle stays on its file. The kernel marks it deleted once another file takes the name,
    // so this counts replacements without trusting timestamps or contents.
    sealed class Original : IDisposable
    {
        readonly FileStream handle;
        public Original(string path) { handle = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete); }
        public bool Replaced => new FileInfo("/proc/self/fd/" + handle.SafeFileHandle.DangerousGetHandle()).LinkTarget
            .EndsWith(" (deleted)", StringComparison.Ordinal);
        public void Dispose() => handle.Dispose();
    }

    static bool Rewrites(string path, Action run)
    {
        using (var original = new Original(path)) { run(); return original.Replaced; }
    }

    // ---- a real primary bar, signal, position and close ----
    void Bar(DateTime at)
    {
        Clock(at);
        High[0] = Low[0] = Close[0] = Open[0] = Market;
        Volume[0] = 1;
        OnBarUpdate();
    }

    // Twenty-nine of thirty minutes below the VBreak2 barrier and VWAP. The next bar at this time sells.
    void Arm(DateTime at)
    {
        int elapsed = (at.Hour * 60 + at.Minute - 1020 + 1440) % 1440;
        Set("vDate", Day); Set("vbDate", Day); Set("vbValid", true); Set("vbAtr", 100.0);
        Set("vbOpen", Market + 100); Set("vbHigh", Market + 100); Set("vbLow", Market);
        Set("vbPV", (Market + 50) * 1000); Set("vbVol", 1000.0);
        Set("vbBucket", (elapsed - 1) / 30); Set("vbBucketCount", 29);
    }

    static DispatchTests BarEntry(DispatchTests d)
    {
        d.Arm(Day.AddHours(12));
        d.Bar(Day.AddHours(12));
        Check(d.Enters == 1 && d.E.OrderAction == A.SellShort && !d.Held, "bar-driven VBreak2 short");
        return d;
    }

    void Protect()
    {
        int side = E.OrderAction == A.Buy ? 1 : -1;
        Account.Orders.Add(E);
        Report(E, S.Working);
        Fill(E, Market, side);
        Account.Send(Get<double>("preCash") - .5);
        stopLeg = Make("Stop loss", 1, side > 0 ? A.Sell : A.BuyToCover, E.Name);
        targetLeg = Make("Profit target", 1, stopLeg.OrderAction, E.Name);
        stopLeg.OrderType = OrderType.StopMarket;
        stopLeg.StopPrice = Market - side * St * TickSize;
        targetLeg.OrderType = OrderType.Limit;
        targetLeg.LimitPrice = Market + side * Tg * TickSize;
        stopLeg.Oco = targetLeg.Oco = "pair";
        foreach (var leg in new[] { stopLeg, targetLeg }) { Account.Orders.Add(leg); Report(leg, S.Working); }
        Check(!Held && Get<int>("filledQty") == 1, "protected position");
    }

    static DispatchTests Position1()
    {
        var d = BarEntry(Start());
        d.Protect();
        d.Tick();
        Check(d.Exits == 0 && !d.Held, "supervised position");
        return d;
    }

    DateTime Due => Get<DateTime>("liveExitDeadline");
    void Deadline() { Clock(Due); Tick(); }

    void Settle(double ticks = 8)
    {
        double pre = Get<double>("preCash");
        int side = E.OrderAction == A.Buy ? 1 : -1;
        if (!Account.Orders.Contains(X)) { Account.Orders.Add(X); Report(X, S.Working); }
        foreach (var leg in new[] { stopLeg, targetLeg }) Report(leg, S.Cancelled);
        Fill(X, Market + side * ticks * TickSize, 0);
        Account.Send(pre + ticks * TickSize * 2 - 1);
        Tick();
        Check(!Held && !Get<bool>("recoveryRequired") && !Get<bool>("entryActive"), "settled");
    }

    // ---- SPD-002: retained clean record ----
    static void CleanRecordKept()
    {
        var d = Start();
        string path = d.Record, clean = File.ReadAllText(path);
        DateTime written = File.GetLastWriteTimeUtc(path);
        int sessions = d.Lines().Count(l => l.Contains(Session));
        for (int i = 1; i <= 3; ++i)
        {
            Check(!Rewrites(path, () => Check(d.Reconcile(), "reconciled")), "an identical record keeps its file");
            Check(File.GetLastWriteTimeUtc(path) == written && File.ReadAllText(path) == clean, "same write time and bytes");
            Check(d.Lines().Count(l => l.Contains(Session)) == sessions + i, "the session line still proves the log");
        }
        Original marker = null;
        bool atSession = true, atOrder = false, marked = false;
        using (var before = new Original(path))
        {
            d.Printing = l => { if (l.Contains(Session)) atSession = before.Replaced; };
            d.OnEntry = o => { atOrder = before.Replaced; marked = d.Marked; marker = new Original(path); };
            BarEntry(d);
        }
        d.Printing = null;
        Check(!atSession && atOrder && marked, "one replacement before the order, and it is the recovery marker");
        Check(d.Get<string>(Retained) == null, "a marker is never retained");
        using (marker)
        {
            d.Protect();
            d.Deadline();
            Check(d.Exits == 1 && !marker.Replaced && d.Marked, "the exit needs no state write");
            d.Settle();
            Check(marker.Replaced && !d.Marked && File.ReadAllLines(path).Contains("confirmedProfit=3"), "settlement replaces the marker");
        }
        Check(d.Get<string>(Retained) == null, "a settlement is never retained");
        Check(Rewrites(path, () => d.Reconcile()) && !Rewrites(path, () => d.Reconcile()), "one full write, then retained again");
        Check(Directory.GetFiles(Path.GetDirectoryName(path), "*.tmp").Length == 0, "no temporary files left");
    }

    static void ExternalChange(string change)
    {
        var d = Start();
        string path = d.Record, clean = File.ReadAllText(path), edited = clean.Replace("floor=-2000", "floor=-1000");
        DateTime written = File.GetLastWriteTimeUtc(path);
        Check(edited != clean && edited.Length == clean.Length && !Rewrites(path, () => d.Reconcile()), "retained before the change");
        bool late = false;
        switch (change)
        {
            case "appended": File.AppendAllText(path, "note=1\n"); break;
            case "truncated": File.WriteAllText(path, ""); break;
            case "same length": File.WriteAllText(path, edited); break;
            case "same length and time": File.WriteAllText(path, edited); File.SetLastWriteTimeUtc(path, written); break;
            case "write time": File.SetLastWriteTimeUtc(path, written.AddSeconds(1)); break;
            case "replaced copy": File.WriteAllText(path + ".copy", clean); File.Move(path + ".copy", path, true); break;
            case "deleted": File.Delete(path); break;
            // The account reads sit between comparing the record and trusting the file.
            case "during the checks": d.Account.OnRead = () => { if (!late) { late = true; File.WriteAllText(path, edited); } }; break;
        }
        if (change == "deleted")
        {
            d.Signal();
            Check(d.Calls == 0 && d.Held && !d.Get<bool>("stateOk") && !File.Exists(path), "a missing record stops the strategy before any order");
            Check(d.Log.Any(l => l.Contains("HOLD: state write failed: ")), "and says why");
            return;
        }
        Check(Rewrites(path, () => Check(d.Reconcile(), "reconciled")), "a changed file is written in full");
        d.Account.OnRead = null;
        Check(File.ReadAllText(path) == clean && !d.Held, "the strategy's own record is durable again");
        Check(!Rewrites(path, () => d.Reconcile()), "and retained again");
        d.Signal();
        Check(d.Enters == 1 && d.Marked && !d.Held, "entry with its own marker");
    }

    static void ChangedRecord(string field)
    {
        var d = Start();
        string path = d.Record, expected = null;
        DateTime day = Day;
        Check(!Rewrites(path, () => d.Reconcile()), "retained before the change");
        switch (field)
        {
            case "balance": d.Set("confirmedProfit", 25.0); d.Account.Cash = 50025; expected = "confirmedProfit=25"; break;
            case "sub-cent balance": d.Account.Cash = 50000.004; expected = "confirmedProfit=0.00"; break;
            case "model": d.Set("xi", 12.5); expected = "modelProfit=12.5"; break;
            case "daily": d.Set("dayPnl", -3.0); expected = "dayPnl=-3"; break;
            case "floor": d.FloorOverride = 48500; expected = "floor=-1500"; break;
            case "status": d.Set("status", "FAILED"); expected = "status=FAILED"; break;
            case "date":
                day = Day.AddDays(1);
                d.Clock(day.AddHours(9));
                d.Call("NewBotDay", day);
                expected = "lastEod=2026-12-22";
                break;
        }
        Func<bool> reconcile = () => (bool)d.Call("Reconcile", day);
        Check(Rewrites(path, () => Check(reconcile(), "reconciled")), "a changed record is written in full");
        Check(File.ReadAllLines(path).Any(l => l.StartsWith(expected, StringComparison.Ordinal)), "the new value is durable");
        Check(!Rewrites(path, () => reconcile()) && !d.Held, "then the new record is the retained one");
    }

    void Forge(string record)
    {
        var file = new FileInfo(Record);
        Set(Retained, record);
        Set("lastInstalledLength", file.Length);
        Set("lastInstalledWriteTicks", file.LastWriteTimeUtc.Ticks);
    }

    // Even a forged match cannot turn a marker or a settlement into a skipped write.
    static void NeverSkipped()
    {
        var d = Position1();
        d.Forge(File.ReadAllText(d.Record));
        Check(Rewrites(d.Record, () => Check((bool)d.Call("SaveState", null, 0.0, null), "saved")) && d.Marked, "marker always replaced");
        d.Deadline();
        d.Settle();
        string final = File.ReadAllText(d.Record);
        Release();
        d = Position1();
        d.Deadline();
        d.Printing = l => { if (l.Contains("cash observed ")) { File.WriteAllText(d.Record, final); d.Forge(final); } };
        using (var disk = new Original(d.Record))
        {
            d.Settle();
            Check(disk.Replaced && File.ReadAllText(d.Record) == final, "settlement always replaced");
        }
        Release();
        foreach (string loss in new[] { "LoseOwnership", "Hold" })
        {
            d = Start();
            d.Reconcile();
            d.Call(loss, "injected");
            Check(!Rewrites(d.Record, () => Check(!d.Reconcile(), "held")), "no save after " + loss);
            Check(loss == "Hold" || d.Get<string>(Retained) == null, "lost ownership drops the record");
            Release();
        }
    }

    // A failing disk that the skipped write no longer reveals must still stop the entry at its marker.
    static void DiskFailure()
    {
        if (Environment.UserName == "root") return; // permissions do not bind root
        var d = Start();
        string folder = Path.GetDirectoryName(d.Record), clean = File.ReadAllText(d.Record);
        var mode = File.GetUnixFileMode(folder);
        File.SetUnixFileMode(folder, UnixFileMode.UserRead | UnixFileMode.UserExecute);
        try
        {
            Check(d.Reconcile() && !d.Held, "nothing to write");
            d.Signal();
        }
        finally { File.SetUnixFileMode(folder, mode); }
        Check(d.Calls == 0 && d.Held && !d.Get<bool>("stateOk") && File.ReadAllText(d.Record) == clean, "no order without a durable marker");
    }

    // Another thread owns one monitor from the last cash read of the repeated checks.
    static void BusyChecks()
    {
        foreach (string name in new[] { "Orders", "Executions", "Positions", "holdLock", "cashLock" })
        {
            var d = Start();
            d.Inject("cash", 0, null);
            Check(!Rewrites(d.Record, () => d.Reconcile()), "retained");
            int last = d.reads;
            object monitor = name == "Orders" ? d.Account.Orders : name == "Executions" ? d.Account.Executions :
                name == "Positions" ? (object)d.Account.Positions : d.Get<object>(name);
            Thread owner = null;
            using (var taken = new ManualResetEventSlim())
            {
                d.Inject("cash", last, () =>
                {
                    owner = new Thread(() => { lock (monitor) { taken.Set(); Thread.Sleep(120); } });
                    owner.Start();
                    taken.Wait();
                });
                Check(!d.Reconcile() && d.Held && !d.Get<bool>("stateOk"), "a busy " + name + " still vetoes");
                owner.Join();
            }
            Check(d.Get<string>(Retained) == null, "a failed check drops the record");
            Release();
        }
    }

    static void Restarted()
    {
        var d = Start();
        string path = d.Record, folder = NinjaTrader.Core.Globals.UserDataDir;
        d.Go(State.Terminated);
        Check(Rewrites(path, () => Start(folder: folder)), "a restart installs its own record");
#if !FUNDED && !MFFU_FUNDED
        d = Start(configure: s => { s.DrillOnly = true; s.DrillSide = 1; s.DrillTimes = "09:15"; s.DrillAccount = s.Account.Name; });
        for (int i = 0; i < 2; ++i) Check(Rewrites(d.Record, () => d.Reconcile()), "drills keep the full transaction");
#endif
    }

    // ---- startup compilation ----
    static int Own(Type type)
    {
        if (type.ContainsGenericParameters) return 0;
        const BindingFlags own = BindingFlags.DeclaredOnly | BindingFlags.Static | BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
        return type.GetMethods(own).Count(m => !m.IsAbstract && !m.ContainsGenericParameters) +
            type.GetConstructors(own).Count(c => !c.IsStatic) + type.GetNestedTypes(own).Sum(Own);
    }

    static void Prepared()
    {
        Once.SetValue(null, 0);
        var analyzer = Start(analyzer: true);
        Check((int)Once.GetValue(null) == 0 && !analyzer.Log.Any(l => l.Contains(Compiled)), "never in the Analyzer");
        var d = Start();
        var line = Regex.Match(d.Log.Single(l => l.Contains(Compiled)), @"\A" + typeof(Bot).Name + Compiled + @"(\d+), ms=\d+\z");
        Check(line.Success && int.Parse(line.Groups[1].Value) == Own(typeof(Bot)) + Own(typeof(HashSet<double>)), "every method, closure and record");
        Check(!d.Lines().Any(l => l.Contains(Compiled)), "Output window only");
        Check(!Start().Log.Any(l => l.Contains(Compiled)), "once per process");
        Once.SetValue(null, 0);
        Start(configure: s => s.Printing = l => { if (l.Contains(Compiled)) throw new IOException("injected"); });
    }

    // ---- SPD-001: waterfalls ----
    static double[] Fields(string line, string pattern)
    {
        var match = Regex.Match(line.Substring(24), @"\A" + pattern.Replace("#", @"(\d+\.\d)") + @"\z");
        Check(match.Success, "numeric fields only: " + line);
        return match.Groups.Cast<Group>().Skip(1).Select(g => double.Parse(g.Value, CultureInfo.InvariantCulture)).ToArray();
    }

    // Exactly one new line since the log had this many.
    static string Saved(DispatchTests d, string text, int logged = 0)
    {
        var lines = d.Lines().Skip(logged).ToArray();
        string line = lines[One(lines, text)];
        timing.Add(line);
        return line;
    }

    static void EntryWaterfall()
    {
        var d = AfterTrade();
        d.Arm(Day.AddHours(12));
        bool watch = false, save = false, check = false;
        d.Account.OnRead = () =>
        {
            if (!watch) { watch = true; Thread.Sleep(30); }
            else if (d.Calls == 2 && !check) { check = true; Thread.Sleep(50); }
        };
        d.Account.Executions[0].ReadFee = () =>
        {
            if (save || !d.Get<bool>("recoveryRequired") || d.Get<bool>("markerInstalled")) return;
            save = true;
            Thread.Sleep(35);
        };
        d.Printing = l => { if (l.Contains(Session)) Thread.Sleep(40); };
        d.OnStop = () => Thread.Sleep(45);
        d.OnEntry = o => Thread.Sleep(60);
        d.High[0] = d.Low[0] = d.Close[0] = d.Open[0] = d.Market;
        d.Clock(Day.AddHours(12));
        d.Account.Connection.Now = Day.AddHours(12).AddSeconds(1.5);
        int logged = d.Lines().Length;
        var wall = Stopwatch.StartNew();
        d.OnBarUpdate();
        double elapsed = wall.Elapsed.TotalMilliseconds;
        Check(d.Enters == 1 && !d.Held && d.Get<long>("barEnterTs") == 0, "bar-driven entry, mark cleared");
        double[] ms = Fields(Saved(d, Timing, logged), "waiting: dispatch timing ms barToSub=# watch=# recon=# total=# save=# brackets=# check=# enter=# barLag=1500\\.0");
        Check(ms[1] >= 29 && ms[2] >= 39 && ms[4] >= 34 && ms[5] >= 44 && ms[6] >= 49 && ms[7] >= 59, "each stage owns its delay");
        Check(Math.Abs(ms[3] - ms.Skip(4).Sum()) <= .3, "stages add up to the total");
        Check(ms[0] >= ms[1] + ms[2] - .2 && ms[0] + ms[3] <= elapsed + .2, "bar entry to order return is covered once");
        Release();
        d = Start();
        d.Signal();
        Fields(Saved(d, Timing), "waiting: dispatch timing ms recon=# total=# save=# brackets=# check=# enter=# barLag=0\\.0");
    }

    static void ExitWaterfall()
    {
        var d = Position1();
        DateTime due = d.Due;
        bool watch = false, prep = false;
        d.Account.OnRead = () => { if (!watch) { watch = true; Thread.Sleep(30); } };
        d.PriceRead = () => { if (d.Dispatching && !prep) { prep = true; Thread.Sleep(40); } };
        d.OnExit = o => Thread.Sleep(60);
        d.Clock(due);
        d.Account.Connection.Now = due.AddMilliseconds(250);
        d.OnBarUpdate();
        Check(d.Exits == 1 && !d.Held, "exit on its bar");
        double[] ms = Fields(Saved(d, ExitTiming), "waiting: exit timing ms barToExit=# prep=# exitCall=# barLag=250\\.0");
        Check(ms[0] >= 29 && ms[1] >= 39 && ms[2] >= 59, "each stage owns its delay");
        var lines = d.Lines();
        File.WriteAllLines("exit.log", lines.Skip(One(lines, Wanted)));
        Release();
        // A timer has no bar. The previous bar's mark must not leak into its line.
        d = Position1();
        d.Deadline();
        Check(d.Exits == 1, "exit on the watchdog");
        Fields(Saved(d, ExitTiming), "waiting: exit timing ms prep=# exitCall=# barLag=0\\.0");
        Release();
        d = Start(analyzer: true);
        d.Signal();
        d.Fill(d.E, d.Market, 1);
        d.Call("ExitPosition");
        Check(d.Exits == 1 && !d.Log.Any(l => l.Contains(" timing ms ")), "nothing in the Analyzer");
    }

    // ---- SPD-004: deferred exit lines, unchanged vetoes ----
    static void ExitLines(string mode)
    {
        var d = Position1();
        string path = d.LogPath, order = null;
        bool once = false, early = true;
        Action<Action> preparing = act => d.PriceRead = () => { if (d.Dispatching && !once) { once = true; act(); } };
        d.OnExit = o =>
        {
            early = d.Log.Any(l => l.Contains(Wanted) || l.Contains("checking FPX")) || File.ReadAllLines(path).Any(l => l.Contains(Wanted));
            order = o.Name;
            if (mode == "callback") { d.Account.Orders.Add(o); d.Report(o, S.Working); }
            if (mode == "throwing call") throw new InvalidOperationException("injected");
        };
        d.NullExit = mode == "null order";
        if (mode == "connection lost") preparing(() => d.Account.Connection.Status = ConnectionStatus.ConnectionLost);
        if (mode == "manual switch") preparing(() => File.WriteAllText(d.Switch, ""));
        if (mode == "cash moved") preparing(() => d.Account.Send(d.Account.Cash + 3));
        if (mode == "stop filled") preparing(() => { d.Report(d.targetLeg, S.Cancelled); d.Fill(d.stopLeg, d.stopLeg.StopPrice, 0); });
        if (mode == "pair cancelled") preparing(() => { d.Report(d.stopLeg, S.Cancelled); d.Report(d.targetLeg, S.Cancelled); });
        if (mode == "unwritable log") d.Set("liveLogPath", Path.GetDirectoryName(path));
        if (mode == "failing print") d.Printing = l => { if (l.Contains(Wanted)) throw new IOException("injected"); };
        if (mode == "slot end") { d.Clock(d.Due); d.Account.Connection.Now = d.Due.AddSeconds(-1); d.OnBarUpdate(); }
        else d.Deadline();
        d.PriceRead = null;
        d.Printing = null;
        d.Set("liveLogPath", path);
        bool vetoed = mode == "connection lost" || mode == "manual switch" || mode == "cash moved" || mode == "stop filled" || mode == "pair cancelled";
        Check(d.Exits == (vetoed ? 0 : 1), "order calls: " + mode);
        if (vetoed) Check(once, "changed during the preparation");
        else Check(!early && order == "FPX1_" + d.E.Name && d.X.Quantity == 1 && d.X.OrderType == OrderType.Market, "no line before the order call");
        if (mode == "unwritable log" || mode == "failing print")
        {
            Check(d.Held, "a failing log latches HOLD after the exit, never instead of it");
            d.Tick();
            Check(d.Exits == 1, "exactly once");
            return;
        }
        var lines = d.Lines();
        int w = One(lines, Wanted + (mode == "slot end" ? "end of the slot" : "scheduled CT deadline ")), c = Array.FindIndex(lines, l => l.Contains(" checking FPX1_"));
        Check(w < c && lines.Count(l => l.Contains(" checking FPX1_")) == 1, "wanted, then checking");
        if (vetoed) Check(lines.Skip(c + 1).Any(l => l.Contains(") withheld on final exposure")) || d.Get<bool>("tradeBooked"), "then the refusal");
        else if (mode == "null order") Check(c < One(lines, "FPX1_"), "then the null return");
        else if (mode == "throwing call") Check(c < One(lines, "HOLD: FPX1_"), "then the failure");
        else Check(c < One(lines, "FPX1_") && One(lines, "FPX1_") < One(lines, ExitTiming), "then the return and its timing");
        if (mode == "callback") Check(c < Array.FindIndex(lines, l => l.Contains(" FPX1_") && l.Contains("order ")), "a nested callback follows both");
        Check(lines.Count(l => l.Contains(ExitTiming)) == (vetoed || mode == "throwing call" ? 0 : 1), "timing only when the call returned");
        Ordered(lines);
    }

    static void UnlockedLines()
    {
        // The watch cannot start while another thread owns the ledger. The request itself is still logged.
        var d = Position1();
        object ledger = d.Get<object>("ledgerLock");
        using (var taken = new ManualResetEventSlim())
        using (var release = new ManualResetEventSlim())
        {
            var owner = new Thread(() => { lock (ledger) { taken.Set(); release.Wait(); } });
            owner.Start();
            taken.Wait();
            d.Call("RequestExit", "end of the slot");
            release.Set();
            owner.Join();
        }
        Check(d.Exits == 0 && d.Get<bool>("exitWanted"), "request kept for the next audit");
        One(d.Lines(), Wanted + "end of the slot");
    }

    static void CoverageText()
    {
        var d = Position1();
        const string text = "stop coverage 1/1, targets 1, protected";
        Func<int> logged = () => d.Lines().Count(l => l.Substring(24) == text);
        string kept = d.Get<string>("lastCoverage");
        Check(kept == text && logged() == 1, "logged once");
        for (int i = 0; i < 3; ++i) d.Tick();
        Check(object.ReferenceEquals(d.Get<string>("lastCoverage"), kept) && logged() == 1, "unchanged coverage is not formatted");
        d.Set("lastCoverage", null);
        d.Tick();
        Check(logged() == 2, "a new trade with the same numbers logs again");
        d.Set("lastCoverage", "partial close lot allocation unresolved, 1 exposed");
        d.Tick();
        Check(logged() == 3, "so does coverage after another message");
        d.Market = d.stopLeg.StopPrice;
        d.Tick();
        Check(d.Get<string>("lastCoverage") == "stop coverage 0/1, targets 1, unsafe or closing", "a touched stop changes the numbers");
    }

    // ---- SPD-005 ----
    static void HistoryCheck()
    {
        var d = Start();
        var complete = (Func<bool>)Delegate.CreateDelegate(typeof(Func<bool>), d, typeof(Bot).GetMethod("HistoryComplete", Private));
        var random = new Random(48);
        string[] ids = { null, "", " ", "a", "A", "b", "\u00e9", "e\u0301" };
        Func<HashSet<string>> some = () => new HashSet<string>(ids.Where(_ => random.Next(3) != 0));
        HashSet<string> before = d.Get<HashSet<string>>("beforeEntry"), seeds = d.Get<HashSet<string>>("seedOrders");
        int agreed = 0;
        for (int i = 0; i < 20000; ++i)
        {
            HashSet<string> rows = some(), orders = some(), links = some();
            before.Clear();
            seeds.Clear();
            foreach (string id in ids) { if (random.Next(4) == 0) before.Add(id); if (random.Next(4) == 0) seeds.Add(id); }
            d.Set("lastExecRows", rows);
            d.Set("lastOrderRows", orders);
            d.Set("lastLinks", links);
            // The v48 expression, with its temporary union.
            var represented = new HashSet<string>(orders);
            represented.UnionWith(links);
            bool expected = before.IsSubsetOf(rows) && seeds.IsSubsetOf(represented);
            if (complete() != expected) throw new Exception("history check differs from the set expression");
            if (expected) ++agreed;
        }
        Check(agreed > 1000 && agreed < 19000, "both outcomes exercised");
        long from = GC.GetAllocatedBytesForCurrentThread();
        for (int i = 0; i < 100; ++i) complete();
        Check(GC.GetAllocatedBytesForCurrentThread() == from, "no allocation");
    }

    static void StatusLabel()
    {
        var d = Start();
        int drawn = Draw.Texts;
        d.Call("ShowStatus");
        Check(Draw.Texts == drawn, "nothing without a chart");
        d.ChartControl = new object();
        for (int i = 0; i < 3; ++i) { d.Tick(); d.Bar(Day.AddHours(10).AddMinutes(i)); }
        Check(Draw.Texts == drawn + 1, "one label for unchanged values");
        d.Set("yardstick", 101.0);
        Draw.OnText = () => throw new InvalidOperationException("injected");
        try { d.Call("ShowStatus"); }
        catch (TargetInvocationException) { ++drawn; }
        finally { Draw.OnText = null; }
        d.Tick();
        d.Tick();
        Check(Draw.Texts == drawn + 1, "a failed label is drawn again, once");
        d.ChartControl = null;
    }

    static void SpeedTests(Action<string, Action> test)
    {
        test("identical clean record is not rewritten, marker and settlement are", CleanRecordKept);
        foreach (string change in new[] { "appended", "truncated", "same length", "same length and time", "write time", "replaced copy", "deleted", "during the checks" })
            test("record changed outside the strategy: " + change, () => ExternalChange(change));
        foreach (string field in new[] { "balance", "sub-cent balance", "model", "daily", "floor", "status", "date" })
            test("changed record always written in full: " + field, () => ChangedRecord(field));
        test("no forged match skips a marker or a settlement", NeverSkipped);
        test("disk failure behind a retained record", DiskFailure);
        test("busy monitors during the repeated checks", BusyChecks);
        test("restart and drills write in full", Restarted);
        test("live path compiled once at startup", Prepared);
        test("entry waterfall from a real bar", EntryWaterfall);
        test("scheduled exit waterfall from a real bar", ExitWaterfall);
        foreach (string mode in new[] { "dispatched", "slot end", "callback", "null order", "throwing call", "unwritable log", "failing print",
                                        "connection lost", "manual switch", "cash moved", "stop filled", "pair cancelled" })
            test("scheduled exit lines: " + mode, () => ExitLines(mode));
        test("exit request logged while the ledger is busy", UnlockedLines);
        test("coverage text formatted only on change", CoverageText);
        test("history check matches the set expression, without allocation", HistoryCheck);
        test("status label drawn only on change", StatusLabel);
        test("timing lines kept for both log readers", () =>
        {
            Check(timing.Count == 4, "entry and exit, with and without a bar");
            File.WriteAllLines("timing.log", timing);
        });
    }

    // One fresh process per mode, with full compilation as on .NET Framework. "ondemand" suppresses the
    // startup compilation, which leaves v48's behavior. Thirty idle bars and audits precede the signal.
    internal static int Cold(string mode)
    {
        Check = (passed, text) => { if (!passed) throw new Exception(text); };
        if (mode == "ondemand") Once.SetValue(null, 1);
        var d = Start();
        for (int i = 1; i < 30; ++i) { d.Bar(Day.AddHours(11.5).AddMinutes(i)); d.Tick(); }
        long called = 0, entered = 0, exited = 0;
        d.OnEntry = o => { called = Stopwatch.GetTimestamp(); entered = JitInfo.GetCompiledMethodCount(true); };
        d.OnExit = o => exited = Stopwatch.GetTimestamp();
        d.Arm(Day.AddHours(12));
        d.Clock(Day.AddHours(12));
        long methods = JitInfo.GetCompiledMethodCount(true), from = Stopwatch.GetTimestamp();
        TimeSpan jit = JitInfo.GetCompilationTime(true);
        d.OnBarUpdate();
        jit = JitInfo.GetCompilationTime(true) - jit;
        Check(d.Enters == 1, "cold entry");
        double entry = (called - from) * 1000.0 / Stopwatch.Frequency;
        d.Protect();
        for (int i = 1; i < 30; ++i) { d.Bar(Day.AddHours(14).AddMinutes(i)); d.Tick(); }
        d.Clock(d.Due);
        from = Stopwatch.GetTimestamp();
        d.OnBarUpdate();
        Check(d.Exits == 1, "cold exit");
        double exit = (exited - from) * 1000.0 / Stopwatch.Frequency;
        bool ok = mode == "ondemand" ? entered - methods > 20 : entered - methods < 10;
        Console.WriteLine(string.Format(CultureInfo.InvariantCulture,
            "{0} cold start {1} {2}: first entry {3:F1} ms from bar to order call, {4} methods compiled before it, {5:F1} ms compiling; first exit {6:F1} ms",
            ok ? "PASS" : "FAIL", typeof(Bot).Name, mode, entry, entered - methods, jit.TotalMilliseconds, exit));
        Release();
        return ok ? 0 : 1;
    }
}
