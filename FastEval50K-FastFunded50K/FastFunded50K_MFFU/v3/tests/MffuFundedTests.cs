// Offline NT8 callbacks adapted from the v7 Driver, LiveSupport and V7Test fixtures.
// The simulated playback clock and WatchTick drive the actual strategy assembly.
using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text.Json;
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
    string Record => Path.Combine(folder, "FastFunded50K_MFFU", Account.Name.Replace('-', '_') + ".txt");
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
            foreach (var instance in Instances) instance.VerifyWire();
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
        string banner = "FastFunded50K_MFFU v3, module " + T.Module.ModuleVersionId;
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
        foreach (var instance in new[] { late, changed })
            Check(Text(instance.Events("signal_blocked").Single(), "reason") == "NewsBlackout", "dispatch news attribution");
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
            if (shortened)
                Check(Text(d.Events("signal_blocked").Single(), "reason") == "ShortenedSession", "real shortened VBreak2");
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

    // Each execution gets its own managed OCO pair. Order.Filled is cumulative.
    static MffuFundedTests SplitOrder(int qty, bool cashOnly, int minute = 775, double fee = 1.90, double yardstick = 12.5)
    {
        DateTime start = minute == 775 ? Noon : Noon.AddDays(1);
        if (minute == 675) start = start.AddHours(-3);
        var d = Create(start, s => {
            s.MaxMicros = qty;
            s.VerifiedRoundTurn = fee;
            s.CashOnlyEntryPerMicro = cashOnly ? .95 : -1;
        });
        d.Set("yardstick", yardstick);
        d.Signal(start, minute == 675 ? 2 : 3);
        Check(d.Enters == 1 && d.E.Quantity == qty, "reserved " + qty);
        d.Account.Orders.Add(d.E);
        d.Report(d.E);
        return d;
    }

    void ExecutionCallback(Order o, int qty, double price)
    {
        var e = new Execution {
            Order = o, Quantity = qty, Price = price, ExecutionId = "exec" + ++Serial,
            Fee = CashOnlyEntryPerMicro < 0 && VerifiedRoundTurn > 0 ? .95 * qty : 0
        };
        Account.Executions.Add(e);
        OnExecutionUpdate(e, e.ExecutionId, price, qty, Position.MarketPosition, o.OrderId, Now);
    }

    void AddFill(int qty = 1)
    {
        int total = E.Filled + qty;
        E.AverageFillPrice = Market;
        Report(E, total == E.Quantity ? S.Filled : S.PartFilled, total);
        PositionAt(total);
        ExecutionCallback(E, qty, Market);
        var sl = Make("Stop loss", qty, A.Sell, E.Name);
        sl.OrderType = OrderType.StopMarket;
        sl.StopPrice = Market - St * TickSize;
        var tp = Make("Profit target", qty, A.Sell, E.Name);
        tp.OrderType = OrderType.Limit;
        tp.LimitPrice = Market + Tg * TickSize;
        sl.Oco = tp.Oco = "pair" + total;
        foreach (var leg in new[] { sl, tp })
        {
            Account.Orders.Add(leg);
            Report(leg);
        }
        Check(!Get<bool>("held") && Get<int>("filledQty") == total, "owned fill " + total);
    }

    void FillSplitExit(double points, bool dirty = false)
    {
        Account.Orders.Add(X);
        Report(X);
        X.AverageFillPrice = Market + points;
        Report(X, S.Filled, X.Quantity);
        PositionAt(0);
        ExecutionCallback(X, X.Quantity, X.AverageFillPrice);
        foreach (var leg in Account.Orders.Where(o => o.Oco.Length != 0 && o.OrderState == S.Working))
            if (!dirty || leg.Name != "Profit target") Report(leg, S.Cancelled);
    }

    void FinishSplit(bool dirty = false, bool separateFees = false)
    {
        FillSplitExit(1, dirty);
        if (separateFees) Account.Send(50000 - X.Quantity * 1.90);
        Account.Send(50000 + X.Quantity * (2 - 1.90));
        Tick();
    }

    void AtDeadline()
    {
        Now = Get<DateTime>("liveExitDeadline");
        Tick();
    }

    static void SplitRoundTrip(int minute, int fills, int gap, bool cashOnly, bool components,
                               bool preFill = false, int perFill = 1)
    {
        var d = SplitOrder(fills * perFill, cashOnly, minute);
        double[] amounts = components ? new[] { .35, .54, .55, .95 } : new[] { .95 };
        for (int i = 0; i < fills; ++i)
        {
            if (i != 0)
            {
                // Both the adapter timestamps and the strategy's monotonic clock see the gap.
                System.Threading.Thread.Sleep(gap);
                d.Now = d.Now.AddMilliseconds(gap);
            }
            if (!preFill) d.AddFill(perFill);
            foreach (double amount in amounts)
                d.Account.Send(50000 - perFill * (.95 * i + amount), !preFill);
            if (preFill)
            {
                d.AddFill(perFill); // Account.Get still returns the previous balance.
                Check(!(bool)d.Call("OrdinaryCashSafe", true), "stale cache blocks dispatch");
                d.Account.Cash = 50000 - perFill * .95 * (i + 1);
            }
            d.Tick();
            Check(!d.Get<bool>("closeHint") && d.Exits == 0, "valid entry debit " + (i + 1));
        }
        if (minute == 905)
        {
            // Exercise SafetyFlat independently of the earlier slot deadline.
            d.Set("liveExitDeadline", d.Now.Date.AddHours(15.5));
            d.Set("typ", 99);
            d.Now = d.Time[0] = d.Now.Date.AddMinutes(minute);
            d.OnBarUpdate();
        }
        else
        {
            Check(d.Get<DateTime>("liveExitDeadline") == d.Now.Date.AddMinutes(minute), "CT deadline");
            d.AtDeadline();
        }
        Check(d.Exits == 1 && d.X.Quantity == d.E.Quantity && d.X.Name == "FPX1_" + d.E.Name,
            "exit all confirmed fills");
        d.FinishSplit(separateFees: cashOnly && components);
        Check(!d.Get<bool>("held") && !d.Get<bool>("recoveryRequired") && d.Has("cash confirmed") &&
              File.ReadAllText(d.Record).Contains("recoveryRequired=0"), "cash and orders reconciled");
    }

    void FillTarget(int remaining)
    {
        var leg = Account.Orders.First(o => o.Name == "Profit target" && o.OrderState == S.Working);
        var sibling = Account.Orders.Single(o => o != leg && o.Oco == leg.Oco);
        Check(leg.LimitPrice == Market + 20, "$40 gross target");
        leg.AverageFillPrice = leg.LimitPrice;
        Report(leg, S.Filled, 1);
        Report(sibling, S.Cancelled);
        PositionAt(remaining);
        ExecutionCallback(leg, 1, leg.LimitPrice);
    }

    void ConfirmSettlement(double cash)
    {
        Check(Math.Abs(Get<double>("expectedNetCash") - cash) <= .005 && (bool)Call("CashPathAgrees"),
              "cash path agrees through " + cash);
        Call("ConfirmTrade");
        Check(!Get<bool>("held") && !Get<bool>("entryActive") && !Get<bool>("recoveryRequired") &&
              Math.Abs(Get<double>("confirmedProfit") - (cash - 50000)) <= .005 &&
              File.ReadAllText(Record).Contains("recoveryRequired=0"), "final cash confirmed and marker cleared");
    }

    static void PartialClose(bool cashOnly, bool bounce = false, bool separateFees = false, int qty = 2)
    {
        var d = SplitOrder(qty, cashOnly, yardstick: 50);
        for (int i = 1; i <= qty; ++i)
        {
            d.AddFill();
            if (i == 1 && !separateFees)
            {
                d.Account.Send(49999.65);
                if (bounce) d.Account.Send(49999.75);
                d.Account.Send(49999.05);
            }
        }
        d.Account.Send(50000 - qty * .95);
        for (int closed = 1; closed < qty; ++closed)
        {
            d.FillTarget(qty - closed);
            double net = 50000 + 40 * closed - (qty + closed) * .95;
            if (separateFees)
            {
                if (qty == 3) d.Account.Send(net - 40 + .60); // first $0.35 of this exit fee
                d.Account.Send(net - 40);
            }
            d.Account.Send(net);
            d.Tick();
            Check(d.Get<bool>("partialCash") == !bounce && d.Get<int>("exitQty") == closed,
                  "only a clean cash path can match partial close " + closed);
        }
        d.AtDeadline();
        if (bounce)
        {
            Check(d.Exits == 0 && d.Get<bool>("closeHint"), "entry reversal remains a veto");
            return;
        }
        Check(d.Exits == 1 && d.X.Quantity == 1 && !d.Get<bool>("held"), "exit remaining micro only");
        d.FillSplitExit(5);
        double finalCash = 50000 + 40 * (qty - 1) + 10 - qty * 1.90;
        if (separateFees && qty > 2) d.Account.Send(finalCash - 10);
        d.Account.Send(finalCash);
        d.ConfirmSettlement(finalCash);
    }

    static void PartialCashVetoes()
    {
        foreach (double[] path in new[] {
            new[] { 49997.14 },                        // over the authorized exit fee
            new[] { 49997.60, 49997.85, 49997.15 },    // bounce within the fee range
            new[] { 49997.15, 49998.10, 49997.15 },    // actual event, even at a known balance
            new[] { 50000.01 },                        // unexplained credit
            new[] { 50037.15, 49997.15 }               // fee after gross
        })
        {
            var d = SplitOrder(2, true, yardstick: 50);
            d.AddFill();
            d.AddFill();
            d.Account.Send(49998.10);
            d.FillTarget(1);
            foreach (double value in path) d.Account.Send(value);
            d.Account.Send(50037.15);
            d.AtDeadline();
            Check(!d.Get<bool>("partialCash") && d.Exits == 0, "unexplained partial cash vetoes FPX");
        }
    }

    static void PartialReplay(bool cashOnly)
    {
        var d = SplitOrder(2, cashOnly, yardstick: 50);
        d.AddFill();
        d.AddFill();
        d.Account.Send(49998.10);
        d.FillTarget(1);
        d.Account.Send(50037.15);
        d.AtDeadline();
        Check(d.Exits == 1 && d.X.Quantity == 1, "verified partial permits FPX");
        d.FillSplitExit(5);
        d.Account.Send(50046.20);
        d.Account.Send(50037.15); // new event, not a stale read
        d.Account.Send(50046.20);
        Check(!(bool)d.Call("CashPathAgrees"), "replayed partial balance invalidates settlement");
    }

    static MffuFundedTests ClosingWithLag()
    {
        var d = SplitOrder(2, true);
        d.AddFill();
        d.AddFill();
        d.Account.Send(49998.10);
        d.AtDeadline();
        Check(d.Exits == 1 && d.X.Quantity == 2, "FPX for both micros");
        d.FillSplitExit(5);
        d.Account.Send(49996.20, false);
        d.Account.Send(50016.20, false);
        return d;
    }

    static void StaleClosingCache()
    {
        var d = ClosingWithLag();
        Check(d.Account.Cash == 49998.10 && !(bool)d.Call("OrdinaryCashSafe", true),
              "stale entry cache still blocks dispatch");
        d.Call("ConfirmTrade");
        Check(d.Get<bool>("recoveryRequired") && !(bool)d.Call("FinalEvidence"), "stale cache defers settlement");
        d.Account.Cash = 50016.20;
        d.Call("OrdinaryCashSafe", false);
        d.ConfirmSettlement(50016.20);

        d = ClosingWithLag();
        d.Account.Cash = 50000;
        d.Call("OrdinaryCashSafe", false);
        Check((bool)d.Call("CashPathAgrees"), "stale pre-trade balance does not break fees");
        d.Account.Cash = 49998.11;
        d.Call("OrdinaryCashSafe", false);
        d.Account.Cash = 50016.20;
        Check(!(bool)d.Call("CashPathAgrees"), "unrecognized closing cache remains evidence");
    }

    static void VerifiedCancellation(bool cashOnly)
    {
        var empty = SplitOrder(2, cashOnly);
        Check(!(bool)empty.Call("OrdinaryCashSafe", true), "no exit without confirmed fills");
        empty.AtDeadline();
        Check(empty.Cancels == 1 && empty.Exits == 0, "unfilled order can still be cancelled");
        var d = SplitOrder(3, cashOnly);
        d.AddFill();
        d.Account.Send(50000 - .95);
        d.AddFill();
        d.Account.Send(50000 - 1.90);
        d.AtDeadline();
        Check(d.Cancels == 1 && d.Exits == 0, "cancel remainder before exit");
        d.Report(d.E, S.Cancelled, 2);
        d.Tick();
        Check(d.Exits == 1 && d.X.Quantity == 2, "exit confirmed fills after cancellation");
        d.FinishSplit();
        Check(!d.Get<bool>("recoveryRequired") && !d.Get<bool>("held"), "partial entry settled");
    }

    static void VerifiedVetoes(bool cashOnly)
    {
        foreach (string fault in new[] { "tick loss", "closing fee", "bounce", "baseline", "credit",
                                          "cancel", "pre-cancel", "reservation", "cache loss" })
        {
            var d = SplitOrder(2, cashOnly);
            d.AddFill();
            d.Account.Send(50000 - .95);
            if (fault == "cancel" || fault == "pre-cancel")
            {
                if (fault == "pre-cancel")
                {
                    d.Account.Send(50000 - 1.90);
                    Check(!(bool)d.Call("OrdinaryCashSafe", true), "unconfirmed debit blocks dispatch");
                }
                Check(!d.Get<bool>("closeHint"), "within pending reservation");
                d.Report(d.E, S.Cancelled, 1);
                if (fault == "cancel") d.Account.Send(50000 - .96);
            }
            else if (fault == "reservation")
                d.Account.Send(50000 - 2 * (cashOnly ? .95 : 1.90) - .01);
            else
            {
                d.AddFill();
                d.Account.Send(50000 - 1.90);
                d.Tick();
                Check(!d.Get<bool>("closeHint"), "clean before " + fault);
                if (fault == "cache loss")
                {
                    d.Account.Cash -= .50;
                    d.Tick();
                }
                else
                {
                    double debit = fault == "tick loss" ? 2.40 : fault == "closing fee" ? 2.85 :
                                   fault == "bounce" ? 1.70 : fault == "baseline" ? 0 : -.01;
                    d.Account.Send(50000 - debit);
                }
            }
            Check(d.Get<bool>("closeHint"), "immediate veto for " + fault);
            d.AtDeadline();
            Check(d.Get<bool>("exitWanted") && d.Exits == 0 && d.Cancels == 0, "blocked " + fault);
        }
    }

    static void IncompleteDebit()
    {
        var d = SplitOrder(2, true);
        d.AddFill();
        d.AddFill();
        foreach (double debit in new[] { 0, .35, .95, 1.89 })
        {
            d.Account.Send(50000 - debit);
            d.AtDeadline();
            Check(d.Exits == 0 && !d.Get<bool>("closeHint"), "incomplete entry debit " + debit);
        }
        d.Account.Send(50000 - 1.90);
        d.Tick();
        Check(d.Exits == 1 && d.X.Quantity == 2, "exact cash-only debit releases exit");
        d.FinishSplit();
        Check(!d.Get<bool>("recoveryRequired"), "confirmed late entry debit");
    }

    static void CalibrationTimeout(bool dirty)
    {
        var d = SplitOrder(1, false, fee: -1);
        d.AddFill();
        d.Account.Send(50000 - .95);
        d.AtDeadline();
        Check(d.Exits == 1, "calibration exit");
        d.FinishSplit(dirty);
        Check(d.Get<bool>("tradeBooked") && d.Get<bool>("held") && d.Has("commission unverified"),
              "manual calibration hold");
        // Age the .NET 8 stopwatch independently of the adapter's playback clock.
        var age = d.Get<System.Diagnostics.Stopwatch>("cashAge");
        age.Stop();
        typeof(System.Diagnostics.Stopwatch).GetField("_elapsed", Private)
            .SetValue(age, 65L * System.Diagnostics.Stopwatch.Frequency);
        d.Now = d.Now.AddSeconds(65);
        d.Tick();
        d.Tick();
        Check(d.Has("additional safety fault: trade cash or cleanup unconfirmed for 60 seconds") == dirty,
              "secondary fault only for unresolved orders");
        Check(d.Log.Count(line => line.Contains("calibration trade flat")) == (dirty ? 0 : 1),
              "clean calibration note once");
        Check(d.Get<bool>("held") && d.Get<bool>("recoveryRequired"), "manual recovery still required");
    }

    static void FeeRoom()
    {
        // $100 margin + $10 stop leaves $2.50 for fees.
        foreach (bool historical in new[] { false, true })
        foreach (double fee in new[] { 1.90, 2.00, 2.90 })
        {
            var d = Create(Noon, s => s.VerifiedRoundTurn = fee, historical: historical);
            d.Set("floorRel", -112.50);
            d.Set("yardstick", 25d);
            d.Signal(Noon);
            bool fits = historical || fee <= 2;
            Check(!d.Held && (fits ? d.Enters == 1 && d.St == 20 : d.Calls == 0),
                  "funded room at fee " + fee + ", historical=" + historical);
        }
    }

    static MffuFundedTests SecondaryShort()
    {
        var d = Create(Noon, s => s.MaxMicros = 1);
        d.Signal(Noon, side: -1);
        d.OpenPosition();
        d.Positions[1] = new Position { Instrument = d.Instrument, MarketPosition = M.Short, Quantity = 1 };
        d.BarsInProgress = 1;
        Check(d.Position.MarketPosition == M.Short && d.PositionAccount.MarketPosition == M.Flat &&
              d.PositionAccount.Quantity == 0 && d.Account.Positions.Single().MarketPosition == M.Short,
              "secondary account slot flat while short");
        return d;
    }

    void CheckShortExposure()
    {
        const string agree = "signed strategy -1, PositionAccount -1, account row -1, ledger -1, other exposure False: agree";
        Check(Get<string>("lastExposure") == agree && Log.Any(line => line.Contains(agree)), "primary exposure agrees");
        Check(!Get<bool>("held") && !Get<bool>("ownershipLost") && !Log.Any(line => line.Contains("HOLD:")),
              "short remains owned");
    }

    static void PrimarySeriesTests()
    {
        Test("BIP 1 position callbacks retain ownership through scheduled FPX", () => {
            var d = SecondaryShort();
            for (int i = 0; i < 2; ++i)
            {
                d.OnPositionUpdate(d.Position, d.Market, 1, M.Short);
                Check((bool)d.Call("SafeWatch") && d.BarsInProgress == 1, "callback audit on secondary series");
                d.CheckShortExposure();
                d.Now = d.Now.AddSeconds(20);
            }
            Check(d.Exits == 0, "no premature exit");
            d.Now = d.Get<DateTime>("liveExitDeadline");
            d.Tick();
            Check(d.Exits == 1 && d.X.Name == "FPX1_" + d.E.Name && d.X.FromEntrySignal == d.E.Name &&
                  d.X.OrderAction == A.BuyToCover && d.X.Quantity == 1 && d.X.OrderType == OrderType.Market,
                  "scheduled short FPX");
            d.CheckShortExposure();
        });
        Test("WatchTick dispatches on BIP 0 and restores BIP 1", () => {
            var d = SecondaryShort();
            int calls = d.CustomEventWithSeriesCalls, observed = -1;
            Action<object> queued = null;
            d.Dispatch = f => queued = f;
            d.PriceRead = () => observed = d.BarsInProgress;
            d.Tick();
            Check(queued != null && d.CustomEventWithSeriesCalls == calls + 1 && d.LastCustomEventBarsIndex == 0 &&
                  d.BarsInProgress == 1, "queued primary watchdog");
            queued(null);
            Check(observed == 0 && d.BarsInProgress == 1, "primary audit scoped to callback");
            d.CheckShortExposure();
        });
        Test("BIP 1 genuine primary account mismatch still latches HOLD", () => {
            var d = SecondaryShort();
            // Replace only the account slot, leaving the independent account row short.
            d.PositionsAccount[0] = new Position { Instrument = d.Instrument };
            var age = d.Get<Stopwatch>("mismatchAge");
            Check(!(bool)d.Call("ReadExposure", false, false) && age.IsRunning && !d.Get<bool>("held") &&
                  d.Get<string>("lastExposure").Contains("PositionAccount 0, account row -1, ledger -1, other exposure False: discrepancy"),
                  "primary mismatch starts settlement timer");
            typeof(Stopwatch).GetField("_elapsed", Private).SetValue(age, 16L * Stopwatch.Frequency);
            d.Call("SafeWatch");
            Check(d.Get<bool>("held") && d.Get<bool>("ownershipLost") &&
                  d.Log.Any(line => line.Contains("HOLD: signed exposure unresolved")), "unresolved after 15 seconds");
            d.Now = d.Get<DateTime>("liveExitDeadline");
            d.Tick();
            Check(d.Exits == 0, "unowned FPX vetoed");
        });
    }

    static void AuditRegressions()
    {
        Test("B5 verified $2.90 stop room and unchanged Analyzer sizing", FeeRoom);
        Test("B2 clean calibration HOLD at 65s", () => CalibrationTimeout(false));
        Test("B2 working order on calibration HOLD at 65s", () => CalibrationTimeout(true));
        Test("B1 incomplete cash-only debit defers dispatch", IncompleteDebit);
        Test("R170 B1.2/B1.3 separate target commission and gross through FPX settlement",
             () => PartialClose(true, separateFees: true));
        Test("R170 B1.2 partial exit cash rejects excess, reversals and credits", PartialCashVetoes);
        Test("R170 B1.3 two verified partial closes and separate final fees",
             () => PartialClose(true, separateFees: true, qty: 3));
        Test("R170 B1.4 stale closing cache defers confirmation without breaking fees", StaleClosingCache);
        foreach (bool cashOnly in new[] { false, true })
        {
            string mode = cashOnly ? "cash-only" : "execution";
            Test("B1 " + mode + " settled partial close with intermediate entry debits", () => PartialClose(cashOnly));
            Test("R170 B1.3 " + mode + " replayed partial balance blocks settlement", () => PartialReplay(cashOnly));
            Test("B1 " + mode + " partial close cannot excuse an entry reversal", () => PartialClose(cashOnly, true));
            Test("B1 " + mode + " unfilled and partial cancellations", () => VerifiedCancellation(cashOnly));
            Test("B1 " + mode + " pre-fill debits at the news deadline",
                 () => SplitRoundTrip(775, 2, 20, cashOnly, false, true));
            Test("B1 " + mode + " loss, closing fee, reversal and cap vetoes", () => VerifiedVetoes(cashOnly));
            Test("B1 " + mode + " pre-fill debits and stale reads at 14:30 CT",
                 () => SplitRoundTrip(870, 2, 20, cashOnly, true, true));
            Test("B1 " + mode + " 30 micros at 15:05 CT",
                 () => SplitRoundTrip(905, 5, 20, cashOnly, false, false, 6));
            foreach (int minute in new[] { 675, 775 })
            foreach (bool components in new[] { false, true })
            foreach (int fills in new[] { 2, 5 })
            foreach (int gap in new[] { 20, 200, 1500 })
                Test($"B1 {mode} {minute / 60}:{minute % 60:00} CT, {fills} fills, {gap}ms, {(components ? 4 : 1)} debits",
                     () => SplitRoundTrip(minute, fills, gap, cashOnly, components));
        }
    }

    const string Marker = "TELEMETRY_V1 ";
    const string WireBot = "FastFunded50K_MFFU";

    static JsonElement ParseWire(string line)
    {
        string json = line.Substring(line.IndexOf(Marker, StringComparison.Ordinal) + Marker.Length);
        if (json.IndexOfAny(new[] { '\r', '\n', '\\', '/' }) >= 0 ||
            new[] { "LTE", "DEMO", "private-user", "private-key", "account", "username" }
                .Any(v => json.Contains(v, StringComparison.OrdinalIgnoreCase)))
            throw new Exception("private or multiline telemetry");
        using (var document = JsonDocument.Parse(json))
        {
            var e = document.RootElement;
            string fields;
            switch (e.GetProperty("event").GetString())
            {
                case "trade_complete":
                    fields = "slot side entrySignal qtyRequested qtyFilled fillCount entrySpanMs signalPrice avgEntryPrice " +
                        "entrySlipTicks exitReason expectedExitPrice avgExitPrice exitSlipTicks mfeTicks maeTicks grossUSD " +
                        "actualFeeUSD modeledFeeUSD netActualUSD netModeledUSD driftUSD holdSeconds yardstick roomBefore stopTicks targetTicks";
                    break;
                case "signal_blocked": fields = "slot side reason signalPrice yardstick room dayPnl intendedQty cappedQty"; break;
                case "session_eod":
                    fields = "yardstick orWidthPts roomStart roomEnd floorRel confirmedProfit modelProfit driftUSD dayPnl tradesCount blockedCount holdCount";
                    break;
                case "safety_event": fields = "kind detail"; break;
                default: throw new Exception("unknown telemetry event");
            }
            var names = new HashSet<string>(("v event ts tradingDate bot build " + fields).Split(' '));
            bool trade = Text(e, "event") == "trade_complete";
            bool gap = Text(e, "event") == "signal_blocked" && Text(e, "reason") == "BarGap";
            if (gap)
            {
                names.Add("barMinute");
                int minute = e.GetProperty("barMinute").GetInt32();
                if (minute < 0 || minute > 1440 || Num(e, "cappedQty") != 0 ||
                    e.GetProperty("signalPrice").ValueKind != JsonValueKind.Null ||
                    e.GetProperty("intendedQty").ValueKind != JsonValueKind.Null)
                    throw new Exception("invalid BarGap");
            }
            foreach (var p in e.EnumerateObject())
            {
                if (!names.Remove(p.Name)) throw new Exception("duplicate or unknown telemetry field " + p.Name);
                if (gap && (p.Name == "signalPrice" || p.Name == "intendedQty" ||
                    (p.Name == "yardstick" && p.Value.ValueKind == JsonValueKind.Null))) continue;
                if (trade && p.Value.ValueKind == JsonValueKind.Null &&
                    (p.Name == "expectedExitPrice" || p.Name == "exitSlipTicks" ||
                     ((p.Name == "netActualUSD" || p.Name == "driftUSD") && Num(e, "actualFeeUSD") == -1))) continue;
                if (p.Value.ValueKind != JsonValueKind.String &&
                    (p.Value.ValueKind != JsonValueKind.Number || !double.IsFinite(p.Value.GetDouble())))
                    throw new Exception("invalid telemetry field " + p.Name);
            }
            if (names.Count != 0 || e.GetProperty("v").GetInt32() != 1 || Text(e, "bot") != WireBot ||
                Text(e, "build") != "v3" || e.GetProperty("ts").GetDateTime().Kind != DateTimeKind.Utc ||
                !DateTime.TryParseExact(Text(e, "tradingDate"), "yyyy-MM-dd", CultureInfo.InvariantCulture, DateTimeStyles.None, out _))
                throw new Exception("invalid telemetry envelope");
            return e.Clone();
        }
    }

    // Validate every line across the regression suite, including calibration and recovery.
    void VerifyWire()
    {
        bool startup = false;
        foreach (string line in Log)
        {
            if (line.Contains(" startup ")) startup = true;
            if (!line.Contains(Marker)) continue;
            if (BacktestChain || !startup) throw new Exception("Analyzer or preamble telemetry");
            ParseWire(line);
        }
    }

    static string Text(JsonElement e, string key) => e.GetProperty(key).GetString();
    static double Num(JsonElement e, string key) => e.GetProperty(key).GetDouble();
    IEnumerable<JsonElement> Events(string name) =>
        Log.Where(l => l.Contains(Marker)).Select(ParseWire).Where(e => Text(e, "event") == name);

    JsonElement Limit(string reason, int intended, int capped)
    {
        var e = Events("signal_blocked").Single(x => Text(x, "reason") == reason);
        Check(Num(e, "intendedQty") == intended && Num(e, "cappedQty") == capped, reason + " quantities");
        return e;
    }

    // These isolated excursion samples start mid-session. Supply the preceding
    // VBreak2 minutes just as the fixture already supplies the prior cash ranges.
    void ExcursionBar()
    {
        int index = (int)Time[0].TimeOfDay.TotalMinutes + 419;
        Set("vbDate", Time[0].Date);
        Set("vbValid", true);
        Set("vbBucket", index / 30);
        Set("vbBucketCount", index % 30);
        OnBarUpdate();
    }

    static void TelemetryTrade(bool cashOnly)
    {
        var d = Create(Noon, s => {
            s.Account.Name = "LTE987654";
            s.MaxMicros = 2;
            s.VerifiedRoundTurn = 1.90;
            s.CashOnlyEntryPerMicro = cashOnly ? .95 : -1;
        });
        d.Close[0] = 19999.75;
        d.Set("yardstick", 50d);
        DateTime start = d.Now;
        d.Signal(start);
        var cap = d.Limit("MaxMicrosCap", 7, 2);
        Check(Num(cap, "room") == 2000 && Num(cap, "signalPrice") == 19999.75 && Num(cap, "yardstick") == 50 &&
              Num(cap, "dayPnl") == 0 && Text(cap, "side") == "LONG" && Text(cap, "slot") == "VBreak2", "entry snapshot");
        d.Account.Orders.Add(d.E);
        d.Report(d.E);
        d.AddFill();
        var duplicate = d.Account.Executions.Single();
        d.OnExecutionUpdate(duplicate, duplicate.ExecutionId, duplicate.Price, 1, M.Long, d.E.OrderId, d.Now);
        d.Now = start.AddMilliseconds(45);
        d.AddFill();
        d.Account.Send(49998.10);
        d.Now = d.Time[0] = start.AddMinutes(1);
        d.High[0] = 20003.5; d.Low[0] = 19998.5;
        d.ExcursionBar();
        d.Market = 20003;
        d.AtDeadline();
        Check(d.Exits == 1, "single deadline exit");
        d.FillSplitExit(-.25);
        d.Account.Send(50007.20);
        d.Tick();
        Check(!d.Get<bool>("held") && !d.Get<bool>("recoveryRequired") && d.Get<int>("telEntryFillCount") == 0 &&
            d.Get<double>("telMfeTicks") == 0 && d.Get<DateTime>("telFirstFillUtc") == DateTime.MinValue, "clean retirement");
        var e = d.Events("trade_complete").Single();
        string day = start.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture);
        Check(Text(e, "slot") == "VBreak2" && Text(e, "side") == "LONG" && Text(e, "entrySignal") == d.E.Name &&
              Text(e, "tradingDate") == day && Num(e, "qtyRequested") == 2 && Num(e, "qtyFilled") == 2 &&
              Num(e, "fillCount") == 2 && Num(e, "entrySpanMs") == 45 && Num(e, "holdSeconds") == 3300, "fill timing");
        Check(Num(e, "signalPrice") == 19999.75 && Num(e, "avgEntryPrice") == 20000 && Num(e, "entrySlipTicks") == 1 &&
              Text(e, "exitReason") == "NewsFlatten" && Num(e, "expectedExitPrice") == 20003 &&
              Num(e, "avgExitPrice") == 20002.75 && Num(e, "exitSlipTicks") == 1, "adverse ticks");
        Check(Num(e, "mfeTicks") == 14 && Num(e, "maeTicks") == 6 && Num(e, "yardstick") == 50 &&
              Num(e, "roomBefore") == 2000 && Num(e, "stopTicks") == 40 && Num(e, "targetTicks") == 80, "excursions and risk");
        Check(Num(e, "grossUSD") == 11 && Num(e, "actualFeeUSD") == 3.8 && Num(e, "modeledFeeUSD") == 4 &&
              Num(e, "netActualUSD") == 7.2 && Num(e, "netModeledUSD") == 7 && Num(e, "driftUSD") == .2, "trade economics");
        var news = d.Events("safety_event").Single();
        Check(Text(news, "kind") == "NEWS_FLATTEN" && Text(news, "detail") == "Tier1", "single Tier-1 trigger");
        d.Now = d.Time[0] = start.AddDays(1);
        d.ExcursionBar();
        d.Tick();
        var end = d.Events("session_eod").Single();
        Check(Text(end, "tradingDate") == day && Num(end, "roomStart") == 2000 && Num(end, "roomEnd") == 2007 &&
              Num(end, "floorRel") == -2000 && Num(end, "yardstick") == 50 && Num(end, "dayPnl") == 7 &&
              Num(end, "confirmedProfit") == 7.2 && Num(end, "modelProfit") == 7 && Num(end, "driftUSD") == .2,
              "completed session before floor roll");
        Check(Num(end, "tradesCount") == 1 && Num(end, "blockedCount") == 1 && Num(end, "holdCount") == 0, "session counts");
        var disk = File.ReadAllLines(Path.ChangeExtension(d.Record, ".log")).Where(l => l.Contains(Marker)).ToArray();
        Check(disk.Length == d.Log.Count(l => l.Contains(Marker)) &&
            disk.All(l => l.Substring(24).StartsWith("waiting: " + Marker) && Text(ParseWire(l), "bot") == WireBot), "Fleet diagnostics");
    }

    static void TelemetryCalibration()
    {
        var d = SplitOrder(1, false, fee: -1);
        d.AddFill();
        d.Account.Send(49999.05);
        d.AtDeadline();
        d.FinishSplit();
        Check(d.VerifiedRoundTurn == -1 && d.Get<double>("reportedFees") == 0 && d.Has("commission unverified"),
            "Stage 2 has only cash debits and retains the calibration hold");
        var e = d.Events("trade_complete").Single();
        Check(Num(e, "actualFeeUSD") == -1 && e.GetProperty("netActualUSD").ValueKind == JsonValueKind.Null &&
            e.GetProperty("driftUSD").ValueKind == JsonValueKind.Null, "unknown calibration fees and actual net");
        Check(Num(e, "grossUSD") == 2 && Num(e, "modeledFeeUSD") == 2 && Num(e, "netModeledUSD") == 0,
            "calibration still reports modeled results");
    }

    static void TelemetrySessionClose()
    {
        var d = SplitOrder(1, false);
        d.AddFill();
        d.Account.Send(49999.05);
        d.Now = d.Bars.End.AddSeconds(-d.ExitOnSessionCloseSeconds);
        d.X = d.Make("Exit on session close", 1, A.Sell);
        d.FillSplitExit(1.25);
        d.Tick();
        var e = d.Events("trade_complete").Single();
        Check(d.Exits == 0 && Text(e, "exitReason") == "SessionClose" && Num(e, "avgExitPrice") == 20001.25,
            "actual platform exit without strategy dispatch");
        Check(e.GetProperty("expectedExitPrice").ValueKind == JsonValueKind.Null &&
            e.GetProperty("exitSlipTicks").ValueKind == JsonValueKind.Null, "no exit benchmark or inferred slippage");
    }

    void WarmHistory()
    {
        var history = Get<System.Collections.IList>("history");
        Type session = history.GetType().GetGenericArguments().Single();
        for (int i = 0; i < 120; ++i) history.Add(Activator.CreateInstance(session));
    }

    static void TelemetryDelayedRollover()
    {
        var monday = new DateTime(2026, 12, 21, 9, 15, 0);
        void Configure(MffuFundedTests s)
        {
            s.Account.Name = "SYNTH-ACCT01";
            s.VerifiedRoundTurn = 1.90;
            s.CashOnlyEntryPerMicro = .95;
            s.WarmHistory();
            s.Get<List<double>>("cashRanges").AddRange(Enumerable.Repeat(40d, 20));
        }

        var prior = Create(monday.AddDays(-3), Configure);
        File.Copy(Path.ChangeExtension(prior.Record, ".log"), "startup.log");
        File.Copy(prior.Record, "startup.txt");
        prior.Go(State.Terminated);
        int previousLines = File.ReadLines(Path.ChangeExtension(prior.Record, ".log")).Count();

        var d = Create(monday, s => { Configure(s); s.Account.Cash = 0; }, dir: prior.folder);
        d.Signal(monday, 2);
        Check(d.Enters == 0 && d.Get<bool>("awaitingCash") && d.Has("waiting for account cash"),
            "restart on a new trading date waits for cash");
        d.Account.Cash = 50000;
        d.Tick();
        Check(!d.Get<bool>("held") && !d.Get<bool>("awaitingCash") && d.Get<DateTime>("lastEodDate") == monday.Date,
            "cash reconciled on Monday");
        var lines = File.ReadAllLines(Path.ChangeExtension(d.Record, ".log")).Skip(previousLines).ToArray();
        File.WriteAllLines("rollover.log", lines);
        File.Copy(d.Record, "rollover.txt");
        int end = Array.FindIndex(lines, l => l.Contains(Marker) && Text(ParseWire(l), "event") == "session_eod");
        int session = Array.FindIndex(lines, l => l.Substring(24).StartsWith("session 2026-12-21,"));
        Check(end >= 0 && end < session && Text(ParseWire(lines[end]), "tradingDate") == "2026-12-18",
            "Friday session_eod precedes the first Monday session line");
        Check(lines.Take(session).Where(l => l.Contains(Marker)).All(l =>
            l.Substring(24).StartsWith("no entry: CT session awaiting validation, " + Marker)),
            "Fleet pre-validation prefix for every startup event");
    }

    static void TelemetryBrackets(bool target)
    {
        var d = SplitOrder(1, false, yardstick: 50);
        d.AddFill();
        d.Account.Send(49999.05);
        var leg = d.Account.Orders.Single(o => o.Name == (target ? "Profit target" : "Stop loss"));
        var sibling = d.Account.Orders.Single(o => o != leg && o.Oco == leg.Oco);
        double expected = target ? leg.LimitPrice : leg.StopPrice;
        leg.AverageFillPrice = expected + (target ? .25 : -.25);
        d.Report(leg, S.Filled, 1);
        d.Report(sibling, S.Cancelled);
        d.PositionAt(0);
        d.ExecutionCallback(leg, 1, leg.AverageFillPrice);
        d.Tick();
        var e = d.Events("trade_complete").Single();
        Check(Text(e, "exitReason") == (target ? "ProfitTarget" : "StopLoss") &&
            Num(e, "expectedExitPrice") == expected && Num(e, "exitSlipTicks") == (target ? -1 : 1) &&
            Num(e, "entrySpanMs") == 0 && Num(e, "fillCount") == 1, "managed bracket price and sign");
    }

    static void TelemetrySafety()
    {
        var d = Create(Noon);
        d.Call("Hold", "LTE4321 DEMO90210 /home/private-user apiKey=private-key");
        d.Call("Hold", "LTE4321 DEMO90210 /home/private-user apiKey=private-key");
        var e = d.Events("safety_event").Single();
        Check(Text(e, "kind") == "HOLD" && Text(e, "detail") == "Latched", "fixed HOLD label, no provider text");
        d.Signal(Noon);
        d.Signal(Noon);
        Check(d.Events("signal_blocked").Count(x => Text(x, "reason") == "HoldActive") == 1, "same bar deduplicated");
        d.Call("BeginDay", d.Now.Date.AddDays(1), 0d);
        var end = d.Events("session_eod").Single();
        Check(Num(end, "holdCount") == 1 && Num(end, "blockedCount") == 1 && Num(end, "tradesCount") == 0, "deduped counts");
        d.Call("LoseOwnership", "DEMO54321 private-key");
        Check(d.Events("safety_event").Any(x => Text(x, "kind") == "RECOVERY" &&
            Text(x, "detail") == "OwnershipLost"), "ownership loss");
        var c = Create(Noon);
        var conn = c.Account.Connection;
        foreach (var s in new[] { ConnectionStatus.Disconnected, ConnectionStatus.Connected })
        {
            conn.Status = conn.PriceStatus = s;
            c.OnConnectionStatusUpdate(new ConnectionStatusEventArgs { Connection = conn, Status = s, PriceStatus = s });
            c.Call("FlushHold");
        }
        Check(c.Events("safety_event").Select(x => Text(x, "kind")).SequenceEqual(new[] { "DISCONNECT", "HOLD", "RECONNECT" }),
            "worker events flushed outside locks");
        var manual = Create(Noon);
        string path = manual.Get<string>("manualPath");
        File.WriteAllText(path, "DEMO123 private-key");
        manual.Call("CheckManualSwitch", false);
        File.Delete(path);
        manual.Call("CheckManualSwitch", false);
        Check(manual.Events("safety_event").Where(x => Text(x, "kind") == "MANUAL_SWITCH")
            .Select(x => Text(x, "detail")).SequenceEqual(new[] { "ON", "OFF" }), "manual switch edges");
    }

    static void TelemetryIsolation()
    {
        var d = Create(Noon, s => s.MaxMicros = 1);
        string path = d.Get<string>("liveLogPath");
        d.Printing = line => { if (line.Contains(Marker)) d.Set("liveLogPath", d.folder); };
        d.Set("yardstick", 50d);
        d.Close[0] = double.PositiveInfinity;
        var culture = CultureInfo.CurrentCulture;
        try
        {
            CultureInfo.CurrentCulture = CultureInfo.GetCultureInfo("fr-FR");
            d.Signal(Noon);
        }
        finally { CultureInfo.CurrentCulture = culture; d.Set("liveLogPath", path); }
        Check(d.Events("signal_blocked").Any() && d.Enters == 1 && !d.Get<bool>("held") && !d.Has("live log write failed"),
            "unwritable telemetry never latches a fault");
        var t = SplitOrder(1, false);
        t.Printing = line => { if (line.Contains(Marker)) throw new IOException("telemetry sink failed"); };
        t.AddFill();
        t.Account.Send(49999.05);
        t.AtDeadline();
        t.FinishSplit();
        Check(t.Events("trade_complete").Count() == 1 && !t.Get<bool>("held") && !t.Get<bool>("recoveryRequired") &&
              Math.Abs(t.Get<double>("confirmedProfit") - .1) < .00001, "throwing sink cannot change reconciliation");
        var a = Create(Noon, historical: true);
        a.Signal(Noon);
        a.Call("BeginDay", a.Now.Date.AddDays(1), 0d);
        a.Call("Hold", "test");
        Check(!a.Has(Marker), "no Analyzer telemetry");
    }

    static void TelemetryGates()
    {
        var d = Create(Noon);
        d.DrillOnly = true;
        d.Signal(Noon);
        Check(Text(d.Events("signal_blocked").Single(), "reason") == "DrillOnly", "drill-only gate");
        var inactive = Create(Noon);
        inactive.Instrument.MasterInstrument.InstrumentType = InstrumentType.Future;
        inactive.Signal(Noon);
        Check(Text(inactive.Events("signal_blocked").Single(), "reason") == "ActiveContractFalse", "inactive contract");
        var stopped = Create(Noon);
        stopped.Set("status", "STUCK");
        stopped.Signal(Noon);
        Check(Text(stopped.Events("signal_blocked").Single(), "reason") == "AbandonBelowRoom", "room gate");
        var n = Create(Noon);
        n.Close[0] = 21500.25;
        n.Set("yardstick", 50d);
        n.Signal(Noon.AddMinutes(54));
        n.Signal(Noon.AddMinutes(54));
        var b = n.Limit("NewsBlackout", 7, 0);
        Check(Text(b, "slot") == "VBreak2" && Text(b, "side") == "LONG" && Num(b, "signalPrice") == 21500.25 &&
              Num(b, "yardstick") == 50 && n.Calls == 0, "inclusive news edge");
        n.Signal(Noon.AddMinutes(55));
        Check(n.Events("signal_blocked").Count() == 2, "distinct bar retained");
        var floor = Create(Noon);
        floor.Set("floorRel", -500d);
        floor.Signal(Noon, side: -1);
        Check(Text(floor.Events("signal_blocked").Single(), "reason") == "FloorCap" && floor.Calls == 0, "forced micro refused");
    }

    static void TelemetryShort()
    {
        var d = Create(Noon, s => s.MaxMicros = 1);
        d.Close[0] = 19999.75;
        d.Signal(Noon, side: -1);
        d.OpenPosition();
        d.Now = d.Time[0] = d.Now.AddMinutes(1);
        d.High[0] = 20002; d.Low[0] = 19995;
        d.OnBarUpdate();
        d.AtDeadline();
        d.FillSplitExit(-1);
        d.Tick();
        var e = d.Events("trade_complete").Single();
        Check(Text(e, "side") == "SHORT" && Num(e, "entrySlipTicks") == -1 && Num(e, "exitSlipTicks") == -4 &&
            Num(e, "mfeTicks") == 20 && Num(e, "maeTicks") == 8, "short improvements and direction");
    }

    static void ShortVorb()
    {
        var d = Create(Noon.AddHours(-3));
        d.WarmHistory();
        d.Set("sessionEnd", d.Now.Date.AddHours(13));
        d.CurrentBar = 30;
        d.Volume[0] = 1;
        d.Open[0] = d.Close[0] = 20000;
        d.Low[0] = 19995; d.High[0] = 20005;
        for (int m = 511; m <= 540; m++)
        {
            d.Now = d.Time[0] = d.Now.Date.AddMinutes(m);
            if (m == 540) d.Close[0] = d.High[0] = 20030;
            d.OnBarUpdate();
        }
        var b = d.Events("signal_blocked").Single();
        Check(Text(b, "reason") == "ShortenedSession" && Text(b, "slot") == "VORB" && Num(b, "signalPrice") == 20030 &&
            !d.Get<bool>("consumed") && d.Calls == 0, "only the actual breakout is observed, no trading state changed");
    }

    static void TelemetryTests()
    {
        Test("telemetry split executions, slippage, excursions and rollover", () => TelemetryTrade(false));
        Test("telemetry cash-only fee economics", () => TelemetryTrade(true));
        Test("R171 B3 unknown Stage 2 calibration fees", TelemetryCalibration);
        Test("R171 B4 delayed startup cash on a new trading date", TelemetryDelayedRollover);
        Test("R171 B6 platform session close without dispatch quote", TelemetrySessionClose);
        Test("telemetry stop slippage", () => TelemetryBrackets(false));
        Test("telemetry target improvement", () => TelemetryBrackets(true));
        Test("telemetry short improvements", TelemetryShort);
        Test("telemetry real VORB on shortened day", ShortVorb);
        Test("telemetry safety events, deduplication and privacy", TelemetrySafety);
        Test("telemetry fail-open sinks and Analyzer isolation", TelemetryIsolation);
        Test("telemetry live entry gates and limits", TelemetryGates);
    }

    static int Main(string[] args)
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        if (args.Length != 0) return DispatchTests.Cold(args[0]);
        PrimarySeriesTests();
        TelemetryTests();
        DispatchTests.Run(Test, Check);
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
        AuditRegressions();
        Console.WriteLine($"{passed}/{passed + failed} groups passed, {checks} checks, {failed} failures");
        return failed == 0 ? 0 : 1;
    }
}
