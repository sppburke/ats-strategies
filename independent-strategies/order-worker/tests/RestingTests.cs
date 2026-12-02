using System;
using System.Linq;
using NinjaTrader.NinjaScript.AddOns.AtsWork;

internal static partial class EngineTests
{
    public static void RestingAndControls()
    {
        var b = NewBook(10);
        var r = Route(b, "passive", 12);
        r.Config.EntryMinutes = 2;
        r.Config.PassiveSeconds = 3;
        b.Signal("passive", 1, 100, ExitKind.Signal, 0, Start);
        var first = OnlySubmit(b, Quote(Start));
        Check.Equal(Style.Limit, first.Type, "near-side limit");
        Check.Near(100, first.Price, "buy at bid");
        b.OrderUpdate(first.OrderId, Answer.Working, 0, 0, Start);
        var cancel = b.Step(Quote(Start.AddSeconds(4)));
        Check.True(cancel.Any(x => x.OrderId == first.OrderId && x.Action == ActionKind.Cancel), "passive timeout");
        Check.Equal(0, Submits(cancel).Count, "crossing before passive cancel ack");
        b.OrderUpdate(first.OrderId, Answer.Cancelled, 0, 0, Start.AddSeconds(5));
        var aggressive = OnlySubmit(b, Quote(Start.AddSeconds(10)));
        Check.Equal(Style.Market, aggressive.Type, "passive fallback");
        Fill(b, aggressive, Start.AddSeconds(10));
        b.CancelAll(Start.AddSeconds(11));
        Check.Equal(0, Submits(b.Step(Quote(Start.AddMinutes(1)))).Count, "cancel all must suspend new demand");

        b = NewBook();
        b.Config.ProtectionTicks = 8;
        r = Route(b, "protect", 5);
        b.Signal("protect", 1, 100, ExitKind.Signal, 0, Start);
        Fill(b, OnlySubmit(b, Quote(Start)), Start);
        var later = Start.AddMinutes(1);
        var stop = OnlySubmit(b, Quote(later));
        Check.Equal(Style.StopMarket, stop.Type, "net protection type");
        Check.Equal(-5, stop.SignedQuantity, "net protection size");
        Check.Near(98, stop.Price, "net protection price");
        b.OrderUpdate(stop.OrderId, Answer.Working, 0, 0, later);
        var down = Quote(later.AddSeconds(1));
        down.Connected = false;
        Check.Equal(0, b.Step(down).Count, "disconnection must leave exchange stop alone");
        later = later.AddSeconds(2);
        b.Flatten(true, later);
        var actions = b.Step(Quote(later));
        Check.True(actions.Any(c => c.Action == ActionKind.Cancel && c.OrderId == stop.OrderId), "flatten cancels stop first");
        Check.Equal(0, Submits(actions).Count, "flatten raced exchange stop");
        b.OrderUpdate(stop.OrderId, Answer.Working, 2, 98, later);
        b.OrderUpdate(stop.OrderId, Answer.Cancelled, 2, 98, later);
        later = later.AddMinutes(1);
        var close = OnlySubmit(b, Quote(later, 1));
        Check.Equal(Style.Market, close.Type, "emergency market close");
        Check.Equal(-3, close.SignedQuantity, "emergency flatten covers exact residual despite volume cap");
        Fill(b, close, later);
        Check.Equal(0, r.Virtual, "exit and protective fills conserve inventory");
        Check.Equal(0, Submits(b.Step(Quote(later.AddMinutes(1)))).Count, "flat stopped book sends no order");

        b = NewBook();
        b.Config.ProtectionTicks = 8;
        Route(b, "long");
        Route(b, "short");
        b.Signal("long", 2, 100, ExitKind.Signal, 0, Start);
        Fill(b, OnlySubmit(b, Quote(Start)), Start, 100);
        later = Start.AddMinutes(1);
        b.Signal("long", 7, 110, ExitKind.Signal, 0, later);
        b.Signal("short", -5, 110, ExitKind.Signal, 0, later);
        Check.Equal(0, Submits(b.Step(Quote(later, 10000, 110))).Count, "balanced internal change");
        stop = OnlySubmit(b, Quote(later.AddSeconds(1), 10000, 110));
        Check.Equal(-2, stop.SignedQuantity, "protection follows actual net exposure");
        Check.Near(98, stop.Price, "internal crosses cannot change external stop basis");
    }
}
