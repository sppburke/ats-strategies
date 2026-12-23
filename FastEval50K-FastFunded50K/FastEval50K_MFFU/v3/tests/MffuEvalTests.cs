// Offline NT8 driver adapted from the v46 harness. Tests reference the standalone
// strategy assembly, with no production source transformations or clock hooks.
using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text.Json;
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
    string Record => Path.Combine(folder, Bot, Account.Name.Replace('-', '_') + ".txt");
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
            foreach (var instance in Active) instance.VerifyWire();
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
        d.Call("NewBotDay", d.Now.Date);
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
        string banner = Bot + " v3, module " + F.Module.ModuleVersionId + ", Calculate=OnBarClose";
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

    // Each execution gets its own managed OCO pair. Order.Filled is cumulative.
    static MffuEvalTests SplitOrder(int qty, bool cashOnly, int minute = 675, double fee = 1.90, double target = 1200)
    {
        var d = Start(true, s => {
            s.MaxMicros = qty;
            s.VerifiedRoundTurn = fee;
            s.CashOnlyEntryPerMicro = cashOnly ? .95 : -1;
        });
        d.Set("yardstick", 12.5d);
        d.Signal(minute == 675 ? 2 : 3, target: target);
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
        PositionUpdate(total);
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
        PositionUpdate(0);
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
        PositionUpdate(remaining);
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
        var d = SplitOrder(qty, cashOnly, target: 80);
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
            var d = SplitOrder(2, true, target: 80);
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
        var d = SplitOrder(2, cashOnly, target: 80);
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

    static MffuEvalTests ClosingWithLag()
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
        // $60 reserve + $20 stop leaves $2.50 for fees.
        foreach (bool live in new[] { false, true })
        foreach (double fee in new[] { 1.90, 2.00, 2.90 })
        {
            var d = Start(live, s => s.VerifiedRoundTurn = fee);
            d.Set("floorRel", -82.50);
            d.Signal(stop: 40);
            bool fits = !live || fee <= 2;
            Check(!d.Get<bool>("held") && (fits ? d.Enters == 1 && d.St == 40 : d.Calls == 0),
                  "evaluation room at fee " + fee + ", live=" + live);
        }
        var drill = Start(true, s => {
            s.DrillOnly = true;
            s.DrillAccount = s.Account.Name;
            s.DrillSide = s.MaxMicros = 1;
            s.DrillTimes = "09:15";
            s.DrillStopTicks = 40;
            s.VerifiedRoundTurn = 2.90;
        });
        drill.Set("floorRel", -22.50);
        drill.Signal(4);
        Check(drill.Calls == 0 && drill.Has("drill skipped, insufficient room"), "drill fee reserve");
    }

    static MffuEvalTests SecondaryShort()
    {
        var d = OpenShort();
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
            Test("B1 " + mode + " loss, closing fee, reversal and cap vetoes", () => VerifiedVetoes(cashOnly));
            Test("B1 " + mode + " pre-fill debits and stale reads at 14:30 CT",
                 () => SplitRoundTrip(870, 2, 20, cashOnly, true, true));
            Test("B1 " + mode + " 30 micros at 15:05 CT",
                 () => SplitRoundTrip(905, 5, 20, cashOnly, false, false, 6));
            foreach (int minute in new[] { 675 })
            foreach (bool components in new[] { false, true })
            foreach (int fills in new[] { 2, 5 })
            foreach (int gap in new[] { 20, 200, 1500 })
                Test($"B1 {mode} {minute / 60}:{minute % 60:00} CT, {fills} fills, {gap}ms, {(components ? 4 : 1)} debits",
                     () => SplitRoundTrip(minute, fills, gap, cashOnly, components));
        }
    }

    const string Marker = "TELEMETRY_V1 ";
    const string WireBot = "FastEval50K_MFFU";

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
        var d = Start(true, s => {
            s.Account.Name = "LTE987654";
            s.MaxMicros = 2;
            s.VerifiedRoundTurn = 1.90;
            s.CashOnlyEntryPerMicro = cashOnly ? .95 : -1;
        });
        d.Close[0] = 19999.75;
        d.Set("yardstick", 100d);
        DateTime start = d.Now;
        d.Signal(target: 80);
        var cap = d.Limit("MaxMicrosCap", 8, 2);
        Check(Num(cap, "room") == 2000 && Num(cap, "signalPrice") == 19999.75 && Num(cap, "yardstick") == 100 &&
              Num(cap, "dayPnl") == 0 && Text(cap, "side") == "LONG" && Text(cap, "slot") == "VORB", "entry snapshot");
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
        Check(Text(e, "slot") == "VORB" && Text(e, "side") == "LONG" && Text(e, "entrySignal") == d.E.Name &&
              Text(e, "tradingDate") == day && Num(e, "qtyRequested") == 2 && Num(e, "qtyFilled") == 2 &&
              Num(e, "fillCount") == 2 && Num(e, "entrySpanMs") == 45 && Num(e, "holdSeconds") == 7200, "fill timing");
        Check(Num(e, "signalPrice") == 19999.75 && Num(e, "avgEntryPrice") == 20000 && Num(e, "entrySlipTicks") == 1 &&
              Text(e, "exitReason") == "FPX" && Num(e, "expectedExitPrice") == 20003 &&
              Num(e, "avgExitPrice") == 20002.75 && Num(e, "exitSlipTicks") == 1, "adverse ticks");
        Check(Num(e, "mfeTicks") == 14 && Num(e, "maeTicks") == 6 && Num(e, "yardstick") == 100 &&
              Num(e, "roomBefore") == 2000 && Num(e, "stopTicks") == 120 && Num(e, "targetTicks") == 80, "excursions and risk");
        Check(Num(e, "grossUSD") == 11 && Num(e, "actualFeeUSD") == 3.8 && Num(e, "modeledFeeUSD") == 4 &&
              Num(e, "netActualUSD") == 7.2 && Num(e, "netModeledUSD") == 7 && Num(e, "driftUSD") == .2, "trade economics");

        d.Now = d.Time[0] = start.AddDays(1);
        d.ExcursionBar();
        d.Tick();
        var end = d.Events("session_eod").Single();
        Check(Text(end, "tradingDate") == day && Num(end, "roomStart") == 2000 && Num(end, "roomEnd") == 2007 &&
              Num(end, "floorRel") == -2000 && Num(end, "yardstick") == 100 && Num(end, "dayPnl") == 7 &&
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
        void Configure(MffuEvalTests s)
        {
            s.Account.Name = "SYNTH-ACCT01";
            s.VerifiedRoundTurn = 1.90;
            s.CashOnlyEntryPerMicro = .95;
            s.WarmHistory();
            s.Get<List<double>>("cashRanges").AddRange(Enumerable.Repeat(40d, 20));
        }

        var prior = Start(true, s => {
            Configure(s);
            s.Now = monday.AddDays(-3);
            s.Bars.End = s.Now.Date.AddHours(16);
        });
        File.Copy(Path.ChangeExtension(prior.Record, ".log"), "startup.log");
        File.Copy(prior.Record, "startup.txt");
        prior.Go(State.Terminated);
        int previousLines = File.ReadLines(Path.ChangeExtension(prior.Record, ".log")).Count();

        var d = Start(true, s => { Configure(s); s.Account.Cash = 0; }, prior.folder);
        d.Signal();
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
        var d = SplitOrder(1, false, target: 80);
        d.AddFill();
        d.Account.Send(49999.05);
        var leg = d.Account.Orders.Single(o => o.Name == (target ? "Profit target" : "Stop loss"));
        var sibling = d.Account.Orders.Single(o => o != leg && o.Oco == leg.Oco);
        double expected = target ? leg.LimitPrice : leg.StopPrice;
        leg.AverageFillPrice = expected + (target ? .25 : -.25);
        d.Report(leg, S.Filled, 1);
        d.Report(sibling, S.Cancelled);
        d.PositionUpdate(0);
        d.ExecutionCallback(leg, 1, leg.AverageFillPrice);
        d.Tick();
        var e = d.Events("trade_complete").Single();
        Check(Text(e, "exitReason") == (target ? "ProfitTarget" : "StopLoss") &&
            Num(e, "expectedExitPrice") == expected && Num(e, "exitSlipTicks") == (target ? -1 : 1) &&
            Num(e, "entrySpanMs") == 0 && Num(e, "fillCount") == 1, "managed bracket price and sign");
    }

    static void TelemetrySafety()
    {
        var d = Start(true);
        d.Call("Hold", "LTE4321 DEMO90210 /home/private-user apiKey=private-key");
        d.Call("Hold", "LTE4321 DEMO90210 /home/private-user apiKey=private-key");
        var e = d.Events("safety_event").Single();
        Check(Text(e, "kind") == "HOLD" && Text(e, "detail") == "Latched", "fixed HOLD label, no provider text");
        d.Signal();
        d.Signal();
        Check(d.Events("signal_blocked").Count(x => Text(x, "reason") == "HoldActive") == 1, "same bar deduplicated");
        d.Call("BeginDay", d.Now.Date.AddDays(1), 0d);
        var end = d.Events("session_eod").Single();
        Check(Num(end, "holdCount") == 1 && Num(end, "blockedCount") == 1 && Num(end, "tradesCount") == 0, "deduped counts");
        d.Call("LoseOwnership", "DEMO54321 private-key");
        Check(d.Events("safety_event").Any(x => Text(x, "kind") == "RECOVERY" &&
            Text(x, "detail") == "OwnershipLost"), "ownership loss");
        var c = Start(true);
        var conn = c.Account.Connection;
        foreach (var s in new[] { ConnectionStatus.Disconnected, ConnectionStatus.Connected })
        {
            conn.Status = conn.PriceStatus = s;
            c.OnConnectionStatusUpdate(new ConnectionStatusEventArgs { Connection = conn, Status = s, PriceStatus = s });
            c.Call("FlushHold");
        }
        Check(c.Events("safety_event").Select(x => Text(x, "kind")).SequenceEqual(new[] { "DISCONNECT", "HOLD", "RECONNECT" }),
            "worker events flushed outside locks");
        var manual = Start(true);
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
        var d = Start(true, s => s.MaxMicros = 1);
        string path = d.Get<string>("liveLogPath");
        d.Printing = line => { if (line.Contains(Marker)) d.Set("liveLogPath", d.folder); };
        d.Set("yardstick", 50d);
        d.Close[0] = double.PositiveInfinity;
        var culture = CultureInfo.CurrentCulture;
        try
        {
            CultureInfo.CurrentCulture = CultureInfo.GetCultureInfo("fr-FR");
            d.Signal();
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
        var a = Start(false);
        a.Signal();
        a.Call("BeginDay", a.Now.Date.AddDays(1), 0d);
        a.Call("Hold", "test");
        Check(!a.Has(Marker), "no Analyzer telemetry");
    }

    static void TelemetryGates()
    {
        var d = Start(true);
        d.DrillOnly = true;
        d.Signal();
        Check(Text(d.Events("signal_blocked").Single(), "reason") == "DrillOnly", "drill-only gate");
        var inactive = Start(true);
        inactive.Instrument.MasterInstrument.InstrumentType = InstrumentType.Future;
        inactive.Signal();
        Check(Text(inactive.Events("signal_blocked").Single(), "reason") == "ActiveContractFalse", "inactive contract");
        var stopped = Start(true);
        stopped.Set("status", "REPLACE");
        stopped.Signal();
        Check(Text(stopped.Events("signal_blocked").Single(), "reason") == "AbandonBelowRoom", "room gate");
        var day = Start(true);
        day.Set("dayPnl", 700d);
        day.Close[0] = 21500.25;
        day.Signal(3);
        day.Signal(3, -1);
        var b = day.Limit("DailyEntryStop", 12, 0);
        Check(Text(b, "slot") == "VBreak2" && Text(b, "side") == "LONG" && Num(b, "signalPrice") == 21500.25 &&
              Num(b, "dayPnl") == 700 && Num(b, "room") == 2000 && day.Calls == 0, "daily stop snapshot");
        var cap = Start(true, s => s.DailyEntryStop = 0);
        cap.Set("dayPnl", 750d);
        cap.Signal();
        cap.Limit("DailyTargetCap", 8, 0);
        var scaled = Start(true);
        scaled.Set("dayPnl", 600d);
        scaled.Signal();
        scaled.Limit("DailyTargetCap", 8, 7);
        Check(scaled.Enters == 1 && scaled.E.Quantity == 7, "scaled order still submitted");
        var slot = Start(true);
        slot.Set("daySlotEntriesOpen", 1);
        slot.Signal();
        slot.Limit("MaxEntriesPerSlot", 8, 0);
        var floor = Start(true, s => s.EvalRiskFrac = 1);
        floor.Set("yardstick", 107d);
        floor.Signal();
        floor.Limit("FloorCap", 30, 29);
    }

    static MffuEvalTests OpenShort()
    {
        var d = Start(true, s => { s.MaxMicros = 1; s.VerifiedRoundTurn = 0; });
        d.Close[0] = 19999.75;
        d.Signal(side: -1);
        d.Account.Orders.Add(d.E);
        d.Report(d.E);
        d.E.AverageFillPrice = d.Market;
        d.Report(d.E, S.Filled, 1);
        d.Position.Instrument = d.PositionAccount.Instrument = d.Instrument;
        d.Position.Quantity = d.PositionAccount.Quantity = 1;
        d.Position.MarketPosition = d.PositionAccount.MarketPosition = M.Short;
        d.Account.Positions.Add(d.PositionAccount);
        d.OnPositionUpdate(d.Position, d.Market, 1, M.Short);
        d.ExecutionCallback(d.E, 1, d.Market);
        var stop = d.Make("Stop loss", 1, A.BuyToCover, d.E.Name);
        stop.OrderType = OrderType.StopMarket;
        stop.StopPrice = d.Market + d.St * d.TickSize;
        var target = d.Make("Profit target", 1, A.BuyToCover, d.E.Name);
        target.OrderType = OrderType.Limit;
        target.LimitPrice = d.Market - d.Tg * d.TickSize;
        stop.Oco = target.Oco = "short";
        foreach (var leg in new[] { stop, target })
        {
            d.Account.Orders.Add(leg);
            d.Report(leg);
        }
        return d;
    }

    static void TelemetryShort()
    {
        var d = OpenShort();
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
        var d = Start(true);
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
        AuditRegressions();
        Console.WriteLine($"{groups - failures}/{groups} groups passed ({100.0 * (groups - failures) / groups:0.##}%), {checks} checks, {failures} failures");
        return failures == 0 ? 0 : 1;
    }
}
