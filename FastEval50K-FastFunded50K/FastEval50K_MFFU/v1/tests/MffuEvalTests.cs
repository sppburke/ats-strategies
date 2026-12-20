// Offline NT8 driver adapted from the v46 harness. Tests reference the standalone
// strategy assembly, with no production source transformations or clock hooks.
using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text.RegularExpressions;
using NinjaTrader.Cbi;
using NinjaTrader.Core;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Strategies.FastEvalMffu;
using S = NinjaTrader.Cbi.OrderState;
using A = NinjaTrader.Cbi.OrderAction;
using M = NinjaTrader.Cbi.MarketPosition;

sealed class MffuEvalTests : FastEval50K_MFFU
{
    const string Bot = "FastEval50K_MFFU";
    const BindingFlags Private = BindingFlags.Instance | BindingFlags.NonPublic;
    static readonly Type F = typeof(FastEval50K_MFFU);
    static readonly DateTime Day = new DateTime(2026, 12, 21);
    static readonly List<MffuEvalTests> Active = new List<MffuEvalTests>();
    static int groups, failures, checks;
    string folder;
    string Record => Path.Combine(folder, Bot, Account.Name + ".txt");
    DateTime Now { get => Account.Connection.Now; set => Account.Connection.Now = Time[0] = value; }
    T Get<T>(string field) => (T)F.GetField(field, Private).GetValue(this);
    void Set(string field, object value) => F.GetField(field, Private).SetValue(this, value);
    object Call(string name, params object[] args) => F.GetMethod(name, Private).Invoke(this, args);
    bool Has(string message) => Log.Any(line => line.Contains(message));
    void Go(State state) { State = state; OnStateChange(); }
    void Tick() => Call("WatchTick", Get<object>("run"));

    static void Check(bool ok, string message)
    {
        checks++;
        if (!ok) throw new Exception(message);
    }

    static void Test(string name, Action test)
    {
        groups++;
        try
        {
            test();
            Console.WriteLine("PASS " + name);
        }
        catch (Exception e)
        {
            failures++;
            Console.Error.WriteLine("FAIL " + name + " " + e);
            if (Active.Count > 0)
                Console.Error.WriteLine(string.Join("\n", Active.Last().Log.TakeLast(12)));
        }
        finally
        {
            foreach (var d in Active)
                if (d.State != State.Terminated) d.Go(State.Terminated);
            Active.Clear();
        }
    }

    MffuEvalTests()
    {
        Active.Add(this);
        Go(State.SetDefaults);
        Now = Day.AddHours(9.25);
        Bars.End = Day.AddHours(16);
    }

    static MffuEvalTests Start(bool live, Action<MffuEvalTests> setup = null,
                               string folder = null, bool valid = true)
    {
        var d = new MffuEvalTests { BacktestChain = !live };
        Globals.UserDataDir = d.folder = folder ?? Guid.NewGuid().ToString("N");
        Connection.PlaybackConnection = d.Account.Connection;
        setup?.Invoke(d);
        d.Go(State.Configure);
        d.Go(State.DataLoaded);
        d.Go(State.Historical);
        d.Call("NewBotDay", Day);
        d.Set("sessionEnd", d.Bars.End);
        d.Set("yardstick", 100.0);
        if (live)
        {
            d.Go(State.Realtime);
            // Drive the real watchdog deterministically, using the playback clock.
            d.Get<System.Threading.Timer>("watchTimer")?.Dispose();
            if (valid)
            {
                Check(!d.Get<bool>("held") && d.Get<bool>("validated") && File.Exists(d.Record), "live startup");
                d.Tick();
                Check(!d.Get<bool>("held"), "live audit");
            }
        }
        return d;
    }

    void Signal(int type = 2, int side = 1, double stop = 400, double target = 1200)
    {
        DateTime date = Get<DateTime>("botDate");
        Now = date.AddHours(type == 3 ? 12 : 9.25);
        Call("TryEnter", type, side, stop, target, type == 3 ? 1140 : 975, date);
    }

    void NewDay()
    {
        DateTime next = Get<DateTime>("botDate").AddDays(1);
        Now = next.AddHours(9.25);
        Bars.End = next.AddHours(16);
        Call("NewBotDay", next);
        Set("sessionEnd", Bars.End);
        Set("yardstick", 100.0);
    }

    void Report(Order o, S state = S.Working, int filled = 0)
    {
        o.OrderState = state;
        o.Filled = filled;
        OnOrderUpdate(o, o.LimitPrice, o.StopPrice, o.Quantity, filled, o.AverageFillPrice,
                      state, Now, ErrorCode.NoError, "");
    }

    void Exec(Order o, double price)
    {
        var e = new Execution { Order = o, Quantity = o.Quantity, Price = price, ExecutionId = "fill" + ++Serial };
        if (!BacktestChain) Account.Executions.Add(e);
        OnExecutionUpdate(e, e.ExecutionId, price, o.Quantity, Position.MarketPosition, o.OrderId, Now);
    }

    void CloseAnalyzer(double net)
    {
        Check(BacktestChain && Get<bool>("pen"), "expected an Analyzer entry");
        E.AverageFillPrice = Market;
        Exec(E, Market);
        int side = E.OrderAction == A.Buy ? 1 : -1;
        var exit = Make("FPX", E.Quantity, side > 0 ? A.Sell : A.BuyToCover, E.Name);
        Exec(exit, Market + side * (net / E.Quantity + CostPerMicro) / Instrument.MasterInstrument.PointValue);
        Check(Get<int>("pos") == 0 && !Get<bool>("pen"), "Analyzer flat");
    }

    static void Format9(string path, bool marked)
    {
        string[] lines = File.ReadAllLines(path);
        const string fields = "format account mode FundedVersion start floor status lastEod confirmedProfit " +
            "confirmedDate modelProfit modelDate dayPnl dayPnlDate recoveryRequired pendingSignal pendingDate";
        Check(lines.Length == 17 && string.Join(" ", lines.Select(l => l.Split('=')[0])) == fields, "Fleet keys");
        Check(lines[0] == "format=9" && lines[2] == "mode=evaluation" && lines[3] == "FundedVersion=10", "format and mode");
        Check(lines[6] == (marked ? "status=RECOVERY" : "status=") &&
              lines[14] == (marked ? "recoveryRequired=1" : "recoveryRequired=0"), "recovery status");
        Check(marked ? Regex.IsMatch(lines[15], @"^pendingSignal=FP[LS]\d+_[0-9a-f]{32}$") :
              lines[15] == "pendingSignal=" && lines[16] == "pendingDate=", "Fleet signal grammar");
    }

    static void Identity()
    {
        var d = Start(true);
        Check(F.FullName == "NinjaTrader.NinjaScript.Strategies.FastEvalMffu." + Bot && d.Name == Bot, "type and name");
        string banner = Bot + " v1, module " + F.Module.ModuleVersionId + ", Calculate=OnBarClose";
        Check(d.Log.First() == banner && d.Log.Count(s => s.Contains(banner)) == 2, "Print and Note banners");
        Check(d.Get<string>("statePath") == d.Record && File.ReadAllText(Path.ChangeExtension(d.Record, ".log")).Contains(banner),
              "separate live folder and log");
        Check(d.Has("EvalRiskFrac 0.25, DailyTargetCap 875, DailyEntryStop 650, MaxEntriesPerSlot 1"), "startup settings");
        Format9(d.Record, false);
        d.Signal();
        Check(d.Enters == 1 && d.Get<int>("daySlotEntriesOpen") == 1, "live submission");
        Format9(d.Record, true);
        var a = Start(false);
        Check(Directory.GetFiles(Path.Combine(a.folder, Bot), "chain_*.csv").Length == 1, "separate Analyzer folder");
        Check(F.GetProperty("TradeLogPath").GetCustomAttribute<DisplayAttribute>().Description.Contains(
            @"Documents\NinjaTrader 8\FastEval50K_MFFU\chain_<time>.csv"), "trade log property");
    }

    static void Defaults()
    {
        var d = new MffuEvalTests();
        Check(d.MaxMicros == 30 && d.ProfitTarget == 3035 && d.AccountStartBalance == 50000 &&
              d.AbandonBelowRoom == 300 && d.TrailingDrawdown == 2000 && !d.Funded && !d.EnableNight, "account defaults");
        Check(d.EvalRiskFrac == .25 && d.DailyTargetCap == 875 && d.DailyEntryStop == 650 &&
              d.MaxEntriesPerSlot == 1 && d.VerifiedRoundTurn == -1, "MFFU defaults");
        foreach (string name in new[] { "EvalRiskFrac", "DailyTargetCap", "DailyEntryStop", "MaxEntriesPerSlot" })
        {
            var p = F.GetProperty(name);
            Check(p.CanRead && p.CanWrite && p.IsDefined(typeof(NinjaScriptPropertyAttribute)) &&
                  p.GetCustomAttribute<DisplayAttribute>().GroupName == "MFFU Eval", name);
        }
    }

    static void Refused(Action<MffuEvalTests> change, string reason = "invalid MFFU Eval settings")
    {
        var d = Start(true, change, valid: false);
        d.Signal();
        Check(d.Get<bool>("held") && !d.Get<bool>("validated") && d.Has(reason) &&
              d.Calls == 0 && !File.Exists(d.Record), "startup must refuse " + reason);
    }

    static void Guards()
    {
        Refused(d => d.MaxMicros = 31, "MFFU Rapid EOD 50K allows at most 30 micros");
        Refused(d => d.MaxMicros = 0, "MFFU Rapid EOD 50K allows at most 30 micros");
        Refused(d => d.Funded = true, "FastEval50K_MFFU is for MFFU Rapid EOD evaluation only; use FastFunded50K_MFFU for funded accounts");
        Refused(d => d.DailyEntryStop = 876);
        Refused(d => d.EvalRiskFrac = 0);
        Refused(d => d.EvalRiskFrac = 1.01);
        Refused(d => d.EvalRiskFrac = double.NaN);
        Refused(d => d.DailyTargetCap = 0);
        Refused(d => d.DailyTargetCap = 149);
        Refused(d => d.DailyTargetCap = 891);
        Refused(d => d.DailyTargetCap = 950);
        Refused(d => d.DailyTargetCap = double.PositiveInfinity);
        Refused(d => d.DailyTargetCap = -1);
        Refused(d => d.DailyEntryStop = double.NaN);
        Refused(d => d.DailyEntryStop = -1);
        Refused(d => d.MaxEntriesPerSlot = -1);
        var live = Start(true);
        live.MaxMicros = 31;
        live.Signal();
        Check(live.Get<bool>("held") && live.Enters == 0, "LiveReady rechecks settings");
    }

    static void Risk()
    {
        var d = Start(false);
        d.Signal();
        Check(d.St == 120 && d.E.Quantity == 8 && d.Tg == 223, "$500 risk budget at $60 per micro");
        d = Start(false);
        d.Set("yardstick", 25.0);
        d.Signal();
        Check(d.St == 30 && d.E.Quantity == 30 && d.Tg == 63, "33 micros clamped to 30, target rounded up");
        d = Start(true);
        d.Signal(stop: 40);
        Check(d.St == 40 && d.E.Quantity == 25 && d.Tg == 74, "native stop before fractional sizing");
        Check(d.Tg * .5 * d.E.Quantity == 875 + d.CostPerMicro * d.E.Quantity, "exact daily target plus costs");
        d = Start(false, s => s.DailyTargetCap = 0);
        d.Signal(stop: 40);
        Check(d.Tg == 247, "uncapped evaluation goal");
        d = Start(false, s => s.EvalRiskFrac = .9999);
        d.Set("x", -1800.0);
        d.Signal(stop: 40);
        Check(d.E.Quantity == 3, "full risk uses original S, even with a tighter native stop");
        d = Start(false, s => s.EvalRiskFrac = 1);
        d.Set("x", -1800.0);
        d.Signal();
        Check(d.E.Quantity == 2, "reserve DeadRoom and all costs");
        d = Start(false);
        d.Set("x", -1800.0);
        d.Signal();
        Check(d.E.Quantity == 1, "one micro within 35 percent fallback");
        d = Start(false);
        d.Set("x", -1850.0);
        d.Signal();
        Check(d.Calls == 0, "no micro beyond fallback");
        d.Signal(stop: 1);
        Check(d.Calls == 0, "two-tick stop minimum");
    }

    static void DailyLimits()
    {
        var d = Start(true);
        d.Set("dayPnl", 650.0);
        d.Signal();
        Check(d.Calls == 0 && d.Has("entry skipped, MFFU daily entry stop reached"), "lock green day at 650");
        // Lower live fees ($1.90 vs $2.00 modeled): confirmed daily net $650.10 stops entry even at $649 modeled.
        d = Start(true);
        d.Account.Cash = 50650.10;
        d.Set("dayPnl", 649.0);
        d.Set("xi", 649.0);
        d.Set("confirmedProfit", 650.10);
        d.Signal();
        Check(d.Calls == 0 && !d.Get<bool>("held") && d.Has("entry skipped, MFFU daily entry stop reached"), "confirmed daily net 650.10 stops entry");
        d = Start(true, s => s.DailyEntryStop = 0);
        d.Set("dayPnl", 750.0);
        d.Signal();
        Check(d.Calls == 0 && d.Has("entry skipped, remaining MFFU daily cap below $150"), "125 left, stop disabled");
        d.Set("dayPnl", 725.0);
        d.Signal();
        Check(d.Enters == 1 && d.E.Quantity == 3 && d.Tg == 104, "150 left is tradable");
        d = Start(false);
        d.Set("dayPnl", 600.0);
        d.Signal();
        Check(d.E.Quantity == 7 && d.Tg == 83, "275 left scales eight micros to seven");
        d = Start(false, s => s.DailyEntryStop = 0);
        d.Set("dayPnl", 800.0);
        d.Set("x", 2990.0);
        d.Set("floorRel", 100.0);
        d.Signal();
        Check(d.E.Quantity == 12 && d.Tg == 12, "smaller evaluation goal bypasses daily crumb check");
    }

    static void Slots()
    {
        var d = Start(false);
        d.Signal();
        d.CloseAnalyzer(-60);
        d.Set("yardstick", 500.0);
        d.Signal(3);
        Check(d.Enters == 2 && d.St == 177 && d.E.Quantity == 5 && d.Tg == 378, "first VBreak2, native long stop");
        d.CloseAnalyzer(60);
        d.Signal(3, -1);
        Check(d.Enters == 2 && d.Get<int>("daySlotEntriesMid") == 1 && d.Get<int>("daySlotEntriesOpen") == 1,
              "same day second VBreak2 blocked across sides");
        Check(d.Get<int>("evalTradeDays") == 1 && d.Get<double>("dayPnl") == 0, "zero-net day counts once");
        d.NewDay();
        Check(d.Get<int>("daySlotEntriesOpen") == 0 && d.Get<int>("daySlotEntriesMid") == 0, "date resets both slots");
        d.Set("yardstick", 500.0);
        d.Signal(3, -1);
        Check(d.Enters == 3 && d.St == 390 && d.Tg == 130, "next day VBreak2, native short limits");
        var unlimited = Start(false, s => s.MaxEntriesPerSlot = 0);
        unlimited.Signal(3);
        unlimited.Report(unlimited.E, S.Cancelled);
        unlimited.Signal(3);
        Check(unlimited.Enters == 2 && unlimited.Get<int>("evalTradeDays") == 0, "unlimited submissions, no trades yet");
    }

    static void Restart()
    {
        // Generate a clean account record. Seed only broker history on restart.
        var first = Start(true);
        first.Go(State.Terminated);
        var d = Start(true, s =>
        {
            s.Now = Day.AddHours(12);
            int dayNumber = (Day - new DateTime(2000, 1, 1)).Days;
            var open = s.Make("FPL2" + dayNumber + "_" + Guid.NewGuid().ToString("N"), 2, A.Buy);
            open.OrderState = S.Filled;
            open.Filled = 2;
            open.AverageFillPrice = s.Market;
            // No order row for the entry, just the links on two partial fills.
            foreach (string id in new[] { "partial1", "partial2" })
                s.Account.Executions.Add(new Execution { Order = open, ExecutionId = id, Quantity = 1, Price = s.Market });
            var exit = s.Make("FPX1_" + open.Name, 2, A.Sell, open.Name);
            exit.Filled = 2;
            exit.OrderState = S.Filled;
            s.Account.Orders.Add(exit);
            s.Account.Executions.Add(new Execution { Order = exit, ExecutionId = "exit", Quantity = 2, Price = s.Market });
            var mid = s.Make("FPS3" + dayNumber + "_" + Guid.NewGuid().ToString("N"), 1, A.SellShort);
            mid.OrderState = S.Cancelled;
            s.Account.Orders.Add(mid);
            var prior = s.Make("FPL3" + (dayNumber - 3) + "_" + Guid.NewGuid().ToString("N"), 1, A.Buy);
            prior.OrderState = S.Cancelled;
            s.Account.Orders.Add(prior);
        }, first.folder);
        Check(d.Get<int>("daySlotEntriesOpen") == 1 && d.Get<int>("daySlotEntriesMid") == 1, "deduplicate partial fills and ignore prior dates");
        d.Signal(3);
        Check(d.Enters == 0 && d.Has("MFFU slot limit reached for VBreak2"), "restart blocks second midday submission");
        d.NewDay();
        d.Tick();
        d.Signal(3);
        Check(d.Enters == 1 && d.Get<int>("daySlotEntriesMid") == 1, "next live day releases slot");
    }

    static void RestartAfterSubmission()
    {
        var d = Start(true, s => s.VerifiedRoundTurn = 0);
        d.Signal(3, -1);
        Check(d.Enters == 1 && d.Get<int>("daySlotEntriesMid") == 1, "live midday submission counted");
        d.Account.Orders.Add(d.E);
        d.Report(d.E);
        d.Report(d.E, S.Cancelled);
        d.Tick();
        Check(!d.Get<bool>("recoveryRequired"), "zero-fill cancellation settled");
        d.Go(State.Terminated);
        var r = Start(true, s => s.Account.Orders.Add(d.E), d.folder);
        Check(r.Get<int>("daySlotEntriesMid") == 1, "order and entry-return log count once");
        r.Go(State.Terminated);
        var logOnly = Start(true, folder: d.folder);
        logOnly.Signal(3);
        Check(logOnly.Enters == 0 && logOnly.Has("MFFU slot limit reached for VBreak2"), "log protects against pruned order history");
    }

    static void AnalyzerPass()
    {
        var d = Start(false, s => { s.MaxMicros = 10; s.ShareOpen = .25; });
        foreach (double net in new[] { 900, 900, 900 })
        {
            d.Signal();
            d.CloseAnalyzer(net);
            d.NewDay();
        }
        Check(d.Get<int>("evalTradeDays") == 3 && d.Get<int>("passes") == 0, "three trading days");
        d.NewDay();
        Check(d.Get<int>("evalTradeDays") == 3, "empty date does not count");
        d.Signal();
        d.CloseAnalyzer(300);
        Check(d.Get<double>("x") == 3000 && d.Get<double>("evalBestDay") == 900 &&
              d.Get<int>("evalTradeDays") == 4 && d.Get<int>("passes") == 1 && !d.Get<bool>("alive"),
              "pass at firm threshold with exactly 30 percent best day");
        d.Call("NewAccount");
        Check(d.Get<double>("evalBestDay") == 0 && d.Get<int>("evalTradeDays") == 0 &&
              d.Get<double>("dayPnl") == 0, "new account clears dated economics");
        var live = Start(true);
        Check((string)live.Call("NextStatus", 3000.0, false) == "PASSED" &&
              (string)live.Call("NextStatus", 2999.99, false) == "", "live threshold remains profit-only");
    }

    static void Consistency()
    {
        var d = Start(false, s => { s.DailyTargetCap = 0; s.DailyEntryStop = 0; s.MaxMicros = 1; });
        d.Signal();
        d.CloseAnalyzer(1200);
        d.Signal(3);
        d.CloseAnalyzer(-150);
        Check(d.Get<double>("evalBestDay") == 1050 && d.Get<int>("evalTradeDays") == 1, "best net day excludes intraday peak");
        foreach (double net in new[] { 1000, 1000 })
        {
            d.NewDay();
            d.Signal();
            d.CloseAnalyzer(net);
        }
        Check(d.Get<double>("x") == 3050 && d.Get<int>("passes") == 0 && d.Get<bool>("alive"), "above cushion after only three days");
        d.NewDay();
        d.MaxMicros = 30;
        d.Signal();
        Check(d.E.Quantity == 1 && d.Tg == 54, "one micro and $25 net while waiting");
        d.CloseAnalyzer(25);
        Check(d.Get<int>("evalTradeDays") == 4 && d.Get<int>("passes") == 0 && d.Get<bool>("alive"), "inconsistent fourth day");
    }

    void PositionUpdate(int quantity)
    {
        Position.Instrument = PositionAccount.Instrument = Instrument;
        Position.Quantity = PositionAccount.Quantity = quantity;
        Position.MarketPosition = PositionAccount.MarketPosition = quantity == 0 ? M.Flat : M.Long;
        Account.Positions.Clear();
        if (quantity > 0) Account.Positions.Add(PositionAccount);
        OnPositionUpdate(Position, 0, quantity, Position.MarketPosition);
    }

    Order stopOrder, targetOrder;
    static MffuEvalTests LivePosition(double fee = -1)
    {
        var d = Start(true, s => { s.MaxMicros = 1; s.VerifiedRoundTurn = fee; });
        d.Signal(stop: 40, target: 80);
        Check(d.Enters == 1 && d.VerifiedRoundTurn == fee && d.CashOnlyEntryPerMicro == -1, "ordinary entry");
        d.Account.Orders.Add(d.E);
        d.Report(d.E);
        d.E.AverageFillPrice = d.Market;
        d.Report(d.E, S.Filled, 1);
        d.PositionUpdate(1);
        d.Exec(d.E, d.Market);
        d.stopOrder = d.Make("Stop loss", 1, A.Sell, d.E.Name);
        d.stopOrder.StopPrice = d.Market - d.St * d.TickSize;
        d.stopOrder.OrderType = OrderType.StopMarket;
        d.targetOrder = d.Make("Profit target", 1, A.Sell, d.E.Name);
        d.targetOrder.LimitPrice = d.Market + d.Tg * d.TickSize;
        d.targetOrder.OrderType = OrderType.Limit;
        foreach (var leg in new[] { d.stopOrder, d.targetOrder })
        {
            leg.Oco = "pair";
            d.Account.Orders.Add(leg);
            d.Report(leg);
        }
        Check(!d.Get<bool>("held") && d.Get<int>("filledQty") == 1 && d.Get<bool>("recoveryRequired"), "protected open position");
        return d;
    }

    void FillExit(double cash)
    {
        Account.Orders.Add(X);
        Report(X);
        X.AverageFillPrice = Market + 5;
        Report(X, S.Filled, 1);
        Report(stopOrder, S.Cancelled);
        Report(targetOrder, S.Cancelled);
        PositionUpdate(0);
        Exec(X, Market + 5);
        Account.Send(cash);
        Tick();
    }

    static void RestartAfterFill()
    {
        var d = LivePosition(0);
        d.Now = Day.AddHours(11.25);
        d.Tick();
        Check(d.Exits == 1, "verified slot exit");
        d.FillExit(50010);
        Check(!d.Get<bool>("held") && !d.Get<bool>("recoveryRequired"), "clean verified settlement");
        Format9(d.Record, false);
        d.Go(State.Terminated);
        var r = Start(true, s =>
        {
            s.Account = d.Account;
            s.Instrument = d.Instrument;
            Connection.PlaybackConnection = s.Account.Connection;
            s.VerifiedRoundTurn = 0;
            s.Now = Day.AddHours(12);
        }, d.folder);
        Check(r.Get<double>("dayPnl") == 8 && r.Get<double>("x") == 8, "model cost and daily P&L restored");
        Check(r.Get<int>("daySlotEntriesOpen") == 1 && r.Get<int>("daySlotEntriesMid") == 0,
              "entry, execution and log agree, exits do not count");
    }

    static void BurstExit()
    {
        var d = LivePosition();
        string marker = File.ReadAllText(d.Record);
        foreach (double total in new[] { .35, .54, .55, .94 }) d.Account.Send(50000 - total);
        d.Tick();
        Check(!d.Get<bool>("closeHint") && !d.Get<bool>("held") && d.Exits == 0, "four bounded debit events");
        d.Now = Day.AddHours(11.25);
        Check(d.Get<DateTime>("liveExitDeadline") == d.Now, "VORB deadline");
        d.Tick();
        Check(d.Exits == 1 && d.X.Name == "FPX1_" + d.E.Name && d.X.Quantity == 1 && d.Get<bool>("pex"), "one 11:15 CT exit");
        Check(d.X.Name.Length <= 50 && ("FPX9999_" + d.E.Name).Length <= 50, "NT8 managed signal length");
        d.FillExit(50000 + 10 - 1.88);
        Check(d.Get<bool>("held") && d.Has("commission unverified") && File.ReadAllText(d.Record) == marker,
              "unverified fees retain recovery marker after flat");
    }

    static void StopVeto()
    {
        var d = LivePosition();
        string marker = File.ReadAllText(d.Record);
        d.Account.Send(50000 - 20.50);
        d.Now = Day.AddHours(11.25);
        d.Call("RequestExit", "fixture");
        d.Tick();
        Check(d.Get<bool>("closeHint") && d.Exits == 0 && d.Cancels == 0 && File.ReadAllText(d.Record) == marker,
              "stop-sized cash drop vetoes duplicate FPX");
    }

    static void SafetyFlat()
    {
        var d = LivePosition();
        d.Set("liveExitDeadline", Day.AddHours(15.5));
        d.Set("typ", 99);
        d.Set("pos", 1);
        d.Now = Day.AddHours(15).AddMinutes(4);
        d.OnBarUpdate();
        Check(!d.Get<bool>("exitWanted"), "15:04 CT");
        d.Now = d.Now.AddMinutes(1);
        d.OnBarUpdate();
        Check(d.Get<bool>("exitWanted") && d.Has("exit wanted: end of the slot"), "15:05 CT");
    }

    static void ShortenedDay()
    {
        foreach (bool shortened in new[] { true, false })
        {
            var d = Start(false);
            d.Set("vDate", Day);
            d.Set("shortened", shortened);
            d.Set("vbDate", Day);
            d.Set("vbValid", true);
            d.Set("vbAtr", 100.0);
            d.Set("vbOpen", 20000.0);
            d.Set("vbHigh", 20060.0);
            d.Set("vbLow", 19995.0);
            d.Set("vbPV", 20010.0 * 100);
            d.Set("vbVol", 100.0);
            d.Set("vbBucket", 37);
            d.Set("vbBucketCount", 29);
            d.High[0] = 20080; d.Low[0] = 20050; d.Close[0] = 20075; d.Volume[0] = 10;
            d.Now = Day.AddHours(12);
            d.Call("VBreak2Bar", 1140, 720, Day);
            Check(d.Enters == (shortened ? 0 : 1), "noon VBreak2 shortened=" + shortened);
        }
    }

    static int Main()
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        Test("identity, banners, settings, folders and Fleet format 9", Identity);
        Test("evaluation defaults and NinjaScript properties", Defaults);
        Test("live startup and pre-entry refusals", Guards);
        Test("fractional sizing, 30 micros, stop and room limits, target costs", Risk);
        Test("daily entry stop, remaining cap and size scaling", DailyLimits);
        Test("slot limits, new date and native VBreak2 brackets", Slots);
        Test("restart with split fills and order-only history", Restart);
        Test("restart with a submitted cancellation and pruned history", RestartAfterSubmission);
        Test("restart after a verified round trip with daily P&L", RestartAfterFill);
        Test("four-day pass, new account and live status", AnalyzerPass);
        Test("net best day, consistency veto and waiting target", Consistency);
        Test("Stage 2 four-debit burst, 11:15 CT exit and post-close hold", BurstExit);
        Test("Stage 2 adversarial stop-loss drop veto", StopVeto);
        Test("15:05 CT SafetyFlat", SafetyFlat);
        Test("VBreak2 shortened-day guard", ShortenedDay);
        Console.WriteLine($"{groups - failures}/{groups} groups passed ({100.0 * (groups - failures) / groups:0.##}%), {checks} checks, {failures} failures");
        return failures == 0 ? 0 : 1;
    }
}
