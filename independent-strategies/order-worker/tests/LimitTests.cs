using System;
using System.Linq;
using NinjaTrader.NinjaScript.AddOns.AtsWork;

internal static partial class EngineTests
{
    public static void MirrorCannotStarveExit()
    {
        var b = NewBook();
        var a = Route(b, "target", 3);
        var other = Route(b, "other", 4);
        a.Config.MirrorTargets = true;
        b.Signal("target", 1, 100, ExitKind.Signal, 105, Start);
        b.Signal("other", 1, 100, ExitKind.Signal, 0, Start);
        Fill(b, OnlySubmit(b, Quote(Start)), Start);
        var next = Start.AddSeconds(1);
        var limit = OnlySubmit(b, Quote(next));
        Check.Equal(Style.Limit, limit.Type, "reserve first route target");
        b.OrderUpdate(limit.OrderId, Answer.Working, 0, 0, next);
        next = Start.AddMinutes(1);
        b.Signal("other", 0, 100, ExitKind.Stop, 0, next);
        var commands = b.Step(Quote(next));
        if (commands.Any(x => x.Action == ActionKind.Cancel && x.OrderId == limit.OrderId))
        {
            b.OrderUpdate(limit.OrderId, Answer.Cancelled, 0, 0, next);
            commands = commands.Concat(b.Step(Quote(next.AddSeconds(1)))).ToList();
        }
        var urgent = Submits(commands);
        Check.Equal(1, urgent.Count, "unrelated live same-side mirror starved a stop");
        Check.Equal(-4, urgent[0].SignedQuantity, "stop size independent of other route");
        Fill(b, urgent[0], next.AddSeconds(1));
        Check.Equal(0, other.Virtual, "mandatory stop completed");
        Check.Equal(3, a.Virtual, "unrelated limit route unaffected");
    }

    // 2026-12-01, Playback: with one contract a minute for the book, two equal entries must share it, not go to the lower route ID every minute.
    public static void EqualDemandsAlternate()
    {
        var b = NewBook();
        var a = Route(b, "a", 5);
        var c = Route(b, "b", 5);
        a.Config.EntryMinutes = 5;
        c.Config.EntryMinutes = 5;
        b.Signal("a", 1, 100, ExitKind.Signal, 0, Start);
        b.Signal("b", 1, 100, ExitKind.Signal, 0, Start);
        for (int m = 0; m < 4; m++)
        {
            DateTime now = Start.AddMinutes(m);
            var sent = Submits(b.Step(Quote(now, 1)));
            Check.Equal(1, sent.Count, "one order a minute at minute " + m);
            Check.Equal(1, sent[0].SignedQuantity, "one contract a minute at minute " + m);
            Fill(b, sent[0], now);
        }
        Check.Equal(2, a.Virtual, "first route's share of four contracts");
        Check.Equal(2, c.Virtual, "second route's share of four contracts");
    }

    public static void Participation()
    {
        var b = NewBook(10);
        b.Config.WorkedShare = .1;
        b.Config.InstantShare = .04;
        var r = Route(b, "entry", 90);
        r.Config.EntryMinutes = 3;
        b.Signal("entry", 1, 100, ExitKind.Signal, 0, Start);
        for (int i = 0; i < 12; i++)
        {
            DateTime now = Start.AddSeconds(i * 10);
            double realized = 20 * (1 + i % 6);
            var f = Quote(now, 100);
            f.Realized = realized;
            foreach (var c in Submits(b.Step(f)))
            {
                int perSlice = Math.Max(1, (int)(Math.Min(100, realized) * .04));
                Check.True(c.SignedQuantity <= perSlice, "instant cap violated in slice " + i);
                Fill(b, c, now);
            }
            int minuteVolume = r.Virtual - (i < 6 ? 0 : 10);
            int cap = Math.Max(1, (int)(Math.Min(100, realized) * .1));
            Check.True(minuteVolume <= cap, "cumulative worked cap at slice " + i);
            if (i % 6 == 5) Check.Equal(10, minuteVolume, "participation headroom fully used");
        }

        // Send once near a minute boundary. A new civil minute cannot reset a
        // rolling submission-rate limit.
        b = NewBook(10);
        b.Config.MaxOrdersPerMinute = 1;
        b.Config.MaxOrder = 1;
        r = Route(b, "rate", 9);
        r.Config.EntryMinutes = 3;
        var t0 = Start.AddSeconds(50);
        b.Signal("rate", 1, 100, ExitKind.Signal, 0, t0);
        Fill(b, OnlySubmit(b, Quote(t0)), t0);
        for (int i = 1; i < 60; ++i)
            Check.Equal(0, Submits(b.Step(Quote(t0.AddSeconds(i)))).Count, "rolling rate boundary " + i);
        Fill(b, OnlySubmit(b, Quote(t0.AddMinutes(1))), t0.AddMinutes(1));
        Check.Equal(2, r.Virtual, "released after rolling minute expired");
    }

    public static void ContradictoryBroker()
    {
        var b = NewBook();
        var r = Route(b, "cancelled", 4);
        b.Signal("cancelled", 1, 100, ExitKind.Signal, 0, Start);
        var child = OnlySubmit(b, Quote(Start));
        b.OrderUpdate(child.OrderId, Answer.Cancelled, 0, 0, Start);
        var later = Start.AddSeconds(1);
        b.OrderUpdate(child.OrderId, Answer.Working, 1, 100, later);
        Check.True(b.Blocked && !string.IsNullOrEmpty(b.Alarm), "fill after definitive terminal must alarm");
        Check.Equal(1, r.Virtual, "account every real fill despite contradiction");
        b.Reconcile(1, later);
        Check.Equal(0, Submits(b.Step(Quote(later))).Count, "contradiction left book active");

        b = NewBook();
        r = Route(b, "corrected", 4);
        b.Signal("corrected", 1, 100, ExitKind.Signal, 0, Start);
        child = OnlySubmit(b, Quote(Start));
        Fill(b, child, Start, 100);
        int before = r.Virtual;
        b.OrderUpdate(child.OrderId, Answer.Filled, before, 100.25, later);
        Check.True(b.Blocked, "same cumulative quantity with amended price must alarm");
        Check.Equal(before, r.Virtual, "price correction cannot create another fill");
    }

    public static void DispatchRate()
    {
        var b = NewBook(1);
        b.Config.MaxOrdersPerMinute = b.Config.MaxOrder = 1;
        var r = Route(b,"delayed",4);
        r.Config.EntryMinutes = 4;
        b.Signal("delayed",1,100,ExitKind.Signal,0,Start);
        var c = OnlySubmit(b,Quote(Start));
        var sent = Start.AddSeconds(8);
        b.MarkSubmitted(b.FindTicket(c.OrderId),sent);
        Fill(b,c,sent);
        Check.Equal(sent.AddMinutes(1), b.LimitsExpire(), "finishing a run cannot reset the rolling rate");
        Check.Equal(0, Submits(b.Step(Quote(Start.AddMinutes(1)))).Count, "slow dispatch released its slot too early");
        Check.Equal(1, OnlySubmit(b,Quote(sent.AddMinutes(1))).SignedQuantity, "slot expires sixty seconds after submit");
    }
}
