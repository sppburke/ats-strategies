using System;
using System.Linq;
using NinjaTrader.NinjaScript.AddOns.AtsWork;

internal static partial class EngineTests
{
    public static void UncertainOrderReports()
    {
        foreach (var answer in new[]{(Answer)99, Answer.Filled})
        {
            var b = NewBook();
            var r = Route(b, "source", 4);
            b.Signal(r.Config.Id, 1, 100, ExitKind.Signal, 0, Start);
            var c = OnlySubmit(b, Quote(Start));
            b.OrderUpdate(c.OrderId, answer, 2, 100, Start);
            Check.True(b.Blocked && !b.FindTicket(c.OrderId).Terminal, "uncertain finality must preserve reservation");
            Check.Equal(2, r.Virtual, "count valid partial despite uncertain state");
            b.OrderUpdate(c.OrderId, Answer.Cancelled, 3, 101, Start);
            b.OrderUpdate(c.OrderId, Answer.Working, 2, 100, Start);
            Check.Equal(3, r.Virtual, "eventual terminal books only the difference");
            Check.Near(101, r.Average, "cumulative average after uncertain report");
        }

        var neg = NewBook();
        var source = Route(neg, "quantity");
        neg.Signal(source.Config.Id, 1, 100, ExitKind.Signal, 0, Start);
        var order = OnlySubmit(neg, Quote(Start));
        neg.OrderUpdate(order.OrderId, Answer.Working, -1, 0, Start);
        Check.True(neg.Blocked && !neg.FindTicket(order.OrderId).Terminal, "negative working quantities require an alarm");
    }

    public static void UnsolicitedCancellation()
    {
        var b = NewBook();
        b.Config.MaxRetries = 1;
        var r = Route(b, "source", 5);
        b.Signal(r.Config.Id, 1, 100, ExitKind.Signal, 0, Start);
        var entry = OnlySubmit(b, Quote(Start));
        b.OrderUpdate(entry.OrderId, Answer.Cancelled, 3, 100, Start);
        Check.Equal(3, r.Virtual, "cancel may contain new fills");
        Check.True(r.EntryPaused && b.Events.Any(e=>e.Event=="alarm"), "cancelled entry must not silently relaunch");
        var now = Start.AddMinutes(1);
        b.Signal(r.Config.Id, 0, 100, ExitKind.Stop, 0, now);
        var exit = OnlySubmit(b, Quote(now));
        b.OrderUpdate(exit.OrderId, Answer.Cancelled, 1, 100, now);
        Check.Equal(2, r.Virtual, "partial during unsolicited exit cancel");
        Check.True(r.RetryAfter>now && !b.Blocked, "unsolicited exit cancel has bounded retries");
        now = now.AddMinutes(1);
        b.OrderUpdate(OnlySubmit(b, Quote(now)).OrderId, Answer.Cancelled, 0, 0, now);
        Check.True(b.Blocked, "repeated venue cancellations must stop retrying");
    }

    public static void LateFillAfterParentClosure()
    {
        foreach (bool replacement in new[]{false,true})
        {
            var b = NewBook();
            var r = Route(b, "source", 5);
            r.Config.PassiveSeconds = 1;
            b.Signal(r.Config.Id, 1, 100, ExitKind.Signal, 0, Start);
            var near = OnlySubmit(b, Quote(Start));
            var parent = b.Parents.Single();
            b.OrderUpdate(near.OrderId, Answer.Working, 0, 0, Start);
            var now = Start.AddSeconds(2);
            if (!replacement) b.StopEntries(now);
            Check.True(b.Step(Quote(now)).Any(c=>c.Action==ActionKind.Cancel), "request owned cancel");
            b.OrderUpdate(near.OrderId, Answer.Cancelled, 0, 0, now);
            if (replacement) Fill(b, OnlySubmit(b, Quote(now)), now);
            Check.True(parent.Closed, "original intent is completed or recorded unfilled");
            int before = r.Virtual;
            int used = b.Used;
            b.OrderUpdate(near.OrderId, Answer.Filled, 5, 100, now);
            Check.True(b.Blocked, "contradictory terminal must alarm");
            Check.Equal(before+5, r.Virtual, "late fill still changes real inventory");
            Check.Equal(used+5, b.Used, "late fill consumes the released participation allowance");
            Check.Equal(before, parent.Done, "closed parent must keep its original completion record");
            var fill = b.Events.Last(e=>e.Event=="fill");
            Check.True(string.IsNullOrEmpty(fill.Parent) && fill.Kind=="LateFill", "unplanned fill lacks an intended parent");
            RoundTrip(b).Validate();
        }
    }

    public static void ProtectionWithNoOrderRoom()
    {
        var b = NewBook();
        b.Config.MaxPosition = 1;
        b.Config.ProtectionTicks = 4;
        var first = Route(b, "first");
        var another = Route(b, "another");
        b.Signal(first.Config.Id, 1, 100, ExitKind.Signal, 0, Start);
        Fill(b, OnlySubmit(b, Quote(Start)), Start);
        var now = Start.AddSeconds(1);
        var stop = OnlySubmit(b, Quote(now));
        b.OrderUpdate(stop.OrderId, Answer.Working, 0, 0, now);
        now = Start.AddMinutes(1);
        b.Signal(another.Config.Id, 1, 100, ExitKind.Signal, 0, now);
        Check.Equal(0, b.Step(Quote(now)).Count, "impossible entry must leave valid protection alone");
        b.Reconcile(0, now);
        Check.True(b.Blocked, "foreign close causes position mismatch");
        b.Flatten(true, now);
        Check.True(b.Step(Quote(now)).Any(c=>c.Action==ActionKind.Cancel && c.OrderId==stop.OrderId),
            "old sell stop could reopen a broker-flat instrument");
    }

    public static void MandatoryExitWarnings()
    {
        var b = NewBook();
        b.Config.MaxPosition = 1;
        var l = Route(b, "long");
        var s = Route(b, "short");
        b.Signal(l.Config.Id, 1, 100, ExitKind.Signal, 0, Start);
        b.Signal(s.Config.Id, -1, 100, ExitKind.Signal, 0, Start);
        b.Step(Quote(Start));
        var now = Start.AddMinutes(1);
        b.Signal(l.Config.Id, 0, 100, ExitKind.Signal, 0, now);
        b.Signal(s.Config.Id, 0, 100, ExitKind.Signal, 0, now);
        var stale = Quote(now);
        stale.LastTick = Start;
        Check.Equal(0, b.Step(stale).Count, "no one-sided exposure from matched exit");
        stale.Ask = stale.Bid - .25;
        stale.LastTick = now;
        Check.Equal(0, b.Step(stale).Count, "no cross at inverted quotes");
        Check.Equal(1, b.Events.Count(e=>e.Event=="alarm"), "warn once for stale/crossed offsets");
        Check.Equal(1, l.Virtual, "stale quotes must preserve route lots");
        b.Step(Quote(now.AddSeconds(1)));
        Check.Equal(0, l.Virtual, "offsets close once quote returns");
        Check.Equal(0, s.Virtual, "both sides close");

        b = NewBook();
        b.Config.MaxPosition = 1;
        l = Route(b, "long"); s = Route(b, "short");
        b.Signal(l.Config.Id, 2, 100, ExitKind.Signal, 0, Start);
        b.Signal(s.Config.Id, -1, 100, ExitKind.Signal, 0, Start);
        Fill(b, OnlySubmit(b, Quote(Start)), Start);
        b.Signal(s.Config.Id, 0, 100, ExitKind.Stop, 0, now);
        Check.Equal(0, b.Step(Quote(now)).Count, "buyback cannot violate physical cap");
        Check.True(!b.Blocked && b.Events.Any(e=>e.Event=="alarm"), "cap-constrained mandatory exit needs operator visibility");
        b.Signal(l.Config.Id, 1, 100, ExitKind.Signal, 0, now);
        b.Step(Quote(now.AddSeconds(1)));
        Check.Equal(0, s.Virtual, "new offset frees blocked mandatory exit");
    }

    public static void RecoveryPositionLimits()
    {
        var b = NewBook();
        b.Foreign = b.Config.MaxPosition+1;
        bool rejected = false;
        try { b.Validate(); } catch (ArgumentException) { rejected=true; }
        Check.True(rejected, "foreign baseline exceeds physical limit");

        foreach (bool checkRoute in new[]{false,true})
        {
            b = NewBook();
            var r = Route(b, "source", 3);
            b.Signal(r.Config.Id, 1, 100, ExitKind.Signal, 0, Start);
            OnlySubmit(b, Quote(Start));
            if (checkRoute)
            {
                r.Config.MaxContracts = 1;
                r.Wanted = 1;
            }
            else b.Config.MaxPosition = 1;
            b = RoundTrip(b);
            rejected=false;
            try { b.Validate(); } catch (ArgumentException) { rejected=true; }
            Check.True(rejected, "pending order exceeds recovered exposure limit");
        }
    }

    public static void CancelWithTargetOnly()
    {
        var b = NewBook();
        var r = Route(b, "source");
        r.Config.PassiveSeconds = 30;
        b.Signal(r.Config.Id, 1, 100, ExitKind.Signal, 0, Start);
        var child = OnlySubmit(b, Quote(Start));
        b.OrderUpdate(child.OrderId, Answer.Working, 0, 0, Start);
        var f = Quote(Start.AddSeconds(1));
        f.Connected = false;
        Check.Equal(0, b.Step(f).Count, "disconnected target cannot acknowledge cancellation");
        f.CancellationConnected = true;
        var actions = b.Step(f);
        Check.True(actions.Count==1 && actions[0].Action==ActionKind.Cancel && actions[0].OrderId==child.OrderId,
            "source gate cannot suppress cancellation at a reachable target");
    }

    public static void CrossAtVenueRateLimit()
    {
        var b = NewBook(10);
        b.Config.MaxOrdersPerMinute = 1;
        var seed = Route(b, "existing");
        var a = Route(b, "long");
        var z = Route(b, "short");
        b.Signal(seed.Config.Id, 1, 100, ExitKind.Signal, 0, Start);
        Fill(b, OnlySubmit(b, Quote(Start)), Start);
        var now = Start.AddSeconds(50);
        b.Signal(a.Config.Id, 2, 100, ExitKind.Signal, 0, now);
        b.Signal(z.Config.Id, -1, 100, ExitKind.Signal, 0, now);
        Check.Equal(0, b.Step(Quote(now)).Count, "venue rate precludes sending unmatched excess");
        Check.Equal(1, a.Virtual, "buy offset available before entry deadline");
        Check.Equal(-1, z.Virtual, "sell offset available despite venue rate limit");
        Check.Equal(1, b.ExternalQuantity, "local transfer preserved physical inventory");
    }
}
