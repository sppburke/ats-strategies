// Offline NT8 callbacks adapted from the v7 Driver, LiveSupport and V7Test fixtures.
// The simulated playback clock and WatchTick drive the actual strategy assembly.
using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using NinjaTrader.Cbi;
using NinjaTrader.Core;
using NinjaTrader.NinjaScript;
using Bot = NinjaTrader.NinjaScript.Strategies.FastFundedMffu.FastFunded50K_MFFU;
using S = NinjaTrader.Cbi.OrderState;
using M = NinjaTrader.Cbi.MarketPosition;
using A = NinjaTrader.Cbi.OrderAction;

sealed class MffuFundedTests : Bot
{
    const BindingFlags Private = BindingFlags.Instance | BindingFlags.NonPublic;
    static readonly Type T = typeof(Bot);
    static readonly DateTime Noon = new DateTime(2027, 1, 27, 12, 0, 0);
    static readonly List<MffuFundedTests> Instances = new List<MffuFundedTests>();
    static int passed, failed, checks;
    string folder;
    Order stop, target;
    DateTime Now { get => Account.Connection.Now; set => Account.Connection.Now = value; }
    DateTime Deadline => Get<DateTime>("liveExitDeadline");
    string Record => Path.Combine(folder, "FastFunded50K_MFFU", Account.Name + ".txt");
    bool Held => Get<bool>("held");

    V Get<V>(string name) => (V)T.GetField(name, Private).GetValue(this);
    void Set(string name, object value) => T.GetField(name, Private).SetValue(this, value);
    object Call(string name, params object[] args)
    {
        try { return T.GetMethod(name, Private).Invoke(this, args); }
        catch (TargetInvocationException e) { throw e.InnerException; }
    }

    static void Check(bool ok, string label)
    {
        checks++;
        if (!ok) throw new Exception(label);
    }

    static void Test(string name, Action action)
    {
        try
        {
            action();
            Console.WriteLine("PASS " + name);
            passed++;
        }
        catch (Exception e)
        {
            failed++;
            Console.Error.WriteLine("FAIL " + name + " " + e);
            if (Instances.Count != 0) Console.Error.WriteLine(string.Join("\n", Instances.Last().Log.TakeLast(12)));
        }
        finally
        {
            foreach (var d in Instances)
                if (d.State != State.Terminated) d.Go(State.Terminated);
            Instances.Clear();
        }
    }

    bool Has(string text) => Log.Any(s => s.Contains(text));
    void Go(State state) { State = state; OnStateChange(); }
    void Tick() => Call("WatchTick", Get<object>("run"));
    void Bar(DateTime time) { Now = Time[0] = time; OnBarUpdate(); }
    static MffuFundedTests Create(DateTime when, Action<MffuFundedTests> setup = null,
                                  bool historical = false, bool expectHold = false, string dir = null)
    {
        var d = new MffuFundedTests();
        Instances.Add(d);
        Globals.UserDataDir = d.folder = dir ?? Path.Combine("fixtures", Guid.NewGuid().ToString("N"));
        Connection.PlaybackConnection = d.Account.Connection;
        d.Go(State.SetDefaults);
        d.Now = d.Time[0] = when;
        d.Bars.End = when.Date.AddHours(16);
        d.BacktestChain = historical;
        d.VerifiedRoundTurn = 0;
        setup?.Invoke(d);
        d.Go(State.Configure);
        d.Go(State.DataLoaded);
        d.Go(State.Historical);
        d.Call("NewBotDay", when.Date);
        d.Set("sessionEnd", d.Bars.End);
        d.Set("yardstick", 500d);
        if (historical) return d;
        d.Go(State.Realtime);
        d.Get<System.Threading.Timer>("watchTimer")?.Dispose();
        if (!expectHold)
        {
            Check(!d.Held && d.Get<bool>("validated") && d.TraceOrders, "realtime startup");
            d.Tick();
            Check(!d.Held, "first timer audit");
        }
        return d;
    }

    void Signal(DateTime time, int type = 3, int side = 1)
    {
        Now = Time[0] = time;
        Call("TryEnter", type, side, 40d, 80d, 420 + time.Hour * 60 + time.Minute, time.Date);
    }

    void Report(Order order, S state = S.Working, int filled = 0)
    {
        order.OrderState = state;
        order.Filled = filled;
        OnOrderUpdate(order, order.LimitPrice, order.StopPrice, order.Quantity, filled,
            order.AverageFillPrice, state, Now, ErrorCode.NoError, "");
    }

    void PositionAt(int signed)
    {
        Position.Instrument = PositionAccount.Instrument = Instrument;
        Position.Quantity = PositionAccount.Quantity = Math.Abs(signed);
        Position.MarketPosition = PositionAccount.MarketPosition = signed > 0 ? M.Long : signed < 0 ? M.Short : M.Flat;
        Account.Positions.Clear();
        if (signed != 0) Account.Positions.Add(PositionAccount);
        OnPositionUpdate(Position, Market, Position.Quantity, Position.MarketPosition);
    }

    void Fill(Order order, int net, int? partial = null)
    {
        int quantity = partial ?? order.Quantity;
        order.AverageFillPrice = Market;
        Report(order, partial.HasValue ? S.PartFilled : S.Filled, quantity);
        if (!BacktestChain) PositionAt(net);
        var e = new Execution { Order = order, Quantity = quantity, Price = Market, ExecutionId = "exec" + (++Serial) };
        if (!BacktestChain) Account.Executions.Add(e);
        OnExecutionUpdate(e, e.ExecutionId, Market, e.Quantity, net > 0 ? M.Long : net < 0 ? M.Short : M.Flat, order.OrderId, Now);
        if (BacktestChain) PositionAt(net);
    }

    void WorkingEntry()
    {
        Check(Enters == 1 && E != null, "entry sent");
        if (!BacktestChain) Account.Orders.Add(E);
        Report(E);
    }

    void OpenPosition(int? partial = null)
    {
        WorkingEntry();
        int side = E.OrderAction == A.Buy ? 1 : -1;
        int quantity = partial ?? E.Quantity;
        Fill(E, side * quantity, partial);
        A action = side > 0 ? A.Sell : A.BuyToCover;
        stop = Make("Stop loss", quantity, action, E.Name);
        stop.StopPrice = Market - side * St * TickSize;
        stop.OrderType = OrderType.StopMarket;
        target = Make("Profit target", quantity, action, E.Name);
        target.LimitPrice = Market + side * Tg * TickSize;
        target.OrderType = OrderType.Limit;
        stop.Oco = target.Oco = "fixture-pair";
        foreach (var order in new[] { stop, target })
        {
            if (!BacktestChain) Account.Orders.Add(order);
            Report(order);
        }
        Check(!Held && Get<int>("pos") == side, "owned position");
    }

    // Model the platform's managed OCO cancellations after the strategy exit fills.
    void CompleteExit()
    {
        if (!BacktestChain) Account.Orders.Add(X);
        Report(X);
        Market += 1;
        Fill(X, 0);
        Report(stop, S.Cancelled);
        Report(target, S.Cancelled);
        if (!BacktestChain) Tick();
    }

    static void Refuse(Action<MffuFundedTests> setup, string reason, DateTime? when = null)
    {
        var d = Create(when ?? Noon, setup, expectHold: true);
        Check(d.Held && d.Has(reason) && !d.Get<bool>("validated"), "refusal " + reason);
        d.Signal(d.Now);
        Check(d.Calls == 0 && !File.Exists(d.Record), "no orders or state on invalid startup");
    }

    static void Identity()
    {
        var d = Create(Noon);
        string banner = "FastFunded50K_MFFU v1, module " + T.Module.ModuleVersionId;
        Check(T.FullName == "NinjaTrader.NinjaScript.Strategies.FastFundedMffu.FastFunded50K_MFFU" &&
            d.Name == T.Name && T.BaseType == typeof(Strategy), "strategy identity");
        Check(d.Log[0].StartsWith(banner) && File.ReadAllText(Path.ChangeExtension(d.Record, ".log")).Contains(banner),
            "Print and Note banners");
        Check(d.Has("56 distinct CT releases, pad 5 minutes, valid through 2027-12-31"), "startup calendar");
        Check(d.Get<string>("statePath") == d.Record, "dedicated state folder");
        var lines = File.ReadAllLines(d.Record);
        const string keys = "format account mode FundedVersion start floor status lastEod confirmedProfit confirmedDate " +
            "modelProfit modelDate dayPnl dayPnlDate recoveryRequired pendingSignal pendingDate";
        Check(string.Join(" ", lines.Select(s => s.Split('=')[0])) == keys && lines.Contains("format=9") &&
              lines.Contains("mode=funded") && lines.Contains("FundedVersion=21"), "format 9 keys and version");
        var preset = T.GetProperty("FundedVersion", Private);
        Check(!preset.CanWrite && (int)preset.GetValue(d) == 21 && (bool)T.GetProperty("Funded", Private).GetValue(d), "locked preset");
        Check((int)T.GetField("SafetyFlat", BindingFlags.Static | BindingFlags.NonPublic).GetRawConstantValue() == 1325,
              "15:05 CT");
        Check(d.MaxMicros == 30 && d.FloorLock == 100 && d.TrailingDrawdown == 2000 &&
              d.EnforceTier1NewsBlackout && d.NewsBlackoutPadMinutes == 5 &&
              d.NewsScheduleValidThrough == "2027-12-31" && d.ExtraNewsBlackouts == "", "defaults");
        Check(!d.Get<bool>("fUseS6") && d.Get<bool>("fUseOpen") && d.Get<bool>("fUseMid") &&
              d.Get<double>("fShareS6") == .20 && d.Get<double>("fShareOpen") == .30 && d.Get<double>("fShareMid") == .20 &&
              d.Get<double>("fTargetMult") == 2 && d.Get<int>("fMicros") == 0, "slots and sizing");
        Check(d.Get<double>("fDayCap") == 0 && d.Get<double>("fDayLossCap") == 0 &&
              d.Get<double>("fRiskFrac") == .075 && d.Get<double>("fRiskFrac2") == .10 &&
              d.Get<bool>("fMin1") && d.Get<double>("fReserve") == 1500, "risk and payout preset");
        foreach (string prop in new[] { "EnforceTier1NewsBlackout", "NewsBlackoutPadMinutes", "ExtraNewsBlackouts", "NewsScheduleValidThrough" })
        {
            var p = T.GetProperty(prop);
            Check(p.IsDefined(typeof(NinjaScriptPropertyAttribute)) && p.GetCustomAttribute<DisplayAttribute>().GroupName == "MFFU News", prop);
        }
        Check(T.GetProperty("TradeLogPath").GetCustomAttribute<DisplayAttribute>().Description.Contains(
            @"Documents\NinjaTrader 8\FastFunded50K_MFFU\chain_<time>.csv"), "trade log description");
        var a = Create(Noon, historical: true);
        Check(Directory.GetFiles(Path.Combine(a.folder, T.Name), "chain_*.csv").Length == 2, "dedicated Analyzer logs");
    }

    static void Payouts()
    {
        var d = Create(Noon, historical: true);
        Action<double> settle = x => { d.Set("x", x); d.Set("dayPnl", x); d.Call("FundedDayEnd"); };
        settle(4099.99);
        Check(d.Get<int>("fPayouts") == 0 && d.Get<double>("floorRel") == 100, "below first minimum");
        settle(4100);
        Check(d.Get<int>("fPayouts") == 1 && d.Get<double>("x") == 3600 && d.Get<double>("fLastPostPayout") == 3600, "first $500");
        d.Set("fLastPostPayout", 3800d);
        settle(4299.99);
        Check(d.Get<int>("fPayouts") == 1, "fresh profit must reach $500 even if available exceeds it");
        settle(4300);
        Check(d.Get<int>("fPayouts") == 2 && d.Get<double>("x") == 3600, "repeat unlock at exactly $500 fresh profit");
        settle(8600);
        Check(d.Get<int>("fPayouts") == 3 && d.Get<double>("x") == 3600, "uncapped $5,000 repeat");
        d.Call("NewAccount");
        Check(d.Get<double>("fLastPostPayout") == 0 && d.Get<int>("fPayouts") == 0, "reset on replacement");
        settle(8800);
        Check(d.Get<int>("fPayouts") == 1 && d.Get<double>("x") == 3600, "uncapped first payout without consistency test");
    }

    static void RiskCap()
    {
        var d = Create(Noon, historical: true);
        d.Set("x", -1500d);
        d.Set("floorRel", -2000d);
        d.Set("yardstick", 1000d);
        foreach (double ticks in new[] { 160d, 200d, 201d, 250d })
        {
            object[] args = { 2, 1, ticks, 500d, 0d, 0d, 0d };
            bool ok = (bool)d.Call("FundedSize", args);
            Check(ticks <= 200 ? ok && (double)args[6] == 1 : !ok, "20% of $500 at " + ticks + " ticks");
        }
    }

    static void Calendar()
    {
        var d = Create(Noon);
        var events = d.Get<List<DateTime>>("tier1Events");
        Check(events.Count == 56 && events.Distinct().OrderBy(t => t).SequenceEqual(events), "sorted, unique calendar");
        foreach (string dates in new[] {
            "13:00 2026-01-28 2026-02-18 2026-03-18 2026-04-08 2026-04-29 2026-05-20 2026-06-17 2026-07-08 " +
            "2026-07-29 2026-08-19 2026-09-16 2026-10-07 2026-10-28 2026-11-18 2026-12-09 2026-12-30",
            "13:00 2027-01-27 2027-02-17 2027-03-17 2027-04-07 2027-04-28 2027-05-19 2027-06-09 2027-06-30 " +
            "2027-07-28 2027-08-18 2027-09-15 2027-10-06 2027-11-17 2027-12-08",
            "07:30 2026-12-04 2026-12-10 2027-01-08 2027-01-13 2027-02-05 2027-02-11 2027-03-05 2027-03-10 " +
            "2027-04-02 2027-04-13 2027-05-07 2027-05-12 2027-06-04 2027-06-10 2027-07-02 2027-07-14 " +
            "2027-08-06 2027-08-11 2027-09-03 2027-09-14 2027-10-08 2027-10-14 2027-11-05 2027-11-10 2027-12-03 2027-12-10" })
        {
            foreach (string date in dates.Substring(6).Split(' '))
            {
                DateTime ev = DateTime.ParseExact(date + " " + dates.Substring(0, 5), "yyyy-MM-dd HH:mm", CultureInfo.InvariantCulture);
                object[] args = { ev.AddMinutes(-6), DateTime.MinValue };
                Check((bool)d.Call("IsInTier1NewsBlackout", args) && (DateTime)args[1] == ev, "release " + ev);
                Check(!(bool)d.Call("IsInTier1NewsBlackout", ev.AddMinutes(-6).AddTicks(-1), null), "before " + ev);
                Check((bool)d.Call("IsInTier1NewsBlackout", ev.AddMinutes(5), null), "inclusive end " + ev);
                Check(!(bool)d.Call("IsInTier1NewsBlackout", ev.AddMinutes(5).AddTicks(1), null), "after " + ev);
            }
        }
    }

    static void BlackoutEntries()
    {
        foreach (bool analyzer in new[] { false, true })
        {
            var d = Create(Noon, historical: analyzer);
            foreach (int minute in new[] { 54, 55, 60, 65 })
            {
                d.Signal(Noon.AddMinutes(minute));
                Check(d.Calls == 0 && !d.Held && !d.Get<bool>("recoveryRequired"), "clean skip " + minute);
            }
            Check(analyzer || d.Log.Count(s => s.Contains("signal skipped, MFFU Tier-1 news blackout")) == 4, "four live skips");
            d.Signal(Noon.AddMinutes(66));
            Check(d.Enters == 1, "resume after 13:05");
        }
        var late = Create(Noon);
        late.Time[0] = Noon.AddMinutes(53);
        late.Now = Noon.AddMinutes(54);
        late.Call("TryEnter", 3, 1, 0d, 0d, 1193, Noon.Date);
        Check(late.Calls == 0 && late.Has("signal skipped, MFFU Tier-1 news blackout") && !late.Held, "wall clock veto");
        var changed = Create(Noon);
        changed.OnTarget = () => changed.Now = Noon.AddMinutes(54);
        changed.Signal(Noon.AddMinutes(53));
        Check(changed.Held && changed.Enters == 0, "dispatcher crossed blackout during setup");
    }

    static void TimerExit()
    {
        var d = Create(Noon);
        d.Set("dayPnl", 500d);
        d.Signal(Noon);
        d.OpenPosition();
        Check(d.Deadline == Noon.AddMinutes(55), "news-clamped deadline");
        d.Now = Noon.AddMinutes(55).AddSeconds(-1);
        d.Tick();
        Check(d.Exits == 0 && !d.Get<bool>("exitWanted"), "no early flatten");
        d.Now = Noon.AddMinutes(55);
        d.Tick();
        Check(d.Time[0] == Noon && d.Exits == 1 && d.X.Name == "FPX1_" + d.E.Name && d.X.Quantity == d.E.Quantity &&
            d.X.FromEntrySignal == d.E.Name && !d.Held, "12:55 FPX1 without any bars");
        d.Tick();
        Check(d.Exits == 1, "no duplicate exit");
        d.CompleteExit();
        Check(d.Account.Orders.All(o => o.OrderState == S.Filled || o.OrderState == S.Cancelled) &&
              d.Position.MarketPosition == M.Flat && d.Exits == 1, "managed cleanup callbacks");
        d.Account.Send(d.Account.Cash + 2 * d.E.Quantity);
        d.Tick();
        Check(!d.Held && !d.Get<bool>("recoveryRequired") && File.ReadAllText(d.Record).Contains("recoveryRequired=0"),
              "reconciled cash and flat ledger");
    }

    static void PendingEntry()
    {
        var d = Create(Noon);
        d.Signal(Noon.AddMinutes(53));
        d.WorkingEntry();
        d.OnCancel = order => Check(order == d.E, "cancel only owned entry");
        d.Now = Noon.AddMinutes(55);
        d.Tick();
        d.Tick();
        Check(d.Cancels == 1 && d.Exits == 0, "one pending-entry cancellation at deadline");
        d.Report(d.E, S.Cancelled);
        d.Tick();
        Check(d.Exits == 0, "no FPX without fills");
    }

    static void PartialEntry()
    {
        var d = Create(Noon);
        d.Set("yardstick", 100d);
        d.Signal(Noon);
        Check(d.E.Quantity > 1, "multi-micro fixture");
        d.OpenPosition(1);
        d.Now = Noon.AddMinutes(55);
        d.Tick();
        Check(d.Cancels == 1 && d.Exits == 0, "cancel unfilled remainder first");
        d.Report(d.E, S.Cancelled, 1);
        d.Tick();
        Check(d.Exits == 1 && d.X.Quantity == 1 && d.X.Name == "FPX1_" + d.E.Name,
              "exit exactly the confirmed partial fill");
    }

    static void OpenSlot()
    {
        DateTime morning = Noon.AddHours(-3);
        var d = Create(morning, s => {
            s.ExtraNewsBlackouts = "2027-01-27@10:00";
            s.NewsBlackoutPadMinutes = 30;
        });
        d.Signal(morning, type: 2);
        d.OpenPosition();
        Check(d.Deadline == morning.AddMinutes(30), "VORB clamped ahead of 11:15");
        d.Now = morning.AddMinutes(91);
        d.Tick();
        Check(d.Exits == 1 && d.X.Name == "FPX1_" + d.E.Name, "missed window still has an overdue exit");
    }

    static void BarExits()
    {
        foreach (bool analyzer in new[] { true, false })
        {
            var d = Create(Noon, historical: analyzer);
            d.Signal(Noon, side: -1);
            d.OpenPosition();
            if (!analyzer) d.Set("liveExitDeadline", Noon.AddMinutes(150)); // exercise the independent bar fallback
            d.Bar(Noon.AddMinutes(54));
            Check(d.Exits == 0, "entry-only pre-pad minute");
            d.Bar(Noon.AddMinutes(55));
            Check(d.Exits == 1 && d.X.Name == (analyzer ? "FPX" : "FPX1_" + d.E.Name) && d.X.OrderAction == A.BuyToCover, "short bar exit");
            d.Bar(Noon.AddHours(1));
            Check(d.Exits == 1, "no repeated bar exit");
        }
        var disabled = Create(Noon, s => s.EnforceTier1NewsBlackout = false, historical: true);
        disabled.Signal(Noon.AddMinutes(55));
        disabled.OpenPosition();
        disabled.Bar(Noon.AddHours(1));
        Check(disabled.Exits == 0, "Analyzer-only bypass");
    }

    static void ExtraDates()
    {
        DateTime day = new DateTime(2028, 1, 26, 12, 0, 0);
        var d = Create(day, s => {
            s.NewsScheduleValidThrough = "2028-12-31";
            s.ExtraNewsBlackouts = "2028-01-26@13:00";
        });
        d.Signal(day.AddMinutes(55));
        Check(d.Enters == 0 && d.Has("signal skipped, MFFU Tier-1 news blackout"), "2028 extension");
        var more = Create(day, s => {
            s.NewsScheduleValidThrough = "2028-12-31";
            s.ExtraNewsBlackouts = "2028-01-26@13:00;2028-01-26@12:30;2028-01-26@12:30;2028-01-26@12:33";
            s.NewsBlackoutPadMinutes = 3;
        });
        DateTime end = day.AddMinutes(150);
        Check(more.Has("59 distinct") &&
              (DateTime)more.Call("NextPreNewsFlattenDeadline", day, end) == day.AddMinutes(27), "earliest distinct custom deadline");
        Check((DateTime)more.Call("NextPreNewsFlattenDeadline", day.AddMinutes(27), end) == day.AddMinutes(30), "strictly future deadline");
        Check((DateTime)more.Call("NextPreNewsFlattenDeadline", day, day.AddMinutes(15)) == day.AddMinutes(15), "respect earlier slot");
        Check((DateTime)more.Call("NextPreNewsFlattenDeadline", day.AddDays(-1), end) == end, "same date only");
        Check((bool)more.Call("Tier1Window", day.AddMinutes(33), false, null), "overlap after first window ends");
        more.Signal(day);
        Check(more.Enters == 1 && more.Deadline == day.AddMinutes(27), "custom live deadline");
    }

    static void VBreak2()
    {
        foreach (bool shortened in new[] { false, true })
        {
            DateTime noon = Noon.AddDays(1);
            var d = Create(noon, s => { if (shortened) s.Bars.End = noon.AddMinutes(45); });
            d.Set("dayPnl", 500d);
            d.Get<Queue<double>>("priorRanges").Enqueue(100);
            d.Open[0] = d.Close[0] = d.High[0] = d.Low[0] = 20000;
            d.Volume[0] = 1;
            d.Bar(noon.AddHours(-19).AddMinutes(1)); // 17:01 CT, first bar of trading date
            for (int i = -29; i <= 0; ++i)
            {
                if (i == 0) d.High[0] = d.Close[0] = 20060;
                d.Bar(noon.AddMinutes(i));
            }
            Check(d.Get<bool>("shortened") == shortened && d.Get<bool>("vbComplete"), "VBreak2 signal fixture");
            Check(d.Enters == (shortened ? 0 : 1), "VBreak2 after +500, shortened=" + shortened);
            if (!shortened)
                Check(d.Get<int>("pType") == 3 && d.Deadline == noon.AddMinutes(150), "ordinary 14:30 CT deadline");
        }
    }

    static void Restart()
    {
        var d = Create(Noon);
        d.Signal(Noon);
        Check(File.ReadAllText(d.Record).Contains("recoveryRequired=1"), "pending marker");
        d.Go(State.Terminated);
        var restarted = Create(Noon.AddMinutes(1), expectHold: true, dir: d.folder);
        Check(restarted.Held && restarted.Has("previous trade requires reconciliation") &&
            restarted.Deadline == Noon.AddMinutes(55) && restarted.Calls == 0, "recovery bound with no adoption");
    }

    static void StageTwo(bool adversarial)
    {
        var d = Create(Noon, s => { s.MaxMicros = 1; s.VerifiedRoundTurn = -1; });
        d.Signal(Noon);
        d.OpenPosition();
        double initial = d.Account.Cash;
        if (adversarial) d.Account.Send(initial - 20.50);
        else foreach (double debit in new[] { .35, .54, .55, .94 }) d.Account.Send(initial - debit);
        d.Now = Noon.AddMinutes(55);
        d.Tick();
        Check(d.Get<bool>("exitWanted"), "deadline exit requested");
        if (adversarial)
            Check(d.Get<bool>("closeHint") && d.Exits == 0, "large loss vetoes duplicate exit");
        else
        {
            Check(!d.Get<bool>("closeHint") && d.Exits == 1 && d.X.Name == "FPX1_" + d.E.Name, "bounded four-item burst permits exit");
            d.CompleteExit();
            Check(d.Held && d.Has("commission unverified") && d.Get<bool>("recoveryRequired"), "post-close reconciliation hold");
        }
    }

    static int Main()
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        Test("identity, preset 21, state, calendar and properties", Identity);
        Test("reject 31 micros", () => Refuse(s => s.MaxMicros = 31, "MFFU Rapid EOD 50K allows at most 30 micros"));
        Test("reject disabled news", () => Refuse(s => s.EnforceTier1NewsBlackout = false, "MFFU Rapid Sim-Funded requires EnforceTier1NewsBlackout=true"));
        Test("reject pads 2 and 31", () => {
            foreach (int pad in new[] { 2, 31 }) Refuse(s => s.NewsBlackoutPadMinutes = pad, "NewsBlackoutPadMinutes");
        });
        Test("reject malformed dates and empty tokens", () => {
            foreach (var bad in new[] { "2027-02-29@13:00", "2027-01-02@24:00", "2027-01-02 13:00", "2027-1-02@13:00",
                "2028-01-26@13:00;", "2028-01-26@13:00;bad", " 2028-01-26@13:00", "2028-01-26@13:00:00" })
                Refuse(s => s.ExtraNewsBlackouts = bad, "ExtraNewsBlackouts");
            Refuse(s => s.NewsScheduleValidThrough = "2027-12-32", "NewsScheduleValidThrough");
        });
        const string expired = "MFFU Tier-1 news calendar expired; update ExtraNewsBlackouts and NewsScheduleValidThrough before trading";
        Test("expired 2028-01-05 startup", () => Refuse(null, expired, new DateTime(2028, 1, 5, 12, 0, 0)));
        Test("expiry on bar and silent 17:00 CT rollover", () => {
            foreach (bool silent in new[] { true, false })
            {
                var d = Create(Noon, s => s.NewsScheduleValidThrough = "2027-01-27");
                d.Now = Noon.AddHours(5);
                if (silent) d.Tick(); else d.Bar(d.Now.AddMinutes(1));
                Check(d.Held && d.Has(expired) && d.Enters == 0, "expired calendar rollover");
            }
        });
        Test("uncapped gross payouts and fresh-profit unlock", Payouts);
        Test("v7 forced-one-micro 20% risk boundary", RiskCap);
        Test("all built-in events and inclusive entry boundaries", Calendar);
        Test("FOMC entry blocks, resumption and dispatch race", BlackoutEntries);
        Test("VBreak2 at +$500, regular deadline and shortened-day guard", VBreak2);
        Test("FOMC watchdog FPX1 at 12:55 CT and managed cleanup", TimerExit);
        Test("cancel pending entry without a fill", PendingEntry);
        Test("cancel remainder before closing an owned partial fill", PartialEntry);
        Test("custom VORB deadline remains due across a clock gap", OpenSlot);
        Test("historical and realtime short exits on bar close", BarExits);
        Test("2028 extension, overlaps and custom padding", ExtraDates);
        Test("restart retains v7 recovery hold and clamps safety deadline", Restart);
        Test("Stage 2 bounded unverified entry debit and post-close hold", () => StageTwo(false));
        Test("Stage 2 adversarial cash veto", () => StageTwo(true));
        Console.WriteLine($"{passed}/{passed + failed} groups passed, {checks} checks, {failed} failures");
        return failed == 0 ? 0 : 1;
    }
}
