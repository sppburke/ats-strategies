// Shared NT8 callback tests. Each build references its standalone production DLL.
using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Threading;
using NinjaTrader.Cbi;
using NinjaTrader.Core;
using NinjaTrader.NinjaScript;
using A = NinjaTrader.Cbi.OrderAction;
using M = NinjaTrader.Cbi.MarketPosition;
using S = NinjaTrader.Cbi.OrderState;
#if FUNDED
using Bot = NinjaTrader.NinjaScript.Strategies.FastFunded.FastFunded50K;
#else
using Bot = NinjaTrader.NinjaScript.Strategies.FastEval.FastEval50K;
#endif

sealed partial class StrategyTests : Bot
{
    const BindingFlags Private = BindingFlags.NonPublic | BindingFlags.Instance;
    const double StartCash = 50000;
    static readonly DateTime Day = new DateTime(2026, 12, 21);
    static readonly List<StrategyTests> Active = new List<StrategyTests>();
    static int groups, failures, checks, failedChecks;
    readonly List<Order> brackets = new List<Order>();
    DateTime Now { get => Account.Connection.Now; set => Account.Connection.Now = Time[0] = value; }
    DateTime Due => Get<DateTime>("liveExitDeadline");
    double SideFee => CashOnlyEntryPerMicro >= 0 ? CashOnlyEntryPerMicro : VerifiedRoundTurn / 2;
    bool Held => Get<bool>("held");
    bool Hint => Get<bool>("closeHint");
    int Filled => Get<int>("filledQty");
    int Closed => Get<int>("exitQty");
    T Get<T>(string field) => (T)typeof(Bot).GetField(field, Private).GetValue(this);
    void Set(string field, object value) => typeof(Bot).GetField(field, Private).SetValue(this, value);
    object Call(string name, params object[] args) => typeof(Bot).GetMethod(name, Private).Invoke(this, args);
    int Count(string part) => Log.Count(l => l.Contains(part));
    void Go(State state) { State = state; OnStateChange(); }
    void Tick() => Call("WatchTick", Get<object>("run"));
    bool Safe() => (bool)Call("OrdinaryCashSafe", true);
    static bool Near(double a, double b) => Math.Abs(a - b) < 1e-7;

    static void Check(bool ok, string description)
    {
        ++checks;
        if (ok) return;
        ++failedChecks;
        throw new Exception(description);
    }

    static void Test(string name, Action run)
    {
        ++groups;
        try
        {
            run();
            Console.WriteLine("PASS " + name);
        }
        catch (Exception ex)
        {
            ++failures;
            Console.Error.WriteLine("FAIL " + name + " " + ex.GetBaseException().Message);
            if (Active.Count > 0)
            {
                var d = Active.Last();
                Console.Error.WriteLine("  enters={0} exits={1} filled={2} closed={3} held={4} hint={5} lastClosing={6} lastDecision={7} hold={8}",
                    d.Enters, d.Exits, d.Filled, d.Closed, d.Held, d.Hint, d.Get<string>("lastClosing"),
                    d.Get<string>("lastDecision"), d.Get<string>("holdReason"));
            }
        }
        finally
        {
            foreach (var d in Active)
            {
                d.Go(State.Terminated);
                File.AppendAllLines("events.log", d.Log.Where(line => line.Contains(Marker)));
            }
            Active.Clear();
        }
    }

    static StrategyTests Start(int n, double turn, double debit = -1, bool analyzer = false,
                               Action<StrategyTests> configure = null)
    {
        var d = new StrategyTests();
        Active.Add(d);
        d.Go(State.SetDefaults);
        d.BacktestChain = analyzer;
        d.MaxMicros = n;
        d.VerifiedRoundTurn = turn;
        d.CashOnlyEntryPerMicro = debit;
        d.Now = Day.AddHours(9.25);
        d.Bars.End = Day.AddHours(16);
        Globals.UserDataDir = Guid.NewGuid().ToString("N");
        Connection.PlaybackConnection = d.Account.Connection;
        configure?.Invoke(d);
        d.Go(State.Configure);
        d.Go(State.DataLoaded);
        d.Go(State.Historical);
        d.Get<List<double>>("cashRanges").AddRange(Enumerable.Repeat(40.0, 20));
        var history = d.Get<IList>("history");
        var session = history.GetType().GetGenericArguments()[0];
        for (int i = 0; i < 120; ++i) history.Add(Activator.CreateInstance(session));
        d.Call("NewBotDay", Day);
        d.Set("sessionEnd", d.Bars.End);
        if (!analyzer)
        {
            d.Go(State.Realtime);
            d.Get<Timer>("watchTimer")?.Dispose();
            Check(!d.Held && d.Get<bool>("validated") && d.Get<bool>("stateOk"), "startup");
            d.Tick();
            Check(!d.Held, "first live audit");
        }
        return d;
    }

    void Signal(int slot = 2, double stop = 40, double target = 80)
    {
        Now = Day.AddHours(slot == 3 ? 12 : 9.25);
        Call("TryEnter", slot, 1, stop, target, slot == 3 ? 1140 : 975, Day);
    }

    static StrategyTests Reserve(int n, double debit, int slot = 2, double turn = 1)
    {
        var d = Start(n, turn, debit);
        d.Signal(slot);
        Check(d.Enters == 1 && d.E.Quantity == n && d.Get<bool>("pen"), "reservation");
        Check(d.Due == Day.AddHours(slot == 2 ? 11.25 : 14.5), "CT deadline");
        d.Account.Orders.Add(d.E);
        d.Report(d.E);
        return d;
    }

    void Report(Order o, S state = S.Working, int filled = 0)
    {
        o.OrderState = state;
        o.Filled = filled;
        OnOrderUpdate(o, o.LimitPrice, o.StopPrice, o.Quantity, filled, o.AverageFillPrice,
                      state, Now, ErrorCode.NoError, "");
    }

    void PositionAt(int qty, M side = M.Long)
    {
        Position.Instrument = PositionAccount.Instrument = Instrument;
        Position.Quantity = PositionAccount.Quantity = qty;
        Position.MarketPosition = PositionAccount.MarketPosition = qty == 0 ? M.Flat : side;
        Account.Positions.Clear();
        if (qty > 0) Account.Positions.Add(PositionAccount);
        OnPositionUpdate(Position, 0, qty, Position.MarketPosition);
    }

    void Exec(Order o, int qty, double price, double fee)
    {
        var e = new Execution { Order = o, Quantity = qty, Price = price, ExecutionId = "fill" + ++Serial, Fee = fee };
        Account.Executions.Add(e);
        OnExecutionUpdate(e, e.ExecutionId, price, qty, Position.MarketPosition, o.OrderId, Now);
    }

    void Fill(int qty, double? commission = null, bool straddle = false)
    {
        int total = Filled + qty;
        E.AverageFillPrice = Market;
        Report(E, total == E.Quantity ? S.Filled : S.PartFilled, total);
        int side = E.OrderAction == A.Buy ? 1 : -1;
        PositionAt(total, side > 0 ? M.Long : M.Short);
        if (straddle)
        {
            Account.Send(StartCash - Filled * SideFee - .35);
            Check(!Hint && !Safe(), "first component before execution");
            Thread.Sleep(20);
        }
        Exec(E, qty, Market, commission ?? (CashOnlyEntryPerMicro < 0 && VerifiedRoundTurn > 0 ? qty * SideFee : 0));
        if (straddle)
            foreach (double part in new[] { .54, .55, .94 })
                Account.Send(StartCash - (Filled - 1) * SideFee - part);
        A action = side > 0 ? A.Sell : A.BuyToCover;
        var stop = Make("Stop loss", qty, action, E.Name);
        stop.StopPrice = Market - side * St * TickSize;
        stop.OrderType = OrderType.StopMarket;
        var target = Make("Profit target", qty, action, E.Name);
        target.LimitPrice = Market + side * Tg * TickSize;
        target.OrderType = OrderType.Limit;
        stop.Oco = target.Oco = "pair" + total;
        foreach (var o in new[] { stop, target })
        {
            brackets.Add(o);
            Account.Orders.Add(o);
            Report(o);
        }
        Check(Filled == total && Closed == 0 && !Held && Get<bool>("recoveryRequired"), "protected fill");
    }

    void Debit(int prior, int qty, bool stale = false)
    {
        double initial = StartCash - prior * SideFee;
        if (SideFee == .94)
            foreach (double part in new[] { .35, .54, .55 })
                Account.Send(initial - qty * part, !stale);
        Account.Send(StartCash - (prior + qty) * SideFee, !stale);
    }

    void ExpectExit(int qty, bool safety = false)
    {
        DateTime deadline = safety ? Day.AddHours(15).AddMinutes(5) : Due;
        Now = Due.AddMilliseconds(-1);
        Tick();
        Check(Exits == 0 && !Get<bool>("exitWanted"), "no premature exit");
        Now = deadline;
        Tick();
        Check(Exits == 1 && X.Name == "FPX1_" + E.Name && X.FromEntrySignal == E.Name &&
              X.OrderAction == A.Sell && X.OrderType == OrderType.Market && X.Quantity == qty &&
              Get<bool>("pex") && Count("exit wanted: scheduled CT deadline") == 1, "scheduled FPX");
        Account.Orders.Add(X);
        Report(X);
        Tick();
        Check(Exits == 1 && Cancels == 0, "exactly once");
    }

    void ExitFill(bool leaveWorking = false)
    {
        X.AverageFillPrice = Market + 5;
        Report(X, S.Filled, X.Quantity);
        foreach (var leg in brackets)
            if (leg.OrderState == S.Working && (!leaveWorking || leg != brackets[0]))
                Report(leg, S.Cancelled);
        PositionAt(0);
        Exec(X, X.Quantity, X.AverageFillPrice,
             VerifiedRoundTurn > 0 && CashOnlyEntryPerMicro < 0 ? X.Quantity * SideFee : 0);
        Check(Get<bool>("tradeBooked") && Filled == Closed, "booked");
    }

    void Confirm(double priorGross = 0, bool splitExit = false, bool stale = false)
    {
        int n = Filled;
        double gross = priorGross + X.Quantity * 10;
        double final = StartCash + gross - n * VerifiedRoundTurn;
        ExitFill();
        Check(Near(Get<double>("expectedNetCash"), final), "expected settlement");
        if (splitExit)
        {
            foreach (double component in new[] { .35, .54, .55, .94 })
                Account.Send(StartCash - n * (SideFee + component));
        }
        Account.Send(final, !stale);
        if (stale)
        {
            Tick();
            Check(Get<bool>("recoveryRequired") && Count("cash confirmed ") == 0, "wait for final cache");
            Account.Cash = final;
        }
        Check((bool)Call("CashPathAgrees"), "ordered cash or validated intermediates");
        Check((bool)Call("FinalEvidence"), "final evidence");
        Tick();
        Check(!Held && !Get<bool>("entryActive") && !Get<bool>("recoveryRequired") &&
              Count("cash confirmed ") == 1 && Count("recovery marker cleared") == 1 &&
              Near(Get<double>("confirmedProfit"), final - StartCash), "settled and retired");
        Check(Near(Get<double>("xi"), gross - n * CostPerMicro) &&
              Near(Get<double>("dayPnl"), gross - n * CostPerMicro), "model retains CostPerMicro");
    }

    static void Multi(int[] sizes, int gap, double debit, int slot, bool early = false,
                      bool stale = false, bool safety = false, bool splitExit = false)
    {
        int n = sizes.Sum();
        var d = Reserve(n, debit, slot, debit == .94 ? 1.88 : 1);
        foreach (int qty in sizes)
        {
            int prior = d.Filled;
            if (prior > 0)
            {
                Thread.Sleep(gap);
                d.Now = d.Now.AddMilliseconds(gap);
            }
            if (early)
            {
                d.Debit(prior, qty, stale);
                Check(!d.Hint && !d.Safe() && d.Get<bool>("pen"), "pending cash alone cannot authorize dispatch");
            }
            d.Fill(qty);
            if (!early) d.Debit(prior, qty, stale);
            if (stale)
            {
                d.Tick();
                Check(!d.Safe() && !d.Hint, "lagging cache is a temporary veto");
                d.Account.Cash = StartCash - d.Filled * d.SideFee;
            }
            d.Tick();
            Check(!d.Hint && d.Safe() && !d.Held, "monotonic debit reconciled");
        }
        Check(d.Get<HashSet<double>>("observedCash").Count(v => v < StartCash) >= sizes.Length,
              "retained intermediate entry balances");
        d.ExpectExit(n, safety);
        d.Confirm(splitExit:splitExit, stale:stale);
    }

    void Veto(bool requireHint = true)
    {
        if (requireHint) Check(Hint, "immediate sticky hint");
        Check(!Safe(), "dispatch gate");
        Now = Due;
        Tick();
        Tick();
        Check(Exits == 0 && Get<bool>("exitWanted") && Get<bool>("recoveryRequired"), "FPX veto");
    }

    double CloseFirstBracket(bool stop = false)
    {
        var leg = brackets[stop ? 0 : 1];
        leg.AverageFillPrice = stop ? leg.StopPrice : leg.LimitPrice;
        Report(leg, S.Filled, leg.Quantity);
        Report(brackets[stop ? 1 : 0], S.Cancelled);
        PositionAt(Filled - leg.Quantity);
        Exec(leg, leg.Quantity, leg.AverageFillPrice, CashOnlyEntryPerMicro < 0 ? leg.Quantity * SideFee : 0);
        return (leg.AverageFillPrice - Market) * 2 * leg.Quantity;
    }

    static void Partial(double debit, bool unexpected)
    {
        var d = Reserve(2, debit, turn:debit == .94 ? 1.88 : 1);
        d.Fill(1);
        d.Debit(0, 1);
        d.Fill(1);
        d.Debit(1, 1);
        double gross = d.CloseFirstBracket();
        double net = StartCash + gross - d.VerifiedRoundTurn - d.SideFee;
        d.Account.Send(net);
        d.Tick();
        Check(d.Closed == 1 && (bool)d.Call("MatchedPartial", net) && d.Safe(), "partial agreed");
        if (unexpected)
        {
            d.Account.Send(net - .50);
            d.Veto();
            d.Account.Send(net);
            d.Veto();
            return;
        }
        d.ExpectExit(1);
        d.Confirm(gross);
    }

    static void SplitPartialTests()
    {
        foreach (bool stop in new[] { false, true })
            Test("split partial " + (stop ? "stop" : "target") + " then FPX and settlement", () => {
                var d = Reserve(2, .95, turn:1.90);
                d.Fill(1);
                d.Fill(1);
                d.Account.Send(49998.10);
                Check(d.Safe(), "full entry debit");
                double gross = d.CloseFirstBracket(stop);
                Check(d.Closed == 1 && Near(gross, stop ? -20 : 40), "realized partial gross");
                d.Account.Send(49997.15);
                Check(!d.Safe(), "fee alone cannot prove the partial net");
                double net = stop ? 49977.15 : 50037.15;
                d.Account.Send(net);
                d.Tick();
                Check((bool)d.Call("MatchedPartial", net) && d.Safe(), "fee and gross agree");
                d.ExpectExit(1);
                d.Confirm(gross);
                Check(Near(d.Account.Cash, stop ? 49986.20 : 50046.20), "final cash after 10 gross FPX");
            });
        Test("two partial exit fees before gross", () => {
            var d = Reserve(3, .95, turn:1.90);
            d.Fill(2);
            d.Fill(1);
            d.Account.Send(49997.15);
            double gross = d.CloseFirstBracket();
            Check(d.Closed == 2 && Near(gross, 80), "two realized targets");
            d.Account.Send(49996.20);
            d.Account.Send(49995.25);
            d.Account.Send(50075.25);
            Check(d.Safe(), "both exit fees accounted for");
            d.ExpectExit(1);
            d.Confirm(gross);
        });
        foreach (double extra in new[] { 49997.14, 49997.65, 49996.20, 50037.16 })
            Test("unexplained split partial cash " + extra, () => {
                var d = Reserve(2, .95, turn:1.90);
                d.Fill(1);
                d.Fill(1);
                d.Account.Send(49998.10);
                d.CloseFirstBracket();
                d.Account.Send(49997.15);
                d.Account.Send(extra);
                Check(!d.Safe(), "unexplained movement");
                d.Account.Send(50037.15);
                d.Veto();
            });
    }

    static void Negative(double debit, string mode)
    {
        var d = Reserve(2, debit);
        if (mode == "reservation cap")
        {
            d.Account.Send(StartCash - (debit < 0 ? 2.01 : 1.01));
            d.Veto();
            return;
        }
        if (mode == "pending debit" || mode == "cancel" || mode == "cancel after debit")
        {
            d.Fill(1);
            d.Debit(0, 1);
            if (mode == "cancel") d.Report(d.E, S.Cancelled, 1);
            d.Debit(1, 1);
            if (mode != "cancel")
                Check(!d.Hint && !d.Safe(), "reservation cannot replace confirmed quantity or fees");
            if (mode == "cancel after debit") d.Report(d.E, S.Cancelled, 1);
            if (mode != "pending debit") Check(!d.Get<bool>("pen"), "entry settled");
            d.Veto(mode != "pending debit");
            return;
        }

        d.Fill(1);
        d.Debit(0, 1);
        d.Fill(1);
        d.Debit(1, 1);
        Check(!d.Hint && d.Safe(), "established entry");
        switch (mode)
        {
            case "tick loss": d.Account.Send(StartCash - 2); break;
            case "breakeven": d.Account.Send(StartCash - 1.5); break;
            case "profit": d.Account.Send(StartCash + 1); break;
            case "bounce": d.Account.Send(StartCash - .5); break;
            case "return": d.Account.Send(StartCash); break;
            case "over cap": d.Account.Send(StartCash - 1.01); break;
            default: throw new ArgumentException(mode);
        }
        d.Veto();
        d.Account.Send(StartCash - 1);
        d.Veto();
    }

    static void CashLimits()
    {
        Test("burst straddles both callbacks", () => {
            var d = Reserve(2, .94, turn:1.88);
            d.Fill(1, straddle:true);
            Thread.Sleep(20);
            d.Fill(1, straddle:true);
            d.ExpectExit(2);
            d.Confirm();
        });
        foreach (double debit in new[] { -1.0, .50 })
        {
            Test("over-cap cache leads event " + debit, () => {
                var d = Reserve(1, debit);
                d.Fill(1);
                d.Debit(0, 1);
                d.Account.Cash = StartCash - 1;
                d.Tick();
                d.Account.Cash = StartCash - .50;
                d.Veto();
            });
            Test("cancel with stale provisional cash " + debit, () => {
                var d = Reserve(2, debit);
                d.Fill(1);
                d.Debit(0, 1);
                d.Debit(1, 1, true);
                Check(!d.Hint && !d.Safe(), "provisional cash");
                d.Report(d.E, S.Cancelled, 1);
                d.Veto();
            });
            Test("legitimate partial cancellation " + debit, () => {
                var d = Reserve(2, debit);
                d.Fill(1);
                d.Debit(0, 1);
                d.Report(d.E, S.Cancelled, 1);
                d.ExpectExit(1);
                d.Confirm();
            });
        }
        Test("verified missing final cash still alarms", () => {
            var d = Reserve(1, -1);
            d.Fill(1);
            d.Debit(0, 1);
            d.ExpectExit(1);
            d.ExitFill();
            d.AdvanceCashAge();
            d.Tick();
            Check(d.Count("HOLD: trade cash or cleanup unconfirmed for 60 seconds") == 1, "verified alarm");
        });
        Test("uneven reported entry commissions", () => {
            var d = Reserve(2, -1);
            d.Fill(1, .25);
            d.Account.Send(StartCash - .25);
            d.Fill(1, .75);
            d.Account.Send(StartCash - 1);
            d.ExpectExit(2);
            d.Confirm();
        });
        Test("cash multi-quantity components", () => Multi(new[] {2,1,1}, 200, .94, 3, early:true));
        Test("cash 1500 ms", () => Multi(new[] {1,1}, 1500, .94, 2));
        Test("incomplete 2 of 4", () => {
            var d = Reserve(1, .94, turn:1.88);
            d.Fill(1);
            d.Account.Send(StartCash - .35);
            d.Account.Send(StartCash - .54);
            Check((bool)d.Call("IncompleteEntry", 1), "incomplete components");
            d.Veto(false);
        });
        Test("incomplete single component", () => {
            var d = Reserve(1, .94, turn:1.88);
            d.Fill(1);
            d.Account.Send(StartCash - .35);
            d.Veto(false);
        });
        Test("late component in unfinished debit", () => {
            var d = Reserve(1, .94, turn:1.88);
            d.Fill(1);
            d.Account.Send(StartCash - .35);
            Thread.Sleep(20);
            d.Account.Send(StartCash - .94);
            d.Veto();
        });
        Test("missing second cash posting", () => {
            var d = Reserve(2, .50);
            d.Fill(1);
            d.Debit(0, 1);
            d.Fill(1);
            d.Veto(false);
        });
        foreach (double debit in new[] { .50, .95 })
            Test("no cash posting after two fills " + debit, () => {
                var d = Reserve(2, debit, turn:2 * debit);
                d.Fill(1);
                d.Fill(1);
                Check(d.Account.Cash == StartCash && !d.Hint, "unchanged cash");
                d.Veto(false);
                Check((bool)d.Call("IncompleteEntry", 2) && !(bool)d.Call("VerifiedEntryCashAllowed", StartCash),
                      "positive debit still missing");
                d.Account.Send(StartCash - 2 * debit);
                d.Tick();
                Check(d.Exits == 1 && d.X.Quantity == 2, "retry once full debit arrives");
            });
        Test("zero entry debit permits FPX at baseline", () => {
            var d = Reserve(2, 0, turn:1.90);
            d.Fill(1);
            d.Fill(1);
            d.ExpectExit(2);
            d.Confirm();
        });
        Test("exec fee cap once settled", () => {
            var d = Reserve(1, -1);
            d.Fill(1, .20);
            d.Account.Send(StartCash - .25);
            d.Veto();
        });
        Test("exec max lower than commission", () => {
            var d = Reserve(1, -1);
            d.Fill(1, 1.10);
            d.Account.Send(StartCash - 1.01);
            d.Veto();
        });
        Test("zero entry debit requires baseline", () => {
            var d = Reserve(1, 0);
            d.Fill(1);
            Check(d.Safe(), "zero fee baseline");
            d.Account.Send(StartCash - .01);
            d.Veto();
        });
        Test("cache lags through deadline", () => {
            var d = Reserve(2, .50);
            d.Fill(1);
            d.Debit(0, 1);
            d.Fill(1);
            d.Debit(1, 1, true);
            d.Veto(false);
            Check(!d.Hint, "stale read does not latch");
            d.Account.Cash = StartCash - 1;
            d.Tick();
            Check(d.Exits == 1 && d.X.Quantity == 2, "resume after cache catches up");
        });
        Test("cash only boundary", () => {
            var d = Reserve(1, .50);
            d.Fill(1);
            d.Account.Send(StartCash - .505);
            Check(d.Safe(), "inclusive half cent");
            d.Account.Send(StartCash - .5051);
            d.Veto();
        });
    }

    void AdvanceCashAge()
    {
        // Advance only the strategy's running timeout stopwatch, never production source.
        var age = Get<Stopwatch>("cashAge");
        typeof(Stopwatch).GetField("_elapsed", Private).SetValue(age, 65L * Stopwatch.Frequency);
        Check(age.IsRunning && age.Elapsed.TotalSeconds >= 65, "65 elapsed seconds");
    }

    static void Calibration(string mode)
    {
        var d = Reserve(1, -1, turn:-1);
        d.Fill(1);
        foreach (double part in new[] { .35, .54, .55, .94 }) d.Account.Send(StartCash - part);
        d.ExpectExit(1);
        d.ExitFill(mode == "working");
        d.Account.Send(StartCash + 10 - 1.88);
        d.Tick();
        Check(d.Held && d.Count("HOLD: commission unverified") == 1 && d.Get<bool>("recoveryRequired"),
              "original calibration hold retained");
        if (mode == "position") d.PositionAt(1);
        d.AdvanceCashAge();
        d.Tick();
        d.Tick();
        string info = "calibration trade flat and clean, awaiting manual fee reconciliation";
        string fault = "additional safety fault: trade cash or cleanup unconfirmed for 60 seconds";
        if (mode == "clean")
        {
            Check(d.Count("additional safety fault:") == 0 && d.Count(info) == 1, "clean calibration note once");
            Check(d.Held && d.Get<bool>("recoveryRequired") && d.Count("cash confirmed ") == 0, "no automatic release");
            d.PositionAt(1);
            d.Tick();
            Check(d.Count(fault) == 1, "later exposure still alarms");
        }
        else Check(d.Count(fault) == 1 && d.Count(info) == 0, "real cleanup alarm");
    }

    static StrategyTests SecondaryShort()
    {
        var d = Start(1, -1);
        d.Call("TryEnter", 2, -1, 40d, 80d, 975, Day);
        d.Account.Orders.Add(d.E);
        d.Report(d.E);
        d.Fill(1);
        foreach (double part in new[] { .35, .54, .55, .94 }) d.Account.Send(StartCash - part);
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

    static void Banner()
    {
        var d = Start(5, 1, .50);
        string prefix = typeof(Bot).Name + " " + Version + ", module " + typeof(Bot).Module.ModuleVersionId;
        Check(d.Count(prefix + ", Calculate=OnBarClose") == 2, "Print and Note versions");
        string[] lines = File.ReadAllLines(d.Get<string>("liveLogPath"));
        Check(lines.Length >= 9 && lines[0].Substring(24).StartsWith("session close enabled=") &&
              lines[1].Substring(24).StartsWith("trading hours ") && lines[2].Substring(24).StartsWith(prefix) &&
              lines[3].Substring(24).StartsWith("startup ") && lines[4].Substring(24) == "no entry: CT session awaiting validation, " + Extra &&
              d.Log.Any(line => line.EndsWith(" " + Extra, StringComparison.Ordinal)) &&
              d.Count("extra settings:") == 1 && d.Count("warning:") == 0, "startup order and settings");
        File.WriteAllLines("startup.log", lines);
    }

    static int Main(string[] args)
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        if (args.Length != 0) return DispatchTests.Cold(args[0]);
        Test("startup banner", Banner);
        SizingTests();
        PrimarySeriesTests();
        TelemetryTests();
        DispatchTests.Run(Test, Check);
        foreach (int gap in new[] { 20, 200, 1500 })
        {
            Test("exec 1+1 gap " + gap, () => Multi(new[] {1,1}, gap, -1, 2));
            Test("exec 2+1+1+1 gap " + gap, () => Multi(new[] {2,1,1,1}, gap, -1, 3));
            Test("exec five fills gap " + gap, () => Multi(new[] {1,1,1,1,1}, gap, -1, 2));
        }
        foreach (double debit in new[] { .50, .94 })
        foreach (int gap in new[] { 20, 200 })
        {
            Test("cash " + debit + " 1+1 gap " + gap, () => Multi(new[] {1,1}, gap, debit, 2));
            Test("cash " + debit + " 1+1+1 gap " + gap, () => Multi(new[] {1,1,1}, gap, debit, 3));
        }
        Test("cash separate closing fees and gross", () => Multi(new[] {1,1}, 20, .94, 2, splitExit:true));
        Test("15:05 CT delayed watchdog", () => Multi(new[] {1,1}, 20, .50, 3, safety:true));
        foreach (double debit in new[] { -1.0, .50, .94 })
        {
            Test("debits before callbacks " + debit, () => Multi(new[] {1,1}, 200, debit, 2, early:true));
            Test("stale cache " + debit, () => Multi(new[] {1,1}, 20, debit, 3, stale:true));
            Test("partial target then FPX " + debit, () => Partial(debit, false));
            Test("unexplained after partial " + debit, () => Partial(debit, true));
        }
        foreach (double debit in new[] { -1.0, .50 })
        foreach (string mode in new[] { "reservation cap", "pending debit", "cancel", "cancel after debit",
                                        "tick loss", "breakeven", "profit", "bounce", "return", "over cap" })
            Test(mode + " " + debit, () => Negative(debit, mode));
        SplitPartialTests();
        CashLimits();
        foreach (string mode in new[] { "clean", "working", "position" })
            Test("calibration " + mode, () => Calibration(mode));
        Console.WriteLine("{0} {1} groups passed={2} failed={3}, assertions passed={4} failed={5}",
            typeof(Bot).Name, Version, groups - failures, failures, checks - failedChecks, failedChecks);
        return failures == 0 ? 0 : 1;
    }
}
