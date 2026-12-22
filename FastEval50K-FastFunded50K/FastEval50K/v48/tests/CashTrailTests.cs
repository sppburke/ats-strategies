// Trades that fill in several parts, replayed through the NT8 callbacks with every fee and every lot as its own
// cash event. A third part of DispatchTests, so all four suites run it on their own DLL.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.Linq;
using System.Threading;
using NinjaTrader.Cbi;
using A = NinjaTrader.Cbi.OrderAction;
using M = NinjaTrader.Cbi.MarketPosition;
using S = NinjaTrader.Cbi.OrderState;

sealed partial class DispatchTests
{
#if MFFU_EVAL || MFFU_FUNDED
    const int Most = 30;
#else
    const int Most = 40;
#endif
    const string Uncommitted = "state write failed: recovery changed during final commit";
    readonly List<Order> legs = new List<Order>();
    int opened, closed, way;

    static DispatchTests Rates(double debit = .50, double fee = 1) => Start(configure: d => {
        d.MaxMicros = Most;
        d.CashOnlyEntryPerMicro = debit;
        d.VerifiedRoundTurn = fee;
    });

    // An exact size. The sizing rules differ between the builds and have their own tests.
    void Reserve(int side, int qty, double price, double hour = 10.02, int slot = 2, double target = 1200)
    {
        int before = Enters;
        legs.Clear();
        opened = closed = 0;
        way = side;
        Market = price;
        Clock(Day.AddHours(hour));
        Call("SubmitLive", slot, side, qty, 400.0, target, Day);
        Check(!Held && Enters == before + 1 && E.Quantity == qty && Marked, "entry reserved");
        Account.Orders.Add(E);
        Report(E, S.Working);
    }

    // One partial fill of an order, optionally with cash ahead of the execution callback and a pause after it.
    void Part(Order o, int qty, double price, double[] early = null, int pause = 0)
    {
        int total = o.Filled + qty;
        o.AverageFillPrice = (o.AverageFillPrice * o.Filled + price * qty) / total;
        if (o == E) opened += qty; else closed += qty;
        int open = opened - closed;
        Report(o, total == o.Quantity ? S.Filled : S.PartFilled, total);
        foreach (var leg in legs)
            if (leg != o && leg.OrderState == S.Working && (open == 0 || (o.Oco != "" && leg.Oco == o.Oco))) Report(leg, S.Cancelled);
        Position.Instrument = PositionAccount.Instrument = Instrument;
        Position.Quantity = PositionAccount.Quantity = open;
        Position.MarketPosition = PositionAccount.MarketPosition = open == 0 ? M.Flat : way > 0 ? M.Long : M.Short;
        Account.Positions.Clear();
        if (open != 0) Account.Positions.Add(PositionAccount);
        OnPositionUpdate(Position, 0, open, Position.MarketPosition);
        Post(early ?? new double[0]);
        Thread.Sleep(pause);
        var e = new Execution { Order = o, Quantity = qty, Price = price, ExecutionId = "part" + ++Serial };
        Account.Executions.Add(e);
        OnExecutionUpdate(e, e.ExecutionId, price, qty, Position.MarketPosition, o.OrderId, Times[0][0]);
        if (o != E) return;
        var stop = Make("Stop loss", qty, way > 0 ? A.Sell : A.BuyToCover, E.Name);
        stop.OrderType = OrderType.StopMarket;
        stop.StopPrice = price - way * St * TickSize;
        var aim = Make("Profit target", qty, stop.OrderAction, E.Name);
        aim.OrderType = OrderType.Limit;
        aim.LimitPrice = price + way * Tg * TickSize;
        stop.Oco = aim.Oco = "pair" + Serial;
        foreach (var leg in new[] { stop, aim }) { legs.Add(leg); Account.Orders.Add(leg); Report(leg, S.Working); }
    }

    void Post(params double[] balances) { foreach (double b in balances) Account.Send(b); }

    // The scheduled exit of everything still open.
    void Flatten(double price)
    {
        int before = Exits;
        Market = price;
        Deadline();
        Check(!Held && Exits == before + 1 && X.Quantity == opened - closed && X.OrderAction == (way > 0 ? A.Sell : A.BuyToCover),
              "scheduled FPX: " + Get<string>("lastDecision"));
        Account.Orders.Add(X);
        Report(X, S.Working);
    }

    int Confirmed(double cash) => Log.Count(l => l.Contains("cash confirmed " + cash.ToString("F2", CultureInfo.InvariantCulture)));

    void Commits(double cash)
    {
        Tick();
        Check(!Held && !Log.Any(l => l.Contains("HOLD")), "no HOLD: " + Get<string>("holdReason"));
        Check(!Marked && !Get<bool>("recoveryRequired") && !Get<bool>("entryActive") && Confirmed(cash) == 1 &&
              Get<string>("status") == "" && Math.Abs(Get<double>("confirmedProfit") - (cash - 50000)) < 1e-6, "committed at " + cash);
    }

    void Refuses(double cash, string why)
    {
        Tick();
        Check(Held && Get<string>("holdReason") == Uncommitted && Marked && Get<bool>("entryActive") && Confirmed(cash) == 0,
              why + " must stay on HOLD, reason: " + Get<string>("holdReason"));
        Tick();
        Check(Marked && Confirmed(cash) == 0, why + " is never released");
    }

    // The account before the live trade of 22 December 2026: one losing micro from $50,000.00 to $49,799.00.
    static DispatchTests Before()
    {
        var d = Rates();
        d.Reserve(1, 1, 27800, 9.25);
        d.Part(d.E, 1, 27800);
        d.Post(49999.50);
        d.Market = 27700;
        d.Part(d.legs[0], 1, 27700);
        d.Post(49999, 49799);
        d.Commits(49799);
        return d;
    }

    // Its fills in either direction, up to the first exit. Short is the live trade and long the same loss.
    static DispatchTests Live(int side = -1)
    {
        var d = Before();
        d.Reserve(side, 5, 27730);
        d.Part(d.E, 1, 27730);
        d.Post(49798.50);
        d.Part(d.E, 4, 27729.75);
        d.Post(49796.50);
        d.Tick();
        Check(d.legs[0].StopPrice == 27730 - side * 100 && d.legs[2].StopPrice == 27729.75 - side * 100, "two bracket prices");
        Check((bool)d.Call("OrdinaryCashSafe", true) && d.Exits == 0, "entry debit posted");
        d.Flatten(27645.75);
        return d;
    }

    // The first exit fill of four micros, its postings, the second of one micro, and its postings.
    static DispatchTests Exit(int side, double[] first, double[] second)
    {
        var d = Live(side);
        d.Part(d.X, 4, 27645.75);
        d.Post(first);
        d.Part(d.X, 1, 27646);
        d.Post(second);
        return d;
    }

    static void Golden()
    {
        var d = Exit(-1, new[] { 49794.50, 50298.50, 50467.00 }, new[] { 50466.50, 50634.00 });
        Check(d.Get<double>("expectedNetCash") == 50634 && (bool)d.Call("CashPathAgrees"), "all seven balances explained");
        d.Commits(50634);
        Check(d.Get<double>("confirmedProfit") == 634, "real profit 634.00");
        d.Set("yardstick", 100.0);
        d.Reserve(1, 1, 27600, 12, 3);
        Check(d.Get<double>("preCash") == 50634 && d.Get<int>("cashSteps") == 0, "the next trade starts a new trail");
        d.Part(d.E, 1, 27600);
        d.Post(50633.50);
        d.Flatten(27610);
        d.Part(d.X, 1, 27610);
        d.Post(50633, 50653);
        d.Commits(50653);
    }

    static void Variants()
    {
        Exit(1, new[] { 49794.50, 49290.50, 49122.00 }, new[] { 49121.50, 48954.00 }).Commits(48954);
        Release();
        Exit(-1, new[] { 49794.50, 50467.00 }, new[] { 50466.50, 50634.00 }).Commits(50634);          // one 672.50 posting
        Release();
        Exit(-1, new[] { 49794.50, 49963.00, 50467.00 }, new[] { 50466.50, 50634.00 }).Commits(50634); // first in, first posted
        Release();
        Exit(-1, new[] { 49794.50, 50299.00, 50467.00 }, new[] { 50466.50, 50634.00 }).Commits(50634); // 504.50 pairs two and one
        Release();
        Exit(-1, new[] { 49794.50 }, new[] { 49794.00, 49961.50, 50465.50, 50634.00 }).Commits(50634); // lots after both fees
        Release();
        Exit(-1, new[] { 50300.50, 50298.50, 50467.00 }, new[] { 50634.50, 50634.00 }).Commits(50634); // fees after lots
        Release();
        Exit(-1, new[] { 49794.50, 50298.50, 50467.00 }, new[] { 50466.75, 50466.50, 50634.00 }).Commits(50634); // quick fee halves
    }

    // Cash that leads the strategy's own execution callbacks.
    static void CashFirst()
    {
        var d = Live();
        d.Part(d.X, 4, 27645.75, new[] { 49794.50, 50298.50, 50467.00 });
        d.Part(d.X, 1, 27646, new[] { 50466.50, 50634.00 });
        Check(d.Get<double>("expectedNetCash") == 50634, "booked");
        d.Post(50634);
        d.Commits(50634);
    }

    static void Tampered()
    {
        var bad = new Dictionary<string, double[][]> {
            { "a $50 credit taken back", new[] { new[] { 49794.50, 50348.50, 50467.00 }, new[] { 50466.50, 50634.00 } } },
            { "a $50 credit and debit between fills", new[] { new[] { 49794.50, 50298.50, 50467.00, 50517.00, 50467.00 }, new[] { 50466.50, 50634.00 } } },
            { "a $50 debit and credit after the net", new[] { new[] { 49794.50, 50298.50, 50467.00 }, new[] { 50466.50, 50634.00, 50584.00, 50634.00 } } },
            { "an extra fee refunded", new[] { new[] { 49794.50, 50298.50, 50467.00 }, new[] { 50466.50, 50466.00, 50466.50, 50634.00 } } },
            { "an extra fee hidden in a lot", new[] { new[] { 49794.50, 50298.50, 50467.00 }, new[] { 50466.50, 50466.00, 50634.00 } } },
            { "a first exit fee never posted alone", new[] { new[] { 50298.50, 50467.00 }, new[] { 50466.50, 50634.00 } } },
            { "a last exit fee never posted alone", new[] { new[] { 49794.50, 50298.50, 50467.00 }, new[] { 50634.00 } } },
            { "no exit fee posted alone", new[] { new[] { 50466.50 }, new[] { 50634.00 } } },
            { "a lot off by ten cents", new[] { new[] { 49794.50, 50298.60, 50467.00 }, new[] { 50466.50, 50634.00 } } },
            { "a lot off by a dollar", new[] { new[] { 49794.50, 50297.50, 50467.00 }, new[] { 50466.50, 50634.00 } } },
            { "a cent that comes and goes", new[] { new[] { 49794.50, 50298.50, 50467.00 }, new[] { 50467.01, 50467.00, 50466.50, 50634.00 } } }
        };
        foreach (var path in bad)
        {
            Exit(-1, path.Value[0], path.Value[1]).Refuses(50634, path.Key);
            Release();
        }
    }

    static void TamperedEntry()
    {
        foreach (double[] entry in new[] { new[] { 49798.50, 49799.00, 49796.50 }, new[] { 49797.50, 49798.50, 49796.50 },
                                           new[] { 49846.50, 49796.50 }, new[] { 49794.50 } })
        {
            var d = Before();
            d.Reserve(-1, 5, 27730);
            d.Part(d.E, 1, 27730);
            d.Part(d.E, 4, 27729.75);
            d.Post(entry);
            foreach (var leg in d.legs.Where(l => l.Name == "Profit target").ToArray())
            {
                d.Market = leg.LimitPrice;
                d.Part(leg, leg.Quantity, leg.LimitPrice);
            }
            // Both targets pay 300 points. The fees and lots themselves are clean.
            if (d.Account.Cash == 49796.50) d.Post(49796.00, 50396.00, 50394.00, 52794.00); else d.Post(50394.00, 52794.00);
            d.Refuses(52794, "entry debits " + string.Join(", ", entry));
            Release();
        }
    }

    // Half a fee has five milliseconds to complete, on either side of the trade.
    static void SlowFee()
    {
        var d = Live();
        d.Part(d.X, 4, 27645.75);
        d.Post(49794.50, 50298.50, 50467.00);
        d.Part(d.X, 1, 27646);
        d.Post(50466.75);
        Thread.Sleep(20);
        d.Post(50466.50, 50634.00);
        d.Refuses(50634, "a slow exit fee");
        Release();

        d = Before();
        d.Reserve(-1, 2, 27730);
        d.Part(d.E, 1, 27730);
        d.Post(49798.75);
        Thread.Sleep(20);
        d.Post(49798.50);
        d.Part(d.E, 1, 27729.75);
        d.Post(49798.00);
        foreach (var leg in d.legs.Where(l => l.Name == "Profit target").ToArray())
        {
            d.Market = leg.LimitPrice;
            d.Part(leg, 1, leg.LimitPrice);
        }
        d.Post(49797.50, 50397.50, 50397.00, 50997.00);
        d.Refuses(50997, "a slow entry fee");
        Release();

        // A component can arrive long before its own execution callback. The window then starts at the callback,
        // where the first cash read after the fill is counted brings the rest.
        d = Before();
        d.Reserve(-1, 5, 27730);
        d.Part(d.E, 1, 27730);
        d.Post(49798.50);
        d.Account.OnRead = () => { if (d.Get<int>("filledQty") == 5) { d.Account.OnRead = null; d.Post(49796.50); } };
        d.Part(d.E, 4, 27729.75, new[] { 49797.75 }, 20);
        d.Flatten(27645.75);
        d.Part(d.X, 4, 27645.75);
        d.Post(49794.50, 50298.50, 50467.00);
        d.Part(d.X, 1, 27646);
        d.Post(50466.50, 50634.00);
        d.Commits(50634);
    }

    // A fee that never arrives, or one too many, leaves the wrong final cash. That times out into HOLD.
    static void WrongNet()
    {
        foreach (double[] last in new[] { new[] { 50634.50 }, new[] { 50466.50, 50634.00, 50633.50 } })
        {
            var d = Exit(-1, new[] { 49794.50, 50298.50, 50467.00 }, last);
            d.Tick();
            Check(d.Marked && d.Get<bool>("entryActive") && d.Confirmed(50634) == 0, "wrong cash cannot commit");
            var age = d.Get<Stopwatch>("cashAge");
            typeof(Stopwatch).GetField("_elapsed", Private).SetValue(age, 65L * Stopwatch.Frequency);
            d.Tick();
            Check(d.Held && d.Get<string>("holdReason") == "trade cash or cleanup unconfirmed for 60 seconds" && d.Marked, "timed out into HOLD");
            Release();
        }
    }

    // A balance that returns after the net was accepted by value alone before the trail kept the order.
    static void Replayed()
    {
        var d = Rates();
        d.Reserve(1, 1, 27600);
        d.Part(d.E, 1, 27600);
        d.Post(49999.50);
        d.Flatten(27605);
        d.Part(d.X, 1, 27605);
        d.Post(50009.00, 49999.50, 50009.00);
        d.Refuses(50009, "the entry balance after the net");
        Release();

        d = Rates();
        d.Reserve(1, 1, 27600);
        d.Part(d.E, 1, 27600);
        d.Post(49999.50);
        d.Flatten(27605);
        d.Part(d.X, 1, 27605);
        d.Post(50009.00);
        d.Commits(50009);
    }

    // Only the cache ever showed these balances, one inside the entry debit and one below it,
    // followed either by split exit postings or by one combined final net posting (SPD-021).
    static void CacheOnly()
    {
        // Control: identical trade with no phantom cached balance commits on one combined final net posting.
        var ok = Before();
        ok.Reserve(-1, 5, 27730);
        ok.Part(ok.E, 1, 27730);
        ok.Post(49798.50);
        ok.Part(ok.E, 4, 27729.75);
        ok.Post(49796.50);
        ok.Market = 27430;
        foreach (var leg in ok.legs.Where(l => l.Name == "Profit target").ToArray()) ok.Part(leg, leg.Quantity, leg.LimitPrice);
        ok.Post(52794.00);
        ok.Commits(52794);
        Release();

        foreach (double cached in new[] { 49798.80, 49790.00 })
        {
            foreach (double[] closing in new[] {
                new[] { 49796.00, 50396.00, 50394.00, 52794.00 },
                new[] { 52794.00 }
            })
            {
                var d = Before();
                d.Reserve(-1, 5, 27730);
                d.Part(d.E, 1, 27730);
                if (cached > 49798.50) { d.Account.Cash = cached; d.Tick(); }
                d.Post(49798.50);
                d.Part(d.E, 4, 27729.75);
                d.Post(49796.50);
                if (cached < 49796.50) { d.Account.Cash = cached; d.Tick(); d.Account.Cash = 49796.50; }
                d.Market = 27430;
                foreach (var leg in d.legs.Where(l => l.Name == "Profit target").ToArray()) d.Part(leg, leg.Quantity, leg.LimitPrice);
                d.Post(closing);
                d.Refuses(52794, "an unexplained cached balance of " + cached + " (" + closing.Length + " close post)");
                Release();
            }
        }
    }

    // A target closes four of five micros. The broker pairs one of them with the other entry price.
    static DispatchTests Target()
    {
        var d = Before();
        d.Reserve(-1, 5, 27730, target: 200);
        d.Part(d.E, 1, 27730);
        d.Post(49798.50);
        d.Part(d.E, 4, 27729.75);
        d.Post(49796.50);
        d.Market = 27679.75;
        d.Part(d.legs[3], 4, 27679.75);
        d.Tick();
        Check(d.closed == 4 && !d.Held, "target filled");
        return d;
    }

    static void PartialThenExit()
    {
        var d = Target();
        d.Post(49794.50);
        Check(!(bool)d.Call("OrdinaryCashSafe", true), "a fee alone proves nothing");
        d.Post(50094.50);
        Check(!(bool)d.Call("OrdinaryCashSafe", true), "three of four micros prove nothing");
        d.Post(50195.00);
        d.Tick();
        Check((bool)d.Call("OrdinaryCashSafe", true) && d.Get<bool>("partialCash") && !d.Held, "both lots explain the close");
        d.Flatten(27700);
        d.Part(d.X, 1, 27700);
        d.Post(50194.50, 50254.00);
        d.Commits(50254);
        Release();

        // The same partial, then one update for the last fee and lot.
        d = Target();
        d.Post(49794.50, 50094.50, 50195.00);
        d.Flatten(27700);
        d.Part(d.X, 1, 27700);
        d.Post(50254.00);
        d.Commits(50254);
        Release();

        // The proven balances of the partial, replayed before that last update.
        d = Target();
        d.Post(49794.50, 50094.50, 50195.00);
        d.Tick();
        d.Post(50094.50, 50195.00);
        d.Market = 27680;
        d.Part(d.legs[1], 1, 27680);
        d.Post(50294.00);
        d.Refuses(50294, "a replayed partial close");
        Release();

        foreach (double[] path in new[] {
            new[] { 50096.50, 50197.00 },                                  // no exit fee
            new[] { 49794.50, 49895.00, 49995.50, 50195.50 },              // the one micro at 27730 closed twice
            new[] { 49794.50, 50094.50, 50195.00, 50194.50 },              // the fifth micro's fee, not yet executed
            new[] { 49794.50, 50094.50, 50195.00, 50194.50, 50195.00 },    // and taken back
            new[] { 49794.50, 50144.50, 50195.00 },                        // $50 too early
            new[] { 49794.50, 50094.50, 50195.00, 50254.50 } })            // the fifth micro's lot, not yet executed
        {
            d = Target();
            d.Post(path);
            d.Tick();
            Check(!(bool)d.Call("OrdinaryCashSafe", true), "unexplained partial cash");
            int before = d.Exits;
            d.Market = 27700;
            d.Deadline();
            d.Tick();
            Check(d.Exits == before && d.Get<bool>("exitWanted") && d.Marked, "FPX withheld after " + string.Join(", ", path));
            Release();
        }
    }

    // One micro closes at its entry price and posts nothing.
    static void FlatLot()
    {
        var d = Before();
        d.Reserve(-1, 5, 27730);
        d.Part(d.E, 1, 27730);
        d.Post(49798.50);
        d.Part(d.E, 4, 27729.75);
        d.Post(49796.50);
        d.Flatten(27730);
        d.Part(d.X, 2, 27730);
        d.Post(49795.50, 49795.00);
        d.Part(d.X, 3, 27730);
        d.Post(49793.50, 49792.00);
        d.Commits(49792);
        Release();

        // A whole close at its entry price, ahead of losses small enough to pass for fees.
        d = Rates();
        var broker = new Broker(50000, .50, 1, -1);
        d.Reserve(-1, 20, 27700);
        foreach (var (qty, price) in new[] { (5, 27700.75), (8, 27700.25), (7, 27700.00) }) { d.Part(d.E, qty, price); d.Post(broker.Open(qty, price)); }
        d.Flatten(27700.75);
        foreach (var (qty, price) in new[] { (5, 27700.75), (1, 27701.00), (14, 27700.50) }) { d.Part(d.X, qty, price); d.Post(broker.Close(qty, price)); }
        d.Commits(49968);
    }

    // First in, first out. The lots of one closing fill post last to first, as on the live account.
    sealed class Broker
    {
        readonly List<double[]> lots = new List<double[]>();
        readonly double entry, exit;
        readonly int side;
        public double Cash;
        public Broker(double cash, double debit, double fee, int side) { Cash = cash; entry = debit; exit = fee - debit; this.side = side; }

        double[] Balances(IEnumerable<double> moves) => moves.Where(m => m != 0).Select(m => Cash = Math.Round(Cash + m, 2)).ToArray();

        // $0.94 a side posts as four components.
        static IEnumerable<double> Fee(double rate, int qty) => rate == .94 ? new[] { .35, .19, .01, .39 }.Select(c => -c * qty) : new[] { -rate * qty };

        public double[] Open(int qty, double price) { lots.Add(new[] { price, qty }); return Balances(Fee(entry, qty)); }

        public double[] Close(int qty, double price)
        {
            var moves = new List<double>();
            for (int left = qty; left > 0;)
            {
                int n = (int)Math.Min(left, lots[0][1]);
                moves.Insert(0, side * (price - lots[0][0]) * 2 * n);
                left -= n;
                if ((lots[0][1] -= n) == 0) lots.RemoveAt(0);
            }
            return Balances(Fee(exit, qty).Concat(moves));
        }
    }

    // Splits a trade over several fills on both sides. The caller may change any posting of the exit.
    static DispatchTests Split(int seed, double debit, double fee, int qty, int parts, int spread, int points, Action<List<double[]>> change = null)
    {
        var random = new Random(seed);
        int side = random.Next(2) * 2 - 1;
        var d = Rates(debit, fee);
        var broker = new Broker(50000, debit, fee, side);
        int[] Sizes()
        {
            var cuts = Enumerable.Range(1, qty - 1).OrderBy(i => random.Next()).Take(parts - 1).OrderBy(i => i).ToList();
            cuts.Add(qty);
            return cuts.Select((c, i) => c - (i == 0 ? 0 : cuts[i - 1])).ToArray();
        }
        double Price(double around) => around + random.Next(spread + 1) * .25;

        d.Reserve(side, qty, 27700);
        foreach (int n in Sizes())
        {
            double price = Price(27700);
            d.Part(d.E, n, price);
            d.Post(broker.Open(n, price));
        }
        d.Tick();
        double middle = 27700 + side * points;
        d.Flatten(middle);
        var fills = Sizes().Select(n => new { n, price = Price(middle) }).ToArray();
        var posts = fills.Select(f => broker.Close(f.n, f.price)).ToList();
        change?.Invoke(posts);
        for (int i = 0; i < fills.Length; ++i) { d.Part(d.X, fills[i].n, fills[i].price); d.Post(posts[i]); }
        return d;
    }

    static void RandomSplits()
    {
        double[][] rates = { new[] { .50, 1 }, new[] { .95, 1.90 }, new[] { .94, 1.88 } };
        for (int seed = 0; seed < 24; ++seed)
        {
            var rate = rates[seed % 3];
            int qty = 5 + seed * 7 % (Most - 4), points = (seed % 2 == 0 ? 1 : -1) * (10 + seed % 5 * 4);
            int parts = 2 + seed % 4;
            var d = Split(seed, rate[0], rate[1], qty, parts, 1 + seed % 4, points);
            double net = d.Get<double>("expectedNetCash");
            Check(Math.Abs(d.Account.Cash - net) <= .005, "simulated broker ends on the exact net");
            d.Tick();
            Check(!d.Held && d.Confirmed(net) == 1 && !d.Marked, "split trade " + seed + " commits, reason: " + d.Get<string>("holdReason"));
            Release();

            // The same trade with $50 credited and taken back somewhere in the exit.
            d = Split(seed, rate[0], rate[1], qty, parts, 1 + seed % 4, points, posts => {
                int i = seed % posts.Count, k = seed % posts[i].Length;
                var changed = posts[i].ToList();
                changed.InsertRange(k + 1, new[] { posts[i][k] + 50, posts[i][k] });
                posts[i] = changed.ToArray();
            });
            d.Refuses(net, "split trade " + seed + " with $50 in and out");
            Release();
        }
    }

    // The largest order with every fill at its own price, then the longest search there is.
    static void Bounded()
    {
        double Best(DispatchTests x, bool expected)
        {
            // The first calls are unoptimized here. NT8 compiles the method once, before the first trade.
            double best = double.MaxValue;
            bool same = true;
            var limit = Stopwatch.StartNew();
            for (int i = 0; i < 300 || (best >= 1 && limit.Elapsed.TotalSeconds < 5); ++i)
            {
                long from = Stopwatch.GetTimestamp();
                bool verdict = (bool)x.Call("CashPathAgrees");
                best = Math.Min(best, (Stopwatch.GetTimestamp() - from) * 1000.0 / Stopwatch.Frequency);
                same &= verdict == expected;
            }
            Check(same, "same verdict every time");
            return best;
        }
        var d = Split(3, .50, 1, Most, 8, 7, 30);
        Check(d.Get<int>("cashSteps") >= 24, "eight fills on each side");
        double proof = Best(d, true);
        d.Tick();
        Check(!d.Held && !d.Marked, "largest split trade commits, reason: " + d.Get<string>("holdReason"));
        Release();

        // Exits around the entry prices, posted as one lot per fill, with one tick moved between two of them.
        double search = 0;
        for (int seed = 0; seed < 6; ++seed)
        {
            d = Split(seed, .50, 1, Most, 8, 7, 1, posts => {
                for (int i = 0; i < posts.Count; ++i) posts[i] = new[] { posts[i][0], posts[i].Last() };
                posts[2][1] += .5;
            });
            search = Math.Max(search, Best(d, (bool)d.Call("CashPathAgrees")));
            Release();
        }
        Console.WriteLine("cash proof {0} micros: valid trade {1:F3} ms, longest search {2:F3} ms", Most, proof, search);
        Check(proof < 1 && search < 1, "under a millisecond");
    }

    // More events than the trail holds. They are counted, never stored, and prove nothing.
    static void Overflow()
    {
        var d = Live();
        for (int i = 0; i < 700; ++i) d.Post(49796.50 - (i + 1) % 2 * .01);
        d.Part(d.X, 4, 27645.75);
        d.Post(49794.50, 50298.50, 50467.00);
        d.Part(d.X, 1, 27646);
        d.Post(50466.50, 50634.00);
        Check(d.Get<int>("cashSteps") == d.Get<double[]>("cashTrail").Length + 1, "bounded trail");
        d.Refuses(50634, "an overflowing trail");
    }

    static void CashTrailTests(Action<string, Action> test)
    {
        test("cash trail, live trade of 22 December, 49799.00 to 50634.00", Golden);
        test("cash trail, loss, coalesced lots and other posting orders", Variants);
        test("cash trail, cash before the execution callbacks", CashFirst);
        test("cash trail, tampered exit cash", Tampered);
        test("cash trail, tampered entry cash", TamperedEntry);
        test("cash trail, slow fee components", SlowFee);
        test("cash trail, fee missing or charged twice", WrongNet);
        test("cash trail, balance replayed after the net", Replayed);
        test("cash trail, balance seen only in the cache", CacheOnly);
        test("cash trail, target across two entry prices, then FPX", PartialThenExit);
        test("cash trail, lot closed at its entry price", FlatLot);
        test("cash trail, 24 random split trades, clean and tampered", RandomSplits);
        test("cash trail, " + Most + " micros in 8 by 8 fills under a millisecond", Bounded);
        test("cash trail, overflow", Overflow);
    }
}
