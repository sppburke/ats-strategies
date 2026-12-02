using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Xml.Serialization;
using NinjaTrader.NinjaScript.AddOns.AtsWork;

internal static partial class EngineTests
{
    // All quoted prices refer to a synthetic, quarter-tick instrument.
    private static readonly DateTime Start = new DateTime(2025, 1, 9, 9, 0, 0);

    private static Frame Quote(DateTime now, int volume = 10000, double bid = 100)
    {
        return new Frame
        {
            Now = now, SessionStart = Start.AddHours(-1), SessionEnd = Start.AddHours(6),
            LastTick = now, Connected = true, Bid = bid, Ask = bid + .25,
            Forecast = volume, Realized = volume
        };
    }

    private static Book NewBook(int sliceSeconds = 60)
    {
        var cfg = new BookSettings
        {
            Instrument = "ES TEST", SliceSeconds = sliceSeconds, MaxPosition = 100,
            MaxOrder = 100, MaxOrdersPerMinute = 100, WorkedShare = .5, InstantShare = .5,
            AckSeconds = 15
        };
        return new Book(cfg, 0);
    }

    private static RouteState Route(Book book, string id, int multiplier = 1)
    {
        var config = new RouteSettings
        {
            Id = id, Multiplier = multiplier, EntryMinutes = 1, ExitMinutes = 1,
            MaxContracts = 100, WorkedShare = .5, InstantShare = .5
        };
        RouteState r = book.Add(config);
        book.Signal(id, 0, 100, ExitKind.Signal, 0, Start);
        return r;
    }

    private static List<Command> Submits(IEnumerable<Command> commands)
    {
        return commands.Where(c => c.Action == ActionKind.Submit).ToList();
    }

    private static Command OnlySubmit(Book b, Frame f)
    {
        List<Command> submits = Submits(b.Step(f));
        Check.Equal(1, submits.Count, "single submit at " + f.Now + ", alarm " + b.Alarm);
        return submits[0];
    }

    private static void Fill(Book b, Command c, DateTime now, double price = 100)
    {
        b.OrderUpdate(c.OrderId, Answer.Filled, Math.Abs(c.SignedQuantity), price, now);
    }

    public static void InternalCross()
    {
        Book b = NewBook();
        var a = Route(b, "buy", 6);
        var z = Route(b, "sell", 6);
        b.Signal("buy", 1, 100, ExitKind.Signal, 0, Start);
        b.Signal("sell", -1, 100, ExitKind.Signal, 0, Start);
        Check.Equal(0, Submits(b.Step(Quote(Start))).Count, "balanced cross sent an external order");
        Check.Equal(6, a.Virtual, "long inventory");
        Check.Equal(-6, z.Virtual, "short inventory");
        Check.Near(100.125, a.Average, "long cross average");
        Check.Near(a.Average, z.Average, "cross sides at same price");
        var later = Start.AddMinutes(1);
        b.Signal("buy", 0, 101, ExitKind.Signal, 0, later);
        b.Signal("sell", 0, 101, ExitKind.Signal, 0, later);
        Check.Equal(0, Submits(b.Step(Quote(later, 10000, 101))).Count, "offsetting exits went outside");
        Check.Equal(0, a.Virtual, "long flat");
        Check.Equal(0, z.Virtual, "short flat");
        Check.Near(300, a.RealizedPnl, "long realized dollars");
        Check.Near(-300, z.RealizedPnl, "short realized dollars");
        b.Reconcile(0, later);
        Check.True(!b.Blocked, "cross ledger failed reconciliation");
    }

    public static void Deadlines()
    {
        var b = NewBook();
        var r = Route(b, "slow", 9);
        r.Config.EntryMinutes = 2;
        b.Signal("slow", 1, 100, ExitKind.Signal, 0, Start);
        for (int minute = 0; minute < 4; ++minute)
        {
            var now = Start.AddMinutes(minute);
            var submits = Submits(b.Step(Quote(now, 1)));
            Check.Equal(minute < 2 ? 1 : 0, submits.Count, "entry deadline minute " + minute);
            foreach (var order in submits)
            {
                Check.Equal(1, order.SignedQuantity, "one-contract minimum");
                Fill(b, order, now);
            }
        }
        Check.Equal(2, r.Virtual, "unfilled entry remainder expired");
        var exit = Start.AddMinutes(4);
        b.Signal("slow", 0, 100, ExitKind.Signal, 0, exit);
        for (int i = 0; i < 2; ++i)
        {
            var now = exit.AddMinutes(i);
            var c = OnlySubmit(b, Quote(now, 1));
            Check.Equal(-1, c.SignedQuantity, "mandatory exit continued");
            Fill(b, c, now);
        }
        Check.Equal(0, r.Virtual, "exit eventually flat past deadline");

        b = NewBook(10);
        r = Route(b, "slices", 12);
        b.Signal("slices", 1, 100, ExitKind.Signal, 0, Start);
        for (int i = 0; i < 6; ++i)
        {
            var now = Start.AddSeconds(i * 10);
            var c = OnlySubmit(b, Quote(now));
            Check.Equal(2, c.SignedQuantity, "equal ten-second slice " + i);
            Fill(b, c, now);
            Check.Equal(0, Submits(b.Step(Quote(now))).Count, "same slice released twice");
        }
        Check.Equal(12, r.Virtual, "six slices completed entry");
    }

    public static void CapsAndPriorities()
    {
        var b = NewBook();
        var small = Route(b, "small");
        var big = Route(b, "big");
        var exit = Route(b, "exit");
        var entry = Route(b, "entry");
        b.Signal("small", 2, 100, ExitKind.Signal, 0, Start);
        b.Signal("big", 6, 100, ExitKind.Signal, 0, Start);
        b.Signal("exit", 3, 100, ExitKind.Signal, 0, Start);
        var seed = OnlySubmit(b, Quote(Start));
        Check.Equal(11, seed.SignedQuantity, "combined initial order");
        Fill(b, seed, Start);
        var m = Start.AddMinutes(1);
        b.Config.WorkedShare = .01;
        b.Config.InstantShare = .01;
        b.Signal("small", 0, 100, ExitKind.Stop, 0, m);
        b.Signal("big", 0, 100, ExitKind.Stop, 0, m);
        b.Signal("exit", 0, 100, ExitKind.Signal, 0, m);
        b.Signal("entry", -3, 100, ExitKind.Signal, 0, m);
        var o = OnlySubmit(b, Quote(m, 400));
        Check.Equal(-4, o.SignedQuantity, "shared minute cap across routes");
        Fill(b, o, m);
        Check.Equal(1, small.Virtual, "small stop received one quarter");
        Check.Equal(3, big.Virtual, "large stop received three quarters");
        Check.Equal(3, exit.Virtual, "signal exit deferred for stops");
        Check.Equal(0, entry.Virtual, "entry deferred for stops");
        entry.Config.EntryMinutes = 5;
        m = m.AddMinutes(1);
        Fill(b, OnlySubmit(b, Quote(m, 400)), m);
        Check.Equal(0, small.Virtual + big.Virtual, "remaining stops first");
        m = m.AddMinutes(1);
        var after = OnlySubmit(b, Quote(m, 400));
        Check.True(after.SignedQuantity <= -3, "mandatory exits missing");
        b.OrderUpdate(after.OrderId, Answer.Working, 2, 100, m);
        Check.Equal(1, exit.Virtual, "first partial allocated to signal exit");
        Check.Equal(0, entry.Virtual, "no entry filled ahead of exit");

        b = NewBook(10);
        var clipped = Route(b, "clip", 20);
        b.Config.MaxOrder = 2;
        b.Config.MaxOrdersPerMinute = 2;
        b.Config.MaxPosition = 3;
        b.Signal("clip", 1, 100, ExitKind.Signal, 0, Start);
        int sent = 0;
        for (int sec = 0; sec < 60; ++sec)
        {
            var now = Start.AddSeconds(sec);
            foreach (var c in Submits(b.Step(Quote(now))))
            {
                Check.True(c.SignedQuantity > 0 && c.SignedQuantity <= 2, "per-order maximum");
                ++sent;
                Fill(b, c, now);
            }
            Check.True(clipped.Virtual <= 3, "book maximum breached");
        }
        Check.True(sent > 0 && sent <= 2, "orders per minute");
        Check.Equal(3, clipped.Virtual, "filled to instrument maximum");
    }

    public static void EntryGates()
    {
        foreach (string gate in new[] { "disconnect", "stale", "spread", "session", "stop entries" })
        {
            var b = NewBook();
            Route(b, "gated");
            b.Signal("gated", 1, 100, ExitKind.Signal, 0, Start);
            var f = Quote(Start);
            if (gate == "disconnect") f.Connected = false;
            if (gate == "stale") f.LastTick = Start.AddMinutes(-1);
            if (gate == "spread") f.Ask += 20;
            if (gate == "session") f.SessionEnd = Start.AddSeconds(30);
            if (gate == "stop entries") b.StopEntries(Start);
            Check.Equal(0, Submits(b.Step(f)).Count, "unsafe entry allowed under " + gate);
        }

        var book = NewBook();
        var r = book.Add(new RouteSettings { Id = "existing" });
        book.Signal("existing", 1, 100, ExitKind.Signal, 0, Start);
        Check.Equal(0, Submits(book.Step(Quote(Start))).Count, "startup adopted a live signal");
        var next = Start.AddMinutes(1);
        book.Adopt("existing", next);
        Fill(book, OnlySubmit(book, Quote(next)), next);
        Check.Equal(1, r.Virtual, "explicit adoption");
        next = next.AddMinutes(1);
        book.Absent("existing", next);
        Fill(book, OnlySubmit(book, Quote(next)), next);
        Check.Equal(0, r.Virtual, "missing strategy worked out");

        book = NewBook();
        book.Config.NoEntryLastMinutes = 1;
        r = Route(book, "closing", 6);
        r.Config.ExitMinutes = 3;
        book.Signal("closing", 1, 100, ExitKind.Signal, 0, Start);
        var sessionEnd = Start.AddMinutes(5);
        var open = Quote(Start);
        open.SessionEnd = sessionEnd;
        Fill(book, OnlySubmit(book, open), Start);
        for (int i = 1; i < 5; ++i)
        {
            var now = Start.AddMinutes(i);
            var f = Quote(now);
            f.SessionEnd = sessionEnd;
            var submits = Submits(book.Step(f));
            Check.Equal(i < 2 ? 0 : 1, submits.Count, "session close minute " + i);
            foreach (var c in submits)
            {
                Check.Equal(-2, c.SignedQuantity, "session lead child");
                Fill(book, c, now);
            }
        }
        Check.Equal(0, r.Virtual, "flat by exclusive session end");
    }
}
